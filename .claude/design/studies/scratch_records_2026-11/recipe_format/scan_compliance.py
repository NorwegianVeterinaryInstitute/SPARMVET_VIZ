"""Scratch: measure every shipped recipe against the format decided on 2026-11-12 (home_audit_steps.md 5a).

Read-only. Prints one row per recipe and totals. Not committed (tmpAI is agent scratch).
Run: PYTHONPATH=. ./.venv/bin/python tmpAI/recipe_format/scan_compliance.py [--json out.json]
"""
import argparse
import contextlib
import io
import json
from collections import Counter
from pathlib import Path

import yaml

from utils.config_loader import ConfigManager

ROOT = Path(".")
SCHEMA_SECTIONS = ("data_schemas", "additional_datasets_schemas")
# keys the engine reads at the top level today (rules_data_analysis_recipe_structure.md, config_loader.py, orchestrator)
KNOWN_TOP = {"id", "info", "data_schemas", "additional_datasets_schemas", "metadata_schema", "joins",
             "analysis_groups", "plot_defaults", "plots", "final_contract"}
NEW_TOP = {"data_engine", "plot_engine", "entity"}


def load(path):
    err = io.StringIO()
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            return ConfigManager(str(path)).raw_config, None
    except (Exception, SystemExit) as exc:  # noqa: BLE001
        line = next((ln for ln in err.getvalue().splitlines() if ln.startswith("[FATAL]")), str(exc))
        return None, line[:140]


def dict_steps(block):
    """Return (tier1, tier2) lists of a wrangling block whatever its shape."""
    if isinstance(block, dict):
        return block.get("tier1") or [], block.get("tier2") or []
    return (block or []), []


def scan_pipeline(path):
    raw, err = load(path)
    row = {"file": str(path), "load_error": err}
    if raw is None:
        return row
    top = set(raw)
    row["top_unknown"] = sorted(top - KNOWN_TOP - NEW_TOP)
    row["has_data_engine"] = "data_engine" in raw
    row["has_plot_engine"] = "plot_engine" in raw
    row["has_entity"] = "entity" in raw
    schemas = {}
    for sec in SCHEMA_SECTIONS:
        schemas.update(raw.get(sec) or {})
    if isinstance(raw.get("metadata_schema"), dict):
        schemas["metadata_schema"] = raw["metadata_schema"]
    joins = raw.get("joins") or {}
    row["n_schemas"], row["n_joins"] = len(schemas), len(joins)
    # which schemas are ingredients of a join, which are plotted directly
    ingredients = set()
    for spec in joins.values():
        steps = (spec or {}).get("steps") or {}
        t1, t2 = dict_steps(steps) if isinstance(steps, dict) else (steps, [])
        for st in list(t1) + list(t2):
            if isinstance(st, dict) and st.get("right_ingredient"):
                ingredients.add(st["right_ingredient"])
        for ing in (spec or {}).get("ingredients") or []:
            ingredients.add(ing if isinstance(ing, str) else (ing or {}).get("dataset_id"))
        base = (spec or {}).get("base_ingredient") or (spec or {}).get("base") or (spec or {}).get("left")
        if base:
            ingredients.add(base)
    targets = Counter()
    n_plots = 0
    plot_no_label = plot_no_desc = plot_info = group_no_label = group_no_desc = 0
    for gid, g in (raw.get("analysis_groups") or {}).items():
        if not g.get("label"):
            group_no_label += 1
        if not g.get("description"):
            group_no_desc += 1
        for pid, p in (g.get("plots") or {}).items():
            n_plots += 1
            if not p.get("label"):
                plot_no_label += 1
            if not (p.get("description") or (p.get("spec") or {}).get("description")):
                plot_no_desc += 1
            if "info" in p or "info" in (p.get("spec") or {}):
                plot_info += 1
            targets[(p.get("spec") or {}).get("target_dataset")] += 1
            if "tier3" in p or "steps" in p:
                row.setdefault("plot_t3_container", 0)
                row["plot_t3_container"] += 1
    row.update(n_plots=n_plots, plot_no_label=plot_no_label, plot_no_desc=plot_no_desc, plot_info_old_name=plot_info,
               group_no_label=group_no_label, group_no_desc=group_no_desc)
    plotted_schemas = {t for t in targets if t in schemas}
    row["plotted_directly"] = sorted(plotted_schemas)
    tier2_on_schema = {}
    pk_decl, pk_missing = [], []
    ds_no_label = ds_no_desc = ds_info_old = 0
    for sid, spec in schemas.items():
        if not isinstance(spec, dict):
            continue
        if not spec.get("label"):
            ds_no_label += 1
        if not spec.get("description"):
            ds_no_desc += 1
        if "info" in spec:
            ds_info_old += 1
        _, t2 = dict_steps(spec.get("wrangling"))
        if t2:
            tier2_on_schema[sid] = {"steps": len(t2), "plotted_directly": sid in plotted_schemas,
                                    "ingredient": sid in ingredients}
        flds = spec.get("input_fields") or {}
        keys = [f for f, v in flds.items() if isinstance(v, dict) and v.get("is_primary_key")]
        (pk_decl if keys else pk_missing).append(sid)
    row.update(ds_no_label=ds_no_label, ds_no_desc=ds_no_desc, ds_info_old_name=ds_info_old,
               tier2_on_schema=tier2_on_schema, schemas_with_key=len(pk_decl), schemas_without_key=len(pk_missing))
    j_no_label = j_no_desc = 0
    for jid, spec in joins.items():
        if not (spec or {}).get("label"):
            j_no_label += 1
        if not (spec or {}).get("description"):
            j_no_desc += 1
    row.update(join_no_label=j_no_label, join_no_desc=j_no_desc)
    info = raw.get("info") if isinstance(raw.get("info"), dict) else {}
    row["info_display_name"] = "display_name" in info
    row["info_keys"] = sorted(info)
    return row


