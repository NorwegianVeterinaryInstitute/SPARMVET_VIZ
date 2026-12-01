"""Scratch: the Python type of every container of every recipe, against ADR-041 (keyed = dictionary, ordered = list)."""
import io, sys, contextlib
from collections import Counter, defaultdict
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
    sys.path.insert(0, "tmpAI/recipe_format")
    from key_inventory import KINDS, load

WRAP = {"input_fields", "output_fields", "wrangling", "source", "steps", "spec", "final_contract"}
def unwrap(x, key):
    # ConfigManager removes ONE wrapper key from an included fragment; mirror it
    if isinstance(x, dict) and len(x) == 1 and next(iter(x)) in WRAP and key in WRAP:
        return x[next(iter(x))], True
    return x, False

forms = defaultdict(Counter); where = defaultdict(list); wrapped = Counter()
def note(path, x, f, key=None):
    x2, w = unwrap(x, key or path.split(".")[-1])
    if w: wrapped[path] += 1
    t = type(x2).__name__
    forms[path][t] += 1
    if t not in ("dict",): where[(path, t)].append(f.name)
    return x2

for kind, files in KINDS.items():
    for f in files:
        try: raw = load(f)
        except Exception: continue
        if not isinstance(raw, dict): continue
        for k in ("data_schemas", "additional_datasets_schemas", "joins", "analysis_groups", "plot_defaults", "info", "entity"):
            if k in raw: note(k, raw[k], f, k)
        schemas = {}
        for sec in ("data_schemas", "additional_datasets_schemas"):
            if isinstance(raw.get(sec), dict): schemas.update(raw[sec])
        if isinstance(raw.get("metadata_schema"), dict): schemas["metadata_schema"] = raw["metadata_schema"]
        for sid, s in schemas.items():
            if not isinstance(s, dict): continue
            for k in ("input_fields", "output_fields"):
                if k in s:
                    fx = note(f"schema.{k}", s[k], f, k)
                    if isinstance(fx, dict):
                        for slug, props in fx.items():
                            if not isinstance(props, dict): forms[f"schema.{k}.<field>"][type(props).__name__] += 1; where[(f"schema.{k}.<field>", type(props).__name__)].append(f.name)
                            else: forms[f"schema.{k}.<field>"]["dict"] += 1
            if "source" in s: note("schema.source", s["source"], f, "source")
            if "wrangling" in s:
                w = note("schema.wrangling", s["wrangling"], f, "wrangling")
                if isinstance(w, dict):
                    for t in ("tier1", "tier2"):
                        if t in w: note(f"schema.wrangling.{t}", w[t], f, t)
        for jid, j in (raw.get("joins") or {}).items():
            if not isinstance(j, dict): continue
            if "ingredients" in j: note("join.ingredients", j["ingredients"], f, "ingredients")
            if "steps" in j:
                st = note("join.steps", j["steps"], f, "steps")
                if isinstance(st, dict):
                    for t in ("tier1", "tier2"):
                        if t in st: note(f"join.steps.{t}", st[t], f, t)
            for k in ("final_contract", "output_fields"):
                if k in j:
                    fx = note(f"join.{k}", j[k], f, k)
        for gid, g in (raw.get("analysis_groups") or {}).items():
            if isinstance(g, dict) and "plots" in g: note("group.plots", g["plots"], f, "plots")
            for pid, p in ((g or {}).get("plots") or {}).items():
                if isinstance(p, dict) and "spec" in p:
                    sp = note("plot.spec", p["spec"], f, "spec")
                    if isinstance(sp, dict):
                        for k in ("layers", "mapping"):
                            if k in sp: note(f"spec.{k}", sp[k], f, k)

print("EXPECTED  dict: data_schemas, joins, analysis_groups, plots, input/output_fields, field entries, source, mapping, final_contract")
print("EXPECTED  list: tier1, tier2, ingredients, layers\n")
for path in sorted(forms): print(f"{path:30s} {dict(forms[path])}")
print("\nwrapper key present in the fragment (ConfigManager removes it):", dict(wrapped))
print("\nunexpected forms (container, type) -> files:")
exp_list = {"schema.wrangling.tier1", "schema.wrangling.tier2", "join.steps.tier1", "join.steps.tier2", "join.ingredients", "spec.layers"}
for (path, t), fs in sorted(where.items()):
    if (path in exp_list and t == "list") : continue
    print(f"  {path:28s} {t:8s} {sorted(set(fs))[:6]}")
