"""Scratch proof of concept: can a gallery example be a STANDARD recipe, rendered through the same path as HOME?

For each of the 34 bundles: write a standard recipe (engines, info, one data schema reading example_data.tsv,
one group, one plot), load it with ConfigManager, build the collection with DataOrchestrator, render with
VizFactory exactly as HOME does, and compare the picture with the committed preview_plot.png.

Also reports: taxonomy values outside TAXONOMY_CHEATSHEET.md, tag strip of example_meta.md against info,
geom against the first geom layer. Nothing in assets/ is changed; output goes to tmpAI/recipe_format/gallery_poc/.

Run: PYTHONPATH=. ./.venv/bin/python tmpAI/recipe_format/gallery_poc.py [--only name ...]
"""
import argparse
import contextlib
import io
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np
import polars as pl
import yaml
from PIL import Image

from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from utils.config_loader import ConfigManager
from viz_factory.viz_factory import VizFactory

ROOT = Path(".")
GAL = ROOT / "assets/gallery_data"
OUT = ROOT / "tmpAI/recipe_format/gallery_poc"

ap = argparse.ArgumentParser()
ap.add_argument("--only", nargs="*")
args = ap.parse_args()

# allowed terms from the cheat sheet (parse the markdown tables)
cheat = (GAL / "TAXONOMY_CHEATSHEET.md").read_text()
allowed = {}
sect = None
for line in cheat.splitlines():
    if line.startswith("### "):
        sect = line
    m = re.match(r"\|\s*`([^`]+)`\s*\|", line)
    if m and sect:
        allowed.setdefault(sect, set()).add(m.group(1))
axis_of = {"family": "Family", "pattern": "Data Pattern", "difficulty": "Difficulty", "show": "What it Shows", "sample_size": "Sample Size"}
allowed_by_axis = {k: next((v for s, v in allowed.items() if label in s), set()) for k, label in axis_of.items()}
# geoms are listed in a paragraph, not a table
geoms_allowed = set(re.findall(r"`((?:geom|stat)_[a-z_0-9]+)`", cheat))


def bundle_recipe(d, body):
    info = body["info"]
    pid = next(iter(body["plots"]))
    w = body.get("wrangling") or {}
    return {
        "id": d.name,
        "data_engine": "python-polars",
        "plot_engine": "python-plotnine",
        "info": {"label": info.get("name", d.name), "description": f"Gallery example: {info.get('name', d.name)}"},
        "data_schemas": {"example": {
            "label": "Example data",
            "source": {"type": "local_tsv", "path": f"./assets/gallery_data/{d.name}/example_data.tsv"},
            "input_fields": {},
            "wrangling": {"tier1": w.get("tier1") or [], "tier2": w.get("tier2") or []},
        }},
        "analysis_groups": {"example": {"label": "Example", "plots": {pid: {
            "label": info.get("name", d.name),
            "spec": {"target_dataset": "example", **body["plots"][pid]},
        }}}},
    }, pid


def tag_strip(md):
    for line in md.splitlines():
        if line.startswith(">"):
            return line
    return None


rows = []
tmp = OUT / "recipes"
tmp.mkdir(parents=True, exist_ok=True)
(OUT / "png").mkdir(exist_ok=True)
for d in sorted(p for p in GAL.iterdir() if p.is_dir()):
    if args.only and d.name not in args.only:
        continue
    r = {"id": d.name}
    body = yaml.safe_load((d / "data_analysis_recipe.yaml").read_text())
    info = body["info"]
    # --- data quality of the taxonomy
    bad = {ax: info.get(ax) for ax in axis_of if info.get(ax) not in allowed_by_axis[ax]}
    r["taxonomy_outside_cheatsheet"] = bad
    pid = next(iter(body["plots"]))
    layers = body["plots"][pid].get("layers") or []
    first_geom = next((l["name"] for l in layers if l["name"].startswith(("geom_", "stat_"))), None)
    r["geom_matches_first_layer"] = (info.get("geom") == first_geom)
    r["geom_in_cheatsheet"] = info.get("geom") in geoms_allowed
    strip = tag_strip((d / "example_meta.md").read_text())
    exp = [info.get(k) for k in ("family", "pattern", "difficulty", "geom", "show", "sample_size")]
    r["strip_matches_info"] = bool(strip) and all(str(v) in strip for v in exp)
    # --- standard recipe through the real path
    recipe, plot_id = bundle_recipe(d, body)
    rpath = tmp / f"{d.name}.yaml"
    rpath.write_text(yaml.safe_dump(recipe, sort_keys=False, allow_unicode=True))
    try:
        clear_data_analysis_recipe_cache()
        with contextlib.redirect_stdout(io.StringIO()):
            raw = ConfigManager(str(rpath)).raw_config
            o = DataOrchestrator(tmp, ROOT)
            keys = o.compute_data_analysis_recipe_keys(d.name)
            work = OUT / "work"; work.mkdir(exist_ok=True)
            o.materialize_tier1(d.name, "example", work / f"{d.name}.parquet", keys=keys)
            lf = o.materialize_tier2(d.name, "example", work / f"{d.name}.parquet", keys=keys)
            p = VizFactory().render(lf, raw, plot_id)
            png = OUT / "png" / f"{d.name}.png"
            p.save(png, width=8, height=5, dpi=120, verbose=False)
        a = np.asarray(Image.open(png).convert("RGB")).astype(int)
        b = np.asarray(Image.open(d / "preview_plot.png").convert("RGB")).astype(int)
        if a.shape != b.shape:
            r["picture"] = f"size differs {a.shape} vs {b.shape}"
        else:
            diff = np.abs(a - b)
            r["picture"] = "identical" if diff.max() == 0 else f"differs: {100 * (diff.sum(axis=2) > 0).mean():.2f}% of pixels, max {diff.max()}"
    except BaseException as e:  # noqa: BLE001
        r["picture"] = f"ERROR {type(e).__name__}: {str(e)[:110]}"
    rows.append(r)

n = len(rows)
print(f"bundles: {n}")
print("picture identical:", sum(1 for r in rows if r["picture"] == "identical"))
print("picture differs / size differs:", [(r["id"], r["picture"]) for r in rows if r["picture"] != "identical" and not r["picture"].startswith("ERROR")])
print("errors:", [(r["id"], r["picture"]) for r in rows if r["picture"].startswith("ERROR")])
print("taxonomy outside the cheat sheet:", [(r["id"], r["taxonomy_outside_cheatsheet"]) for r in rows if r["taxonomy_outside_cheatsheet"]])
print("geom != first geom layer:", [r["id"] for r in rows if not r["geom_matches_first_layer"]])
print("geom not in cheat sheet:", [r["id"] for r in rows if not r["geom_in_cheatsheet"]])
print("example_meta tag strip != info:", [r["id"] for r in rows if not r["strip_matches_info"]])
