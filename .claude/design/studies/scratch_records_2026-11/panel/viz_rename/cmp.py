import sys, copy, warnings
sys.path.insert(0, "libs/viz_factory/tests")
warnings.simplefilter("ignore")
import plotnine
from plotnine import *
import test_registry_audit_vs_plotnine as T
import viz_factory
from viz_factory.registry import PLOT_COMPONENTS as C
DF = T.DF
print(DF.dtypes.to_dict(), len(DF))
def base(**m):
    return ggplot(DF, aes(**m))
def run(label, mk_through, mk_direct):
    r = []
    for f in (mk_through, mk_direct):
        try:
            p = f(); r.append(("ok", p))
        except Exception as e:
            r.append(("err", f"{type(e).__name__}: {e}"))
    (a, pa), (b, pb) = r
    if a == b == "ok":
        s = T.snapshot(pa) == T.snapshot(pb)
        try: pic = T.picture(pa) == T.picture(pb)
        except Exception as e: pic = f"pic-err {type(e).__name__}: {str(e)[:100]}"
        print(f"{label}: both ok; snapshot equal={s}; picture equal={pic}")
    else:
        print(f"{label}: through={a} {pa if a=='err' else ''} | direct={b} {pb if b=='err' else ''}")
cols = dict(x="x", y="y", color="g") if "g" in DF.columns else dict(x="x", y="y")
print(list(DF.columns))
m = dict(x="x", y="y", color="g")
pt = lambda: base(**m) + geom_point()
run("facet_rows", lambda: C["facet_rows"](pt(), {"facets":"g"}), lambda: pt()+facet_grid(rows=["g"]))
run("facet_rows vs facet_grid(rows='g')", lambda: C["facet_rows"](pt(), {"facets":"g"}), lambda: pt()+facet_grid(rows="g"))
run("facet_rows vs facet_grid('g ~ .')", lambda: C["facet_rows"](pt(), {"facets":"g"}), lambda: pt()+facet_grid("g ~ ."))
run("facet_cols", lambda: C["facet_cols"](pt(), {"facets":"g"}), lambda: pt()+facet_grid(cols=["g"]))
run("facet_cols vs facet_grid('. ~ g')", lambda: C["facet_cols"](pt(), {"facets":"g"}), lambda: pt()+facet_grid(". ~ g"))
run("facet_rows scales free", lambda: C["facet_rows"](pt(), {"facets":"g","scales":"free_y"}), lambda: pt()+facet_grid(rows=["g"],scales="free_y"))
run("coord_lims", lambda: C["coord_lims"](pt(), {"xlim":[0,5]}), lambda: pt()+coord_cartesian(xlim=[0,5]))
for n, kw in [("guide_title",{"title":"T"}),("guide_ncol",{"ncol":2}),("guide_nrow",{"nrow":2}),("guide_reverse",{"reverse":True}),("guide_direction",{"direction":"horizontal"})]:
    k = list(kw)[0]
    run(n, lambda n=n,kw=kw: C[n](pt(), {"mapping":"color", **kw}), lambda kw=kw: pt()+guides(color=guide_legend(**kw)))
