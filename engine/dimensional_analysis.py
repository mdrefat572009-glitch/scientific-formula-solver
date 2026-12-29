
"""Dimensional consistency checks using exponent vectors.

Each dimension is a six-component vector: mass, length, time, current,
temperature, and amount. This avoids the algebraic mistake of treating two
lengths added together as "2 x length" (a mismatch).
"""
from __future__ import annotations

import sympy as sp

BASES = ("M", "L", "T", "I", "Theta", "N")
ZERO = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
CONSTANT_DIMENSIONS = {"G": "L^3/(M*T^2)", "k_e": "M*L^3/(T^4*I^2)", "R": "M*L^2/(T^2*Theta*N)", "g": "L/T^2", "NA": "1/N", "c": "L/T", "h": "M*L^2/T", "e": "I*T", "kB": "M*L^2/(T^2*Theta)"}


def vector_from_string(dimension: str):
    if not dimension or dimension == "dimensionless":
        return ZERO
    expr = sp.sympify(dimension.replace("^", "**"), locals={b: sp.Symbol(b) for b in BASES})
    powers = sp.expand(expr).as_powers_dict()
    vector = [0.0] * len(BASES)
    for base, exponent in powers.items():
        name = str(base)
        if name not in BASES:
            raise ValueError(f"Unknown dimension symbol: {name}")
        vector[BASES.index(name)] += float(exponent)
    return tuple(vector)


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _scale(a, factor):
    return tuple(x * factor for x in a)


def dimension_of(expr, variables, assumptions=None):
    if expr.is_number:
        return ZERO
    if expr.is_Symbol:
        name = str(expr)
        if name not in variables:
            raise ValueError(f"Variable {name} is not declared.")
        return vector_from_string(variables[name].get("dimension", "dimensionless"))
    if isinstance(expr, sp.Add):
        args = [dimension_of(a, variables) for a in expr.args]
        if any(a != args[0] for a in args[1:]):
            raise ValueError("Terms added together have different dimensions.")
        return args[0]
    if isinstance(expr, sp.Mul):
        result = ZERO
        for arg in expr.args:
            result = _add(result, dimension_of(arg, variables))
        return result
    if isinstance(expr, sp.Pow):
        base, exponent = expr.args
        base_dim = dimension_of(base, variables)
        if base_dim == ZERO:
            return ZERO
        if not exponent.is_number:
            raise ValueError("Power exponent must be numeric for a dimensional check.")
        return _scale(base_dim, float(exponent))
    if expr.func in (sp.sin, sp.cos, sp.tan, sp.exp, sp.log):
        arg_dim = dimension_of(expr.args[0], variables)
        if arg_dim != ZERO:
            raise ValueError("Transcendental function received a dimensional argument.")
        return ZERO
    if isinstance(expr, sp.Abs):
        return dimension_of(expr.args[0], variables)
    if expr.func == sp.sqrt:
        return _scale(dimension_of(expr.args[0], variables), 0.5)
    raise ValueError(f"Unsupported operation in dimensional check: {expr}")


def check_formula(formula: dict) -> dict:
    try:
        left, right = formula["equation"].split("=", 1)
        variables = dict(formula["variables"])
        for symbol in formula.get("constants", {}):
            variables.setdefault(symbol, {"dimension": CONSTANT_DIMENSIONS.get(symbol, "dimensionless")})
        lhs = dimension_of(sp.sympify(left), variables)
        rhs = dimension_of(sp.sympify(right), variables)
        consistent = lhs == rhs
        def show(vec):
            return "dimensionless" if vec == ZERO else ", ".join(
                f"{b}^{e:g}" for b, e in zip(BASES, vec) if e != 0)
        return {"consistent": consistent, "left": show(lhs), "right": show(rhs),
                "message": "Dimensions agree." if consistent else
                           f"Dimension mismatch: left is {show(lhs)}, right is {show(rhs)}."}
    except Exception as exc:
        return {"consistent": False, "left": "", "right": "",
                "message": f"Dimensional check could not be completed: {exc}"}
