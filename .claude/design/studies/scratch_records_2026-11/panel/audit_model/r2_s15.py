import sys, time, io, contextlib; sys.path.insert(0, "tmpAI/panel/audit_model")
from common import *
from utils.filter_values import read_filter_value, filter_condition, check_filter_value, FilterValueError
out = []; P = out.append
def act(name, lf, spec): return ACTIONS[name](lf, spec)
t1 = pl.DataFrame({"id": ["a", "b", "c", "d", "e", "f"], "Year": [2001.0, 2002.0, 2002.5, 2002.5, 2003.0, 2002.0]})
P("## S15 her 2002.5 case on a small table")
P("T1 (Year, Float64): " + str(t1["Year"].to_list()) + " with ids " + str(t1["id"].to_list()))
# (0) the engine's own cast
try:
    act("polars_cast", t1.lazy(), {"columns": ["Year"], "dtype": "Int64"}).collect()
    P("polars_cast Float64 -> Int64 on 2002.5: ran (no refusal)")
except Exception as e:
    P(f"polars_cast Float64 -> Int64 on the table with 2002.5: REFUSED: {type(e).__name__}: {str(e)[:260]}")
# (1) the recipe writes the many-to-one explicitly: floor, then cast
with contextlib.redirect_stdout(io.StringIO()):
    t2lf = act("polars_with_columns", t1.lazy(), {"named_exprs": {"Year": "pl.col('Year').floor()"}})
    t2lf = act("polars_cast", t2lf, {"columns": ["Year"], "dtype": "Int64"})
t2 = t2lf.collect()
P("T2 = step 1 `Year = pl.col('Year').floor()` (the explicit, visible lossy step), step 2 `polars_cast Year Int64` (now accepted): Year = " + str(t2["Year"].to_list()) + f" (type {t2['Year'].dtype})")
P("distinct values: T1 " + str(sorted(set(t1["Year"].to_list()))) + "; T2 " + str(sorted(set(t2["Year"].to_list()))) + " -> 3 values... 2002.0 and 2002.5 are two values at T1 and one at T2.")
def sel(df, op, v, strict=False):
    cond = filter_condition("Year", op, v, df.schema["Year"], strict=strict)
    return df.filter(cond)["id"].to_list()
P("\n### The condition `Year = 2002` at each place")
P(f"- at T1 (Float64), value 2002 read as {read_filter_value(2002, t1.schema['Year'])!r}: selects ids {sel(t1, 'eq', 2002)} (2002.0 only; 2002.5 is another value)")
P(f"- at T2 (Int64), value 2002: selects ids {sel(t2, 'eq', 2002)} (all four: the two rows that were 2002.5 are now 2002)")
P("- two places, two row sets: T1 gives 2 rows (b, f), T2 gives 4 rows (b, c, d, f).")
# (2) steps written per place
def run_t2(df_after_t1):
    with contextlib.redirect_stdout(io.StringIO()):
        l = act("polars_with_columns", df_after_t1.lazy(), {"named_exprs": {"Year": "pl.col('Year').floor()"}})
        l = act("polars_cast", l, {"columns": ["Year"], "dtype": "Int64"})
    return l.collect()
step_t1 = lambda df: act("modif_filter", df.lazy(), {"column": "Year", "op": "ne", "value": 2002, "na": "keep"}).collect()
A = step_t1(t1); A2 = run_t2(A)
P("\n### Writing `Year != 2002` (remove 2002)")
P(f"- only at T1: T1 ids {A['id'].to_list()}; T2 ids {A2['id'].to_list()} Year {A2['Year'].to_list()}: the rows c and d (2002.5) are STILL there, and at T2 they read 2002. The same condition evaluated again at T2 finds {len(A2.filter(pl.col('Year')==2002))} rows.")
B = act("modif_filter", t2.lazy(), {"column": "Year", "op": "ne", "value": 2002, "na": "keep"}).collect()
P(f"- only at T2: T2 ids {B['id'].to_list()}; T1 unchanged ({t1.height} rows).")
P(f"- at T1 AND at T2: T2 ids {act('modif_filter', A2.lazy(), {'column': 'Year', 'op': 'ne', 'value': 2002, 'na': 'keep'}).collect()['id'].to_list()}: the second step is NOT redundant (it removes c and d).")
P("So the rule 'the earliest place covers the later ones' fails when a lossy step sits between: T1-only leaves the 2002.5 rows, which show as 2002 at T2.")
# (3) typed value per place
P("\n### A typed value written per place (what exists today: `utils.filter_values.read_filter_value`, the dialog's reader; and the strict reader `check_filter_value` of the recipe action)")
cases = [(2002, pl.Float64), (2002, pl.Int64), (2002.0, pl.Int64), (2002.5, pl.Int64), (2002, pl.String), ("2002", pl.Float64), ("2002", pl.Int64), ("2002.5", pl.Float64), ("2002.5", pl.Int64), (2002.5, pl.String), ("abc", pl.Int64)]
for v, d in cases:
    try:
        r = read_filter_value(v, d); r = f"read as {r!r}"
    except FilterValueError as e:
        r = f"refused: {str(e)[:80]}"
    try:
        check_filter_value(v, d); s = "accepted"
    except FilterValueError as e:
        s = f"refused: {str(e)[:70]}"
    P(f"- value {v!r} for a {d} column: dialog reader {r}; strict (recipe action) {s}")
