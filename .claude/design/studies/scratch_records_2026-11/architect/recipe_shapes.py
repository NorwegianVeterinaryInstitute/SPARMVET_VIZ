"""What shapes do the shipped recipes have? joins, declared keys, plots on bare schemas, tier2 use (scratch)."""
from pathlib import Path
from utils.config_loader import ConfigManager
import contextlib, io
R = Path("config/data_analysis_recipes/pipelines")
for p in sorted(R.glob("*.yaml")):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            raw = ConfigManager(str(p)).raw_config
    except SystemExit:
        print(f"RESULT {p.stem}: does not load"); continue
    schemas = {}
    schemas.update(raw.get("data_schemas") or {}); schemas.update(raw.get("additional_datasets_schemas") or {})
    if raw.get("metadata_schema"): schemas["metadata_schema"] = raw["metadata_schema"]
    keys = {}
    for ds, spec in schemas.items():
        f = (spec or {}).get("input_fields") or {}
        ks = [c for c, v in f.items() if isinstance(v, dict) and v.get("is_primary_key")] if isinstance(f, dict) else []
        if ks: keys[ds] = ks
    joins = raw.get("joins") or {}
    targets = []
    for g, grp in (raw.get("analysis_groups") or {}).items():
        if str(g).startswith("QA"): continue
        for pid, e in ((grp or {}).get("plots") or {}).items():
            t = ((e or {}).get("spec") or {}).get("target_dataset")
            targets.append(t)
    bare = sorted({t for t in targets if t and t not in joins})
    none = [t for t in targets if not t]
    tier2 = sum(1 for j in joins.values() if isinstance(j.get("steps"), dict) and j["steps"].get("tier2"))
    print(f"RESULT {p.stem}: datasets={len(schemas)} joins={len(joins)} plots={len(targets)} plots on a bare schema={len([t for t in targets if t in bare])} (no target: {len(none)}) | datasets with a declared key: {len(keys)} of {len(schemas)} {sorted(set(sum(keys.values(), [])))} | joins with tier2: {tier2}")
