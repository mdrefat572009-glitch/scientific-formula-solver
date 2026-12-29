
"""Unit conversion with explicit dimensions and temperature offsets.

The table is intentionally transparent so students and teachers can audit it.
All non-temperature factors convert to the SI base unit for that dimension.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Unit:
    dimension: str
    factor: float
    offset: float = 0.0


UNITS: dict[str, Unit] = {
    # length
    "m": Unit("L", 1), "km": Unit("L", 1000), "cm": Unit("L", 0.01),
    "mm": Unit("L", 0.001), "um": Unit("L", 1e-6), "nm": Unit("L", 1e-9),
    "in": Unit("L", 0.0254), "ft": Unit("L", 0.3048), "mile": Unit("L", 1609.344),
    # time
    "s": Unit("T", 1), "ms": Unit("T", 1e-3), "min": Unit("T", 60),
    "h": Unit("T", 3600), "day": Unit("T", 86400), "year": Unit("T", 31557600),
    # mass
    "kg": Unit("M", 1), "g": Unit("M", 0.001), "mg": Unit("M", 1e-6),
    "lb": Unit("M", 0.45359237),
    # temperature (special handling)
    "K": Unit("Theta", 1), "degC": Unit("Theta", 1, 273.15), "degF": Unit("Theta", 5/9, 255.3722222222),
    # derived mechanics
    "m/s": Unit("L/T", 1), "km/h": Unit("L/T", 1/3.6),
    "m/s^2": Unit("L/T^2", 1), "cm/s^2": Unit("L/T^2", 0.01),
    "kg*m/s": Unit("M*L/T", 1),
    "N": Unit("M*L/T^2", 1), "kN": Unit("M*L/T^2", 1000),
    "J": Unit("M*L^2/T^2", 1), "kJ": Unit("M*L^2/T^2", 1000),
    "cal": Unit("M*L^2/T^2", 4.184), "kcal": Unit("M*L^2/T^2", 4184),
    "eV": Unit("M*L^2/T^2", 1.602176634e-19),
    "W": Unit("M*L^2/T^3", 1), "kW": Unit("M*L^2/T^3", 1000),
    "Pa": Unit("M/(L*T^2)", 1), "kPa": Unit("M/(L*T^2)", 1000),
    "MPa": Unit("M/(L*T^2)", 1e6), "atm": Unit("M/(L*T^2)", 101325),
    "bar": Unit("M/(L*T^2)", 1e5),
    # electricity
    "A": Unit("I", 1), "mA": Unit("I", 0.001),
    "V": Unit("M*L^2/(T^3*I)", 1), "mV": Unit("M*L^2/(T^3*I)", 0.001),
    "ohm": Unit("M*L^2/(T^3*I^2)", 1), "kohm": Unit("M*L^2/(T^3*I^2)", 1000),
    "C": Unit("I*T", 1), "mC": Unit("I*T", 0.001),
    # amount and concentration
    "mol": Unit("N", 1), "mmol": Unit("N", 0.001),
    "mol/L": Unit("N/L^3", 1000), "M": Unit("N/L^3", 1000),
    "mM": Unit("N/L^3", 1), "mol/m^3": Unit("N/L^3", 1),
    # volume
    "m^3": Unit("L^3", 1), "L": Unit("L^3", 0.001), "mL": Unit("L^3", 1e-6),
    "cm^3": Unit("L^3", 1e-6),
    # area
    "m^2": Unit("L^2", 1), "cm^2": Unit("L^2", 1e-4),
    # angles and dimensionless
    "rad": Unit("dimensionless", 1), "degree": Unit("dimensionless", 0.017453292519943295),
    "%": Unit("dimensionless", 0.01), "": Unit("dimensionless", 1),
}


def _to_base(value: float, unit: str) -> float:
    if unit not in UNITS:
        raise ValueError(f"Unsupported unit: {unit}")
    spec = UNITS[unit]
    if spec.dimension == "Theta":
        if unit == "degF":
            return (value - 32) * 5/9 + 273.15
        return value + spec.offset
    return value * spec.factor


def _from_base(value: float, unit: str) -> float:
    spec = UNITS[unit]
    if spec.dimension == "Theta":
        if unit == "degF":
            return (value - 273.15) * 9/5 + 32
        return value - spec.offset
    return value / spec.factor


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Convert *value* between compatible units."""
    if from_unit == to_unit:
        return float(value)
    if from_unit not in UNITS or to_unit not in UNITS:
        raise ValueError(f"Unknown unit conversion: {from_unit} -> {to_unit}")
    if UNITS[from_unit].dimension != UNITS[to_unit].dimension:
        raise ValueError(f"Incompatible dimensions: {from_unit} and {to_unit}")
    return _from_base(_to_base(float(value), from_unit), to_unit)


def compatible_units(unit: str) -> list[str]:
    if unit not in UNITS:
        return [unit]
    dim = UNITS[unit].dimension
    return [name for name, spec in UNITS.items() if spec.dimension == dim]


def conversion_steps(value: float, from_unit: str, to_unit: str) -> str:
    result = convert(value, from_unit, to_unit)
    return f"{value:g} {from_unit} = {result:.10g} {to_unit}"
