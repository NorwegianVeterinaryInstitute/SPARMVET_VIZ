"""Remove the 28 Norway samples 'everywhere' by inserting one not_in step at the end of tier1 of every plotted table (scratch).

Tables that are joins get it in joins.<t>.steps.tier1; a bare data schema (no join) gets it in its own wrangling tier1.
The forked recipe is a plain recipe run by the unmodified engine. Lines start with RESULT.
"""
import contextlib, copy, io, tempfile
from pathlib import Path
import polars as pl, yaml
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from utils.config_loader import ConfigManager

R = Path("config/data_analysis_recipes/pipelines"); RID = "1_test_data_ST22_dummy"
raw = ConfigManager(str(R / f"{RID}.yaml")).raw_config
meta = pl.read_csv(next(Path("assets/test_data/1_test_data_ST22_dummy").glob("test_metadata_*.tsv")), separator="\t")
norway = [str(x) for x in meta.filter(pl.col("Country") == "Norway")["sample_id"].to_list()]
targets = []
for g, grp in raw["analysis_groups"].items():
    if str(g).startswith("QA"): continue
    for pid, e in (grp.get("plots") or {}).items():
        t = (e.get("spec") or {}).get("target_dataset")
        if t and t not in targets: targets.append(t)
step = {"action": "not_in", "column": "sample_id", "values": norway}
fork = copy.deepcopy(raw); fork.pop("plots", None); fork["id"] = "audit_everywhere"
where = {}
for t in targets:
    j = fork.get("joins", {}).get(t)
    if j is not None:
        steps = j.setdefault("steps", {})
        steps["tier1"] = list(steps.get("tier1") or []) + [step]; where[t] = "joins.%s.steps.tier1" % t
    else:
        sc = fork["data_schemas"].get(t) or fork["additional_datasets_schemas"][t]
        w = sc.setdefault("wrangling", {}); w["tier1"] = list(w.get("tier1") or []) + [step]; where[t] = "data schema %s wrangling.tier1 (also feeds other tables)" % t
d = Path(tempfile.mkdtemp()) / "pipelines"; d.mkdir()
(d / "audit_everywhere.yaml").write_text(yaml.safe_dump(fork, sort_keys=False, allow_unicode=True))
clear_data_analysis_recipe_cache()
with contextlib.redirect_stdout(io.StringIO()):
    o = DataOrchestrator(d, Path("assets/test_data")); k = o.compute_data_analysis_recipe_keys("audit_everywhere")
w = Path(tempfile.mkdtemp())
for t in targets:
    with contextlib.redirect_stdout(io.StringIO()):
        t1 = o.materialize_tier1("audit_everywhere", t, w / f"{t}.parquet", keys=k).collect()
        t2 = o.materialize_tier2("audit_everywhere", t, w / f"{t}.parquet", keys=k).collect()
    left = len(set(t2["sample_id"].cast(pl.String).to_list()) & set(norway))
    nor_rows = int((t2["country"].cast(pl.String) == "Norway").sum()) if "country" in t2.columns else "no country column"
    print(f"RESULT {t}: T2 samples={t2['sample_id'].n_unique()} Norway-IDs left={left} rows with country Norway={nor_rows} | step at {where[t]}")
# NA behaviour of the existing ne filter
df = pl.DataFrame({"a": ["x", None, "y"]})
print("RESULT filter a != 'x' keeps:", df.filter(pl.col("a") != "x")["a"].to_list(), "(the null row is dropped silently)")
