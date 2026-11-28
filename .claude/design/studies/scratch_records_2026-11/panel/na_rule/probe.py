import polars as pl, sys
from transformer.actions.modified import action_modif_filter
from app.modules.t3_audit_engine import _apply_filter_rows
from viz_factory import VizFactory

nan = float("nan")
# id 0..5: x = 1,2,3,null,NaN,2 ; s = "a","b","c",None,"NA","b"
df = pl.DataFrame({"id": [0,1,2,3,4,5], "x": [1.0,2.0,3.0,None,nan,2.0], "s": ["a","b","c",None,"NA","b"]})
cases = [("eq",2.0),("ne",2.0),("gt",2.0),("ge",2.0),("lt",2.0),("le",2.0),("in",[2.0]),("not_in",[2.0]),("between",[1.0,2.0])]
scases = [("eq","b"),("ne","b"),("in",["b"]),("not_in",["b"])]

class Stop(Exception): pass
def viz(col, op, val):
    cap = {}
    orig = pl.DataFrame.to_pandas
    def fake(self,*a,**k):
        cap["df"]=self; raise Stop()
    pl.DataFrame.to_pandas = fake
    try:
        recipe = {"plots": {"p": {"mapping": {"x": "id", "y": "id"}, "layers": [{"name": "geom_point"}],
                  "filters": [{"column": col, "op": op, "value": val}]}}}
        try: VizFactory().render(df.lazy(), recipe, "p")
        except Stop: pass
    finally:
        pl.DataFrame.to_pandas = orig
    return sorted(cap["df"]["id"].to_list()) if "df" in cap else "ERR"

def run(f):
    try: return sorted(f()["id"].to_list())
    except Exception as e: return f"ERR {type(e).__name__}: {str(e)[:60]}"
import io, contextlib
for col, cs in (("x",cases),("s",scases)):
    print("COLUMN", col, "rows id: null=3", "NaN=4" if col=="x" else "text 'NA'=4")
    for op,v in cs:
        with contextlib.redirect_stdout(io.StringIO()):
            rem = run(lambda: action_modif_filter(df.lazy(), {"column":col,"op":op,"value":v,"na":"remove"}).collect())
            kee = run(lambda: action_modif_filter(df.lazy(), {"column":col,"op":op,"value":v,"na":"keep"}).collect())
            home = run(lambda: _apply_filter_rows(df.lazy(), [{"column":col,"op":op,"value":v}]).collect())
            vz = viz(col, op, v)
        print(f"{op:8} modif_remove={rem} modif_keep={kee}\n         HOME_table={home} VizFactory={vz}")
