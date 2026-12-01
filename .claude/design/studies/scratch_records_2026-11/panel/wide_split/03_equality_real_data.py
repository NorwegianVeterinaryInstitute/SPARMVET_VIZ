"""The prototype step_split_wide against the explicit chain of polars_ steps, on the real data of the demo recipe.

Three chains are compared for each example:
  step     the prototype (proto_step.py)
  direct   the same calls written in plain Polars
  chain    the explicit recipe chain run through the real DataWrangler: polars_str_split, polars_list_to_struct (registered
           here IN THIS PROCESS ONLY with the project's own generator, because it does not exist today), polars_unnest,
           polars_str_strip_chars, polars_fill_null
and, for the first example, the chain that can be written TODAY (no polars_list_to_struct): polars_str_split, then
polars_with_columns with list.get formulas, then polars_drop.

Run: PYTHONPATH=tmpAI/panel/wide_split ./.venv/bin/python tmpAI/panel/wide_split/03_equality_real_data.py > tmpAI/panel/wide_split/03_equality_real_data.out 2>&1
"""
import time

import polars as pl
from polars.testing import assert_frame_equal

from proto_step import StepError, step_split_wide  # run with PYTHONPATH=tmpAI/panel/wide_split (no path hack)

import transformer.actions  # noqa: F401,E402
from transformer.actions import polars_calls as calls  # noqa: E402
from transformer.data_wrangler import DataWrangler  # noqa: E402
from utils.config_loader import ConfigManager  # noqa: E402
from ingestion.ingestor import DataIngestor  # noqa: E402

# --- register the two missing polars_ actions in this process only (what the build would add) -----------------------
calls.PICKER.update({"list_to_struct": ("reshaping", calls.T12), "replace": ("cleaning", calls.ALL3)})
# what the build must add: `fields` is a list of names (the Polars callable form is not plain data, D-0276), and the
# deprecated, ignored `n_field_strategy` is not exposed (without these two lines the generator makes `fields` a single text)
calls.OVERRIDE[("polars_list_to_struct", "fields")] = {"widget": "list", "label": "Names of the new fields"}
calls.NOT_EXPOSED["polars_list_to_struct"] = {"n_field_strategy": "deprecated and ignored by Polars since 1.33"}
calls._expr("polars_list_to_struct", ["Expr", "list", "to_struct"], "List to struct (Polars list.to_struct).", "- action: polars_list_to_struct\n  columns: [x]\n  fields: [a, b]")
calls._expr("polars_replace", ["Expr", "replace"], "Replace values (Polars Expr.replace).", "- action: polars_replace\n  columns: [x]\n  old: ''\n  new: null")

pl.Config.set_tbl_cols(14)
pl.Config.set_tbl_width_chars(220)

RECIPE = "config/data_analysis_recipes/pipelines/1_test_data_ST22_dummy.yaml"
schemas = ConfigManager(RECIPE).get_data_schemas()
summary = DataIngestor(".").ingest("Summary", schemas["Summary"])[0].select("sample_id", "genotype", "ST")
detailed = DataIngestor(".").ingest("Detailed_summary", schemas["Detailed_summary"])[0]


def equal(label, a, b):
    try:
        assert_frame_equal(a, b, check_dtypes=True, check_column_order=True, check_row_order=True)
        print(f"  EQUAL {label}: rows {a.height}, columns {a.width} {a.columns}, dtypes {sorted(set(map(str, a.dtypes)))}")
    except AssertionError as exc:
        print(f"  DIFFERENT {label}: {str(exc).splitlines()[0]}")
        print(f"    a columns {a.columns}\n    b columns {b.columns}")


def run_step(label, lf, spec):
    notes = []
    t = time.perf_counter()
    try:
        out = step_split_wide(lf, spec, notes).collect()
    except StepError as exc:
        print(f"  STOP ({label}): {exc}")
        return None
    print(f"  step ran in {time.perf_counter() - t:.3f} s; notes:")
    for n in notes:
        print("   ", n)
    return out


GENES8 = [f"gene_{i}" for i in range(1, 9)]

print("=== Example 0: the decided default, too_few: error, on a variable gene list (8 columns)")
run_step("ex0", summary, {"columns": ["genotype"], "str_split": {"by": ", "}, "list_to_struct": {"fields": GENES8},
                          "too_many": "error", "too_few": "error"})
print("\n=== Example 0b: too_many: error with 5 columns")
run_step("ex0b", summary, {"columns": ["genotype"], "str_split": {"by": ", "}, "list_to_struct": {"fields": GENES8[:5]},
                           "too_many": "error", "too_few": "warn"})

