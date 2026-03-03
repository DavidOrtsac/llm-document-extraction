from __future__ import annotations

from pydantic import BaseModel

from app.schemas.base import ExtractedField, ReceiptItem


class ReceiptExtraction(BaseModel):
    merchant_name: ExtractedField
    merchant_address: ExtractedField
    merchant_phone: ExtractedField
    merchant_email: ExtractedField
    merchant_website: ExtractedField
    receipt_number: ExtractedField
    transaction_id: ExtractedField
    cashier_name: ExtractedField
    register_id: ExtractedField
    date: ExtractedField
    time: ExtractedField
    items: list[ReceiptItem]
    subtotal: ExtractedField
    discount: ExtractedField
    tax: ExtractedField
    service_charge: ExtractedField
    tip: ExtractedField
    rounding_adjustment: ExtractedField
    total: ExtractedField
    currency: ExtractedField
    payment_method: ExtractedField
    payment_last4: ExtractedField
