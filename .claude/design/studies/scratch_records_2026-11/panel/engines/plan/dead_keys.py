import matplotlib; matplotlib.use("Agg")
import polars as pl, hashlib, io, contextlib
from viz_factory.viz_factory import VizFactory
df = pl.DataFrame({"x":[1,2,3,4],"y":[2,4,3,5],"g":["a","a","b","b"]})
POINT={"name":"geom_point","params":{}}
def pic(pd):
    recipe={"plots":{"p":{"mapping":{"x":"x","y":"y","facet_by":"g"},"layers":[POINT]}},"plot_defaults":pd}
    with contextlib.redirect_stdout(io.StringIO()) as out:
        pl_=VizFactory().render(df,recipe,"p")
        buf=io.BytesIO(); pl_.save(buf,format="png",verbose=False,dpi=60,width=4,height=3)
    return hashlib.sha256(buf.getvalue()).hexdigest()[:12], out.getvalue()[:100]
for pd in ({}, {"default_font_family":"Liberation Sans"},{"facet_panel_spacing":0.5},{"legend_position":"bottom"},{"optimisation":{"auto_axis_text":False}},{"theme":"theme_minimal"}):
    print(pd, pic(pd))
