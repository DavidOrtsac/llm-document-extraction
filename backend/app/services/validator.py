from __future__ import annotations

from datetime import datetime
from typing import Any

EPSILON = 0.05


def validate_and_adjust(schema_name: str, data: dict[str, Any]) -> tuple[dict[str, bool], list[str], float]:
    validation = _validate(schema_name=schema_name, data=data)
    _adjust_confidence(data, validation)
    flags = _collect_low_confidence_fields(data)
    overall = _overall_confidence(data)
    return validation, flags, overall


def _validate(schema_name: str, data: dict[str, Any]) -> dict[str, bool]:
    if schema_name == "ledger":
        return _validate_ledger(data)
    if schema_name == "invoice":
        return _validate_invoice(data)
    if schema_name == "receipt":
        return _validate_receipt(data)
    if schema_name in {"general", "form"}:
        return {"dates_valid": _validate_date_field(data.get("date")) or _validate_date_field(data.get("submission_date"))}
    return {}


def _validate_invoice(data: dict[str, Any]) -> dict[str, bool]:
    line_items = data.get("line_items", []) or []

    line_item_totals_ok = True
    line_sum = 0.0
    for item in line_items:
        qty = _to_float(item.get("quantity"))
        unit_price = _to_float(item.get("unit_price"))
        total = _to_float(item.get("total"))
        if qty is None or unit_price is None or total is None:
            line_item_totals_ok = False
            continue
        if abs((qty * unit_price) - total) > EPSILON:
            line_item_totals_ok = False
        line_sum += total

    subtotal = _field_to_float(data.get("subtotal"))
    tax = _field_to_float(data.get("tax_amount"))
    total = _field_to_float(data.get("total_amount"))

    subtotal_match = subtotal is not None and abs(line_sum - subtotal) <= EPSILON
    subtotal_plus_tax = (
        subtotal is not None
        and tax is not None
        and total is not None
        and abs((subtotal + tax) - total) <= EPSILON
    )
    dates_valid = _validate_date_field(data.get("invoice_date")) and (
        _validate_date_field(data.get("due_date")) or _field_is_null(data.get("due_date"))
    )

    return {
        "line_item_totals_valid": line_item_totals_ok,
        "line_items_sum_matches_subtotal": subtotal_match,
        "subtotal_plus_tax_equals_total": subtotal_plus_tax,
        "dates_valid": dates_valid,
    }


def _validate_receipt(data: dict[str, Any]) -> dict[str, bool]:
    items = data.get("items", []) or []
    item_sum = 0.0
    has_items = False
    line_math_valid = True

    for item in items:
        price = _to_float(item.get("price"))
        qty = _to_float(item.get("quantity"))
        unit_price = _to_float(item.get("unit_price"))
        if price is None:
            line_math_valid = False
            continue
        has_items = True
        item_sum += price
        if qty is not None and unit_price is not None and abs((qty * unit_price) - price) > 1.0:
            line_math_valid = False

    subtotal = _field_to_float(data.get("subtotal"))
    discount = _field_to_float(data.get("discount")) or 0.0
    tax = _field_to_float(data.get("tax"))
    service_charge = _field_to_float(data.get("service_charge")) or 0.0
    tip = _field_to_float(data.get("tip")) or 0.0
    rounding = _field_to_float(data.get("rounding_adjustment")) or 0.0
    total = _field_to_float(data.get("total"))

    items_match_subtotal = has_items and subtotal is not None and abs(item_sum - subtotal) <= 1.0
    subtotal_plus_tax = (
        subtotal is not None
        and tax is not None
        and total is not None
        and abs((subtotal - discount + tax + service_charge + tip + rounding) - total) <= 1.0
    )

    return {
        "line_item_math_valid": line_math_valid,
        "items_sum_matches_subtotal": items_match_subtotal,
        "subtotal_tax_tip_discount_matches_total": subtotal_plus_tax,
        "dates_valid": _validate_date_field(data.get("date")),
    }


