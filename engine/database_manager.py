
"""Loads and searches the verified formula and constant databases."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "database"


class DatabaseManager:
    def __init__(self, data_dir: Path | str = DATA_DIR) -> None:
        self.data_dir = Path(data_dir)
        self.formulas: list[dict[str, Any]] = self._load("formulas.json")
        self.constants: list[dict[str, Any]] = self._load("constants.json")
        self._constant_index = {c["id"]: c for c in self.constants}

    def _load(self, filename: str) -> list[dict[str, Any]]:
        with open(self.data_dir / filename, encoding="utf-8") as handle:
            return json.load(handle)

    def get_formula(self, formula_id: str) -> dict[str, Any] | None:
        return next((f for f in self.formulas if f["id"] == formula_id), None)

    def get_constant(self, constant_id: str) -> dict[str, Any] | None:
        return self._constant_index.get(constant_id)

    def subjects(self) -> list[str]:
        return sorted({f["subject"] for f in self.formulas})

    def chapters(self, subject: str | None = None) -> list[str]:
        return sorted({f["chapter"] for f in self.formulas if not subject or f["subject"] == subject})

    def topics(self, subject: str | None = None, chapter: str | None = None) -> list[str]:
        return sorted({f["topic"] for f in self.formulas
                       if (not subject or f["subject"] == subject)
                       and (not chapter or f["chapter"] == chapter)})

    def search_formulas(self, query: str = "", subject: str | None = None,
                        chapter: str | None = None, topic: str | None = None) -> list[dict[str, Any]]:
        q = query.strip().lower()
        results = []
        for formula in self.formulas:
            if subject and formula["subject"] != subject:
                continue
            if chapter and formula["chapter"] != chapter:
                continue
            if topic and formula["topic"] != topic:
                continue
            haystack = " ".join([
                formula["name"], formula["equation"], formula["description"],
                formula["subject"], formula["chapter"], formula["topic"],
                " ".join(formula["variables"].keys()),
                " ".join(v["quantity"] for v in formula["variables"].values()),
            ]).lower()
            if not q or q in haystack:
                results.append(formula)
        return results

    def search_constants(self, query: str = "", subject: str | None = None) -> list[dict[str, Any]]:
        q = query.strip().lower()
        results = []
        for constant in self.constants:
            if subject and constant["subject"] != subject:
                continue
            haystack = " ".join([constant["name"], constant["symbol"], constant["description"],
                                 constant["unit"], constant["subject"]]).lower()
            if not q or q in haystack:
                results.append(constant)
        return results

    def target_quantities(self, subject: str | None = None) -> list[str]:
        values = {f["variables"][f["target"]]["quantity"] for f in self.formulas
                  if not subject or f["subject"] == subject}
        return sorted(values)

    def known_quantities(self, subject: str | None = None) -> list[str]:
        values = set()
        for formula in self.formulas:
            if not subject or formula["subject"] == subject:
                values.update(v["quantity"] for v in formula["variables"].values())
        return sorted(values)

    def quantity_unit(self, quantity: str) -> str:
        for formula in self.formulas:
            for variable in formula["variables"].values():
                if variable["quantity"].lower() == quantity.lower():
                    return variable["unit"]
        return "SI"
