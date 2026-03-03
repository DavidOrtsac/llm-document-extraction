from __future__ import annotations

import base64
import io
import re
from pathlib import Path

from fastapi import UploadFile
from pypdf import PdfReader, PdfWriter

MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024
MAX_PDF_PAGES = 10
ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/tiff",
    "application/pdf",
}


class FileValidationError(ValueError):
    pass


async def read_upload_file(upload: UploadFile) -> bytes:
    data = await upload.read()
    if not data:
        raise FileValidationError("Uploaded file is empty.")
    if len(data) > MAX_FILE_SIZE_BYTES:
        raise FileValidationError("File exceeds 20MB limit.")
    return data


def detect_mime_type(filename: str, data: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if data.startswith(b"%PDF") and extension == ".pdf":
        return "application/pdf"
    if data.startswith(b"\x89PNG\r\n\x1a\n") and extension in {".png"}:
        return "image/png"
    if data.startswith(b"\xff\xd8\xff") and extension in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if len(data) > 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP" and extension == ".webp":
        return "image/webp"
    if (data.startswith(b"II*\x00") or data.startswith(b"MM\x00*")) and extension in {".tif", ".tiff"}:
        return "image/tiff"

    raise FileValidationError("Unsupported or corrupted file format.")


def validate_mime_type(mime_type: str) -> None:
    if mime_type not in ALLOWED_MIME_TYPES:
        raise FileValidationError(f"Unsupported file type: {mime_type}")


def save_original_file(
    *,
    job_id: str,
    filename: str,
    data: bytes,
    upload_root: Path,
) -> Path:
    upload_root.mkdir(parents=True, exist_ok=True)
    safe_name = _safe_filename(filename)
    file_path = upload_root / f"{job_id}_{safe_name}"
    file_path.write_bytes(data)
    return file_path


def pdf_page_count(pdf_bytes: bytes) -> int:
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
    except Exception as exc:
        raise FileValidationError("Corrupted PDF file.") from exc

    count = len(reader.pages)
    if count == 0:
        raise FileValidationError("PDF has no pages.")
    if count > MAX_PDF_PAGES:
        raise FileValidationError("PDF exceeds 10-page limit for this prototype.")
    return count


def split_pdf_into_pages(pdf_bytes: bytes) -> list[bytes]:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    pages: list[bytes] = []
    for page in reader.pages:
        writer = PdfWriter()
        writer.add_page(page)
        buffer = io.BytesIO()
        writer.write(buffer)
        pages.append(buffer.getvalue())
    return pages


def as_data_url(mime_type: str, data: bytes) -> str:
    encoded = base64.b64encode(data).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    return cleaned[:120] if len(cleaned) > 120 else cleaned
