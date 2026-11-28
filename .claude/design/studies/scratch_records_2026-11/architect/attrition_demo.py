"""Attrition per step, derived from the stored original stage plus the ordered step list (scratch). Lines start with RESULT.

Each step is applied with the REAL registered action to the frame left by the steps before it; counts (rows, entities by key,
missing values in the filtered column among the removed rows) are taken before and after. Nothing is stored: remove a step and
the numbers of the later steps are recomputed.
"""
import contextlib, io, tempfile
from pathlib import Path
import polars as pl
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from transformer.registry import get_action_function

R = Path("config/data_analysis_recipes/pipelines"); RID = "1_test_data_ST22_dummy"; KEY = "sample_id"
clear_data_analysis_recipe_cache()
with contextlib.redirect_stdout(io.StringIO()):
    import transformer.actions  # noqa: F401  (register the actions)
    o = DataOrchestrator(R, Path("assets/test_data")); k = o.compute_data_analysis_recipe_keys(RID)
w = Path(tempfile.mkdtemp())

def t1(coll):
    with contextlib.redirect_stdout(io.StringIO()):
        return o.materialize_tier1(RID, coll, w / f"{coll}.parquet", keys=k).collect()

def count(df, col=None):
    return {"rows": df.height, "entities": df[KEY].n_unique() if KEY in df.columns else None,
            "missing_in_col": int(df[col].null_count()) if col and col in df.columns else None}

def apply(df, step):
    return get_action_function(step["action"])(df.lazy(), step).collect()

def run(df, steps, label):
    print(f"RESULT --- {label}: start {count(df)}")
    for i, st in enumerate(steps, 1):
        col = st.get("column")
        b = count(df, col); df = apply(df, st); a = count(df, col)
        miss = (b["missing_in_col"] - a["missing_in_col"]) if col and b["missing_in_col"] is not None else None
        ent = (b["entities"] - a["entities"]) if b["entities"] is not None else "n/a (no key)"
        print(f"RESULT   step {i} {st['action']}({col}): rows {b['rows']} -> {a['rows']} (-{b['rows']-a['rows']}), entities {b['entities']} -> {a['entities']} (-{ent}), rows with a missing value in {col} removed: {miss}")
    return df

# 1. QA_ST_with_NA: 42 samples, 2 without sequence type
df = t1("QA_ST_with_NA")
ids = df[KEY].cast(pl.String).unique().sort().to_list()[:4]
stepA = {"action": "not_in", "column": KEY, "values": ids}
stepB = {"action": "filter_ne", "column": "ST", "value": "ST10"}
run(df, [stepA, stepB], "plot QA_ST_with_NA, steps A then B")
run(df, [stepB], "same plot, step A removed: B recomputed")

# 2. aggregated plot: key exists at T1, gone at T2 (summarize), a later step on the groups
agg = t1("QA_aggregated_no_key")
dfA = run(agg, [{"action": "not_in", "column": KEY, "values": [str(x) for x in agg.filter(pl.col("country") == "Norway")[KEY].cast(pl.String).unique().sort().to_list()[:4]]}], "plot QA_aggregated_no_key, T1")
t2 = apply(dfA, {"action": "summarize", "columns": [KEY], "group_by": ["country", "year_label"], "agg": "count", "new_name": "n_samples"})
print(f"RESULT --- T2 after the recipe's summarize: {t2.height} groups, columns {t2.columns} (no key: entities cannot be counted here)")
t3 = apply(t2, {"action": "filter_ne", "column": "country", "value": "Norway"})
print(f"RESULT   T3 step filter_ne(country, Norway): groups {t2.height} -> {t3.height}; sum of n_samples {t2['n_samples'].sum()} -> {t3['n_samples'].sum()} (only the recipe's own count column tells; the software cannot know)")