# what happens with 2002.5 on an int column in a condition
dfi = t2
P(f"- `Year = 2002.5` on the Int64 column through the dialog reader selects ids {sel(dfi, 'eq', 2002.5)} (no row, no message): the dialog reader does not refuse a decimal for a whole-number column today; the strict reader does.")
# lossless conversions
P("\n### Conversions that lose nothing (round trip gives the same value)")
for v, d in [(2022, pl.String), (2022.0, pl.Int64), (2022.5, pl.Int64), ("2022", pl.Float64), ("2022.0", pl.Int64), (2022, pl.Float64)]:
    try:
        if d == pl.String: conv = str(v); back = int(conv) if isinstance(v, int) else float(conv)
        elif d == pl.Int64:
            conv = int(float(v)); back = float(conv) if isinstance(v, (float, str)) else conv
        elif d == pl.Float64:
            conv = float(v); back = int(conv) if float(v).is_integer() else conv
        ok = (float(back) == float(v))
        P(f"- {v!r} -> {d}: gives {conv!r}; lossless: {ok}")
    except Exception as e:
        P(f"- {v!r} -> {d}: error {e}")
# (4) detection
P("\n### Detecting 'two values at T1 become one at T2'")
n1, n2 = t1["Year"].n_unique(), t2["Year"].n_unique()
P(f"- from the data of the two places only: distinct values T1 {n1}, T2 {n2}, same rows ({t1.height}); {n1 - n2} value(s) merged. Needs no row tracing. It is a count, valid when no row is removed in between.")
img = t1.select(pl.col("Year").floor().cast(pl.Int64).alias("img"), "Year").unique()
many = img.group_by("img").agg(pl.col("Year").sort().alias("from")).filter(pl.col("from").list.len() > 1)
P(f"- from the T1 distinct values and the step (the cast and the floor are readable from the recipe): the images: {img.sort('Year').rows()}; images with more than one T1 value: {many.rows()}")
# with ids: join T1 and T2 on the key
j = t1.join(t2, on="id", suffix="_t2").group_by("Year_t2").agg(pl.col("Year").unique().sort().alias("T1 values"))
P(f"- from the data of both places and a unique key (id): join T1 and T2 on `id`: {j.sort('Year_t2').rows()} (value at T2 -> the values it had at T1). Needs a column that identifies a row at both places.")
# cost on a big table
N = 2_000_000
big = pl.DataFrame({"id": pl.arange(0, N, eager=True), "Year": (pl.arange(0, N, eager=True) % 500_000).cast(pl.Float64) / 2.0})
import tempfile, os
d = tempfile.mkdtemp(); big.write_parquet(f"{d}/t1.parquet")
t0 = time.perf_counter(); n_a = pl.scan_parquet(f"{d}/t1.parquet").select(pl.col("Year").n_unique()).collect().item(); ta = time.perf_counter() - t0
big2 = big.with_columns(pl.col("Year").floor().cast(pl.Int64)); big2.write_parquet(f"{d}/t2.parquet")
t0 = time.perf_counter(); n_b = pl.scan_parquet(f"{d}/t2.parquet").select(pl.col("Year").n_unique()).collect().item(); tb = time.perf_counter() - t0
t0 = time.perf_counter(); jj = pl.scan_parquet(f"{d}/t1.parquet").join(pl.scan_parquet(f"{d}/t2.parquet"), on="id", suffix="_t2").group_by("Year_t2").agg(pl.col("Year").n_unique().alias("n")).filter(pl.col("n") > 1).collect(); tj = time.perf_counter() - t0
P(f"- cost on {N:,} rows ({n_a:,} distinct at T1, {n_b:,} at T2): count distinct at one place {ta*1000:.0f} ms; both places {(ta+tb)*1000:.0f} ms; join on the key and find the merged values {tj*1000:.0f} ms ({jj.height:,} values at T2 come from more than one value at T1).")
# (5) reverse: one value becomes two
P("\n### The reverse: one value that becomes two")
c1 = pl.DataFrame({"id": ["a", "b", "c", "d"], "country": ["UK", "UK", "UK", "FR"], "region": ["N", "S", "S", "-"]})
with contextlib.redirect_stdout(io.StringIO()):
    c2 = act("polars_with_columns", c1.lazy(), {"named_exprs": {"country": "pl.when(pl.col('country') == 'UK').then(pl.when(pl.col('region') == 'N').then(pl.lit('Scotland')).otherwise(pl.lit('England'))).otherwise(pl.col('country'))"}}).collect()
P(f"T1 country {c1['country'].to_list()}; T2 country {c2['country'].to_list()} (a recipe step recodes UK by the `region` column).")
P(f"- `country = UK`: selects at T1 ids {c1.filter(pl.col('country')=='UK')['id'].to_list()}; at T2 ids {c2.filter(pl.col('country')=='UK')['id'].to_list()} (the value no longer exists). `country = England` at T2: {c2.filter(pl.col('country')=='England')['id'].to_list()}; at T1: none.")
P(f"- from the distinct values of the two places: values only at T1 {sorted(set(c1['country']) - set(c2['country']))}, values only at T2 {sorted(set(c2['country']) - set(c1['country']))}; which T1 value became which T2 value is NOT in the distinct sets; the join on `id`: {c1.join(c2, on='id', suffix='_t2').group_by('country').agg(pl.col('country_t2').unique().sort()).sort('country').rows()}.")
print("\n".join(out)); open("tmpAI/panel/audit_model/out/r2_s15.md", "w").write("\n".join(out) + "\n")
