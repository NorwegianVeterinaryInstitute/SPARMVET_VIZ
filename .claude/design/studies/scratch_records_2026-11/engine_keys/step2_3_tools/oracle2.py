"""Independent check: expected_new(load(old)) == load(new), at data level."""
import copy, os, sys, yaml
from pathlib import Path

def load(path):
    path = Path(os.path.realpath(path))
    class L(yaml.SafeLoader): pass
    def inc(loader, node):
        return load(path.parent / loader.construct_scalar(node))
    L.add_constructor("!include", inc)
    return yaml.load(path.read_text(), Loader=L)

DEAD = ["default_font_family", "facet_panel_spacing", "legend_position", "optimisation"]

def partial(name):
    from viz_factory.plot_config_resolver import is_partial_theme
    return is_partial_theme(name)

def complete(name):
    return isinstance(name, str) and name.startswith("theme_") and not partial(name)

def has_complete(c):
    if not isinstance(c, dict): return False
    return complete(c.get("theme")) or any(isinstance(l, dict) and complete(l.get("name")) for l in c.get("layers") or [])

def tiers(container, names):
    out = {}
    for k in names:
        if k in container:
            v = container[k]
            out[k] = {"steps": v if v is not None else []}
    return out

def expected(old):
    new = copy.deepcopy(old)
    def table(t):
        w = t.pop("wrangling", None) or {}
        t.update(tiers(w, ("tier1", "tier2")))
        t.setdefault("tier1", {"steps": []})
    for sec in ("data_schemas", "additional_datasets_schemas"):
        for t in (new.get(sec) or {}).values(): table(t)
    if new.get("metadata_schema"): table(new["metadata_schema"])
    for j in (new.get("joins") or {}).values():
        s = j.pop("steps", None) or {}
        j.update(tiers(s, ("tier1", "tier2")))
        j.setdefault("tier1", {"steps": []})
    pd = new.get("plot_defaults")
    for g in (new.get("analysis_groups") or {}).values():
        if "label" in g: g["ui_label"] = g.pop("label")
        for pid, e in g["plots"].items():
            n = {}
            if "label" in e: n["ui_label"] = e["label"]
            for k in ("plot_engine","ui_label","description","comment","taxonomy"):
                if k in e: n[k] = e[k]
            sp = copy.deepcopy(e.get("spec") or {})
            title = sp.pop("title", None)
            n.update(sp)
            for k, v in e.items():
                if k not in ("label","spec","steps","description","comment","taxonomy","plot_engine","ui_label"): n[k] = v
            if title is not None:
                layers = n.setdefault("layers", [])
                labs = [l for l in layers if l.get("name") == "labs"]
                if labs:
                    labs[-1].setdefault("params", {})["title"] = title
                else:
                    layers.append({"name": "labs", "params": {"title": title}})
                n["ui_title"] = title
            if "steps" in e:
                for k, v in e["steps"].items(): n[k] = {"steps": v or []}
            g["plots"][pid] = n
    if pd is not None:
        for k in DEAD: pd.pop(k, None)
    plots = [e for g in (new.get("analysis_groups") or {}).values() for e in g["plots"].values()]
    pdc = new.get("plot_defaults") or {}
    if any(not has_complete(p) for p in plots) and not has_complete(pdc):
        new.setdefault("plot_defaults", {})["theme"] = "theme_bw"
    if "plot_defaults" in new and not new["plot_defaults"]:
        del new["plot_defaults"]
    return new

bad = 0; n = 0
for old_path in sys.argv[1:]:
    new_path = Path(old_path)
    old = load(Path("tmpAI/scratch/old") / old_path)
    if not isinstance(old, dict) or "id" not in old or not ({"data_schemas","analysis_groups"} & set(old)): continue
    n += 1
    exp = expected(old); got = load(new_path)
    if exp != got:
        bad += 1
        print("DIFF", old_path)
        for k in sorted(set(exp) | set(got)):
            if exp.get(k) != got.get(k):
                print("   key", k)
                if isinstance(exp.get(k), dict) and isinstance(got.get(k), dict):
                    for kk in sorted(set(exp[k]) | set(got[k])):
                        if exp[k].get(kk) != got[k].get(kk):
                            print("      ", kk, "\n        exp:", str(exp[k].get(kk))[:300], "\n        got:", str(got[k].get(kk))[:300])
print(n, "recipes compared,", bad, "differ")
