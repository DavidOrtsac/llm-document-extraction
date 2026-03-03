from __future__ import annotations

from fastapi import APIRouter

from app.models.response import SchemaDefinition

router = APIRouter(prefix="/api/v1", tags=["schemas"])


@router.get("/schemas", response_model=list[SchemaDefinition])
def list_schemas() -> list[SchemaDefinition]:
    return [
        SchemaDefinition(
            name="ledger",
            description="Financial ledger extraction with running entries, balances, tallies, and categories.",
            fields=[
                "ledger_name",
                "organization_name",
                "statement_date",
                "period_start",
                "period_end",
                "currency",
                "opening_balance",
                "closing_balance",
                "total_debits",
                "total_credits",
                "entries",
                "category_totals",
                "notes",
            ],
        ),
        SchemaDefinition(
            name="invoice",
            description="Invoice extraction with line-item and total validation.",
            fields=[
                "vendor_name",
                "vendor_address",
                "invoice_number",
                "invoice_date",
                "due_date",
                "subtotal",
                "tax_amount",
                "total_amount",
                "currency",
                "line_items",
            ],
        ),
        SchemaDefinition(
            name="receipt",
            description="Receipt extraction with receipt metadata, payment details, and itemized totals.",
            fields=[
                "merchant_name",
                "merchant_address",
                "merchant_phone",
                "merchant_email",
                "merchant_website",
                "receipt_number",
                "transaction_id",
                "cashier_name",
                "register_id",
                "date",
                "time",
                "items",
                "subtotal",
                "discount",
                "tax",
                "service_charge",
                "tip",
                "rounding_adjustment",
                "total",
                "currency",
                "payment_method",
                "payment_last4",
            ],
        ),
        SchemaDefinition(
            name="form",
            description="Form extraction with key-value focus.",
            fields=[
                "form_name",
                "form_id",
                "submission_date",
                "applicant_name",
                "key_value_pairs",
            ],
        ),
        SchemaDefinition(
            name="general",
            description="General document extraction for letters and reports.",
            fields=[
                "title",
                "date",
                "author",
                "body_text",
                "key_value_pairs",
            ],
        ),
        SchemaDefinition(
            name="auto",
            description="Classify first, then extract with the selected schema.",
            fields=["ledger", "invoice", "receipt", "form", "general"],
        ),
    ]
