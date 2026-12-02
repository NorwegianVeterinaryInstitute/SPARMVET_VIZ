"""No shipped formula uses a member that the formula check refuses by name.

Moved from libs/utils/tests/test_formula_reads_no_outside_data.py (D-0801, M751 point 2a): these tests read the shipped app recipes, data or examples, so they belong to the app and not to the library.
"""
import inspect
import re
import polars as pl
import pytest
from utils import formula_check
from utils.formula_check import FormulaError, evaluate_formula, formula_problems


def test_no_shipped_formula_uses_a_member_that_is_refused_by_name():
    """The by-name set must not break a shipped recipe: the shipped formulas are read from the YAML files."""
    from pathlib import Path
    repo = Path(__file__).resolve().parents[2]
    from utils.formula_check import REFUSED_BY_NAME
    names = {name for (_, name) in REFUSED_BY_NAME if name != "meta"}
    hits = []
    for root in ("config", "testing", "assets", "libs"):
        for path in (repo / root).rglob("*.yaml"):
            if ".venv" in path.parts or "outdated" in path.parts:
                continue
            text = path.read_text(errors="ignore")
            hits += [(str(path.relative_to(repo)), n) for n in names if f".{n}(" in text]
    assert not hits, hits
