import inspect, re, polars as pl
from utils import formula_check as fc
print("polars", pl.__version__)
mod=[n for n in dir(pl) if not n.startswith("_") and callable(getattr(pl,n))]
pat=re.compile(r"^(read|scan|write|sink|from_|to_|load|using|plugin|register|align|Config|SQLContext|sql|StringCache|enable|disable|thread|set_|get_|cs$|selectors)")
io=[n for n in mod if pat.match(n)]
print("MODULE LEVEL IO-LIKE:", io)
print("allowed module fns:", sorted(fc.MODULE_FUNCTIONS))
print("module names refused (count):", len([n for n in mod if n not in fc.MODULE_FUNCTIONS]), "of", len(mod))
print("sql-ish:", [n for n in mod if "sql" in n.lower()])
ref=fc.refused_members()
for k,v in ref.items():
    print("REFUSED",k,{n:w[:40] for n,w in v.items()})
al=fc._allowed()
print({k:len(v) for k,v in al.items()})
# words in docs of ALLOWED members
w=re.compile(r"\b(file|path|pickle|serializ|plugin|json|print|url|http|environment|os\.)",re.I)
for lab,cls in [("expr",pl.Expr)]+list(fc._namespace_classes().items()):
    if lab=="meta": continue
    for n in sorted(al.get(lab,[])):
        d=inspect.getdoc(getattr(cls,n)) or ""
        if w.search(d): print("DOCWORD",lab,n,sorted({m.group(0).lower() for m in w.finditer(d)}))
# members of allowed with str/bytes params of suspicious type
for lab,cls in [("expr",pl.Expr)]+list(fc._namespace_classes().items()):
    if lab=="meta": continue
    for n in sorted(al.get(lab,[])):
        ps=inspect.signature(getattr(cls,n)).parameters
        s=[p for p in ps if p in("format","pattern","separator","fmt")]
