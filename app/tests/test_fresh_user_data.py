"""The helper that gives a test its own `user_data` (TEST-ISOLATION-SHARED-FOLDERS).

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_fresh_user_data.py -q
"""
from pathlib import Path

import pytest
import yaml

from app.tests.fresh_user_data import REPO, with_fresh_user_data

SHIPPED = ["testing/deployments/local.yaml", "testing/deployments/pipeline_test.yaml",
           "testing/deployments/demo-vetinst.yaml", "testing/deployments/web-demo.yaml"]


@pytest.mark.parametrize("deployment", SHIPPED)
def test_user_data_is_a_fresh_folder_and_the_rest_of_the_file_is_kept(deployment, tmp_path):
    staged = yaml.safe_load(Path(with_fresh_user_data(deployment, tmp_path)).read_text())
    shipped = yaml.safe_load((REPO / deployment).read_text())
    user = Path(staged["locations"]["user_data"])
    assert user.is_absolute() and tmp_path in user.parents
    assert user.resolve() != (REPO / shipped["locations"]["user_data"]).resolve()
    staged["locations"].pop("user_data")
    shipped["locations"].pop("user_data")
    assert staged == shipped, "only user_data may differ from the shipped file"


def test_two_calls_with_two_folders_do_not_share_user_data(tmp_path):
    a = yaml.safe_load(Path(with_fresh_user_data(SHIPPED[0], tmp_path / "a")).read_text())["locations"]["user_data"]
    b = yaml.safe_load(Path(with_fresh_user_data(SHIPPED[0], tmp_path / "b")).read_text())["locations"]["user_data"]
    assert a != b


@pytest.mark.parametrize("name", ["test_every_app_features_starts", "test_shiny_deployment_branding", "test_shiny_gallery_left_out"])
def test_the_browser_files_that_start_a_shipped_deployment_use_the_helper(name):
    """A browser file that starts the app on a shipped deployment must not point it at the shared folder (the helper is the one way)."""
    source = (REPO / "app" / "tests" / f"{name}.py").read_text()
    assert "with_fresh_user_data(" in source
