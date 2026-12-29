
"""Numerical calculation and step-by-step presentation."""
from __future__ import annotations

import math
import sympy as sp

from engine.database_manager import DatabaseManager
from engine.equation_solver import solve_for


def _symbol_for_quantity(formula: dict, quantity: str) -> str:
    for symbol, info in formula["variables"].items():
        if info["quantity"].lower() == quantity.lower():
            return symbol
    raise ValueError(f"Quantity {quantity} not present in formula.")


def calculate(formula: dict, known: list[dict], db: DatabaseManager | None = None,
              precision: int = 10) -> dict:
    """Solve a selected formula using SI values already converted by the caller."""
    db = db or DatabaseManager()
    target_symbol = formula["target"]
    target_info = formula["variables"][target_symbol]

    substitutions: dict[str, float] = {}
    for item in known:
        try:
            symbol = _symbol_for_quantity(formula, item["quantity"])
        except ValueError:
            continue
        if symbol != target_symbol:
            substitutions[symbol] = float(item["value"])

    constants_used = []
    for symbol, constant_id in formula.get("constants", {}).items():
        constant = db.get_constant(constant_id)
        if constant is None:
            raise ValueError(f"Constant {constant_id} is missing from the database.")
        substitutions[symbol] = float(constant["value"])
        constants_used.append(constant)

    missing = [info["quantity"] for sym, info in formula["variables"].items()
               if sym != target_symbol and sym not in substitutions]
    if missing:
        raise ValueError("Insufficient information. Missing: " + ", ".join(missing))

    solutions = solve_for(formula["equation"], target_symbol)
    numeric = []
    for solution in solutions:
        value = solution.subs({sp.Symbol(k): v for k, v in substitutions.items()})
        evaluated = complex(sp.N(value, precision))
        if abs(evaluated.imag) < 1e-12:
            numeric.append(float(evaluated.real))
        else:
            numeric.append(evaluated)

    # Physical lengths and masses are normally positive; retain all roots but
    # present the positive real root first and flag genuine ambiguity.
    real_positive = [x for x in numeric if isinstance(x, float) and x >= 0]
    ordered = real_positive + [x for x in numeric if x not in real_positive]

    symbolic_solution = solutions[0]
    substituted = symbolic_solution.subs({sp.Symbol(k): v for k, v in substitutions.items()})
    final = ordered[0] if ordered else None

    steps = [
        "Identify the target and list the known quantities.",
        f"Select the relationship: {formula['equation']}",
        f"Rearrange for {target_symbol}: {target_symbol} = {sp.sstr(symbolic_solution)}",
        "Substitute known values and database constants.",
        "Evaluate with full precision, then round only the final display.",
    ]

    return {
        "value": final,
        "values": ordered,
        "unit": target_info["unit"],
        "quantity": target_info["quantity"],
        "symbol": target_symbol,
        "rearranged": f"{target_symbol} = {sp.sstr(symbolic_solution)}",
        "substituted": f"{target_symbol} = {sp.sstr(substituted)}",
        "substitutions": substitutions,
        "constants_used": constants_used,
        "steps": steps,
        "ambiguous": len(ordered) > 1,
    }


def format_number(value, significant_figures: int = 6) -> str:
    if value is None:
        return "No real result"
    if isinstance(value, complex):
        return f"{value.real:.{significant_figures}g} + {value.imag:.{significant_figures}g}i"
    if value == 0:
        return "0"
    magnitude = abs(value)
    if magnitude >= 1e6 or magnitude < 1e-3:
        return f"{value:.{significant_figures}g}"
    decimals = max(0, significant_figures - int(math.floor(math.log10(magnitude))) - 1)
    return f"{value:.{decimals}f}".rstrip("0").rstrip(".")
