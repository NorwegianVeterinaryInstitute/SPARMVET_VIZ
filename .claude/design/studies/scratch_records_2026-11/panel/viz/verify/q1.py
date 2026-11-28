import glob, os
from pathlib import Path
from utils.recipe_loader import check_recipe_file
from app.modules.data_analysis_recipe_validator import checker_catalogs
from app.modules.gallery_examples import recipe_catalogs
H=checker_catalogs(); F=recipe_catalogs()
files=[(f,"run") for d in ("pipelines","templates","retest","experimental") for f in sorted(glob.glob(f"config/data_analysis_recipes/{d}/*.yaml"))]
files+=[(f,"gallery") for f in sorted(glob.glob("assets/gallery_data/*/data_analysis_recipe.yaml"))]
nrec=0;tot=0;bad=0
for f,prof in files:
    stem=Path(f).parent.name if prof=="gallery" else Path(f).stem
    a=check_recipe_file(f,prof,catalogs=H,file_stem=stem); b=check_recipe_file(f,prof,catalogs=F,file_stem=stem)
    ta={p.text() for p in a.errors}; new=[p for p in b.errors if p.text() not in ta]
    tot+=1; bad+=bool(a.errors)
    if new:
        nrec+=1
        for p in new: print(f"{f} [{prof}] NEW: [{p.code}] {p.path} : {p.message}")
print("recipes",tot,"already-with-errors(HOME cat.)",bad,"with new errors",nrec)
