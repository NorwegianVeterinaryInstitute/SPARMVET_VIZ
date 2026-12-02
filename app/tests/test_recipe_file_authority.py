"""`DataOrchestrator.recipe_file` is the ONE authority for which recipe file a view runs (session register slice S6b; D-0721).

A view that runs a restored session on its kept copy of the recipe must not have a reader that still opens the recipe on disk. This test reads the source of `app/` (no import, no run) and
fails when a file other than the ones listed builds the path of a recipe by itself or loads a recipe from a path that did not come from `recipe_file`.

Why a reading of the source and not only behaviour tests: a reader that was missed gives a right answer while no session runs on a copy, so only a test that looks at the source can see it.
Each allowed place has its reason; adding a place here is a decision to be argued in the review, not a way to make the test pass.

Mutation index: M9 `audit_view.py` builds the path from `data_analysis_recipes_dir` again -> test_no_reader_builds_the_path_of_a_recipe_itself

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_recipe_file_authority.py -q
"""
from __future__ import annotations

import re
from pathlib import Path

APP = Path(__file__).resolve().parents[1]

# files that may name the recipes folder, with the reason
FOLDER_ALLOWED = {
    "modules/orchestrator.py": "defines recipe_file and recipe_disk_file",
    "src/bootloader.py": "finds the recipes on disk at start (the gate of the recipes on disk)",
    "src/server.py": "hands the folder to the orchestrator it makes",
    "modules/bundle_importer.py": "writes the recipe of an imported bundle on disk",
}
# `get_location("data_analysis_recipes")` is the same folder: allowed where the folder (not a recipe file of a view) is the point
LOCATION_ALLOWED = {
    "src/bootloader.py", "src/server.py", "handlers/ingestion_handlers.py", "handlers/recipe_gate_handlers.py", "handlers/home_theater.py",
}
# `load_data_analysis_recipe(<argument>)`: the argument must come from `recipe_file` / `run`, except in these places (the recipe on disk is the point there)
LOAD_ALLOWED = {
    "handlers/home_theater.py": "the slots of the plots at start, from every recipe on disk (the copy's own plots are added by `_plot_slots_follow_recipe`)",
    "modules/recipe_snapshot.py": "reads the recipe on disk to keep a copy of it and to compare with it",
    "modules/recipe_run.py": "reads the recipe on disk for its hash, and the copy it wrote",
    "modules/session_manager.py": "the hash of a recipe path it is handed",
    "modules/data_analysis_recipe_validator.py": "validates a path it is handed (BLUEPRINT's Validate and the gate)",
    "src/bootloader.py": "the gate of the recipes on disk",
    "handlers/recipe_gate_handlers.py": "`load` is a parameter: the caller gives the path (the copy when there is a run)",
    "modules/gallery_examples.py": "the Gallery examples are not recipes of a view",
    "modules/cache_keys.py": "defines it",
}


def _sources():
    for path in sorted(APP.rglob("*.py")):
        rel = path.relative_to(APP).as_posix()
        if rel.startswith("tests/") or "/tests/" in rel:
            continue
        yield rel, path.read_text(encoding="utf-8").splitlines()


def _code(line: str) -> str:
    return line.split("#", 1)[0]


def test_no_reader_builds_the_path_of_a_recipe_itself():
    bad = []
    for rel, lines in _sources():
        if rel in FOLDER_ALLOWED:
            continue
        for number, line in enumerate(lines, 1):
            code = _code(line)
            if "data_analysis_recipes_dir" in code:                       # MUTATION M9 fails here
                bad.append(f"app/{rel}:{number}: {line.strip()}")
    assert not bad, "a reader opens the recipe on disk while a session may run on its copy; ask `orchestrator.recipe_file(recipe_id)`:\n" + "\n".join(bad)


def test_no_reader_names_the_recipes_folder_by_location():
    bad = []
    for rel, lines in _sources():
        if rel in LOCATION_ALLOWED:
            continue
        for number, line in enumerate(lines, 1):
            if re.search(r'get_location\("data_analysis_recipes"\)', _code(line)):
                bad.append(f"app/{rel}:{number}: {line.strip()}")
    assert not bad, "\n".join(bad)


def test_every_load_of_a_recipe_takes_its_path_from_recipe_file():
    bad = []
    pattern = re.compile(r"(?<![A-Za-z_])load_data_analysis_recipe\(([^)]*)\)")
    for rel, lines in _sources():
        if rel in LOAD_ALLOWED:
            continue
        for number, line in enumerate(lines, 1):
            code = _code(line)
            if "def load_data_analysis_recipe" in code or "import " in code:
                continue
            for argument in pattern.findall(code):
                came_from_recipe_file = "recipe_file(" in argument or (rel == "modules/orchestrator.py" and argument.strip() in {"data_analysis_recipe_path", "path"})
                if not came_from_recipe_file:
                    bad.append(f"app/{rel}:{number}: {line.strip()}")
    assert not bad, "\n".join(bad)


def test_the_orchestrator_has_no_other_way_to_a_recipe_file():
    text = (APP / "modules" / "orchestrator.py").read_text(encoding="utf-8")
    assert text.count("data_analysis_recipes_dir /") == 2, "only recipe_file and recipe_disk_file build the path"
