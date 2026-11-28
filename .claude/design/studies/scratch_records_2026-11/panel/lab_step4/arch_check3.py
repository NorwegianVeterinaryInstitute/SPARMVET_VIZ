from utils.recipe_loader import load_recipe
from pathlib import Path
p = Path("config/data_analysis_recipes/templates/simple_template.yaml")
rec, problems = load_recipe(p)
print("problems:", [str(x)[:80] for x in problems][:3])
for sid, s in rec["data_schemas"].items():
    print(sid, "null_values", s.get("null_values"), "strip", s.get("strip"), "src", s.get("source"))
    for f, d in list(s["input_fields"].items())[:5]:
        print("  ", f, d)
