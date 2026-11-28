"""DIALOG-PREVIEW-COST-1 measurements on recipe 1 (read-only on the repo). Usage: measure.py SCALE(1|10) OUTJSON"""
import sys, os, io, json, time, copy, tempfile, contextlib, shutil
sys.path.insert(0, "tmpAI/panel/audit_model")
from pathlib import Path
import polars as pl, yaml
from common import *   # noqa
import engine
from engine import fork_with
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.orchestrator import DataOrchestrator
from viz_factory import VizFactory
import matplotlib; matplotlib.use("Agg")

SCALE = int(sys.argv[1]); OUT = sys.argv[2]; REPS = 3
SCR = Path("tmpAI/panel/dialog_preview/x10")
def load():
    return os.getloadavg()[0]

# ---- 10x scratch copy of the data (sample ids suffixed so joins do not explode) ----
def src_paths(fork):
    out = []
    for k in ("data_schemas", "additional_datasets_schemas"):
        for n, s in fork[k].items(): out.append(s["source"])
    out.append(fork["metadata_schema"]["source"])
    return out
def make_scaled(fork, n):
    done = {}
    for s in src_paths(fork):
        p = Path(s["path"]); 
        if "ref_data" in str(p): continue
        if str(p) in done: s["path"] = done[str(p)]; continue
        df = pl.read_csv(p, separator="\t", infer_schema=False, quote_char=None)
        parts = []
        for i in range(n):
            d = df if i == 0 else df.with_columns((pl.col("sample_id") + f"_r{i}").alias("sample_id"))
            parts.append(d)
        big = pl.concat(parts)
        q = SCR / p.name; q.parent.mkdir(parents=True, exist_ok=True)
        big.write_csv(q, separator="\t", quote_style="never")
        done[str(p)] = "./" + str(q); s["path"] = "./" + str(q)
    return fork

BASE_FORK = copy.deepcopy(RAW); BASE_FORK['id'] = 'audit_fork'; BASE_FORK.pop('plots', None)
if SCALE > 1:
    # note: the same file may be named by two schemas (Summary, Summary_quality): the dict `done` handles it
    BASE_FORK = make_scaled(BASE_FORK, SCALE)

def fork_steps(steps_at):
    f = copy.deepcopy(BASE_FORK); f["id"] = "audit_fork"; f.pop("plots", None)
    tmpl = fork_with(steps_at)   # uses RAW; reuse its logic by transplanting wrangling/steps
    for k in ("data_schemas", "additional_datasets_schemas"):
        for n in f[k]: f[k][n]["wrangling"] = tmpl[k][n].get("wrangling", f[k][n].get("wrangling"))
    f["metadata_schema"]["wrangling"] = tmpl["metadata_schema"].get("wrangling", f["metadata_schema"].get("wrangling"))
    f["joins"] = tmpl["joins"]
    return f

class Runner:
    def __init__(self, fork, tables=None):
        self.fork = fork
        self.d = Path(tempfile.mkdtemp()) / "pipelines"; self.d.mkdir()
        (self.d / "audit_fork.yaml").write_text(yaml.safe_dump(fork, sort_keys=False, allow_unicode=True))
        self.w = Path(tempfile.mkdtemp())
        self.tables = tables or (list(fork["joins"]) + list(fork["data_schemas"]) + list(fork["additional_datasets_schemas"]) + ["metadata_schema"])
        clear_data_analysis_recipe_cache()
        with contextlib.redirect_stdout(io.StringIO()):
            self.o = DataOrchestrator(self.d, Path("assets/test_data")); self.k = self.o.compute_data_analysis_recipe_keys("audit_fork")
    def read(self, tables=None, head=None):
        out = {}
        with contextlib.redirect_stdout(io.StringIO()):
            for t in (tables or self.tables):
                p = self.w / f"{t}.parquet"
                l1 = self.o.materialize_tier1("audit_fork", t, p, keys=self.k)
                l2 = self.o.materialize_tier2("audit_fork", t, p, keys=self.k)
                if head: out[("t1", t)] = l1.head(head).collect(); out[("t2", t)] = l2.head(head).collect()
                else: out[("t1", t)] = l1.collect(); out[("t2", t)] = l2.collect()
        return out

def timed(fn):
    t = time.perf_counter(); r = fn(); return time.perf_counter() - t, r

