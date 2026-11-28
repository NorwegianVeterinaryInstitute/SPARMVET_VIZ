"""Scratch: facts about every data schema and collection of an ST22 recipe, and a content-hash baseline.

Used (1) to write true descriptions (what one row is, how many entities, what was removed) and
(2) as the before/after oracle when the recipe is migrated: the migration must not change any collection
except by an intended, named change.

Run: PYTHONPATH=. ./.venv/bin/python tmpAI/recipe_format/st22_facts.py [recipe_dir] [recipe_id] [out.json]
"""
import contextlib
import hashlib
import io
import json
import sys
import tempfile
from pathlib import Path

import polars as pl

from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from utils.config_loader import ConfigManager

recipe_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "config/data_analysis_recipes/pipelines")
rid = sys.argv[2] if len(sys.argv) > 2 else "1_test_data_ST22_dummy"
out = Path(sys.argv[3] if len(sys.argv) > 3 else "tmpAI/recipe_format/st22_baseline.json")

with contextlib.redirect_stdout(io.StringIO()):
    raw = ConfigManager(str(recipe_dir / f"{rid}.yaml")).raw_config
clear_data_analysis_recipe_cache()
o = DataOrchestrator(recipe_dir, Path("assets/test_data"))
with contextlib.redirect_stdout(io.StringIO()):
    keys = o.compute_data_analysis_recipe_keys(rid)


def digest(df: pl.DataFrame) -> str:
    return hashlib.sha256(df.write_csv().encode()).hexdigest()[:16]


def ent(df, col="sample_id"):
    return int(df[col].n_unique()) if col in df.columns else None


facts = {"schemas": {}, "collections": {}}
schemas = {}
for sec in ("data_schemas", "additional_datasets_schemas"):
    schemas.update(raw.get(sec) or {})
if isinstance(raw.get("metadata_schema"), dict):
    schemas["metadata_schema"] = raw["metadata_schema"]
for sid, spec in schemas.items():
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            df = o.prepare_ingredient(sid, spec).collect()
        facts["schemas"][sid] = {"rows": df.height, "cols": df.width, "samples": ent(df), "columns": df.columns,
                                 "hash": digest(df)}
    except Exception as e:  # noqa: BLE001
        facts["schemas"][sid] = {"error": f"{type(e).__name__}: {str(e)[:100]}"}

targets = list((raw.get("joins") or {}).keys())
for g in (raw.get("analysis_groups") or {}).values():
    for p in (g.get("plots") or {}).values():
        t = (p.get("spec") or {}).get("target_dataset")
        if t and t not in targets:
            targets.append(t)
work = Path(tempfile.mkdtemp())
for t in targets:
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            t1 = o.materialize_tier1(rid, t, work / f"{t}.parquet", keys=keys).collect()
            t2 = o.materialize_tier2(rid, t, work / f"{t}.parquet", keys=keys).collect()
        facts["collections"][t] = {"t1_rows": t1.height, "t1_cols": t1.width, "t1_samples": ent(t1), "t1_hash": digest(t1),
                                   "t2_rows": t2.height, "t2_cols": t2.width, "t2_samples": ent(t2), "t2_hash": digest(t2),
                                   "t2_columns": t2.columns}
    except Exception as e:  # noqa: BLE001
        facts["collections"][t] = {"error": f"{type(e).__name__}: {str(e)[:120]}"}
out.write_text(json.dumps(facts, indent=1))
for k, v in facts["schemas"].items():
    print(f"SCHEMA {k:28s}", {a: b for a, b in v.items() if a not in ("columns",)})
for k, v in facts["collections"].items():
    print(f"COLL   {k:38s}", {a: b for a, b in v.items() if a != "t2_columns"})
