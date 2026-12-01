"""Facts for the forensics of the audit design (scratch, agent-internal): keys declared, plots without a key column, build times."""
import io, contextlib, tempfile, time
from pathlib import Path
import polars as pl
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from utils.config_loader import ConfigManager
ROOT = Path(".").resolve(); D = ROOT/"config/data_analysis_recipes/pipelines"
for y in sorted(D.glob("*.yaml")):
    rid = y.stem
    raw = ConfigManager(str(y)).raw_config
    schemas = {}
    for sec in ("data_schemas", "additional_datasets_schemas"):
        schemas.update(raw.get(sec) or {})
    if isinstance(raw.get("metadata_schema"), dict): schemas["metadata_schema"] = raw["metadata_schema"]
    def declared(s):
        f = s.get("input_fields") or {}
        return [k for k, v in f.items() if isinstance(v, dict) and v.get("is_primary_key")]
    with_key = {k: declared(s) for k, s in schemas.items() if declared(s)}
    print(f"RESULT {rid}: {len(schemas)} schemas, {len(with_key)} with is_primary_key: {sorted(set(sum(with_key.values(), [])))}")
    clear_data_analysis_recipe_cache()
    orch = DataOrchestrator(D, ROOT/"assets/test_data")
    with contextlib.redirect_stdout(io.StringIO()):
        keys = orch.compute_data_analysis_recipe_keys(rid)
    tmp = Path(tempfile.mkdtemp())
    seen = {}
    for g in (raw.get("analysis_groups") or {}).values():
        for pid, e in (g.get("plots") or {}).items():
            t = (e.get("spec") or {}).get("target_dataset")
            if t in seen: 
                seen[t][1].append(pid); continue
            t0 = time.time()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    orch.materialize_tier2(rid, t, tmp/f"{t}.parquet", keys=keys).collect()
                    df = orch.materialize_tier2(rid, t, tmp/f"{t}.parquet", keys=keys).collect()
                seen[t] = [(time.time()-t0, df.shape, "sample_id" in df.columns, [c for c in df.columns if c.lower().endswith("id")]), [pid]]
            except Exception as ex:
                seen[t] = [(0, None, None, [str(ex)[:60]]), [pid]]
    nokey = [(t, v[1]) for t, v in seen.items() if v[0][2] is False]
    slow = sorted(((round(v[0][0], 2), t, v[0][1]) for t, v in seen.items()), reverse=True)[:2]
    print(f"RESULT   plot targets: {len(seen)}; targets whose T2 has NO sample_id column: {nokey}; slowest builds (s, collection, shape): {slow}")