def to_places(out):
    """engine output -> place frames like common.build"""
    res = {}
    for d in DATASETS:
        res[("DS", d, 1)] = out[("t1", d)]; res[("DS", d, 2)] = out[("t2", d)]
    for j in JOINS:
        res[("J", j, 1)] = out[("t1", j)]; res[("J", j, 2)] = out[("t2", j)]
    return res
def plot_frames(res, t3=None):
    t3 = t3 or {}
    for p, t in PLOTS.items():
        base = res[("J", t, 2)] if t in JOINS else res[("DS", t, 2)]
        df = base
        for st in t3.get(p, []):
            spec = {k: v for k, v in st.items() if k != "action"}
            df = ACTIONS[st["action"]](df.lazy(), spec).collect()
        res[("P", p, 3)] = df
    return res

def counts(res):
    return {n: (res[n].height, nsamples(res[n])) for n in res if not isinstance(res[n], str)}

R = {"scale": SCALE, "reps": REPS, "load_start": load(), "cpus": os.cpu_count()}

# ---- baseline stored ----
bt, base_runner = timed(lambda: Runner(BASE_FORK))
R["runner_init_s"] = bt
base_cold = []; base_warm = []
for i in range(REPS):
    rr = Runner(BASE_FORK); L = load()
    tc, out = timed(lambda: rr.read()); tw, out2 = timed(lambda: rr.read())
    base_cold.append(tc); base_warm.append(tw)
    if i == 0: base_runner = rr; base_out = out
R["base_cold_all_tables_s"] = base_cold; R["base_warm_all_tables_s"] = base_warm
base_places = plot_frames(to_places(base_out))
R["rows_total_base"] = sum(v.height for v in base_places.values() if not isinstance(v, str))
R["rows_by_place_max"] = sorted([(name(n), v.height) for n, v in base_places.items()], key=lambda x: -x[1])[:3]
t0 = time.perf_counter(); cb = counts(base_places); R["count_73_base_s"] = time.perf_counter() - t0

# ---- candidates ----
country_places = [n for n in all_nodes() if "country" in (cols(base_places[n]) or [])]
sid_places = [n for n in all_nodes() if "sample_id" in (cols(base_places[n]) or [])]
R["n_country_places"] = len(country_places); R["n_sid_places"] = len(sid_places)
md = base_places[("DS", "metadata_schema", 1)]
nor_ids = country_ids(md)  # at T1 of metadata (28 at scale 1)
R["norway_ids"] = len(nor_ids)
step_prop = f_prop("country", "ne", "Norway"); step_ids = f_ids(nor_ids)

def place(nodes, step):
    return {n: [step] for n in nodes}

def candidate(nodes, step, tables=None):
    """the placements at nodes -> (steps_at for the engine, t3 for plots)"""
    eng, t3 = steps_for(place(nodes, step))
    return fork_steps(eng), t3

def measure_candidate(label, nodes, step, tables=None, only_places=None):
    f, t3 = candidate(nodes, step)
    cold = []; warm = []; cnt = []; places = None
    for i in range(REPS):
        L = load()
        rr = Runner(f, tables)
        tc, out = timed(lambda: rr.read()); tw, _ = timed(lambda: rr.read())
        cold.append(tc); warm.append(tw)
        res = to_places({k: v for k, v in out.items()}) if tables is None else None
        if res is not None:
            res = plot_frames(res, t3)
            t, c = timed(lambda: counts(res)); cnt.append(t); places = res
    r = {"cold_s": cold, "warm_s": warm, "count_s": cnt, "load_at_end": load()}
    if places is not None:
        ch = [n for n in places if not isinstance(places[n], str) and not isinstance(base_places[n], str) and counts({n: places[n]})[n] != counts({n: base_places[n]})[n]]
        r["places_with_other_counts"] = len(ch)
        r["places_total"] = len(places)
    R[label] = r
    return places

# (a1) ONE place: step at metadata T1, counts at MLST_with_metadata@T2 (build only that table + ingredients)
f, t3 = candidate([("DS", "metadata_schema", 1)], step_prop)
cold = []; warm = []
for i in range(REPS):
    rr = Runner(f, ["MLST_with_metadata"]); tc, _ = timed(lambda: rr.read()); tw, _ = timed(lambda: rr.read())
    cold.append(tc); warm.append(tw)
