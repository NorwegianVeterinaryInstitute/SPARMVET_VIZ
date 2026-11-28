"""Proof of concept: can an audit state be a forked recipe file run by a second DataOrchestrator? (scratch)"""
import io, contextlib, tempfile, copy
from pathlib import Path
import polars as pl, yaml
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from blueprint_arch.t3_translator import build_mode2_recipe
from utils.config_loader import ConfigManager

ROOT = Path(".").resolve(); D = ROOT/"config/data_analysis_recipes/pipelines"
RID = "1_test_data_ST22_dummy"
raw = ConfigManager(str(D/f"{RID}.yaml")).raw_config
node = {"node_type": "filter_row", "id": "n1", "reason": "poc",
        "params": {"column": "source", "op": "ne", "value": "Broiler", "dtype": "categorical"}}
forked, skipped = build_mode2_recipe(raw, {"miaou": [node]})
forked["id"] = "audit_poc"
out_dir = ROOT/"tmpAI/poc_audit/pipelines"
(out_dir/"audit_poc.yaml").write_text(yaml.safe_dump(forked, sort_keys=False, allow_unicode=True))
print("RESULT skipped:", skipped, "| fork joins:", [j for j in forked["joins"] if "__t3_" in j])

clear_data_analysis_recipe_cache()
with contextlib.redirect_stdout(io.StringIO()):
    o_orch = DataOrchestrator(D, ROOT/"assets/test_data")
    o_keys = o_orch.compute_data_analysis_recipe_keys(RID)
    a_orch = DataOrchestrator(out_dir, ROOT/"assets/test_data")
    a_keys = a_orch.compute_data_analysis_recipe_keys("audit_poc")
tmp = Path(tempfile.mkdtemp())
with contextlib.redirect_stdout(io.StringIO()):
    orig = o_orch.materialize_tier2(RID, "Quast_with_metadata", tmp/"o.parquet", keys=o_keys).collect()
    o_orch.materialize_tier2(RID, "Quast_with_metadata", tmp/"o.parquet", keys=o_keys).collect()
    aud = a_orch.materialize_tier2("audit_poc", "Quast_with_metadata__t3_miaou", tmp/"a.parquet", keys=a_keys).collect()
expected = orig.filter(pl.col("source").cast(pl.String) != "Broiler")
print(f"RESULT original T2 {orig.shape}; audit T2 {aud.shape}; direct Polars filter {expected.shape}; equal: {aud.equals(expected)}")
print(f"RESULT keys: tier1 original {o_keys.tier1_key[:10]} vs forked {a_keys.tier1_key[:10]} (differ: {o_keys.tier1_key != a_keys.tier1_key}); fileset hash differ: {o_keys.data_analysis_recipe_sha256[:8] != a_keys.data_analysis_recipe_sha256[:8]}" if hasattr(o_keys, "data_analysis_recipe_sha256") else "RESULT keys fields: " + str([f for f in dir(o_keys) if not f.startswith("_")]))
