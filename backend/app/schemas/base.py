from __future__ import annotations

from pydantic import BaseModel, Field


class ExtractedField(BaseModel):
    value: str | float | int | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    total: float
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class ReceiptItem(BaseModel):
    name: str
    price: float
    quantity: float | None = None
    unit_price: float | None = None
    sku: str | None = None
    category: str | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class KeyValuePair(BaseModel):
    key: str
    value: str
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class LedgerEntry(BaseModel):
    entry_date: str | None = None
    description: str
    reference: str | None = None
    account_name: str
    category: str | None = None
    debit: float | None = None
    credit: float | None = None
    amount: float | None = None
    running_balance: float | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class LedgerCategoryTotal(BaseModel):
    category: str
    debit_total: float
    credit_total: float
    net_total: float
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
