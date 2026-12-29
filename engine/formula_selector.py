
"""The intelligent formula-selection engine.

It matches target quantity, checks variable availability, retrieves database
constants automatically, and ranks viable candidates conservatively.
"""
from __future__ import annotations

from typing import Any

from engine.database_manager import DatabaseManager


def _available_index(known: list[dict]) -> dict[str, dict]:
    return {item["quantity"].strip().lower(): item for item in known}


def evaluate_formula(formula: dict[str, Any], known: list[dict], db: DatabaseManager) -> dict[str, Any]:
    available = _available_index(known)
    target_symbol = formula["target"]
    target_info = formula["variables"][target_symbol]
    target_quantity = target_info["quantity"].lower()
    required = []
    missing = []
    constants_used = []

    for symbol, constant_id in formula.get("constants", {}).items():
        const = db.get_constant(constant_id)
        constants_used.append({"symbol": symbol, "name": const["name"] if const else symbol,
                               "value": const["value"] if const else None,
                               "unit": const["unit"] if const else ""})
        required.append(symbol)

    for symbol, info in formula["variables"].items():
        if symbol == target_symbol or symbol in formula.get("constants", {}):
            continue
        quantity = info["quantity"].lower()
        if quantity in available:
            required.append(symbol)
        else:
            missing.append({"symbol": symbol, "quantity": info["quantity"], "unit": info["unit"]})

    return {
        "formula": formula,
        "target_quantity": target_info["quantity"],
        "required_symbols": required,
        "missing": missing,
        "constants_used": constants_used,
        "applicable": not missing,
        "assumption_count": len(formula.get("assumptions", [])),
    }


def select_formulas(subject: str, target_quantity: str, known: list[dict],
                    db: DatabaseManager | None = None) -> dict[str, Any]:
    """Return a complete, transparent selection report."""
    db = db or DatabaseManager()
    target_lower = target_quantity.strip().lower()
    known_lower = {item["quantity"].strip().lower() for item in known}

    target_candidates = []
    for formula in db.formulas:
        target_info = formula["variables"].get(formula["target"])
        if not target_info or target_info["quantity"].lower() != target_lower:
            continue
        if subject and formula["subject"] != subject:
            continue
        target_candidates.append(evaluate_formula(formula, known, db))

    viable = [c for c in target_candidates if c["applicable"]]
    insufficient = [c for c in target_candidates if not c["applicable"]]
    viable.sort(key=lambda c: (len(c["required_symbols"]), c["assumption_count"], c["formula"]["name"]))
    insufficient.sort(key=lambda c: (len(c["missing"]), c["formula"]["name"]))

    # A quantity supplied as a target is not a missing input; warn instead.
    if not target_candidates:
        status = "no_formula"
        message = (f"No formula in the library calculates '{target_quantity}'"
                   + (f" for {subject}." if subject else "."))
    elif viable:
        status = "ok" if len(viable) == 1 else "multiple"
        message = ("One applicable formula was found." if len(viable) == 1
                   else f"{len(viable)} applicable formulas were found. The best-supported one is shown first; alternatives are listed below.")
    else:
        status = "insufficient"
        closest = insufficient[0]
        names = ", ".join(m["quantity"] for m in closest["missing"])
        message = (f"A formula exists, but more information is needed. Missing: {names}. "
                   "Add these quantities or choose a different target.")

    return {
        "status": status,
        "message": message,
        "selected": viable[0] if viable else None,
        "alternatives": viable[1:] if len(viable) > 1 else [],
        "insufficient": insufficient,
        "all_candidates": target_candidates,
        "target_already_known": target_lower in known_lower,
    }
