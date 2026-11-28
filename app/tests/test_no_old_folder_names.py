"""Guard: production code spells no old folder name of the user's place (D-0720).

Every writer asks `app_folder` (app/modules/app_root.py). A string that is one of the old folder names, written as a path part in app/, libs/*/src or
assets/scripts, would write beside the app folder again. Allowed places are listed one by one, each with its reason.
"""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OLD_NAMES = ("anchors", "_sessions", "audit_anchors", "_id_logs", "_imports", "_blueprint_drafts")
PATTERN = re.compile(r"""["'](%s)["']""" % "|".join(OLD_NAMES))

# (file relative to the repository, old name): reason
ALLOWED = {
    ("assets/scripts/migrate_display_names.py", "_sessions"):
        "a walk over a recipe root that skips the session folders of earlier versions; it reads, it does not write there",
}


def scan(root: Path) -> list[str]:
    """Return 'file:line: name' for every old folder name written as a string in the production source under `root`."""
    roots = [root / "app", root / "assets" / "scripts", *sorted((root / "libs").glob("*/src"))]
    found = []
    for base in roots:
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.py")):
            rel = path.relative_to(root).as_posix()
            if "/tests/" in f"/{rel}" or "/www/" in rel:
                continue
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for m in PATTERN.finditer(line):
                    if (rel, m.group(1)) not in ALLOWED:
                        found.append(f"{rel}:{n}: {m.group(1)}")
    return found


def test_production_source_names_no_old_folder() -> None:
    found = scan(REPO)
    assert not found, ("An old folder name is written as a path part; ask `app_folder` (app/modules/app_root.py) instead, "
                       "or list the place in ALLOWED with its reason:\n" + "\n".join(found))


def test_the_guard_can_fail(tmp_path: Path) -> None:
    """A planted file with an old name is found; a clean file and an allowed place are not."""
    target = tmp_path / "app" / "modules" / "planted.py"
    target.parent.mkdir(parents=True)
    target.write_text('x = user_data / "anchors"\ny = 1\n', encoding="utf-8")
    assert scan(tmp_path) == ["app/modules/planted.py:1: anchors"]
    target.write_text("x = app_folder(root, 'tables')\n", encoding="utf-8")
    assert scan(tmp_path) == []


def test_every_allowed_place_still_exists_and_needs_the_exception() -> None:
    for (rel, name), reason in ALLOWED.items():
        text = (REPO / rel).read_text(encoding="utf-8")
        assert PATTERN.search(text) and name in text and reason, f"{rel} no longer needs its allowance for {name}: remove it from ALLOWED"
