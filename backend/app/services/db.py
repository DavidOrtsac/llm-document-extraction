from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parents[1] / "storage" / "jobs.db"


class JobStore:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    mime_type TEXT NOT NULL,
                    schema_requested TEXT NOT NULL,
                    processing_mode TEXT NOT NULL,
                    language TEXT NOT NULL,
                    document_type TEXT,
                    page_count INTEGER NOT NULL,
                    pages_processed INTEGER NOT NULL DEFAULT 0,
                    result_json TEXT,
                    error TEXT,
                    overall_confidence REAL NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS receipts (
                    receipt_id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL UNIQUE,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    merchant_name TEXT,
                    receipt_date TEXT,
                    total_amount REAL,
                    currency TEXT,
                    payment_method TEXT,
                    item_count INTEGER NOT NULL DEFAULT 0,
                    overall_confidence REAL NOT NULL DEFAULT 0,
                    data_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ledgers (
                    ledger_id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL UNIQUE,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    ledger_name TEXT,
                    organization_name TEXT,
                    statement_date TEXT,
                    period_start TEXT,
                    period_end TEXT,
                    currency TEXT,
                    opening_balance REAL,
                    closing_balance REAL,
                    total_debits REAL,
                    total_credits REAL,
                    entry_count INTEGER NOT NULL DEFAULT 0,
                    overall_confidence REAL NOT NULL DEFAULT 0,
                    data_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ledger_running_items (
                    item_id TEXT PRIMARY KEY,
                    ledger_id TEXT NOT NULL,
                    job_id TEXT NOT NULL,
                    entry_date TEXT,
                    description TEXT NOT NULL,
                    reference TEXT,
                    account_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    debit REAL NOT NULL DEFAULT 0,
                    credit REAL NOT NULL DEFAULT 0,
                    amount REAL NOT NULL DEFAULT 0,
                    running_balance REAL,
                    confidence REAL NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
                """
            )

    def create_job(
        self,
        *,
        job_id: str,
        file_name: str,
        file_path: str,
        mime_type: str,
        schema_requested: str,
        processing_mode: str,
        language: str,
        page_count: int,
    ) -> None:
        now = _utcnow()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO jobs (
                    job_id,
                    status,
                    file_name,
                    file_path,
                    mime_type,
                    schema_requested,
                    processing_mode,
                    language,
                    page_count,
                    pages_processed,
                    created_at,
                    updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job_id,
                    "processing",
                    file_name,
                    file_path,
                    mime_type,
                    schema_requested,
                    processing_mode,
                    language,
                    page_count,
                    0,
                    now,
                    now,
                ),
            )

    def update_progress(self, job_id: str, pages_processed: int) -> None:
        now = _utcnow()
        with self._connect() as conn:
            conn.execute(
                "UPDATE jobs SET pages_processed = ?, updated_at = ? WHERE job_id = ?",
                (pages_processed, now, job_id),
            )

    def complete_job(
        self,
        *,
        job_id: str,
        document_type: str,
        result: dict[str, Any],
        overall_confidence: float,
    ) -> None:
        now = _utcnow()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE jobs
                SET status = ?, document_type = ?, result_json = ?, overall_confidence = ?,
                    pages_processed = page_count, updated_at = ?
                WHERE job_id = ?
                """,
                (
                    "completed",
                    document_type,
                    json.dumps(result),
                    overall_confidence,
                    now,
                    job_id,
                ),
            )

    def fail_job(self, job_id: str, error: str) -> None:
        now = _utcnow()
        with self._connect() as conn:
            conn.execute(
                "UPDATE jobs SET status = ?, error = ?, updated_at = ? WHERE job_id = ?",
                ("failed", error, now, job_id),
            )

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
        if row is None:
            return None
        return _row_to_dict(row)

    def list_history(self, limit: int = 100) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT job_id, created_at, document_type, file_name, overall_confidence, status
                FROM jobs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [_history_row_to_dict(row) for row in rows]

    def save_receipt(
        self,
        *,
        job_id: str,
        file_name: str,
        file_path: str,
        result: dict[str, Any],
        overall_confidence: float,
    ) -> str:
        data = result.get("data", {}) if isinstance(result, dict) else {}
        receipt_id = job_id
        now = _utcnow()

        merchant_name = _field_to_text(data.get("merchant_name"))
        receipt_date = _field_to_text(data.get("date"))
        total_amount = _field_to_float(data.get("total"))
        currency = _field_to_text(data.get("currency"))
        payment_method = _field_to_text(data.get("payment_method"))
        item_count = len(data.get("items", []) or []) if isinstance(data, dict) else 0

        with self._connect() as conn:
            existing = conn.execute(
                "SELECT receipt_id, created_at FROM receipts WHERE job_id = ?",
                (job_id,),
            ).fetchone()

            created_at = existing["created_at"] if existing else now
            if existing:
                receipt_id = existing["receipt_id"]
                conn.execute(
                    """
                    UPDATE receipts
                    SET file_name = ?, file_path = ?, merchant_name = ?, receipt_date = ?, total_amount = ?,
                        currency = ?, payment_method = ?, item_count = ?, overall_confidence = ?, data_json = ?,
                        updated_at = ?
                    WHERE receipt_id = ?
                    """,
                    (
                        file_name,
                        file_path,
                        merchant_name,
                        receipt_date,
                        total_amount,
                        currency,
                        payment_method,
                        item_count,
                        overall_confidence,
                        json.dumps(result),
                        now,
                        receipt_id,
                    ),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO receipts (
                        receipt_id,
                        job_id,
                        file_name,
                        file_path,
                        merchant_name,
                        receipt_date,
                        total_amount,
                        currency,
                        payment_method,
                        item_count,
                        overall_confidence,
                        data_json,
                        created_at,
                        updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        receipt_id,
                        job_id,
                        file_name,
                        file_path,
                        merchant_name,
                        receipt_date,
                        total_amount,
                        currency,
                        payment_method,
                        item_count,
                        overall_confidence,
                        json.dumps(result),
                        created_at,
                        now,
                    ),
                )

        return receipt_id

    def list_receipts(self, limit: int = 200) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT receipt_id, job_id, file_name, file_path, merchant_name, receipt_date, total_amount,
                       currency, payment_method, item_count, overall_confidence, updated_at
                FROM receipts
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [_receipt_row_to_dict(row) for row in rows]

    def get_receipt(self, receipt_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT receipt_id, job_id, file_name, file_path, merchant_name, receipt_date, total_amount,
                       currency, payment_method, item_count, overall_confidence, data_json, updated_at
                FROM receipts
                WHERE receipt_id = ?
                """,
                (receipt_id,),
            ).fetchone()
        if row is None:
            return None
        return _receipt_detail_row_to_dict(row)

    def save_ledger(
        self,
        *,
        job_id: str,
        file_name: str,
        file_path: str,
        result: dict[str, Any],
        overall_confidence: float,
    ) -> str:
        data = result.get("data", {}) if isinstance(result, dict) else {}
        ledger_id = job_id
        now = _utcnow()

        ledger_name = _field_to_text(data.get("ledger_name"))
        organization_name = _field_to_text(data.get("organization_name"))
        statement_date = _field_to_text(data.get("statement_date"))
        period_start = _field_to_text(data.get("period_start"))
        period_end = _field_to_text(data.get("period_end"))
        currency = _field_to_text(data.get("currency"))
        opening_balance = _field_to_float(data.get("opening_balance"))
        closing_balance = _field_to_float(data.get("closing_balance"))
        total_debits = _field_to_float(data.get("total_debits"))
        total_credits = _field_to_float(data.get("total_credits"))
        entries = data.get("entries", []) if isinstance(data, dict) else []
        entry_count = len(entries or [])

        with self._connect() as conn:
            existing = conn.execute(
                "SELECT ledger_id, created_at FROM ledgers WHERE job_id = ?",
                (job_id,),
            ).fetchone()

            created_at = existing["created_at"] if existing else now
            if existing:
                ledger_id = existing["ledger_id"]
                conn.execute(
                    """
                    UPDATE ledgers
                    SET file_name = ?, file_path = ?, ledger_name = ?, organization_name = ?, statement_date = ?,
                        period_start = ?, period_end = ?, currency = ?, opening_balance = ?, closing_balance = ?,
                        total_debits = ?, total_credits = ?, entry_count = ?, overall_confidence = ?, data_json = ?,
                        updated_at = ?
                    WHERE ledger_id = ?
                    """,
                    (
                        file_name,
                        file_path,
                        ledger_name,
                        organization_name,
                        statement_date,
                        period_start,
                        period_end,
                        currency,
                        opening_balance,
                        closing_balance,
                        total_debits,
                        total_credits,
                        entry_count,
                        overall_confidence,
                        json.dumps(result),
                        now,
                        ledger_id,
                    ),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO ledgers (
                        ledger_id,
                        job_id,
                        file_name,
                        file_path,
                        ledger_name,
                        organization_name,
                        statement_date,
                        period_start,
                        period_end,
                        currency,
                        opening_balance,
                        closing_balance,
                        total_debits,
                        total_credits,
                        entry_count,
                        overall_confidence,
                        data_json,
                        created_at,
                        updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ledger_id,
                        job_id,
                        file_name,
                        file_path,
                        ledger_name,
                        organization_name,
                        statement_date,
                        period_start,
                        period_end,
                        currency,
                        opening_balance,
                        closing_balance,
                        total_debits,
                        total_credits,
                        entry_count,
                        overall_confidence,
                        json.dumps(result),
                        created_at,
                        now,
                    ),
                )

            conn.execute("DELETE FROM ledger_running_items WHERE ledger_id = ?", (ledger_id,))
            for index, entry in enumerate(entries or []):
                entry_date = _to_optional_str(entry.get("entry_date"))
                description = _to_optional_str(entry.get("description")) or "Ledger entry"
                reference = _to_optional_str(entry.get("reference"))
                account_name = _to_optional_str(entry.get("account_name")) or "Unknown Account"
                category = _to_optional_str(entry.get("category")) or _infer_ledger_category(account_name, description)
                debit = _to_float(entry.get("debit")) or 0.0
                credit = _to_float(entry.get("credit")) or 0.0
                amount = _to_float(entry.get("amount"))
                if amount is None:
                    amount = debit - credit
                running_balance = _to_float(entry.get("running_balance"))
                confidence = _to_float(entry.get("confidence")) or 0.0

                conn.execute(
                    """
                    INSERT INTO ledger_running_items (
                        item_id,
                        ledger_id,
                        job_id,
                        entry_date,
                        description,
                        reference,
                        account_name,
                        category,
                        debit,
                        credit,
                        amount,
                        running_balance,
                        confidence,
                        created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"{ledger_id}:{index}",
                        ledger_id,
                        job_id,
                        entry_date,
                        description,
                        reference,
                        account_name,
                        category,
                        debit,
                        credit,
                        amount,
                        running_balance,
                        confidence,
                        now,
                    ),
                )

        return ledger_id

    def list_ledgers(self, limit: int = 200) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT ledger_id, job_id, file_name, file_path, ledger_name, organization_name, statement_date,
                       period_start, period_end, currency, total_debits, total_credits, closing_balance,
                       entry_count, overall_confidence, updated_at
                FROM ledgers
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [_ledger_row_to_dict(row) for row in rows]

    def get_ledger(self, ledger_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT ledger_id, job_id, file_name, file_path, ledger_name, organization_name, statement_date,
                       period_start, period_end, currency, total_debits, total_credits, closing_balance,
                       entry_count, overall_confidence, data_json, updated_at
                FROM ledgers
                WHERE ledger_id = ?
                """,
                (ledger_id,),
            ).fetchone()
        if row is None:
            return None
        return _ledger_detail_row_to_dict(row)

    def list_ledger_running_items(
        self,
        *,
        limit: int = 1000,
        category: str | None = None,
    ) -> list[dict[str, Any]]:
        query = (
            """
            SELECT item_id, ledger_id, job_id, entry_date, description, reference, account_name, category,
                   debit, credit, amount, running_balance, confidence, created_at
            FROM ledger_running_items
            """
        )
        params: list[Any] = []
        if category:
            query += " WHERE lower(category) = lower(?)"
            params.append(category)
        query += " ORDER BY created_at DESC, item_id DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(query, tuple(params)).fetchall()
        return [_ledger_running_item_row_to_dict(row) for row in rows]

    def list_ledger_category_summaries(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT category,
                       SUM(debit) AS debit_total,
                       SUM(credit) AS credit_total,
                       SUM(amount) AS net_total,
                       COUNT(*) AS entry_count
                FROM ledger_running_items
                GROUP BY category
                ORDER BY entry_count DESC, category ASC
                """
            ).fetchall()
        return [_ledger_category_summary_row_to_dict(row) for row in rows]

    def ledger_running_totals(self) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT COALESCE(SUM(debit), 0) AS debit_total,
                       COALESCE(SUM(credit), 0) AS credit_total,
                       COALESCE(SUM(amount), 0) AS net_total,
                       COUNT(*) AS entry_count
                FROM ledger_running_items
                """
            ).fetchone()
        return _ledger_running_totals_row_to_dict(row)


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    payload = dict(row)
    result = payload.get("result_json")
    payload["result_json"] = json.loads(result) if result else None
    return payload


def _history_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "job_id": row["job_id"],
        "timestamp": row["created_at"],
        "document_type": row["document_type"] or "unknown",
        "filename": row["file_name"],
        "confidence": float(row["overall_confidence"] or 0.0),
        "status": row["status"],
    }


def _receipt_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "receipt_id": row["receipt_id"],
        "job_id": row["job_id"],
        "saved_at": row["updated_at"],
        "merchant_name": row["merchant_name"],
        "receipt_date": row["receipt_date"],
        "total_amount": float(row["total_amount"]) if row["total_amount"] is not None else None,
        "currency": row["currency"],
        "payment_method": row["payment_method"],
        "item_count": int(row["item_count"] or 0),
        "confidence": float(row["overall_confidence"] or 0.0),
        "file_name": row["file_name"],
        "file_url": f"/uploads/{Path(row['file_path']).name}",
    }


def _receipt_detail_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    payload = _receipt_row_to_dict(row)
    payload["data"] = json.loads(row["data_json"]) if row["data_json"] else {}
    return payload


def _ledger_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "ledger_id": row["ledger_id"],
        "job_id": row["job_id"],
        "saved_at": row["updated_at"],
        "ledger_name": row["ledger_name"],
        "organization_name": row["organization_name"],
        "statement_date": row["statement_date"],
        "period_start": row["period_start"],
        "period_end": row["period_end"],
        "currency": row["currency"],
        "total_debits": float(row["total_debits"]) if row["total_debits"] is not None else None,
        "total_credits": float(row["total_credits"]) if row["total_credits"] is not None else None,
        "closing_balance": float(row["closing_balance"]) if row["closing_balance"] is not None else None,
        "entry_count": int(row["entry_count"] or 0),
        "confidence": float(row["overall_confidence"] or 0.0),
        "file_name": row["file_name"],
        "file_url": f"/uploads/{Path(row['file_path']).name}",
    }


def _ledger_detail_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    payload = _ledger_row_to_dict(row)
    payload["data"] = json.loads(row["data_json"]) if row["data_json"] else {}
    return payload


def _ledger_running_item_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "item_id": row["item_id"],
        "ledger_id": row["ledger_id"],
        "job_id": row["job_id"],
        "entry_date": row["entry_date"],
        "description": row["description"],
        "reference": row["reference"],
        "account_name": row["account_name"],
        "category": row["category"],
        "debit": float(row["debit"] or 0.0),
        "credit": float(row["credit"] or 0.0),
        "amount": float(row["amount"] or 0.0),
        "running_balance": float(row["running_balance"]) if row["running_balance"] is not None else None,
        "confidence": float(row["confidence"] or 0.0),
        "created_at": row["created_at"],
    }


def _ledger_category_summary_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "category": row["category"] or "uncategorized",
        "debit_total": float(row["debit_total"] or 0.0),
        "credit_total": float(row["credit_total"] or 0.0),
        "net_total": float(row["net_total"] or 0.0),
        "entry_count": int(row["entry_count"] or 0),
    }


def _ledger_running_totals_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "debit_total": float(row["debit_total"] or 0.0),
        "credit_total": float(row["credit_total"] or 0.0),
        "net_total": float(row["net_total"] or 0.0),
        "entry_count": int(row["entry_count"] or 0),
    }


def _field_to_text(field: Any) -> str | None:
    if not isinstance(field, dict):
        return None
    value = field.get("value")
    if value in (None, ""):
        return None
    return str(value)


def _to_optional_str(value: Any) -> str | None:
    if value in (None, ""):
        return None
    return str(value)


def _field_to_float(field: Any) -> float | None:
    if not isinstance(field, dict):
        return None
    return _to_float(field.get("value"))


def _to_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.replace(",", "").strip()
        if not cleaned:
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def _infer_ledger_category(account_name: str, description: str | None) -> str:
    text = f"{account_name} {description or ''}".lower()

    if any(token in text for token in ("cash", "bank", "receivable", "inventory", "asset")):
        return "assets"
    if any(token in text for token in ("payable", "loan", "liability", "debt")):
        return "liabilities"
    if any(token in text for token in ("equity", "capital", "owner")):
        return "equity"
    if any(token in text for token in ("sales", "revenue", "income")):
        return "revenue"
    if any(token in text for token in ("expense", "cost", "rent", "salary", "utility")):
        return "expenses"
    return "uncategorized"


def _utcnow() -> str:
    return datetime.now(tz=UTC).isoformat()


job_store = JobStore()
