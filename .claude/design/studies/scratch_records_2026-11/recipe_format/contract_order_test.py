"""Scratch: if the key order of final_contract changes, do the stored T1 and T2 follow? (same cache folder, two runs)"""
import contextlib, io, shutil, tempfile
from pathlib import Path
import yaml
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator

src = Path("config/data_analysis_recipes/pipelines")
tmp = Path(tempfile.mkdtemp()); rec = tmp / "pipelines"; rec.mkdir()
shutil.copy(src / "1_test_data_ST22_dummy.yaml", rec / "1_test_data_ST22_dummy.yaml")
shutil.copytree(src / "1_test_data_ST22_dummy", rec / "1_test_data_ST22_dummy")
frag = rec / "1_test_data_ST22_dummy/output_fields/ST22_Anchor_final_output_fields.yaml"
work = tmp / "work"; work.mkdir()
RID, CID = "1_test_data_ST22_dummy", "ST22_Anchor"

def run(label):
    clear_data_analysis_recipe_cache()
    with contextlib.redirect_stdout(io.StringIO()):
        o = DataOrchestrator(rec, Path("assets/test_data")); k = o.compute_data_analysis_recipe_keys(RID)
        t1 = o.materialize_tier1(RID, CID, work / f"{CID}.parquet", keys=k).collect()
        t2 = o.materialize_tier2(RID, CID, work / f"{CID}.parquet", keys=k).collect()
    print(f"{label:34s} T1 first columns: {t1.columns[:4]}   T2 first columns: {t2.columns[:4]}")
    return t1.columns, t2.columns

a1, a2 = run("run 1: original contract order")
d = yaml.safe_load(frag.read_text())
body = d["output_fields"] if "output_fields" in d else d
rev = dict(reversed(list(body.items())))
frag.write_text(yaml.safe_dump({"output_fields": rev} if "output_fields" in d else rev, sort_keys=False))
b1, b2 = run("run 2: contract keys REVERSED")
print("\nT1 follows the new order:", b1 != a1 and b1[:2] == list(rev)[:2] or b1 == [c for c in rev if c in b1])
print("T2 follows the new order:", b2[:2] == b1[:2], "(False = the stored T2 kept the old column order)")
print("same set of columns in both runs:", sorted(a1) == sorted(b1))