R["a1_one_place_MLST_with_metadata_T2_cold_s"] = cold; R["a1_one_place_warm_s"] = warm
# before at the same place, stored: warm read of that table only
bw = []
for i in range(REPS):
    rr = Runner(BASE_FORK, ["MLST_with_metadata"]); rr.read(); tw, _ = timed(lambda: rr.read()); bw.append(tw)
R["a1_before_one_place_warm_s"] = bw
# (a2) 39 places with country, property step ticked at each
p39 = measure_candidate("a2_country_places_prop_step", country_places, step_prop)
# (a3) 73 places with sample_id, ids step ticked at each
p73 = measure_candidate("a3_all_places_ids_step", sid_places, step_ids)

# (b) first 100 rows before/after at one chosen place: ST22_Anchor T2 (largest join table the plots read)
chosen = "ST22_Anchor"
fa, _ = candidate([("J", chosen, 2)], step_ids)   # candidate step at that place only (plus nothing else)
fb, _ = candidate(sid_places and [n for n in sid_places if n[0] in ("DS", "J")], step_ids)  # step at every table place (what "all tables" writes)
bh_cold = []; bh_warm = []; ah_cold = []; ah_warm = []; ah_all_cold = []
for i in range(REPS):
    rr = Runner(BASE_FORK, [chosen]); tc, _ = timed(lambda: rr.read([chosen], head=100)); tw, _ = timed(lambda: rr.read([chosen], head=100))
    bh_cold.append(tc); bh_warm.append(tw)
    rr = Runner(fa, [chosen]); tc, _ = timed(lambda: rr.read([chosen], head=100)); tw, _ = timed(lambda: rr.read([chosen], head=100))
    ah_cold.append(tc); ah_warm.append(tw)
    rr = Runner(fb, [chosen]); tc, _ = timed(lambda: rr.read([chosen], head=100)); ah_all_cold.append(tc)
R["b_head100_before_cold_s"] = bh_cold; R["b_head100_before_warm_s"] = bh_warm
R["b_head100_after_cold_s_candidate_at_the_place_only"] = ah_cold; R["b_head100_after_warm_s"] = ah_warm
R["b_head100_after_cold_s_step_at_all_tables"] = ah_all_cold
R["b_chosen_rows_before"] = base_places[("J", chosen, 2)].height
R["b_chosen_rows_after_ids_at_place"] = None

# (c) plots: render to PNG as HOME does
vf = VizFactory()
def render_png(df, pid):
    spec = None
    for g in RAW["analysis_groups"].values():
        if pid in g["plots"]: spec = g["plots"][pid]["spec"]
    rec = {"plots": {pid: spec}, "plot_defaults": RAW.get("plot_defaults", {}), **({"plot_engine": RAW["plot_engine"]} if "plot_engine" in RAW else {})}
    t0 = time.perf_counter(); fig = vf.render(df.lazy(), rec, pid); t1 = time.perf_counter()
    d = fig.draw() if hasattr(fig, "draw") else fig
    buf = io.BytesIO(); d.savefig(buf, format="png", dpi=100)
    t2 = time.perf_counter()
    import matplotlib.pyplot as plt; plt.close(d)
    return t1 - t0, t2 - t1, len(buf.getvalue())
plot_ids = list(PLOTS)
rows = {p: base_places[("P", p, 3)].height for p in plot_ids}
small = min(rows, key=rows.get); large = max(rows, key=rows.get)
R["c_plot_rows_before"] = rows; R["c_small"] = small; R["c_large"] = large
def plot_times(frames):
    out = {}
    for p in plot_ids:
        ts = []
        for i in range(REPS):
            try: a, b, sz = render_png(frames[("P", p, 3)], p); ts.append(a + b)
            except Exception as e: ts.append(repr(e)[:120]); break
        out[p] = ts
    return out
PT_before = plot_times(base_places); PT_after = plot_times(p73)
R["c_plot_before_s"] = PT_before; R["c_plot_after_ids_all_places_s"] = PT_after
def tot(d): return [sum(v[i] for v in d.values() if all(isinstance(x, float) for x in v)) for i in range(REPS)]
R["c_all17_before_total_s"] = tot(PT_before); R["c_all17_after_total_s"] = tot(PT_after)
R["c_plot_rows_after"] = {p: p73[("P", p, 3)].height for p in plot_ids}
R["load_end"] = load()
json.dump(R, open(OUT, "w"), indent=1, default=str)
print("done", OUT)
