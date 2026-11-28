import collections, sys
from pathlib import Path
from utils.recipe_loader import check_recipe_file
try:
    from app.modules.data_analysis_recipe_validator import checker_catalogs
    catalogs = checker_catalogs()
except Exception as e:
    print("no catalogs:", type(e).__name__, e); catalogs = None
root = Path(".").resolve()
masters = [p for d in ("config/data_analysis_recipes", "app/tests/equality/recipes") for p in sorted(Path(d).rglob("*.yaml"))
           if "\nid:" in "\n" + p.read_text() and ("data_schemas:" in p.read_text())]
codes = collections.Counter(); n = 0
for p in masters:
    r = check_recipe_file(p, "run", catalogs=catalogs, base=root) if catalogs else check_recipe_file(p, "run")
    es = [x for x in r.problems if x.severity == "E"]
    n += 1
    codes.update(x.code for x in es)
    for x in es[:6]: print(p, x.code, x.path, x.message[:140])
print("masters", n, dict(codes))
codes = collections.Counter(); n = 0
for d in sorted(Path("assets/gallery_data").iterdir()):
    if not (d / "data_analysis_recipe.yaml").exists(): continue
    r = check_recipe_file(d / "data_analysis_recipe.yaml", "gallery", file_stem=d.name, **({"catalogs": catalogs, "base": root} if catalogs else {}))
    es = [x for x in r.problems if x.severity == "E"]; n += 1
    codes.update(x.code for x in es)
    for x in es[:4]: print(d.name, x.code, x.path, x.message[:140])
print("bundles", n, dict(codes))
