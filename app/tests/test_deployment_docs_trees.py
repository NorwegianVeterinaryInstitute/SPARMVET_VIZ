"""The folder trees of the deployment documentation (`docs/deployment/_tester_guide.md` for the zip, `docs/deployment/container.qmd` for the container) name only folders and files that exist:
a name in the zip tree must be a destination of `release/profile.toml` (or a file the build adds at the top, or a folder the app makes: `app.modules.app_root.FOLDERS`, the console log of
`release/launch.py`); a name in the container tree must be a folder the Dockerfile makes or copies. A tree starts after a line `<!-- tree:zip -->` or `<!-- tree:container -->`.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_deployment_docs_trees.py -q
"""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

from app.modules.app_root import APP_ROOT_NAME, FOLDERS

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "deployment" / "_tester_guide.md"
CONTAINER = ROOT / "docs" / "deployment" / "container.qmd"
TOP_FILES_OF_THE_BUILD = {"start.bat", "start.sh", "sparmvet_settings.yaml", "README.txt", "my_data"}      # written or made by the build / the first start, not `[[copy]]` entries of the profile


def tree_paths(text: str, name: str) -> list[str]:
    """The paths of the tree after `<!-- tree:<name> -->`, from the indentation (2 spaces a level); a comment after `#` and a trailing `/` are dropped."""
    block = re.search(rf"<!-- tree:{name} -->\n```\n(.*?)\n```", text, flags=re.S)
    assert block, f"no tree '{name}'"
    stack: list[str] = []
    found: list[str] = []
    for line in block.group(1).splitlines():
        entry = line.split("#")[0].rstrip()
        if not entry.strip():
            continue
        depth = (len(entry) - len(entry.lstrip())) // 2
        stack[depth:] = [entry.strip().rstrip("/")]
        found.append("/".join(stack))
    return found


def profile_destinations() -> set[str]:
    data = tomllib.loads((ROOT / "release" / "profile.toml").read_text(encoding="utf-8"))
    return {entry["dest"] for entry in data["copy"]}


def known_in_zip(path: str) -> bool:
    parts = path.split("/")[1:]                                     # the first name is the top folder `sparmvet`
    if not parts:
        return True
    dests = profile_destinations()
    joined = "/".join(parts)
    if parts[0] in TOP_FILES_OF_THE_BUILD and len(parts) == 1:
        return True
    if parts[0] == "my_data":
        inside = parts[1:]
        if not inside:
            return True
        if inside[0] != APP_ROOT_NAME:
            return False
        rest = inside[1:]
        if not rest:
            return True
        if rest[0] == "logs" and len(rest) == 2:
            from release.launch import CONSOLE_LOG_NAME
            return rest[1] in {CONSOLE_LOG_NAME, "id_logs", "audit_logs"} or FOLDERS.get("id_logs") == f"logs/{rest[1]}"
        return len(rest) == 1 and rest[0] in {value.split("/")[0] for value in FOLDERS.values()}
    return any(d == joined or d.startswith(joined + "/") for d in dests) or (len(parts) == 1 and parts[0] in {d.split("/")[0] for d in dests})


def test_every_name_in_the_zip_tree_exists_in_the_built_layout():
    paths = tree_paths(GUIDE.read_text(encoding="utf-8"), "zip")
    assert len(paths) > 15
    unknown = [p for p in paths if not known_in_zip(p)]
    assert unknown == []


def test_the_zip_tree_lists_the_recipes_the_profile_ships():
    shipped = {Path(d).name for d in profile_destinations() if d.startswith("recipes/")}
    text = "\n".join(tree_paths(GUIDE.read_text(encoding="utf-8"), "zip"))
    assert shipped and all(f"recipes/{name}" in text for name in shipped)


def test_every_name_in_the_container_tree_is_made_by_the_dockerfile_or_the_app():
    dockerfile = (ROOT / "assets" / "containers" / "Dockerfile").read_text(encoding="utf-8")
    paths = tree_paths(CONTAINER.read_text(encoding="utf-8"), "container")
    assert len(paths) > 6
    for path in paths[1:]:                                          # the first is the root `/sparmvet`
        parts = path.split("/")[2:]
        if len(parts) == 1:
            assert f"/sparmvet/{parts[0]}" in dockerfile, path
        elif parts[0] == "my_data":
            assert len(parts) == 1 or parts[1] == APP_ROOT_NAME
            if len(parts) == 3:
                assert parts[2] in {v.split("/")[0] for v in FOLDERS.values()}, path


def test_the_check_can_fail_an_invented_folder_is_not_known():
    assert not known_in_zip("sparmvet/my_data/SPARMVET-VIZ_APP/invented")
    assert not known_in_zip("sparmvet/recipes/not_a_recipe.yaml")
