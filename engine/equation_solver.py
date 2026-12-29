
"""Safe symbolic rearrangement of trusted database equations."""
from __future__ import annotations

import sympy as sp


def parse_equation(equation: str):
    if "=" not in equation:
        raise ValueError("Equation must contain '='")
    left, right = equation.split("=", 1)
    return sp.sympify(left.strip()), sp.sympify(right.strip())


def solve_for(equation: str, target_symbol: str):
    """Rearrange a trusted formula and return exact symbolic solutions."""
    lhs, rhs = parse_equation(equation)
    symbol = sp.Symbol(target_symbol)
    solutions = sp.solve(sp.Eq(lhs, rhs), symbol, dict=False)
    if not solutions:
        raise ValueError(f"Cannot isolate {target_symbol} in {equation}")
    return solutions


def substitute_and_evaluate(expression, substitutions: dict[str, float], precision: int = 12):
    """Substitute numerical values without using eval()."""
    return sp.N(expression.subs({sp.Symbol(k): v for k, v in substitutions.items()}), precision)
