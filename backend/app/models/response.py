from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ProgressInfo(BaseModel):
    pages_processed: int = 0
    total_pages: int = 1


class ExtractionPageResult(BaseModel):
    page_number: int
    data: dict[str, Any]
    validation: dict[str, bool]
    flags: list[str]


class ExtractionResult(BaseModel):
    job_id: str
    status: str
    processing_time_ms: int
    model_used: str
    document_type: str
    data: dict[str, Any]
    validation: dict[str, bool] = Field(default_factory=dict)
    flags: list[str] = Field(default_factory=list)
    overall_confidence: float = 0.0
    saved_receipt_id: str | None = None
    saved_ledger_id: str | None = None
    pages: list[ExtractionPageResult] | None = None


class JobResponse(BaseModel):
    job_id: str
    status: str
    progress: ProgressInfo
    result: ExtractionResult | None = None
    error: str | None = None
    file_name: str | None = None
    file_url: str | None = None
    mime_type: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class HistoryItem(BaseModel):
    job_id: str
    timestamp: str
    document_type: str
    filename: str
    confidence: float
    status: str


class SchemaDefinition(BaseModel):
    name: str
    description: str
    fields: list[str]


class ReceiptVaultItem(BaseModel):
    receipt_id: str
    job_id: str
    saved_at: str
    merchant_name: str | None = None
    receipt_date: str | None = None
    total_amount: float | None = None
    currency: str | None = None
    payment_method: str | None = None
    item_count: int = 0
    confidence: float = 0.0
    file_name: str | None = None
    file_url: str | None = None


class ReceiptVaultDetail(ReceiptVaultItem):
    data: dict[str, Any]


class LedgerVaultItem(BaseModel):
    ledger_id: str
    job_id: str
    saved_at: str
    ledger_name: str | None = None
    organization_name: str | None = None
    statement_date: str | None = None
    period_start: str | None = None
    period_end: str | None = None
    currency: str | None = None
    total_debits: float | None = None
    total_credits: float | None = None
    closing_balance: float | None = None
    entry_count: int = 0
    confidence: float = 0.0
    file_name: str | None = None
    file_url: str | None = None


class LedgerVaultDetail(LedgerVaultItem):
    data: dict[str, Any]


class LedgerRunningItem(BaseModel):
    item_id: str
    ledger_id: str
    job_id: str
    entry_date: str | None = None
    description: str
    reference: str | None = None
    account_name: str
    category: str
    debit: float = 0.0
    credit: float = 0.0
    amount: float = 0.0
    running_balance: float | None = None
    confidence: float = 0.0
    created_at: str


class LedgerCategorySummary(BaseModel):
    category: str
    debit_total: float
    credit_total: float
    net_total: float
    entry_count: int


class LedgerRunningTotals(BaseModel):
    debit_total: float
    credit_total: float
    net_total: float
    entry_count: int


class LedgerRunningList(BaseModel):
    items: list[LedgerRunningItem]
    categories: list[LedgerCategorySummary]
    totals: LedgerRunningTotals
