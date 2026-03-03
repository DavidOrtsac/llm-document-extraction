from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from app.models.response import (
    LedgerCategorySummary,
    LedgerRunningItem,
    LedgerRunningList,
    LedgerRunningTotals,
    LedgerVaultDetail,
    LedgerVaultItem,
)
from app.services.db import job_store

router = APIRouter(prefix="/api/v1", tags=["ledgers"])


@router.get("/ledgers/running-list", response_model=LedgerRunningList)
def get_running_list(
    category: str | None = Query(default=None),
    limit: int = Query(default=300, ge=1, le=5000),
) -> LedgerRunningList:
    items = [LedgerRunningItem(**row) for row in job_store.list_ledger_running_items(limit=limit, category=category)]
    categories = [LedgerCategorySummary(**row) for row in job_store.list_ledger_category_summaries()]
    totals = LedgerRunningTotals(**job_store.ledger_running_totals())
    return LedgerRunningList(items=items, categories=categories, totals=totals)


@router.get("/ledgers", response_model=list[LedgerVaultItem])
def list_ledgers() -> list[LedgerVaultItem]:
    rows = job_store.list_ledgers(limit=500)
    return [LedgerVaultItem(**row) for row in rows]


@router.get("/ledgers/{ledger_id}", response_model=LedgerVaultDetail)
def get_ledger(ledger_id: str) -> LedgerVaultDetail:
    row = job_store.get_ledger(ledger_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ledger batch not found")
    return LedgerVaultDetail(**row)


@router.post("/ledgers/{job_id}/save", response_model=LedgerVaultDetail)
def save_ledger(job_id: str) -> LedgerVaultDetail:
    job = job_store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    if job.get("status") != "completed" or not job.get("result_json"):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Job is not completed yet")

    result_payload = job["result_json"]
    if result_payload.get("document_type") != "ledger":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only ledger jobs can be saved to the ledger vault")

    ledger_id = job_store.save_ledger(
        job_id=job_id,
        file_name=job.get("file_name") or "ledger",
        file_path=job.get("file_path") or "",
        result=result_payload,
        overall_confidence=float(result_payload.get("overall_confidence", 0.0)),
    )

    saved = job_store.get_ledger(ledger_id)
    if saved is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to save ledger")

    return LedgerVaultDetail(**saved)
