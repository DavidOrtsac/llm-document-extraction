from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException, status

from app.models.response import HistoryItem, JobResponse, ProgressInfo
from app.services.db import job_store

router = APIRouter(prefix="/api/v1", tags=["jobs"])


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str) -> JobResponse:
    record = job_store.get_job(job_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    result_payload = record.get("result_json")
    file_url = f"/uploads/{Path(record['file_path']).name}"

    return JobResponse(
        job_id=record["job_id"],
        status=record["status"],
        progress=ProgressInfo(
            pages_processed=record["pages_processed"],
            total_pages=record["page_count"],
        ),
        result=result_payload,
        error=record.get("error"),
        file_name=record.get("file_name"),
        file_url=file_url,
        mime_type=record.get("mime_type"),
        created_at=record.get("created_at"),
        updated_at=record.get("updated_at"),
    )


@router.get("/history", response_model=list[HistoryItem])
def get_history() -> list[HistoryItem]:
    rows = job_store.list_history(limit=200)
    return [HistoryItem(**row) for row in rows]
