
"""Builds scientifically meaningful explanations from structured data."""
from __future__ import annotations

from engine.calculator import format_number

def _as_list(value):
    if isinstance(value, str):
        return [value]
    return list(value or [])


def _join_assumptions(value):
    items = [str(item).strip().rstrip(".") for item in _as_list(value)]
    if not items:
        items = ["no additional assumptions"]
    return "; ".join(items)
def explain_selection(formula: dict, target: str, known: list[dict]) -> str:
    known_names = ", ".join(item["quantity"] for item in known)
    conditions = " ".join(formula.get("conditions", []))
    return (f"The target quantity is {target}. The equation {formula['equation']} contains that quantity, "
            f"and every other required variable is available from the supplied values ({known_names}) "
            f"or from the constants database. It applies when: {conditions}")


def explain_rejection(candidate: dict) -> str:
    missing = ", ".join(f"{m['quantity']} ({m['symbol']})" for m in candidate["missing"])
    return (f"{candidate['formula']['name']} was not selected because it needs {missing}, "
            "which was not supplied. The program does not invent missing values.")


def explain_result(formula: dict, result: dict) -> str:
    value = format_number(result["value"])
    text = (f"The calculated {result['quantity']} is {value} {result['unit']}. "
            f"This follows from {formula['equation']}, rearranged as {result['rearranged']}. ")
    if formula.get("assumptions"):
        text += "Assumptions: " + _join_assumptions(formula.get("assumptions")) + ". "
    if formula.get("limitations"):
        text += "Limitations: " + formula["limitations"]
    return text.strip()


def alternative_note(candidate: dict) -> str:
    formula = candidate["formula"]
    return (f"{formula['name']}: {formula['equation']}. "
            f"Uses {len(candidate['required_symbols'])} required quantities and assumes: "
            + _join_assumptions(formula.get("assumptions")) + ".")

