import sys; sys.path.insert(0, "tmpAI/panel/audit_model")
from common import *
base = build()
out = []; P = out.append
mm1, mm2 = ("J", "MLST_with_metadata", 1), ("J", "MLST_with_metadata", 2)
i28, i21 = country_ids(base[mm1]), country_ids(base[mm2])
has_id_t1 = [n for n in all_nodes() if n[2] == 1 and ids(base[n]) is not None]
no_id_t1 = [n for n in all_nodes() if n[2] == 1 and ids(base[n]) is None]
P("## S3. 'Remove these from all tables'")
P(f"Tables with a sample_id column at T1 (ticked): {len(has_id_t1)}; without: {[name(n) for n in no_id_t1]}")
res = {}
for label, idset in (("ids of the T2 view (21)", i21), ("ids of the T1 view (28)", i28)):
    pl_ = {n: [f_ids(idset)] for n in has_id_t1}
    res[label] = build(pl_)
    P(f"\n### {label}: the step `sample_id not_in [{len(idset)} ids]` written at T1 of each of {len(has_id_t1)} tables")
    table, n = compare_table(base, res[label], show_unchanged=False)
    P(f"Places that changed: {n} of {len(all_nodes())}")
    P(table)
    # after-apply check: the same condition evaluated again
    still_prop = [name(x) for x in all_nodes() if isinstance(res[label][x], pl.DataFrame) and country_ids(res[label][x])]
    still_prop_n = {name(x): len(country_ids(res[label][x])) for x in all_nodes() if isinstance(res[label][x], pl.DataFrame) and country_ids(res[label][x])}
    P(f"After Apply, the condition `country = Norway` still matches at: {still_prop_n if still_prop_n else 'no place'}")
    still_ids = {name(x): len(ids(res[label][x]) & i28) for x in all_nodes() if isinstance(res[label][x], pl.DataFrame) and ids(res[label][x]) is not None and (ids(res[label][x]) & i28)}
    P(f"After Apply, Norway sample ids (the 28 of the root) still present at: {still_ids if still_ids else 'no place'}")
# where the two differ
A, B = res["ids of the T2 view (21)"], res["ids of the T1 view (28)"]
P("\n### Where the two differ (T2-view ids vs T1-view ids)")
P("| place | with 21 ids: rows / samples | with 28 ids: rows / samples |")
P("|---|---|---|")
dn = 0
for n in all_nodes():
    a, b = A[n], B[n]
    if isinstance(a, str) or isinstance(b, str): continue
    if not a.equals(b):
        dn += 1; P(f"| {name(n)} | {a.height} / {nsamples(a)} | {b.height} / {nsamples(b)} |")
P(f"Places that differ: {dn}")
pl_diff = [n for n in all_nodes() if n[0] == "P" and not (A[n].equals(B[n]))]
P(f"Plots that differ: {[name(n) for n in pl_diff]}")
P(f"Plots identical: {len([n for n in all_nodes() if n[0]=='P']) - len(pl_diff)} of {len(PLOTS)}")
# tables without country: show
P("\n### Tables with no `country` column that receive the removal by sample id (before -> after, 21-id run and 28-id run)")
P("| table @T1 | before rows/samples | after (21) | after (28) |")
P("|---|---|---|---|")
for n in has_id_t1:
    if isinstance(base[n], pl.DataFrame) and "country" not in base[n].columns:
        P(f"| {name(n)} | {base[n].height}/{nsamples(base[n])} | {A[n].height}/{nsamples(A[n])} | {B[n].height}/{nsamples(B[n])} |")
# the variant roots only
P("\n### Variant: step written at the roots only (datasets with sample_id), not at the joins")
roots = [n for n in has_id_t1 if n[0] == "DS"]
for label, idset in (("21", i21), ("28", i28)):
    r = build({n: [f_ids(idset)] for n in roots})
    sam = {name(x): nsamples(r[x]) for x in all_nodes() if x[0] in ("J", "P") and x[2] != 1 and isinstance(r[x], pl.DataFrame) and nsamples(r[x]) is not None and nsamples(r[x]) > (nsamples(base[x]) - len(idset & (ids(base[x]) or set())))}
    P(f"- roots only, {label} ids: places (T2/T3) where more samples remain than 'all ids removed' would leave: {len(sam)}: " + ", ".join(f"{k} ({v})" for k, v in sam.items()))
open("tmpAI/panel/audit_model/out/s3.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
