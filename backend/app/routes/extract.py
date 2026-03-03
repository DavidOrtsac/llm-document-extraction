from __future__ import annotations

import asyncio
import time
import uuid
from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.models.request import SchemaType
from app.models.response import ExtractionResult, JobResponse, ProgressInfo
from app.services.db import job_store
from app.services.extractor import LLMExtractionError, LLMRefusalError, extraction_service
from app.services.file_utils import (
    FileValidationError,
    detect_mime_type,
    pdf_page_count,
    read_upload_file,
    save_original_file,
    split_pdf_into_pages,
    validate_mime_type,
)
from app.services.validator import validate_and_adjust

router = APIRouter(prefix="/api/v1", tags=["extract"])
UPLOAD_ROOT = Path(__file__).resolve().parents[1] / "storage" / "uploads"


@router.post("/extract", response_model=ExtractionResult | JobResponse)
async def extract_document(
    file: UploadFile = File(...),
    schema_name: str = Form(default=SchemaType.auto.value, alias="schema"),
    language: str = Form(default="en"),
) -> ExtractionResult | JobResponse:
    normalized_schema = _validate_schema(schema_name)

    try:
        file_bytes = await read_upload_file(file)
        mime_type = detect_mime_type(file.filename or "upload.bin", file_bytes)
        validate_mime_type(mime_type)
    except FileValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    pages = pdf_page_count(file_bytes) if mime_type == "application/pdf" else 1

    job_id = str(uuid.uuid4())
    saved_path = save_original_file(
        job_id=job_id,
        filename=file.filename or "upload.bin",
        data=file_bytes,
        upload_root=UPLOAD_ROOT,
    )

    job_store.create_job(
        job_id=job_id,
        file_name=file.filename or "upload.bin",
        file_path=str(saved_path),
        mime_type=mime_type,
        schema_requested=normalized_schema,
        processing_mode="gpt-5.2",
        language=language,
        page_count=pages,
    )

    if pages > 1:
        asyncio.create_task(
            _process_job_async(
                job_id=job_id,
                file_bytes=file_bytes,
                mime_type=mime_type,
                requested_schema=normalized_schema,
                file_name=file.filename or "upload.bin",
                file_path=str(saved_path),
                language=language,
            )
        )
        return JobResponse(
            job_id=job_id,
            status="processing",
            progress=ProgressInfo(pages_processed=0, total_pages=pages),
            result=None,
            error=None,
            file_name=file.filename,
            file_url=f"/uploads/{saved_path.name}",
            mime_type=mime_type,
        )

    try:
        result_payload = await asyncio.to_thread(
            _run_extraction,
            file_bytes,
            mime_type,
            normalized_schema,
            language,
            job_id,
        )
    except FileValidationError as exc:
        job_store.fail_job(job_id, str(exc))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except LLMRefusalError as exc:
        job_store.fail_job(job_id, str(exc))
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except LLMExtractionError as exc:
        job_store.fail_job(job_id, str(exc))
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        job_store.fail_job(job_id, "Unexpected extraction failure")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Extraction failed") from exc

    if result_payload.get("document_type") == "receipt":
        result_payload["saved_receipt_id"] = job_store.save_receipt(
            job_id=job_id,
            file_name=file.filename or "upload.bin",
            file_path=str(saved_path),
            result=result_payload,
            overall_confidence=float(result_payload.get("overall_confidence", 0.0)),
        )
    elif result_payload.get("document_type") == "ledger":
        result_payload["saved_ledger_id"] = job_store.save_ledger(
            job_id=job_id,
            file_name=file.filename or "upload.bin",
            file_path=str(saved_path),
            result=result_payload,
            overall_confidence=float(result_payload.get("overall_confidence", 0.0)),
        )

    job_store.complete_job(
        job_id=job_id,
        document_type=result_payload["document_type"],
        result=result_payload,
        overall_confidence=result_payload.get("overall_confidence", 0.0),
    )

    return ExtractionResult(**result_payload)


async def _process_job_async(
    *,
    job_id: str,
    file_bytes: bytes,
    mime_type: str,
    requested_schema: str,
    file_name: str,
    file_path: str,
    language: str,
) -> None:
    try:
        result_payload = await asyncio.to_thread(
            _run_extraction,
            file_bytes,
            mime_type,
            requested_schema,
            language,
            job_id,
        )
    except Exception as exc:  # noqa: BLE001
        job_store.fail_job(job_id, str(exc))
        return

    if result_payload.get("document_type") == "receipt":
        result_payload["saved_receipt_id"] = job_store.save_receipt(
            job_id=job_id,
            file_name=file_name,
            file_path=file_path,
            result=result_payload,
            overall_confidence=float(result_payload.get("overall_confidence", 0.0)),
        )
    elif result_payload.get("document_type") == "ledger":
        result_payload["saved_ledger_id"] = job_store.save_ledger(
            job_id=job_id,
            file_name=file_name,
            file_path=file_path,
            result=result_payload,
            overall_confidence=float(result_payload.get("overall_confidence", 0.0)),
        )

    job_store.complete_job(
        job_id=job_id,
        document_type=result_payload["document_type"],
        result=result_payload,
        overall_confidence=result_payload.get("overall_confidence", 0.0),
    )


def _run_extraction(
    file_bytes: bytes,
    mime_type: str,
    requested_schema: str,
    language: str,
    job_id: str,
) -> dict[str, Any]:
    started = time.perf_counter()
    page_blobs = split_pdf_into_pages(file_bytes) if mime_type == "application/pdf" else [file_bytes]

    active_schema = requested_schema
    if active_schema == SchemaType.auto.value:
        active_schema = extraction_service.classify(page_blobs[0], mime_type if mime_type != "application/pdf" else "application/pdf")

    model_used = ""
    page_outputs: list[dict[str, Any]] = []
    per_page_details: list[dict[str, Any]] = []

    for index, page_bytes in enumerate(page_blobs, start=1):
        data, model_used, _ = extraction_service.extract_page(
            page_bytes=page_bytes,
            mime_type=mime_type if mime_type != "application/pdf" else "application/pdf",
            schema_name=active_schema,
            language=language,
        )
        validation, flags, _ = validate_and_adjust(active_schema, data)

        page_outputs.append(data)
        per_page_details.append(
            {
                "page_number": index,
                "data": data,
                "validation": validation,
                "flags": flags,
            }
        )
        job_store.update_progress(job_id, index)

    merged_data = extraction_service.merge_pages(active_schema, page_outputs)
    final_validation, final_flags, overall_confidence = validate_and_adjust(active_schema, merged_data)

    processing_time_ms = int((time.perf_counter() - started) * 1000)

    result: dict[str, Any] = {
        "job_id": job_id,
        "status": "completed",
        "processing_time_ms": processing_time_ms,
        "model_used": model_used,
        "document_type": active_schema,
        "data": merged_data,
        "validation": final_validation,
        "flags": final_flags,
        "overall_confidence": overall_confidence,
    }

    if len(page_blobs) > 1:
        result["pages"] = per_page_details

    return result


def _validate_schema(value: str) -> str:
    try:
        return SchemaType(value).value
    except ValueError as exc:
        supported = ", ".join(item.value for item in SchemaType)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"schema must be one of: {supported}") from exc
