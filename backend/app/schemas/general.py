from __future__ import annotations

from pydantic import BaseModel

from app.schemas.base import ExtractedField, KeyValuePair


class GeneralExtraction(BaseModel):
    title: ExtractedField
    date: ExtractedField
    author: ExtractedField
    body_text: ExtractedField
    key_value_pairs: list[KeyValuePair]
