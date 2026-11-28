import sys, copy, json
sys.path[:0]=["."]
from app.modules import cache_keys as ck
import yaml, glob
from utils.config_loader import ConfigManager
import pathlib
p = sorted(glob.glob("config/data_analysis_recipes/pipelines/*.yaml"))
for f in p[:6]:
    try:
        l = ck.load_data_analysis_recipe(f)
    except Exception as e:
        print(f, "ERR", str(e)[:80]); continue
    raw = l.config.raw_config
    a = ck.table_key_parts(raw)
    raw2 = copy.deepcopy(raw)
    raw2.setdefault("info", {})["version"] = "9.9"
    raw2["info"]["description"]="changed"
    b = ck.table_key_parts(raw2)
    same = {k: a[0][k]==b[0][k] for k in a[0]}
    print(pathlib.Path(f).name, "R=", l.data_analysis_recipe_sha256[:12], "info change leaves all table parts equal:", all(same.values()), a[1]==b[1])
