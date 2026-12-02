"""Every formula of the shipped recipes is allowed by the formula check.

Moved from libs/utils/tests/test_formula_check.py (D-0801, M751 point 2a): these tests read the shipped app recipes, data or examples, so they belong to the app and not to the library.
"""
import re
from pathlib import Path
import polars as pl
import pytest
from utils.formula_check import (
    FormulaError,
    MATH_FUNCTIONS,
    denied_methods,
    evaluate_formula,
    formula_problems,
    function_string_problems,
)

REPO = Path(__file__).resolve().parents[2]


def test_every_formula_in_the_shipped_recipes_is_allowed():
    """The allow-list must keep the shipped recipes working: every `expression:` of config, assets and the libs' tests."""
    found = []
    for root in ("config", "testing", "assets", "libs"):
        for path in (REPO / root).rglob("*.yaml"):
            if ".venv" in path.parts or "outdated" in path.parts:
                continue
            for line in path.read_text(errors="ignore").splitlines():
                match = re.match(r"\s*(?:- )?expression:\s*(.+)$", line)
                if match:
                    text = match.group(1).strip().strip("'\"")
                    found.append((str(path.relative_to(REPO)), text))
    assert found, "no shipped formula found: the search is broken"
    refused = [(p, t, formula_problems(t)) for p, t in found if formula_problems(t)]
    assert not refused, refused