run("guide_none", lambda: C["guide_none"](pt(), {"mapping":"color"}), lambda: pt()+guides(color=False))
run("guide_reverse default", lambda: C["guide_reverse"](pt(), {"mapping":"color"}), lambda: pt()+guides(color=guide_legend()))
run("guide_reverse default vs reverse=True", lambda: C["guide_reverse"](pt(), {"mapping":"color"}), lambda: pt()+guides(color=guide_legend(reverse=True)))
run("guide_direction default vs horizontal", lambda: C["guide_direction"](pt(), {"mapping":"color"}), lambda: pt()+guides(color=guide_legend(direction="horizontal")))
run("guide_label", lambda: C["guide_label"](pt(), {"mapping":"color","labels":["a"]}), lambda: pt()+guides(color=guide_legend(labels=["a"])))
run("theme_legend_position", lambda: C["theme_legend_position"](pt(), {"position":"bottom"}), lambda: pt()+theme(legend_position="bottom"))
run("theme_legend_position none", lambda: C["theme_legend_position"](pt(), {"position":"none"}), lambda: pt()+theme(legend_position="none"))
run("theme_legend_position default", lambda: C["theme_legend_position"](pt(), {}), lambda: pt()+theme(legend_position="right"))
run("theme_legend_position default vs theme()", lambda: C["theme_legend_position"](pt(), {}), lambda: pt()+theme())
run("theme_custom", lambda: C["theme_custom"](pt(), {"axis_text_x":{"name":"element_text","params":{"angle":45,"hjust":1}}}), lambda: pt()+theme(axis_text_x=element_text(angle=45,hjust=1)))
run("theme_custom plain value", lambda: C["theme_custom"](pt(), {"legend_position":"top"}), lambda: pt()+theme(legend_position="top"))
run("theme_custom unknown element name", lambda: C["theme_custom"](pt(), {"axis_text_x":{"name":"element_foo","params":{}}}), lambda: pt()+theme())
for suf in ["c","d"]:
    for aes_ in ["color","fill"]:
        n=f"scale_{aes_}_viridis_{suf}"
        d = f"scale_{aes_}_cmap" + ("_d" if suf=="d" else "")
        mm = dict(x="x", y="y", **{aes_: ("g" if suf=="d" else "y")})
        b = lambda mm=mm: ggplot(DF, aes(**mm))+geom_point()
        run(n+" example", lambda n=n,b=b: C[n](b(), {"option":"viridis"}), lambda d=d,b=b: b()+globals()[d](cmap_name="viridis"))
        run(n+" empty", lambda n=n,b=b: C[n](b(), {}), lambda d=d,b=b: b()+globals()[d](cmap_name="viridis"))
        run(n+" empty vs plotnine default", lambda n=n,b=b: C[n](b(), {}), lambda d=d,b=b: b()+globals()[d]())
        run(n+" option=magma", lambda n=n,b=b: C[n](b(), {"option":"magma"}), lambda d=d,b=b: b()+globals()[d](cmap_name="magma"))
        run(n+" direction=-1", lambda n=n,b=b: C[n](b(), {"direction":-1}), lambda d=d,b=b: b()+globals()[d](cmap_name="viridis"))
        if suf=="c":
            run(n+" begin=.2", lambda n=n,b=b: C[n](b(), {"begin":0.2}), lambda d=d,b=b: b()+globals()[d](cmap_name="viridis"))
        run(n+" guide=none", lambda n=n,b=b: C[n](b(), {"guide":"none"}), lambda d=d,b=b: b()+globals()[d](cmap_name="viridis",guide=False))
run("theme_dashboard", lambda: C["theme_dashboard"](pt(), {}), lambda: pt()+theme_bw(base_size=14))
run("theme_dashboard base_size=9", lambda: C["theme_dashboard"](pt(), {"base_size":9}), lambda: pt()+theme_bw(base_size=9))
run("theme_dashboard vs theme_bw()", lambda: C["theme_dashboard"](pt(), {}), lambda: pt()+theme_bw())
run("theme_publication", lambda: C["theme_publication"](pt(), {}), lambda: pt()+theme_classic(base_size=11))
run("theme_publication vs theme_classic()", lambda: C["theme_publication"](pt(), {}), lambda: pt()+theme_classic())
run("theme_bw (registered, modified) default vs theme_bw()", lambda: C["theme_bw"](pt(), {}), lambda: pt()+theme_bw())
# setters
fw = lambda: pt()+facet_wrap("g")
fg = lambda: pt()+facet_grid(rows="g", cols="g")
run("facet_scales free_y", lambda: C["facet_scales"](fw(), {"scales":"free_y"}), lambda: pt()+facet_wrap("g", scales="free_y"))
run("facet_scales free_y on grid", lambda: C["facet_scales"](fg(), {"scales":"free_y"}), lambda: pt()+facet_grid(rows="g", cols="g", scales="free_y"))
run("facet_scales free on wrap", lambda: C["facet_scales"](fw(), {"scales":"free"}), lambda: pt()+facet_wrap("g", scales="free"))
run("facet_space free_x", lambda: C["facet_space"](fg(), {"space":"free_x"}), lambda: pt()+facet_grid(rows="g", cols="g", space="free_x"))
run("facet_space free_x scales fixed", lambda: C["facet_space"](pt()+facet_grid(rows="g", cols="g",scales="free_x"), {"space":"free_x"}), lambda: pt()+facet_grid(rows="g", cols="g", scales="free_x",space="free_x"))
run("facet_margins", lambda: C["facet_margins"](fg(), {"margins":True}), lambda: pt()+facet_grid(rows="g", cols="g", margins=True))
run("facet_labeller", lambda: C["facet_labeller"](fw(), {"labeller":"label_both"}), lambda: pt()+facet_wrap("g", labeller="label_both"))
run("facet_labeller grid", lambda: C["facet_labeller"](fg(), {"labeller":"label_both"}), lambda: pt()+facet_grid(rows="g",cols="g", labeller="label_both"))