print("\n=== Example 1: genotype, separator ', ', 8 named columns, too_few: warn")
spec1 = {"columns": ["genotype"], "str_split": {"by": ", "}, "list_to_struct": {"fields": GENES8}, "too_many": "error", "too_few": "warn"}
s1 = run_step("ex1", summary, spec1)
d1 = summary.with_columns(pl.col("genotype").str.split(", ").list.to_struct(fields=GENES8)).unnest("genotype").collect()
c1 = DataWrangler().run(summary, [
    {"action": "polars_str_split", "columns": ["genotype"], "by": ", "},
    {"action": "polars_list_to_struct", "columns": ["genotype"], "fields": GENES8},
    {"action": "polars_unnest", "columns": ["genotype"]},
]).collect()
equal("step == direct Polars", s1, d1)
equal("step == chain of polars_ steps (with polars_list_to_struct)", s1, c1)
today = DataWrangler().run(summary, [
    {"action": "polars_str_split", "columns": ["genotype"], "by": ", "},
    {"action": "polars_with_columns", "named_exprs": {g: f"pl.col('genotype').list.get({i}, null_on_oob=True)" for i, g in enumerate(GENES8)}},
    {"action": "polars_drop", "columns": ["genotype"], "strict": True},
]).collect()
equal("step == chain writable today (list.get formulas)", s1, today)
equal("step == chain writable today, columns put in the same order", s1, today.select(s1.columns))
print(s1.head(5))

print("\n=== Example 2: genotype, separator ',', width read from the data, strip, fill 'none'")
spec2 = {"columns": ["genotype"], "str_split": {"by": ","}, "list_to_struct": {}, "str_strip_chars": {}, "fill_null": {"value": "none"},
         "too_many": "error", "too_few": "warn"}
s2 = run_step("ex2", summary, spec2)
width = summary.select(pl.col("genotype").str.split(",").list.len().max()).collect().item()
names = [f"field_{i}" for i in range(width)]
d2 = (summary.with_columns(pl.col("genotype").str.split(",").list.to_struct(upper_bound=width)).unnest("genotype")
      .with_columns(pl.col(names).str.strip_chars()).with_columns(pl.col(names).fill_null("none")).collect())
c2 = DataWrangler().run(summary, [
    {"action": "polars_str_split", "columns": ["genotype"], "by": ","},
    {"action": "polars_list_to_struct", "columns": ["genotype"], "upper_bound": width},
    {"action": "polars_unnest", "columns": ["genotype"]},
    {"action": "polars_str_strip_chars", "columns": names},
    {"action": "polars_fill_null", "columns": names, "value": "none"},
]).collect()
equal("step == direct Polars", s2, d2)
equal("step == chain of polars_ steps", s2, c2)
print(s2.head(5))
print("  the 4 samples with no genotype:", s2.filter(pl.col("field_0") == "none").select("sample_id", "field_0", "field_7").to_dicts())

print("\n=== Example 2b: the same without the optional blocks (no strip, no fill)")
spec2b = {k: v for k, v in spec2.items() if k not in ("str_strip_chars", "fill_null")}
s2b = run_step("ex2b", summary, spec2b)
c2b = DataWrangler().run(summary, [
    {"action": "polars_str_split", "columns": ["genotype"], "by": ","},
    {"action": "polars_list_to_struct", "columns": ["genotype"], "upper_bound": width},
    {"action": "polars_unnest", "columns": ["genotype"]},
]).collect()
equal("step without optional blocks == chain without them", s2b, c2b)
print("  leading space kept without strip:", s2b["field_1"].head(3).to_list())

print("\n=== Example 3: the fixed-structure real case, Detailed_summary hsp_lengthtotal_length '123/456'")
spec3 = {"columns": ["hsp_lengthtotal_length"], "str_split": {"by": "/"}, "list_to_struct": {"fields": ["hsp_len", "total_len"]},
         "too_many": "error", "too_few": "error"}
s3 = run_step("ex3", detailed, spec3)
recipe_today = DataWrangler().run(detailed, [
    {"action": "polars_str_splitn", "columns": ["hsp_lengthtotal_length"], "by": "/", "n": 2, "target_column": "_split_parts"},
    {"action": "polars_unnest", "columns": ["_split_parts"]},
    {"action": "polars_rename", "mapping": {"field_0": "hsp_len", "field_1": "total_len"}},
]).collect()
c3 = DataWrangler().run(detailed, [
    {"action": "polars_str_split", "columns": ["hsp_lengthtotal_length"], "by": "/"},
    {"action": "polars_list_to_struct", "columns": ["hsp_lengthtotal_length"], "fields": ["hsp_len", "total_len"]},
    {"action": "polars_unnest", "columns": ["hsp_lengthtotal_length"]},
]).collect()
equal("step == chain of polars_ steps", s3, c3)
equal("step == the recipe's chain today (splitn, unnest, rename; keeps the source, adds at the end)",
      s3, recipe_today.drop("hsp_lengthtotal_length").select(s3.columns))
print("  parts per cell in the real data:", detailed.select(pl.col("hsp_lengthtotal_length").str.split("/").list.len().value_counts()).collect().unnest("hsp_lengthtotal_length").to_dicts())
