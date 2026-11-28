"""Drive the real export_bundle_download generator headless (no Shiny session). Scratch for check 4b."""
import asyncio, io, os, sys, zipfile, shutil, types
from pathlib import Path
from shiny import reactive, render
import app.handlers.export_handlers as eh
import app.modules.notification_utils as nu
from app.modules.orchestrator import DataOrchestrator
from app.modules.cache_keys import load_data_analysis_recipe
from app.modules.t3_audit_engine import filter_rows_from_nodes
from viz_factory import VizFactory

RECIPE = Path(os.environ.get("SPV_RECIPE", "config/data_analysis_recipes/pipelines/1_test_data_ST22_dummy.yaml"))
RID = RECIPE.stem
NOTES = []

class V:
    def __init__(self, v): self.v = v
    def get(self): return self.v
    def set(self, v): self.v = v

class FakeBL:
    def __init__(self, user_data):
        self.user_data = Path(user_data)
        self.available_data_analysis_recipes = {RID: RECIPE}
        self.rejected_data_analysis_recipes = {}
        self.data_analysis_recipes_dir = RECIPE.parent
    def get_location(self, k):
        return {"user_data": self.user_data, "raw_data": Path("assets/test_data"),
                "data_analysis_recipes": RECIPE.parent}[k]
    def is_enabled(self, f): return True
    def get_default_data_analysis_recipe(self): return RID
    def get_imports_dir(self): return self.user_data / "_imports"

def capture():
    holder = {}
    def dl(**kw):
        def deco(fn): holder["fn"] = fn; return fn
        return deco
    render.download = dl
    render.ui = lambda f: f
    reactive.Effect = lambda f: f
    reactive.event = lambda *a, **k: (lambda f: f)
    nu.make_notifier = lambda log=None: (lambda msg, type="message", duration=5: NOTES.append((type, str(msg))))
    return holder

def make(user_data, nodes_by_plot, *, inputs=None, view_keys_override=None, subtab=""):
    holder = capture()
    bl = FakeBL(user_data)
    orch = DataOrchestrator(RECIPE.parent, Path("assets/test_data"), data_lookup="data_analysis_recipe_paths",
                            imports_dir=bl.get_imports_dir())
    cfg = load_data_analysis_recipe(RECIPE).config
    state = V({"t3_audit_steps_by_plot": nodes_by_plot, "t3_plot_overrides": {}})
    ins = {"export_user_name": "chk", "export_scope": "global", "export_include_reproducibility": False,
           "export_plot_format": "png", "export_report_format": "html", "data_analysis_recipe_id": RID}
    ins.update(inputs or {})
    safe_input = lambda input, key, default=None: ins.get(key, default)
    vk = (lambda: view_keys_override) if view_keys_override is not None else (lambda: orch.compute_data_analysis_recipe_keys(RID))
    sub = lambda pid=None: filter_rows_from_nodes(list((state.get().get("t3_audit_steps_by_plot") or {}).get(pid, [])))
    def drops(pid=None):
        return [n["params"]["column"] for n in (state.get().get("t3_audit_steps_by_plot") or {}).get(pid, [])
                if n.get("node_type") == "drop_column"]
    from unittest.mock import MagicMock
    eh.define_export_server(MagicMock(), MagicMock(), MagicMock(), bootloader=bl, orchestrator=orch,
        viz_factory=VizFactory(), current_app_features=V("developer"), active_cfg=lambda: cfg,
        tier1_anchor=lambda: None, tier_toggle=V("T2"), home_state=state, safe_input=safe_input,
        active_home_subtab=V(subtab), notification_log=None, session_processing_issues=V([]),
        t3_filter_rows=sub, t3_drop_columns=drops, view_keys=vk)
    return holder["fn"], orch, cfg, bl

def run(fn):
    async def go():
        out = b""
        async for chunk in fn(): out += chunk
        return out
    return asyncio.run(go())

def node(nid, ntype, params, reason="r"):
    return {"node_type": ntype, "id": nid, "active": True, "reason": reason, "created_at": "2026-11-16T10:00:00",
            "plot_scope": "x", "params": params}
