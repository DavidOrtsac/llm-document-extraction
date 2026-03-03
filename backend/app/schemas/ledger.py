from __future__ import annotations

from pydantic import BaseModel

from app.schemas.base import ExtractedField, LedgerCategoryTotal, LedgerEntry


class LedgerExtraction(BaseModel):
    ledger_name: ExtractedField
    organization_name: ExtractedField
    statement_date: ExtractedField
    period_start: ExtractedField
    period_end: ExtractedField
    currency: ExtractedField
    opening_balance: ExtractedField
    closing_balance: ExtractedField
    total_debits: ExtractedField
    total_credits: ExtractedField
    entries: list[LedgerEntry]
    category_totals: list[LedgerCategoryTotal]
    notes: ExtractedField
