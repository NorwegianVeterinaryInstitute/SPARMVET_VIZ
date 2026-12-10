"""Step-by-step trace of every table of recipe 1 with the real engine (read-only). For each place after each step:
column names and types (collect_schema, no data computed), and for chosen columns the distinct values."""
import sys, io, contextlib, copy; sys.path.insert(0, "tmpAI/panel/audit_model")
from common import *
from transformer.data_wrangler import DataWrangler
from transformer.data_assembler import DataAssembler
from utils.recipe_tiers import tier2_steps
R = Path("config/data_analysis_recipes/pipelines")
orch = DataOrchestrator(R, Path("assets/test_data"))
SCH = {d: (RAW["metadata_schema"] if d == "metadata_schema" else (RAW["data_schemas"].get(d) or RAW["additional_datasets_schemas"][d])) for d in DATASETS}

def sch(lf):
    s = lf.collect_schema(); return {n: str(s[n]) for n in s.names()}

def trace_dataset(d):
    """[(label, action, args, schema, lf)] raw ingest then after each tier1 step; then tier2 steps."""
    with contextlib.redirect_stdout(io.StringIO()):
        lf, _ = orch.ingestor.ingest(d, SCH[d])
    rules = DataWrangler._resolve_tier(SCH[d].get("wrangling", []), "tier1") or []
    out = [("T1:0 ingest", "(read the file with the declared types)", {}, sch(lf), lf)]
    for k, r in enumerate(rules, 1):
        with contextlib.redirect_stdout(io.StringIO()):
            lf2 = DataWrangler().run(lf, rules[:k])
        out.append((f"T1:{k}", r.get("action"), {a: b for a, b in r.items() if a != "action"}, sch(lf2), lf2))
    lf1 = out[-1][4]
    t2 = tier2_steps(RAW, d)
    for k, r in enumerate(t2, 1):
        with contextlib.redirect_stdout(io.StringIO()):
            lf2 = DataWrangler().run(lf1, t2[:k])
        out.append((f"T2:{k}", r.get("action"), {a: b for a, b in r.items() if a != "action"}, sch(lf2), lf2))
    return out

def trace_join(j):
    ings = JOINS[j]
    with contextlib.redirect_stdout(io.StringIO()):
        ingr = {i: orch.prepare_ingredient(i, SCH[i], recipe_id=RID) for i in ings}
    steps = DataWrangler._resolve_tier(RAW["joins"][j].get("steps", []), "tier1") or []
    out = [("T1:0 base " + ings[0], "(first ingredient, its T1)", {}, sch(ingr[ings[0]]), ingr[ings[0]])]
    for k, r in enumerate(steps, 1):
        with contextlib.redirect_stdout(io.StringIO()):
            lf2 = DataAssembler(dict(ingr), recipe_id=RID, join_id=j).assemble(steps[:k])
        out.append((f"T1:{k}", r.get("action"), {a: b for a, b in r.items() if a != "action"}, sch(lf2), lf2))
    lf1 = out[-1][4]
    t2 = tier2_steps(RAW, j)
    for k, r in enumerate(t2, 1):
        with contextlib.redirect_stdout(io.StringIO()):
            lf2 = DataWrangler().run(lf1, t2[:k])
        out.append((f"T2:{k}", r.get("action"), {a: b for a, b in r.items() if a != "action"}, sch(lf2), lf2))
    return out

def diff(prev, cur):
    ev = []
    for c in cur:
        if c not in prev: ev.append(f"+{c}:{cur[c]}")
        elif prev[c] != cur[c]: ev.append(f"{c}: {prev[c]} -> {cur[c]}")
    for c in prev:
        if c not in cur: ev.append(f"-{c}")
    return ev
