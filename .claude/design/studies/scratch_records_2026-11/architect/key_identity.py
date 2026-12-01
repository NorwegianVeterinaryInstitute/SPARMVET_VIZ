"""Do two different collections share the same Tier 1 key today? (scratch)"""
import contextlib, io, tempfile
from pathlib import Path
import polars as pl, pyarrow.parquet as pq
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator, TIER1_KEY_META
R = Path("config/data_analysis_recipes/pipelines"); RID = "1_test_data_ST22_dummy"
clear_data_analysis_recipe_cache()
with contextlib.redirect_stdout(io.StringIO()):
    o = DataOrchestrator(R, Path("assets/test_data")); k = o.compute_data_analysis_recipe_keys(RID)
w = Path(tempfile.mkdtemp())
print("RESULT keys object has one tier1_key for the whole recipe:", k.tier1_key[:16], "...", "length", len(k.tier1_key))
for c in ["QC_Reads_Anchor", "Quast_with_metadata", "MLST_with_metadata"]:
    f = w / f"{c}.parquet"
    with contextlib.redirect_stdout(io.StringIO()):
        df = o.materialize_tier1(RID, c, f, keys=k).collect()
    meta = pq.read_metadata(str(f)).metadata or {}
    stored = {kk.decode(): vv.decode() for kk, vv in meta.items()}.get(TIER1_KEY_META, "?")
    print(f"RESULT {c}: T1 rows={df.height} cols={df.width} stored key={stored[:16]}")
