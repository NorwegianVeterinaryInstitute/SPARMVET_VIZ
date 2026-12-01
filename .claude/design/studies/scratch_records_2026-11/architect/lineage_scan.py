"""Where does a sample removal change the result? Classify the steps of every shipped recipe (scratch).

Classes of an operation, by the question: if sample E is removed, is the result for every other row the same?
  LOCAL     yes: row-wise or row-predicate steps (commute with removal)
  POPULATION no: the result of other rows depends on which samples are present (statistics, ranks, running totals, groups,
             neighbours, deduplication, sampling, pivot)
  JOIN      membership changes with the join type; a removal must be applied to every input that has the key
  MUTATE    depends on the expression: POPULATION if it contains an aggregate or window call, else LOCAL
Prints lines that start with RESULT.
"""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
from utils.config_loader import ConfigManager

POPULATION = {"z_score", "percentile", "window_agg", "count_by_group", "cum_sum", "cum_count", "shift", "fill_nulls_direction",
              "interpolate", "top_n_other", "value_counts", "describe_stats", "summarize", "sample", "drop_duplicates", "unique",
              "unique_rows", "pivot"}
JOIN = {"join", "join_filter"}
AGG_WORDS = re.compile(r"\.(over|mean|sum|std|var|median|min|max|quantile|rank|cum_sum|cum_count|n_unique|count|first|last|shift|rolling_\w+)\(")
ROOT = Path(".")


def classify(step):
    action = step.get("action") if isinstance(step, dict) else None
    if action in POPULATION:
        return "POPULATION"
    if action in JOIN:
        return "JOIN"
    if action == "mutate":
        return "POPULATION" if AGG_WORDS.search(str(step.get("expression", ""))) else "LOCAL"
    return "LOCAL" if action else "?"


def tiers(wr):
    """wrangling block -> {'tier1': [...], 'tier2': [...]} for tiered dicts and legacy lists"""
    if isinstance(wr, dict):
        return {"tier1": list(wr.get("tier1") or []), "tier2": list(wr.get("tier2") or [])}
    return {"tier1": list(wr or []), "tier2": []}


def declared_keys(raw):
    keys = set()
    schemas = {}
    schemas.update(raw.get("data_schemas") or {})
    schemas.update(raw.get("additional_datasets_schemas") or {})
    if raw.get("metadata_schema"):
        schemas["metadata_schema"] = raw["metadata_schema"]
    for ds, spec in schemas.items():
        fields = (spec or {}).get("input_fields") or {}
        if isinstance(fields, dict):
            for col, props in fields.items():
                if isinstance(props, dict) and props.get("is_primary_key"):
                    keys.add(col)
    return keys, schemas


all_counts = collections.Counter()
key_lost_total = 0
rows_out = []
for path in sorted(Path("config/data_analysis_recipes/pipelines").glob("*.yaml")):
    try:
        raw = ConfigManager(str(path)).raw_config
    except SystemExit:
        continue
    keys, schemas = declared_keys(raw)
    joins = raw.get("joins") or {}
    plots_by_coll = collections.defaultdict(list)
    for g, grp in (raw.get("analysis_groups") or {}).items():
        if str(g).startswith("QA"):
            continue
        for pid, e in ((grp or {}).get("plots") or {}).items():
            tgt = ((e or {}).get("spec") or {}).get("target_dataset")
            if tgt:
                plots_by_coll[tgt].append(pid)
    for coll, plots in plots_by_coll.items():
        spec = joins.get(coll)
        if spec:
            ingredients = [i.get("dataset_id") if isinstance(i, dict) else i for i in spec.get("ingredients", [])]
            join_steps = tiers(spec.get("steps"))
        else:
            ingredients, join_steps = [coll], {"tier1": [], "tier2": []}
        stages = []
        for ing in ingredients:
            t = tiers(((schemas.get(ing) or {}).get("wrangling")))
            stages += [(f"{ing}.tier1", s) for s in t["tier1"]] + [(f"{ing}.tier2", s) for s in t["tier2"]]
        stages += [(f"{coll}.join.tier1", s) for s in join_steps["tier1"]] + [(f"{coll}.join.tier2", s) for s in join_steps["tier2"]]
        pop, joins_used, key_lost = [], [], []
        for where, s in stages:
            c = classify(s)
            all_counts[(c, s.get("action") if isinstance(s, dict) else "?")] += 1
            if c == "POPULATION":
                pop.append(f"{s.get('action')}@{where}")
                gb = s.get("group_by") or s.get("by") or s.get("index")
                if s.get("action") in ("summarize",) and gb is not None:
                    gb = [gb] if isinstance(gb, str) else list(gb)
                    if keys and not (set(gb) & keys):
                        key_lost.append(f"summarize@{where} by {gb}")
            if c == "JOIN":
                joins_used.append(f"{s.get('how', 'left')}:{s.get('right_ingredient') or s.get('right') or '?'}")
        key_lost_total += len(key_lost)
        rows_out.append((path.stem, coll, plots, pop, joins_used, key_lost))

print("RESULT recipes scanned:", len({r[0] for r in rows_out}), "| plot collections:", len(rows_out))
print("RESULT steps by class and action (all lineages of plotted collections, counted per collection):")
by_class = collections.Counter()
for (c, a), n in sorted(all_counts.items()):
    by_class[c] += n
print("RESULT   totals:", dict(by_class))
print("RESULT   POPULATION actions used:", {a: n for (c, a), n in all_counts.items() if c == "POPULATION"})
print("RESULT   JOIN actions used:", {a: n for (c, a), n in all_counts.items() if c == "JOIN"})
print("RESULT collections whose lineage contains a POPULATION step:")
for rec, coll, plots, pop, joins_used, key_lost in rows_out:
    if pop:
        print(f"RESULT   {rec} / {coll} (plots {', '.join(plots)}): {', '.join(pop)}" + (f"  KEY NOT IN GROUP-BY: {key_lost}" if key_lost else ""))
print("RESULT summarize steps that drop the key (group_by without a declared key):", key_lost_total)
n_clean = sum(1 for r in rows_out if not r[3])
print(f"RESULT collections with NO population-dependent step: {n_clean} of {len(rows_out)}")
