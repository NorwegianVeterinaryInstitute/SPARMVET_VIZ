"""Cost of 'audit state = forked recipe + second DataOrchestrator' against the original build (scratch, not committed).

For each recipe: take the first plot, build its target collection T2 from the original recipe (cold, warm), fork the
recipe with one plot-level filter (build_mode2_recipe), write the fork to a folder, build it with a second
orchestrator (cold, warm) and report time, rows, files and bytes. Output lines start with RESULT.
"""
import argparse
import contextlib
import io
import shutil
import tempfile
import time
from pathlib import Path

import polars as pl
import yaml

from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from blueprint_arch.t3_translator import build_mode2_recipe
from utils.config_loader import ConfigManager

ROOT = Path(".").resolve()
RECIPES = ROOT / "config/data_analysis_recipes/pipelines"
DATA = ROOT / "assets/test_data"


def quiet():
    return contextlib.redirect_stdout(io.StringIO())


def du(path: Path) -> tuple[int, int]:
    files = [p for p in path.rglob("*") if p.is_file()]
    return len(files), sum(p.stat().st_size for p in files)


def first_plot(raw):
    for group in (raw.get("analysis_groups") or {}).values():
        for plot_id, entry in (group.get("plots") or {}).items():
            spec = entry.get("spec") or {}
            if spec.get("target_dataset"):
                return plot_id, spec["target_dataset"]
    raise SystemExit("no plot")


def timed(fn):
    t = time.perf_counter()
    out = fn()
    return out, time.perf_counter() - t


def main(recipe_id: str):
    raw = ConfigManager(str(RECIPES / f"{recipe_id}.yaml")).raw_config
    plot_id, target = first_plot(raw)
    work = Path(tempfile.mkdtemp(prefix="engine_cost_"))
    clear_data_analysis_recipe_cache()
    with quiet():
        orig = DataOrchestrator(RECIPES, DATA)
        okeys = orig.compute_data_analysis_recipe_keys(recipe_id)
    o_dir = work / "orig"
    o_dir.mkdir()
    with quiet():
        t2, t_cold = timed(lambda: orig.materialize_tier2(recipe_id, target, o_dir / "a.parquet", keys=okeys).collect())
        _, t_warm = timed(lambda: orig.materialize_tier2(recipe_id, target, o_dir / "a.parquet", keys=okeys).collect())
    # a categorical column with at least two values for the filter
    col = next(c for c in t2.columns if t2[c].dtype in (pl.String, pl.Categorical) and 2 <= t2[c].n_unique() <= 50)
    value = str(t2[col].drop_nulls().unique().sort()[0])
    node = {"node_type": "filter_row", "id": "n1", "reason": "cost test",
            "params": {"column": col, "op": "ne", "value": value, "dtype": "categorical"}}
    forked, skipped = build_mode2_recipe(raw, {plot_id: [node]})
    forked["id"] = "audit_cost"
    a_recipes = work / "audit" / "pipelines"
    a_recipes.mkdir(parents=True)
    (a_recipes / "audit_cost.yaml").write_text(yaml.safe_dump(forked, sort_keys=False, allow_unicode=True))
    fork_target = next(j for j in forked["joins"] if "__t3_" in j)
    with quiet():
        aud = DataOrchestrator(a_recipes, DATA)
        akeys = aud.compute_data_analysis_recipe_keys("audit_cost")
    a_dir = work / "audit_anchors"
    a_dir.mkdir()
    with quiet():
        a2, a_cold = timed(lambda: aud.materialize_tier2("audit_cost", fork_target, a_dir / "a.parquet", keys=akeys).collect())
        _, a_warm = timed(lambda: aud.materialize_tier2("audit_cost", fork_target, a_dir / "a.parquet", keys=akeys).collect())
    n_o, b_o = du(o_dir)
    n_a, b_a = du(a_dir)
    orig_yaml = (RECIPES / f"{recipe_id}.yaml").stat().st_size
    fork_yaml = (a_recipes / "audit_cost.yaml").stat().st_size
    expected = t2.filter(pl.col(col).cast(pl.String) != value)
    print(f"RESULT {recipe_id}: plot {plot_id} target {target}; filter {col} != {value!r}; skipped {skipped}")
    print(f"RESULT   rows original T2 {t2.height}, audit T2 {a2.height}, direct filter {expected.height}, equal {a2.equals(expected)}")
    print(f"RESULT   original: cold {t_cold:.2f}s warm {t_warm:.2f}s, {n_o} files {b_o/1e6:.2f} MB")
    print(f"RESULT   fork:     cold {a_cold:.2f}s warm {a_warm:.2f}s, {n_a} files {b_a/1e6:.2f} MB")
    print(f"RESULT   tier1_key differs: {okeys.tier1_key != akeys.tier1_key}; recipe file original (entry only) {orig_yaml} B, fork (one resolved file) {fork_yaml} B")
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("recipes", nargs="+")
    for r in ap.parse_args().recipes:
        main(r)
