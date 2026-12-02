"""The check that no two recipes share an id (`assets/scripts/check_recipe_ids.py`; D-0923, option a): the rule on small made-up files, the failure case, the real tree.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_check_recipe_ids.py -q
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "assets" / "scripts" / "check_recipe_ids.py"
_spec = importlib.util.spec_from_file_location("check_recipe_ids", SCRIPT)
cri = importlib.util.module_from_spec(_spec)
sys.modules["check_recipe_ids"] = cri
_spec.loader.exec_module(cri)


def put(folder: Path, name: str, text: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")


def test_unique_ids_pass(tmp_path, capsys):
    put(tmp_path / "a", "one.yaml", "id: one\n")
    put(tmp_path / "b", "two.yaml", "id: two\n")
    assert cri.main([str(tmp_path / "a"), str(tmp_path / "b")]) == 0
    assert "OK" in capsys.readouterr().out


def test_the_same_id_in_two_folders_is_refused_and_both_files_are_named(tmp_path, capsys):
    put(tmp_path / "a", "same.yaml", "id: same\n")
    put(tmp_path / "b", "same.yaml", "id: same\n")
    assert cri.main([str(tmp_path / "a"), str(tmp_path / "b")]) == 1
    out = capsys.readouterr().out
    assert "'same'" in out and str(tmp_path / "a" / "same.yaml") in out and str(tmp_path / "b" / "same.yaml") in out


def test_the_id_key_decides_not_the_file_name(tmp_path):
    put(tmp_path / "a", "x.yaml", "id: shared\n")
    put(tmp_path / "b", "y.yaml", "id: shared\n")
    duplicated, _ = cri.check([tmp_path / "a", tmp_path / "b"])
    assert list(duplicated) == ["shared"]


def test_a_file_without_an_id_key_uses_its_file_name(tmp_path):
    put(tmp_path / "a", "same.yaml", "info: {}\n")
    put(tmp_path / "b", "same.yaml", "id: same\n")
    assert list(cri.check([tmp_path / "a", tmp_path / "b"])[0]) == ["same"]


def test_sub_folders_are_fragments_not_recipes(tmp_path):
    put(tmp_path / "a", "r.yaml", "id: r\n")
    put(tmp_path / "a" / "r", "r.yaml", "steps: []\n")
    assert cri.check([tmp_path / "a"]) == ({}, [])


def test_a_file_that_cannot_be_read_is_reported_never_skipped(tmp_path, capsys):
    put(tmp_path / "a", "bad.yaml", "id: [unclosed\n")
    assert cri.main([str(tmp_path / "a")]) == 1
    assert "bad.yaml" in capsys.readouterr().out


def test_an_empty_folder_passes_and_a_missing_folder_is_a_wrong_argument(tmp_path):
    (tmp_path / "empty").mkdir()
    assert cri.main([str(tmp_path / "empty")]) == 0
    assert cri.main([str(tmp_path / "nope")]) == 2


def test_help_runs_and_no_folder_is_refused():
    ok = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert ok.returncode == 0 and "D-0923" in ok.stdout
    assert subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True).returncode == 2


def test_the_recipe_folders_of_the_repository_have_unique_ids():
    folders = [p for p in (ROOT / "testing" / "recipes").iterdir() if p.is_dir() and any(p.glob("*.yaml"))] + [ROOT / "testing" / "recipes"]
    duplicated, unreadable = cri.check(folders)
    assert not duplicated and not unreadable