def scan_gallery(path):
    try:
        raw = yaml.safe_load(path.read_text())
    except Exception as exc:  # noqa: BLE001
        return {"file": str(path), "load_error": str(exc)[:100]}
    info = raw.get("info") or {}
    return {"file": str(path), "top": sorted(raw), "info_keys": sorted(info),
            "has_data_engine": "data_engine" in raw, "has_plot_engine": "plot_engine" in raw,
            "has_label": "label" in info, "has_description": "description" in info,
            "root_plots": "plots" in raw}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", help="write full results here")
    args = ap.parse_args()
    cfg = ROOT / "config" / "data_analysis_recipes"
    groups = {
        "pipelines": sorted((cfg / "pipelines").glob("*.yaml")),
        "retest": sorted((cfg / "retest").glob("*.yaml")),
        "templates": sorted((cfg / "templates").glob("*.yaml")),
        "VIGAS-P": sorted((cfg / "VIGAS-P").glob("*.yaml")),
        "ref_data": sorted((ROOT / "assets" / "ref_data").rglob("*recipe*.yaml")),
        "transformer_test_data": sorted((ROOT / "libs" / "transformer" / "tests" / "data").glob("*.yaml")),
    }
    out = {}
    for name, files in groups.items():
        print(f"\n=== {name}: {len(files)} files")
        out[name] = [scan_pipeline(f) for f in files]
        for r in out[name]:
            if r.get("load_error"):
                print(f"  {Path(r['file']).name:55s} LOAD ERROR: {r['load_error']}")
                continue
            print(f"  {Path(r['file']).name:55s} schemas={r['n_schemas']:2d} joins={r['n_joins']:2d} plots={r['n_plots']:2d} "
                  f"engines={'Y' if r['has_data_engine'] and r['has_plot_engine'] else 'n'} entity={'Y' if r['has_entity'] else 'n'} "
                  f"keys={r['schemas_with_key']}/{r['n_schemas']} noDesc(ds/join/plot)={r['ds_no_desc']}/{r['join_no_desc']}/{r['plot_no_desc']} "
                  f"tier2-on-schema={list(r['tier2_on_schema'])} topUnknown={r['top_unknown']}")
    gal = sorted((ROOT / "assets" / "gallery_data").glob("*/data_analysis_recipe.yaml"))
    print(f"\n=== gallery: {len(gal)} bundles")
    out["gallery"] = [scan_gallery(f) for f in gal]
    tops = Counter(tuple(r.get("top", [])) for r in out["gallery"])
    for t, n in tops.most_common():
        print(f"  {n:3d} x top-level keys {list(t)}")
    print("  with data_engine/plot_engine:", sum(1 for r in out["gallery"] if r.get("has_data_engine") or r.get("has_plot_engine")))
    print("  info keys:", Counter(k for r in out["gallery"] for k in r.get("info_keys", [])).most_common())
    if args.json:
        Path(args.json).write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
