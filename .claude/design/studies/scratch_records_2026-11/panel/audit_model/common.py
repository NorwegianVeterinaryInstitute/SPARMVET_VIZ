"""Shared scratch code for the audit-model scenarios (AUDIT-MODEL-SCENARIOS-1). Read-only on the repository.
The real engine builds the tables (DataOrchestrator on a forked copy of the recipe, never in config/); candidate steps are
real recipe actions (`modif_filter`) written at the places the model names. A plot has no tier-3 reader in the engine
(recipe_check.py:46), so the step at a plot (T3) is applied here with the SAME registered action on the plot's T2 table.
"""
import contextlib, copy, io, os, sys, tempfile
from pathlib import Path
import polars as pl, yaml

sys.path.insert(0, str(Path(__file__).parent))
from engine import RAW, RID, fork_with, summ  # noqa: E402  (engine.py = copy of n7_4/engine.py, read it)
from app.modules.cache_keys import clear_data_analysis_recipe_cache  # noqa: E402
from app.modules.orchestrator import DataOrchestrator  # noqa: E402
import transformer.actions  # noqa: F401,E402
from transformer.actions.base import AVAILABLE_WRANGLING_ACTIONS as ACTIONS  # noqa: E402

DATASETS = (list(RAW["data_schemas"]) + list(RAW["additional_datasets_schemas"]) + ["metadata_schema"])
JOINS = {j: [i["dataset_id"] for i in v["ingredients"]] for j, v in RAW["joins"].items()}
PLOTS = {}
for g in RAW["analysis_groups"].values():
    for pid, p in g["plots"].items():
        PLOTS[pid] = p["spec"]["target_dataset"]

# ---- nodes: ("DS", id, 1|2), ("J", id, 1|2), ("P", id, 3) ----------------------------------------------------------
def all_nodes():
    n = []
    for d in DATASETS: n += [("DS", d, 1), ("DS", d, 2)]
    for j in JOINS: n += [("J", j, 1), ("J", j, 2)]
    for p in PLOTS: n += [("P", p, 3)]
    return n

def edges():
    e = []
    for d in DATASETS: e.append((("DS", d, 1), ("DS", d, 2)))
    for j, ings in JOINS.items():
        for d in ings: e.append((("DS", d, 1), ("J", j, 1)))
        e.append((("J", j, 1), ("J", j, 2)))
    for p, t in PLOTS.items():
        e.append((("J", t, 2), ("P", p, 3)) if t in JOINS else (("DS", t, 2), ("P", p, 3)))
    return e

def forward(node):
    seen, todo = set(), [node]
    while todo:
        x = todo.pop()
        for a, b in edges():
            if a == x and b not in seen: seen.add(b); todo.append(b)
    return seen

def back(node):
    seen, todo = set(), [node]
    while todo:
        x = todo.pop()
        for a, b in edges():
            if b == x and a not in seen: seen.add(a); todo.append(a)
    return seen

def name(n): return f"{n[0]}:{n[1]}@T{n[2]}"

# ---- build ---------------------------------------------------------------------------------------------------------
def steps_for(placements):
    """placements: {node: [steps]} -> the engine's {('ds'|'t1'|'t2', name): steps}; plot nodes (T3) are returned separately."""
    eng, t3 = {}, {}
    for n, st in placements.items():
        k, i, s = n
        if k == "DS":
            if s == 1: eng.setdefault(("ds", i), []).extend(st)
            else: eng.setdefault(("ds2", i), []).extend(st)
        elif k == "J":
            eng.setdefault(("t1" if s == 1 else "t2", i), []).extend(st)
        else:
            t3.setdefault(i, []).extend(st)
    return eng, t3

def build(placements=None, tables=None):
    """-> {node: DataFrame} for every DS/J/P node. Real engine for DS and J; the same real action for the P nodes."""
    from engine import run
    eng, t3 = steps_for(placements or {})
    out = run(eng, tables=tables)
    res = {}
    for d in DATASETS:
        res[("DS", d, 1)] = out[("t1", d)]; res[("DS", d, 2)] = out[("t2", d)]
    for j in JOINS:
        res[("J", j, 1)] = out[("t1", j)]; res[("J", j, 2)] = out[("t2", j)]
    for p, t in PLOTS.items():
        base = res[("J", t, 2)] if t in JOINS else res[("DS", t, 2)]
        df = base
        for st in t3.get(p, []):
            if isinstance(df, str): break
            spec = {k: v for k, v in st.items() if k != "action"}
            df = ACTIONS[st["action"]](df.lazy(), spec).collect()
        res[("P", p, 3)] = df
    return res

def cols(df): return None if isinstance(df, str) else list(df.columns)
def nrows(df): return None if isinstance(df, str) else df.height
def ids(df):
    if isinstance(df, str) or "sample_id" not in df.columns: return None
    return set(df["sample_id"].cast(pl.String).drop_nulls().to_list())
def nsamples(df):
    i = ids(df); return None if i is None else len(i)

def f_prop(col, op, val, na="keep"): return {"action": "modif_filter", "column": col, "op": op, "value": val, "na": na}
def f_ids(idlist, na="keep"): return {"action": "modif_filter", "column": "sample_id", "op": "not_in", "value": sorted(idlist), "na": na}

def country_ids(df, value="Norway"):
    if isinstance(df, str) or "country" not in df.columns or "sample_id" not in df.columns: return None
    return set(df.filter(pl.col("country").cast(pl.String) == value)["sample_id"].cast(pl.String).to_list())

# ---- reporting ------------------------------------------------------------------------------------------------------
def metrics(df):
    if isinstance(df, str): return {"err": df}
    m = {"rows": df.height, "samples": nsamples(df)}
    if "country" in df.columns:
        c = df["country"].cast(pl.String)
        m["norway"] = df.filter(c == "Norway")["sample_id"].n_unique() if "sample_id" in df.columns else int((c == "Norway").sum())
        m["nullc"] = int(c.is_null().sum())
    return m

def fmt(a, b):
    return f"{a}" if a == b else f"{a} -> {b}"

def compare_table(base, after, only=None, show_unchanged=True):
    """markdown rows: node | rows | samples | Norway rows... | verdict."""
    lines = ["| place | rows | samples | Norway samples | rows with country empty | verdict |", "|---|---|---|---|---|---|"]
    nchanged = 0
    for n in all_nodes():
        if only is not None and n not in only: continue
        b, a = metrics(base[n]), metrics(after[n])
        if "err" in a or "err" in b:
            lines.append(f"| {name(n)} | ERROR {a.get('err', '')[:80]} | | | | error |"); continue
        same = (b == a) and (isinstance(base[n], str) or base[n].equals(after[n]) if not isinstance(after[n], str) else False)
        if b.get("samples") is not None and a.get("samples") is not None and a["samples"] < b["samples"]: v = "samples removed"
        elif b["rows"] != a["rows"]: v = "rows removed, same samples"
        elif not same: v = "content changed"
        else: v = "unchanged"
        if v != "unchanged": nchanged += 1
        if v == "unchanged" and not show_unchanged: continue
        if v == "unchanged" and b.get("norway") is not None and False: pass
        lines.append(f"| {name(n)} | {fmt(b['rows'], a['rows'])} | {fmt(b.get('samples'), a.get('samples'))} | {fmt(b.get('norway', '-'), a.get('norway', '-'))} | {fmt(b.get('nullc', '-'), a.get('nullc', '-'))} | {v} |")
    return "\n".join(lines), nchanged
