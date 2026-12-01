"""The ten synthetic Gallery data files are made again, byte for byte, by one script."""
import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
GALLERY = ROOT / "assets" / "gallery_data"
_spec = importlib.util.spec_from_file_location("gallery_synthetic_data", ROOT / "assets" / "scripts" / "gallery_synthetic_data.py")
gsd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gsd)


def _make(tmp_path, names):
    for n in names:
        (tmp_path / n).mkdir()
    assert gsd.main(["--out", str(tmp_path)] + [a for n in names for a in ("--only", n)]) == 0


@pytest.mark.parametrize("name", sorted(gsd.MAKERS))
def test_script_reproduces_committed_file(tmp_path, name):
    _make(tmp_path, [name])
    assert (tmp_path / name / "example_data.tsv").read_bytes() == (GALLERY / name / "example_data.tsv").read_bytes()


def test_missing_folder_is_refused(tmp_path):
    assert gsd.main(["--out", str(tmp_path), "--only", "ecdf"]) == 1


def test_every_meta_names_the_script():
    for name in gsd.MAKERS:
        assert "gallery_synthetic_data.py" in (GALLERY / name / "example_meta.md").read_text(), name
