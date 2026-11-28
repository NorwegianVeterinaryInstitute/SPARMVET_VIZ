import sys, tempfile, pathlib, yaml
sys.path.insert(0, ".")
from blueprint_arch.new_recipe import new_recipe_draft
from utils.recipe_factory import write_recipe
from utils.config_loader import ConfigManager
d = pathlib.Path(tempfile.mkdtemp(dir="tmpAI/panel/blueprint_step4"))
r = new_recipe_draft("demo_x", "Demo", description="d", author="a", created="2026-11-21")
import inspect
print(inspect.signature(write_recipe))
p = d / "demo_x.yaml"
write_recipe(p, r)
try:
    ConfigManager(str(p)); print("ConfigManager loaded the empty draft")
except BaseException as e:
    print("ConfigManager refused:", type(e).__name__, str(e)[:300])
