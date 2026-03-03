from __future__ import annotations

from pydantic import BaseModel

from app.schemas.base import ExtractedField, KeyValuePair


class FormExtraction(BaseModel):
    form_name: ExtractedField
    form_id: ExtractedField
    submission_date: ExtractedField
    applicant_name: ExtractedField
    key_value_pairs: list[KeyValuePair]
