"""Which registered actions share a name with a Polars method, what do they say they wrap, and how many steps do they do at once."""
import inspect, polars as pl
import transformer.actions  # noqa
from transformer.actions.base import ACTION_SCHEMAS, AVAILABLE_WRANGLING_ACTIONS

lf_methods = set(dir(pl.LazyFrame)); df_methods = set(dir(pl.DataFrame)); expr = set(dir(pl.Expr))
rows = []
for name, fn in sorted(AVAILABLE_WRANGLING_ACTIONS.items()):
    sch = ACTION_SCHEMAS.get(name, {})
    wraps = sch.get("wraps", "")
    same = "LazyFrame" if name in lf_methods else ("Expr" if name in expr else "")
    try:
        src = inspect.getsource(fn)
    except Exception:
        src = ""
    n_calls = src.count("with_columns") + src.count(".select(") + src.count(".filter(") + src.count(".group_by(") + src.count(".join(") + src.count(".sort(") + src.count(".unique(")
    rows.append((name, same, wraps, n_calls, len(src.splitlines())))
print("name\tpolars_same_name\twraps\tpolars_calls_in_body\tlines")
for r in rows: print("\t".join(map(str, r)))