def _validate_ledger(data: dict[str, Any]) -> dict[str, bool]:
    entries = data.get("entries", []) or []

    debit_sum = 0.0
    credit_sum = 0.0
    net_sum = 0.0
    entry_math_valid = True
    running_balance_consistent = True
    previous_balance: float | None = None

    for entry in entries:
        debit = _to_float(entry.get("debit")) or 0.0
        credit = _to_float(entry.get("credit")) or 0.0
        amount = _to_float(entry.get("amount"))
        running = _to_float(entry.get("running_balance"))

        debit_sum += debit
        credit_sum += credit
        net_sum += debit - credit

        if amount is not None and abs((debit - credit) - amount) > EPSILON:
            entry_math_valid = False

        if running is not None and previous_balance is not None:
            expected = previous_balance + (amount if amount is not None else (debit - credit))
            if abs(expected - running) > 1.0:
                running_balance_consistent = False
        if running is not None:
            previous_balance = running

    total_debits = _field_to_float(data.get("total_debits"))
    total_credits = _field_to_float(data.get("total_credits"))
    opening_balance = _field_to_float(data.get("opening_balance"))
    closing_balance = _field_to_float(data.get("closing_balance"))

    totals_match_entries = (
        total_debits is not None
        and total_credits is not None
        and abs(total_debits - debit_sum) <= 1.0
        and abs(total_credits - credit_sum) <= 1.0
    )

    balance_reconciles = (
        opening_balance is not None
        and closing_balance is not None
        and abs((opening_balance + net_sum) - closing_balance) <= 2.0
    )

    dates_valid = (
        _validate_date_field(data.get("statement_date"))
        or _validate_date_field(data.get("period_start"))
        or _validate_date_field(data.get("period_end"))
    )

    return {
        "entry_math_valid": entry_math_valid,
        "running_balance_consistent": running_balance_consistent,
        "totals_match_entries": totals_match_entries,
        "opening_and_net_match_closing": balance_reconciles,
        "dates_valid": dates_valid,
    }


def _adjust_confidence(data: dict[str, Any], validation: dict[str, bool]) -> None:
    if not validation:
        return
    passed = all(validation.values())
    delta = 0.03 if passed else -0.06
    _apply_confidence_delta(data, delta)


def _apply_confidence_delta(node: Any, delta: float) -> None:
    if isinstance(node, dict):
        if "confidence" in node and isinstance(node["confidence"], (int, float)):
            node["confidence"] = round(min(1.0, max(0.0, float(node["confidence"]) + delta)), 4)
        for value in node.values():
            _apply_confidence_delta(value, delta)
    elif isinstance(node, list):
        for value in node:
            _apply_confidence_delta(value, delta)


def _collect_low_confidence_fields(node: Any, path: str = "") -> list[str]:
    flags: list[str] = []
    if isinstance(node, dict):
        confidence = node.get("confidence")
        if isinstance(confidence, (int, float)) and confidence < 0.7:
            label = path or "field"
            flags.append(f"{label} confidence is low ({confidence:.2f})")

        for key, value in node.items():
            if key == "confidence":
                continue
            next_path = f"{path}.{key}" if path else key
            flags.extend(_collect_low_confidence_fields(value, next_path))
    elif isinstance(node, list):
        for idx, value in enumerate(node):
            next_path = f"{path}[{idx}]"
            flags.extend(_collect_low_confidence_fields(value, next_path))
    return flags


def _overall_confidence(data: dict[str, Any]) -> float:
    values: list[float] = []
    _collect_confidence(data, values)
    if not values:
        return 0.0
    return round(sum(values) / len(values), 4)


def _collect_confidence(node: Any, values: list[float]) -> None:
    if isinstance(node, dict):
        confidence = node.get("confidence")
        if isinstance(confidence, (int, float)):
            values.append(float(confidence))
        for value in node.values():
            _collect_confidence(value, values)
    elif isinstance(node, list):
        for value in node:
            _collect_confidence(value, values)


def _validate_date_field(field: Any) -> bool:
    if not isinstance(field, dict):
        return False
    value = field.get("value")
    if value in (None, ""):
        return False
    if not isinstance(value, str):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _field_is_null(field: Any) -> bool:
    return isinstance(field, dict) and field.get("value") in (None, "")


def _field_to_float(field: Any) -> float | None:
    if not isinstance(field, dict):
        return None
    return _to_float(field.get("value"))


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.replace(",", "").strip()
        if not cleaned:
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None
