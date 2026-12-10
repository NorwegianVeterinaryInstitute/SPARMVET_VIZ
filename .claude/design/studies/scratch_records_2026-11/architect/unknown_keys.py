"""Does the validator notice: an unknown top-level key, an unknown step parameter, a forked T3 collection? (scratch)"""
import copy, tempfile, contextlib, io
from pathlib import Path
import yaml
from utils.config_loader import ConfigManager
from app.modules.data_analysis_recipe_validator import validate_data_analysis_recipe
from blueprint_arch.t3_translator import build_mode2_recipe

R = Path("config/data_analysis_recipes/pipelines")
raw = ConfigManager(str(R / "1_test_data_ST22_dummy.yaml")).raw_config
base = copy.deepcopy(raw); base.pop("plots", None)

def check(label, cfg):
    d = Path(tempfile.mkdtemp()); f = d / f"{cfg['id']}.yaml"
    f.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            probs = validate_data_analysis_recipe(f)
        except BaseException as e:
            probs = [f"EXCEPTION {type(e).__name__}: {e}"]
    print(f"RESULT {label}: {len(probs)} problem(s)", [str(p)[:110] for p in probs[:2]])

check("baseline (dumped ST22 recipe)", base)
c = copy.deepcopy(base); c["entity"] = {"noun": "sample"}; check("unknown top-level key 'entity'", c)
c = copy.deepcopy(base); c["entitty_typo"] = 1; check("typo top-level key", c)
c = copy.deepcopy(base)
j = c["joins"]["MLST_with_metadata"]; steps = j["steps"]; steps["tier2"] = list(steps["tier2"]) + [{"action": "filter_ne", "column": "era", "value": "Early", "na": "keep", "nonsense_param": 1}]
check("unknown step parameters (na, nonsense_param)", c)
node = {"node_type": "filter_row", "id": "n1", "reason": "x", "params": {"column": "country", "op": "ne", "value": "Norway", "dtype": "categorical"}}
forked, skipped = build_mode2_recipe(raw, {"mlst_bar": [node]}); forked["id"] = "forked_check"
check("forked T3 recipe (as the export writes it)", forked)
