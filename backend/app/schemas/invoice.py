from __future__ import annotations

from pydantic import BaseModel

from app.schemas.base import ExtractedField, LineItem


class InvoiceExtraction(BaseModel):
    vendor_name: ExtractedField
    vendor_address: ExtractedField
    invoice_number: ExtractedField
    invoice_date: ExtractedField
    due_date: ExtractedField
    subtotal: ExtractedField
    tax_amount: ExtractedField
    total_amount: ExtractedField
    currency: ExtractedField
    line_items: list[LineItem]
