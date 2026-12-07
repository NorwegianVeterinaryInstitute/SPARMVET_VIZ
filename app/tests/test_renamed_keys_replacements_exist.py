"""The replacements that renamed_keys.py names must be names that exist now.

Covers: every replacement that is a bare identifier (a key, flag, panel type, file name or
variable) is found in the code, the config files or the shipped app features files, and the
old deployment keys `prefer_discovery` and `data_lookup` point at the pipeline data file (W5, W6: nothing
looks for a file by the table id, D-0968). It cannot check a replacement written as a sentence (for example
"branding.banner in the deployment file").
"""
import re
from pathlib import Path

import pytest

from app.modules import renamed_keys as rk

ROOT = Path(__file__).resolve().parents[2]
SEARCHED = [p for d in ("app", "config", "libs") for p in (ROOT / d).rglob("*")
            if p.suffix in {".py", ".yaml"} and "tests" not in p.parts]
CORPUS = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in SEARCHED)

TABLES = [rk.RENAMED_DEPLOYMENT_KEYS, rk.RENAMED_LOCATION_KEYS, rk.RENAMED_APP_FEATURES_KEYS,
          rk.RENAMED_FLAG_KEYS, rk.RENAMED_APP_FEATURES_NAMES, rk.RENAMED_PANEL_TYPES,
          rk.RENAMED_SESSION_KEYS, rk.RENAMED_ENV_VARS]
BARE = [new for t in TABLES for new in t.values() if new and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", new)]


@pytest.mark.parametrize("name", sorted(set(BARE)))
def test_a_bare_replacement_exists_in_the_project(name):
    last = name.split(".")[-1]
    assert last in CORPUS, f"renamed_keys.py names {name!r} as the new name, but it is found nowhere"


def test_the_old_lookup_keys_point_at_the_pipeline_data_file():
    """W5 (D-0968): `data_lookup` is removed (there are no choices of a lookup any more) and `prefer_discovery` is renamed to `pipeline_data`; both name the file a
    pipeline writes, which the code reads."""
    assert rk.RENAMED_DEPLOYMENT_KEYS["prefer_discovery"].split()[0] == "pipeline_data"
    assert "pipeline_data" in rk.REMOVED_DEPLOYMENT_KEYS["data_lookup"]
    assert "pipeline_data" in CORPUS and "DATA_LOOKUP_CHOICES" not in CORPUS
