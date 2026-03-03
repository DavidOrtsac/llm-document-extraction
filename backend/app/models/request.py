from __future__ import annotations

from enum import Enum


class SchemaType(str, Enum):
    auto = "auto"
    ledger = "ledger"
    invoice = "invoice"
    receipt = "receipt"
    form = "form"
    general = "general"
