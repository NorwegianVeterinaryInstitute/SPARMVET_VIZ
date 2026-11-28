import inspect, plotnine as p9
from plotnine import *
print(p9.__version__)
for f in (geom_bar, geom_point, stat_summary, theme, guides, scale_color_hue, geom_col, geom_boxplot, geom_jitter):
    try:
        sig = inspect.signature(f)
    except Exception as e: print(f, e); continue
    print("==", f.__name__, "VAR_KW:", any(p.kind is p.VAR_KEYWORD for p in sig.parameters.values()))
    for n, pr in list(sig.parameters.items())[:60]:
        if n in ("position","guide","axis_text_x","legend_position","fun_data","labels","breaks","kwargs"):
            print("  ", n, repr(pr.annotation), pr.default)
print("theme doc has axis_text_x:", "axis_text_x" in (theme.__doc__ or ""))
import re
d = theme.__init__.__doc__ or theme.__doc__ or ""
i = d.find("axis_text_x"); print(d[i-50:i+300])
d = geom_bar.__init__.__doc__ or geom_bar.__doc__ or ""
i = d.find("position"); print(d[i-20:i+200])
# geom init signature
print(inspect.signature(geom_bar.__init__))
print(inspect.signature(theme.__init__))
