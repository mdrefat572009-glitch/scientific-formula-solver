
"""Validation helpers for user values and physical constraints."""
from __future__ import annotations

import math


class ValidationError(ValueError):
    pass


def validate_number(value, label: str = "value") -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{label} must be a number.") from exc
    if not math.isfinite(number):
        raise ValidationError(f"{label} must be finite.")
    return number


def validate_inputs(known: list[dict]) -> list[str]:
    errors = []
    seen = set()
    for item in known:
        quantity = item.get("quantity", "").strip().lower()
        if not quantity:
            errors.append("Every input needs a quantity name.")
        elif quantity in seen:
            errors.append(f"Quantity '{quantity}' was supplied more than once.")
        seen.add(quantity)
        try:
            value = validate_number(item.get("value"), quantity or "value")
            item["value"] = value
        except ValidationError as exc:
            errors.append(str(exc))
        if not item.get("unit"):
            errors.append(f"Unit missing for {quantity}.")
    return errors


def check_non_negative_time(known: list[dict]) -> list[str]:
    return [f"Time cannot be negative ({item['value']} {item['unit']})."
            for item in known if item.get("quantity", "").lower() == "time" and item.get("value", 0) < 0]


def check_division_by_zero(known: list[dict]) -> list[str]:
    return [f"{item['quantity']} cannot be zero because it appears in a denominator."
            for item in known if item.get("quantity", "").lower() in {"time", "mass", "volume", "area", "separation", "radius"}
            and item.get("value", 1) == 0]
