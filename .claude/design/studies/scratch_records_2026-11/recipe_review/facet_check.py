"""Check whether mapping.facet_by produces facets (scratch, agent-internal)."""
import polars as pl
from viz_factory import VizFactory

df = pl.DataFrame({
    "source": ["a","a","b","b","a","b"]*3,
    "metric": ["n50"]*6 + ["total_length"]*6 + ["largest_contig"]*6,
    "value": [1,2,3,4,5,6, 100,200,300,400,500,600, 10,20,30,40,50,60],
})
cases = {
    "facet_by inside mapping": {"mapping": {"x": "source", "y": "value", "fill": "source", "facet_by": "metric"},
                                "layers": [{"name": "geom_violin", "params": {}}]},
    "facet_by at spec level": {"facet_by": "metric", "mapping": {"x": "source", "y": "value", "fill": "source"},
                               "layers": [{"name": "geom_violin", "params": {}}]},
}
for label, spec in cases.items():
    recipe = {"plots": {"p": spec}}
    try:
        p = VizFactory().render(df, recipe, "p")
        print(f"{label}: facet class = {type(p.facet).__name__}; mapping = {dict(p.mapping)}")
    except Exception as e:
        print(f"{label}: ERROR {type(e).__name__}: {str(e)[:300]}")
