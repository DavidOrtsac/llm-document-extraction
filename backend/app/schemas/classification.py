from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class DocumentType(str, Enum):
    ledger = "ledger"
    invoice = "invoice"
    receipt = "receipt"
    form = "form"
    letter = "letter"
    report = "report"
    other = "other"


class ClassificationResult(BaseModel):
    document_type: DocumentType
