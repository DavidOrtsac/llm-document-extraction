from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.models.response import ReceiptVaultDetail, ReceiptVaultItem
from app.services.db import job_store

router = APIRouter(prefix="/api/v1", tags=["receipts"])


@router.get("/receipts", response_model=list[ReceiptVaultItem])
def list_receipts() -> list[ReceiptVaultItem]:
    rows = job_store.list_receipts(limit=500)
    return [ReceiptVaultItem(**row) for row in rows]


@router.get("/receipts/{receipt_id}", response_model=ReceiptVaultDetail)
def get_receipt(receipt_id: str) -> ReceiptVaultDetail:
    row = job_store.get_receipt(receipt_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Receipt not found")
    return ReceiptVaultDetail(**row)


@router.post("/receipts/{job_id}/save", response_model=ReceiptVaultDetail)
def save_receipt(job_id: str) -> ReceiptVaultDetail:
    job = job_store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    if job.get("status") != "completed" or not job.get("result_json"):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Job is not completed yet")

    result_payload = job["result_json"]
    if result_payload.get("document_type") != "receipt":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only receipt jobs can be saved to the receipt vault")

    receipt_id = job_store.save_receipt(
        job_id=job_id,
        file_name=job.get("file_name") or "receipt",
        file_path=job.get("file_path") or "",
        result=result_payload,
        overall_confidence=float(result_payload.get("overall_confidence", 0.0)),
    )

    saved = job_store.get_receipt(receipt_id)
    if saved is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to save receipt")

    return ReceiptVaultDetail(**saved)
