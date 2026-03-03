from __future__ import annotations

import base64
import json
import os
import time
from pathlib import Path
from typing import Any

from openai import OpenAI
from pydantic import BaseModel

from app.schemas import (
    ClassificationResult,
    FormExtraction,
    GeneralExtraction,
    InvoiceExtraction,
    LedgerExtraction,
    ReceiptExtraction,
)

PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "extract.txt"
MODEL_NAME = "gpt-5.2"

SCHEMA_TO_MODEL: dict[str, type[BaseModel]] = {
    "ledger": LedgerExtraction,
    "invoice": InvoiceExtraction,
    "receipt": ReceiptExtraction,
    "form": FormExtraction,
    "general": GeneralExtraction,
}

CLASSIFICATION_TO_SCHEMA = {
    "ledger": "ledger",
    "invoice": "invoice",
    "receipt": "receipt",
    "form": "form",
    "letter": "general",
    "report": "general",
    "other": "general",
}


class LLMExtractionError(RuntimeError):
    pass


class LLMRefusalError(RuntimeError):
    pass


class ExtractionService:
    def __init__(self) -> None:
        self._client: OpenAI | None = None
        self.prompt_template = PROMPT_PATH.read_text(encoding="utf-8")

    def classify(self, page_bytes: bytes, mime_type: str) -> str:
        input_payload = self._build_input_content(page_bytes, mime_type)
        system_prompt = "Classify this document into exactly one category based on visual content."

        result = self._parse_with_retry(
            model=MODEL_NAME,
            input_payload=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": input_payload},
            ],
            schema_model=ClassificationResult,
        )

        document_type = result.document_type.value
        return CLASSIFICATION_TO_SCHEMA.get(document_type, "general")

    def extract_page(
        self,
        *,
        page_bytes: bytes,
        mime_type: str,
        schema_name: str,
        language: str,
    ) -> tuple[dict[str, Any], str, int]:
        if schema_name not in SCHEMA_TO_MODEL:
            raise LLMExtractionError(f"Unsupported schema '{schema_name}'.")

        schema_model = SCHEMA_TO_MODEL[schema_name]
        input_payload = self._build_input_content(page_bytes, mime_type)
        system_prompt = self.prompt_template.format(document_type=schema_name, language=language)

        started = time.perf_counter()
        result = self._parse_with_retry(
            model=MODEL_NAME,
            input_payload=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": input_payload},
            ],
            schema_model=schema_model,
        )
        elapsed = int((time.perf_counter() - started) * 1000)

        return result.model_dump(), MODEL_NAME, elapsed

    def merge_pages(self, schema_name: str, page_payloads: list[dict[str, Any]]) -> dict[str, Any]:
        if not page_payloads:
            return {}
        if len(page_payloads) == 1:
            return page_payloads[0]

        merged: dict[str, Any] = {}
        for payload in page_payloads:
            merged = _merge_payloads(merged, payload)

        # Keep schema fidelity by validating merged data against the schema model.
        schema_model = SCHEMA_TO_MODEL[schema_name]
        return schema_model.model_validate(merged).model_dump()

    def _parse_with_retry(
        self,
        *,
        model: str,
        input_payload: list[dict[str, Any]],
        schema_model: type[BaseModel],
    ) -> BaseModel:
        attempts = 2
        backoff = 0.4
        last_error: Exception | None = None

        for attempt in range(1, attempts + 1):
            try:
                parsed = self._parse_once(model=model, input_payload=input_payload, schema_model=schema_model)
                return parsed
            except LLMRefusalError:
                raise
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt < attempts:
                    time.sleep(backoff)
                    backoff *= 2

        raise LLMExtractionError(str(last_error) if last_error else "Unknown extraction error")

    def _parse_once(
        self,
        *,
        model: str,
        input_payload: list[dict[str, Any]],
        schema_model: type[BaseModel],
    ) -> BaseModel:
        client = self._get_client()
        parse_fn = getattr(client.responses, "parse", None)

        if callable(parse_fn):
            response = parse_fn(
                model=model,
                input=input_payload,
                text_format=schema_model,
            )
            if _is_refusal(response):
                raise LLMRefusalError("Model refused to process this document.")

            parsed = getattr(response, "output_parsed", None)
            if parsed is None:
                raise LLMExtractionError("No parsed output returned by OpenAI.")
            return parsed

        # Fallback path for SDK versions without responses.parse
        response = client.responses.create(
            model=model,
            input=input_payload,
            text={
                "format": {
                    "type": "json_schema",
                    "name": schema_model.__name__,
                    "schema": schema_model.model_json_schema(),
                    "strict": True,
                }
            },
        )
        if _is_refusal(response):
            raise LLMRefusalError("Model refused to process this document.")

        output_text = getattr(response, "output_text", None)
        if not output_text:
            output_text = _extract_output_text(response)
        if not output_text:
            raise LLMExtractionError("Model returned empty output.")

        return schema_model.model_validate(json.loads(output_text))

    def _get_client(self) -> OpenAI:
        if self._client is not None:
            return self._client

        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise LLMExtractionError("OPENAI_API_KEY is not set.")

        self._client = OpenAI(api_key=api_key)
        return self._client

    def _build_input_content(self, page_bytes: bytes, mime_type: str) -> list[dict[str, Any]]:
        if mime_type.startswith("image/"):
            data_url = f"data:{mime_type};base64,{base64.b64encode(page_bytes).decode('utf-8')}"
            return [{"type": "input_image", "image_url": data_url}]

        if mime_type == "application/pdf":
            return [
                {
                    "type": "input_file",
                    "filename": "page.pdf",
                    "file_data": f"data:application/pdf;base64,{base64.b64encode(page_bytes).decode('utf-8')}",
                }
            ]

        raise LLMExtractionError(f"Unsupported mime type: {mime_type}")


def _extract_output_text(response: Any) -> str:
    outputs = getattr(response, "output", []) or []
    chunks: list[str] = []
    for item in outputs:
        content = getattr(item, "content", []) or []
        for block in content:
            block_type = getattr(block, "type", "")
            if block_type in {"output_text", "text"}:
                text = getattr(block, "text", "")
                if text:
                    chunks.append(text)
    return "\n".join(chunks)


def _is_refusal(response: Any) -> bool:
    outputs = getattr(response, "output", []) or []
    for item in outputs:
        content = getattr(item, "content", []) or []
        for block in content:
            if getattr(block, "type", "") == "refusal":
                return True
    return False


def _merge_payloads(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    if not left:
        return right

    merged = dict(left)
    for key, value in right.items():
        if key not in merged:
            merged[key] = value
            continue

        existing = merged[key]
        if _is_extracted_field(existing) and _is_extracted_field(value):
            merged[key] = _pick_better_field(existing, value)
        elif isinstance(existing, list) and isinstance(value, list):
            merged[key] = [*existing, *value]
        elif isinstance(existing, dict) and isinstance(value, dict):
            merged[key] = _merge_payloads(existing, value)
        else:
            merged[key] = existing if existing is not None else value
    return merged


def _is_extracted_field(value: Any) -> bool:
    return isinstance(value, dict) and "value" in value and "confidence" in value


def _pick_better_field(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    a_conf = float(a.get("confidence", 0.0) or 0.0)
    b_conf = float(b.get("confidence", 0.0) or 0.0)

    if a.get("value") in (None, "") and b.get("value") not in (None, ""):
        return b
    if b.get("value") in (None, "") and a.get("value") not in (None, ""):
        return a
    return b if b_conf > a_conf else a


extraction_service = ExtractionService()
