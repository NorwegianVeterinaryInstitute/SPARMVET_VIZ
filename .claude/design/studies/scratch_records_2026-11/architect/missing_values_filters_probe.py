"""Informational probe (2026-11-13, Eve): do the filter ACTIONS, the HOME/audit filter rows and the
VizFactory `filters` treat a missing value (null) and NaN alike?

Run: PYTHONPATH=. ./.venv/bin/python tmpAI/architect/missing_values_filters_probe.py
"""
import polars as pl

import transformer.actions  # noqa: F401
from transformer.actions.base import AVAILABLE_WRANGLING_ACTIONS as A
from app.modules.t3_audit_engine import _apply_filter_rows
from viz_factory.viz_factory import VizFactory
import viz_factory.registry as registry
from plotnine import geom_point

registry.PLOT_COMPONENTS["geom_point"] = lambda p, params: p + geom_point(**params)

# s: text with a missing value; n: numbers with a missing value (null) and a NaN
df = pl.DataFrame({
    "id": [1, 2, 3, 4],
    "s": ["A", "B", None, "A"],
    "n": [1.0, 2.0, None, float("nan")],
})


def ids(lf):
    return sorted(lf.collect()["id"].to_list())


def viz(op, col, val):
    cfg = {"plots": {"p": {"mapping": {"x": "id", "y": "id"}, "filters": [{"column": col, "op": op, "value": val}],
                           "layers": [{"name": "geom_point", "params": {}}]}}}
    try:
        p = VizFactory().render(df.lazy(), cfg, "p")
        return sorted(p.data["id"].to_list())
    except Exception as e:  # noqa: BLE001
        return f"ERROR {type(e).__name__}: {str(e)[:60]}"


def action(name, spec):
    try:
        return ids(A[name](df.lazy(), spec))
    except Exception as e:  # noqa: BLE001
        return f"ERROR {type(e).__name__}: {str(e)[:60]}"


def home(op, col, val):
    return ids(_apply_filter_rows(df.lazy(), [{"column": col, "op": op, "value": val}]))


rows = [
    ("text  != 'A'    ", action("filter_ne", {"column": "s", "value": "A"}), home("ne", "s", "A"), viz("ne", "s", "A")),
    ("text  not in [A]", action("not_in", {"column": "s", "values": ["A"]}), home("not_in", "s", ["A"]), viz("not_in", "s", ["A"])),
    ("text  == 'A'    ", action("filter_eq", {"column": "s", "value": "A"}), home("eq", "s", "A"), viz("eq", "s", "A")),
    ("num   > 1       ", action("filter_gt", {"columns": ["n"], "value": 1}), home("gt", "n", 1), viz("gt", "n", 1)),
    ("num   < 2       ", action("filter_lt", {"columns": ["n"], "value": 2}), home("lt", "n", 2), viz("lt", "n", 2)),
    ("num   != 1      ", action("filter_ne", {"column": "n", "value": 1}), home("ne", "n", 1), viz("ne", "n", 1)),
    ("num in [1.0]    ", action("is_in", {"column": "n", "values": [1.0]}), home("in", "n", [1.0]), viz("in", "n", [1.0])),
    ("num not in [1.0]", action("not_in", {"column": "n", "values": [1.0]}), home("not_in", "n", [1.0]), viz("not_in", "n", [1.0])),
    ("num range 1..2  ", action("filter_range", {"columns": ["n"], "min": 1, "max": 2}), home("between", "n", [1, 2]), viz("between", "n", [1, 2])),
]
print("rows of the test frame: id 1 (A, 1.0)  id 2 (B, 2.0)  id 3 (null, null)  id 4 (A, NaN)\n")
print(f"{'filter':18} | {'action':22} | {'HOME/audit row':22} | VizFactory filters")
for name, a, h, v in rows:
    flag = "" if a == h == v else "   <-- differ"
    print(f"{name} | {str(a):22} | {str(h):22} | {v}{flag}")
