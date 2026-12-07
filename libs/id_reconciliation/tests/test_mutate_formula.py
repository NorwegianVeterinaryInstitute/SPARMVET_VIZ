"""The `mutate` step of an ID transformation takes a Polars formula from a recipe: checked, never run as Python.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest libs/id_reconciliation/tests/test_mutate_formula.py -q
"""
import polars as pl
import pytest

from id_reconciliation.core import apply_recode_step
from id_reconciliation.data_structures import IdTransformation


def run(step, values=("A_1", "B_2")):
    df = pl.DataFrame({"id": list(values)})
    return apply_recode_step(df, "id", IdTransformation(ref_column="id", target_column="id", steps=[step]))


def test_a_polars_formula_works():
    out = run({"action": "mutate", "expression": "pl.col('id').str.to_lowercase()"})
    assert out["id"].to_list() == ["a_1", "b_2"]


@pytest.mark.parametrize("expression, refusal", [
    ("__import__('os').system('echo hacked')", r"the name '__import__' is not allowed; only pl is known"),
    ("pl.read_csv('/etc/passwd')", r"pl\.read_csv is not allowed"),
    ("pl.col('id').map_elements(str)", r"map_elements runs a Python function and is not allowed"),
])
def test_an_attack_is_refused_before_it_runs(expression, refusal):
    with pytest.raises(ValueError, match=refusal):
        run({"action": "mutate", "expression": expression})


@pytest.mark.parametrize("expression", ["pl.col('id').shuffle()", "pl.col('id').sample(n=1, seed=1)", "pl.col('id').rank(method='random')"])
def test_a_random_formula_is_refused(expression):
    with pytest.raises(ValueError, match="differ at each run"):
        run({"action": "mutate", "expression": expression})
