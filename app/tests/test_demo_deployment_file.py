"""The deployment file of the December 2026 demo (202612_demo_deployment.yaml) is valid and starts the app.

It names no default recipe and no default data (the recipe is chosen and the data uploaded during the demo), its user place is
the simulated user directory USER_DIRECTORY (git-ignored, so not in a fresh clone), and its recipe folder is the shipped one (the owner moves her recipe there).
The file itself is never started from the repository: a copy whose user places point at a temporary folder is, so that the test
passes on a fresh clone and never reads or writes USER_DIRECTORY.
"""
from pathlib import Path

import pytest
import yaml

from app.modules.renamed_keys import (REMOVED_DEPLOYMENT_KEYS, RENAMED_BANNER_KEYS, RENAMED_DEPLOYMENT_KEYS,
                                      RENAMED_LOCATION_KEYS)
from app.src.bootloader import Bootloader

REPO = Path(__file__).resolve().parents[2]
DEMO = REPO / "testing" / "deployments" / "202612_demo_deployment.yaml"
LISTED = "listed_data_analysis_recipes:\n  - 1_test_data_ST22_dummy\n  - figshare_integration\n  - cgmlst_hamming\n"      # the list of the shipped demo deployment
LOCATIONS = {"raw_data", "data_analysis_recipes", "user_data", "gallery"}


@pytest.fixture(autouse=True)
def start_from_repo(monkeypatch):
    for var in ("SPARMVET_DEPLOYMENT", "SPARMVET_APP_FEATURES", "SPARMVET_DATA_ANALYSIS_RECIPE"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.chdir(REPO)


def _config(path=DEMO):
    return yaml.safe_load(path.read_text())


def _known_top_level_keys():
    keys = set()
    for path in [*(REPO / "config" / "deployment").glob("*/*.yaml"), *(REPO / "testing" / "deployments").glob("*.yaml")]:
        if path != DEMO:
            keys |= set(yaml.safe_load(path.read_text()) or {})
    keys.add("app_features_override")        # read by the bootloader (the flags a deployment locks); the demo locks Blueprint and Test Lab off
    keys.add("listed_data_analysis_recipes")  # the recipes HOME offers (D-0872, PROVISIONAL key)
    return keys


def _copy_with_temp_places(tmp_path, text=None):
    """A copy of the demo file whose user directory is in tmp_path (nothing of the repository's USER_DIRECTORY is touched)."""
    user = tmp_path / "user"
    user.mkdir(exist_ok=True)
    text = DEMO.read_text() if text is None else text
    text = text.replace('"USER_DIRECTORY/"', f'"{user}/"')
    copy = tmp_path / "demo.yaml"
    copy.write_text(text)
    return copy, user


def test_the_file_is_where_the_demo_deployments_are_and_has_the_required_keys():
    data = _config()
    assert set(data["locations"]) == LOCATIONS
    assert data["deployment_type"] == "filesystem"
    assert data["locations"]["user_data"] == "USER_DIRECTORY/"
    assert not Path(data["locations"]["user_data"]).is_absolute()


def test_it_has_no_retired_key_and_no_unknown_key():
    data = _config()
    retired = set(RENAMED_DEPLOYMENT_KEYS) | set(REMOVED_DEPLOYMENT_KEYS)
    assert not (retired & set(data))
    assert not (set(RENAMED_LOCATION_KEYS) & set(data["locations"]))
    assert not (set(RENAMED_BANNER_KEYS) & set((data.get("branding") or {}).get("banner") or {}))
    assert set(data) <= _known_top_level_keys(), sorted(set(data) - _known_top_level_keys())


def test_it_names_no_default_recipe_and_its_app_features_exist():
    data = _config()
    assert "default_data_analysis_recipe" not in data
    assert (REPO / "config" / "app_features" / f"{data['default_app_features']}.yaml").exists()


def test_its_recipe_folder_is_the_shipped_one():
    folder = REPO / _config()["locations"]["data_analysis_recipes"]
    assert folder.is_dir()
    assert folder == REPO / "testing" / "recipes"  # every recipe there is checked by test_every_recipe_follows_the_spec.py


def test_it_starts_with_no_default_recipe_and_opens_none_until_the_user_chooses(tmp_path, monkeypatch):
    copy, user = _copy_with_temp_places(tmp_path)
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    b = Bootloader()
    assert b.app_features == "developer"
    assert b.get_location("user_data") == user
    assert b.available_data_analysis_recipes
    assert b.get_default_data_analysis_recipe() is None          # D2: the selector is visible and nothing is named
    assert b.recipe_named is False
    assert list(b.recipe_selector_choices(["x"])) == ["", "x"]    # the empty choice with its prompt comes first


def test_a_recipe_without_its_data_is_listed_and_its_missing_files_are_named_with_this_file(tmp_path, monkeypatch):
    """D-0760, D-0764: the demo deployment holds a recipe whose data is uploaded during the demo; it must be selectable, not unlisted."""
    recipes = tmp_path / "recipes"
    recipes.mkdir()
    source = REPO / "testing" / "recipes"
    for item in source.glob("1_test_data_ST22_dummy*"):
        if item.is_dir():
            import shutil
            shutil.copytree(item, recipes / item.name)
        else:
            (recipes / item.name).write_text(item.read_text().replace("testing/data", "NO_SUCH_PLACE/data"))
    for item in recipes.rglob("*.yaml"):
        item.write_text(item.read_text().replace("testing/data", "NO_SUCH_PLACE/data"))
    text = DEMO.read_text().replace('"testing/recipes/"', f'"{recipes}/"')
    # only the one recipe is copied here, so only it is listed (the shipped list also names figshare_integration and cgmlst_hamming)
    text = text.replace(LISTED, "listed_data_analysis_recipes:\n  - 1_test_data_ST22_dummy\n")
    assert "cgmlst_hamming" not in text
    copy, _ = _copy_with_temp_places(tmp_path, text)
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    b = Bootloader()
    assert list(b.available_data_analysis_recipes) == ["1_test_data_ST22_dummy"]
    assert b.rejected_data_analysis_recipes == {}
    status = b.data_status("1_test_data_ST22_dummy")
    assert status.missing and all("is not there" in p for p in status.missing) and status.wrong == ()
    assert b.get_default_data_analysis_recipe() is None          # and HOME still opens with none chosen


def test_a_retired_key_in_a_copy_is_refused(tmp_path, monkeypatch):
    """The test can fail: the same file with a retired key does not start."""
    copy, _ = _copy_with_temp_places(tmp_path, DEMO.read_text() + '\ndeployment_name: "old"\n')
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    with pytest.raises(SystemExit):
        Bootloader()
    assert "deployment_name" in (set(REMOVED_DEPLOYMENT_KEYS) | set(RENAMED_DEPLOYMENT_KEYS))


def test_its_branding_is_the_default_one(tmp_path, monkeypatch):
    """It sets no branding: the default stylesheet and no banner, no contact (checked on the copy that starts)."""
    copy, _ = _copy_with_temp_places(tmp_path)
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    b = Bootloader()
    assert "branding" not in _config()
    assert b.get_ui_banner() is None and b.get_contact() is None
    assert b.show_recipe_name() is True


def test_it_offers_the_demo_recipe_and_hides_the_recipes_made_only_for_tests(tmp_path, monkeypatch):
    """D-0872: the list of the deployment hides the test-only recipes; the demo recipe stays offered."""
    copy, _ = _copy_with_temp_places(tmp_path)
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    b = Bootloader()
    assert set(b.available_data_analysis_recipes) == {"1_test_data_ST22_dummy", "figshare_integration", "cgmlst_hamming"}      # Eve: the demo lists these three
    assert not {"3_test_no_joins", "stress_test_master"} & set(b.available_data_analysis_recipes)


def test_without_the_list_every_recipe_of_the_folder_is_offered(tmp_path, monkeypatch):
    """The test can fail: the same file without the key offers the test-only recipes again."""
    text = DEMO.read_text().replace(LISTED, "")
    assert "listed_data_analysis_recipes:" not in text
    copy, _ = _copy_with_temp_places(tmp_path, text)
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    b = Bootloader()
    assert {"3_test_no_joins", "stress_test_master"} <= set(b.available_data_analysis_recipes)


def test_a_listed_recipe_that_is_not_in_the_folder_is_refused_in_plain_words(tmp_path, monkeypatch, capsys):
    text = DEMO.read_text().replace("  - 1_test_data_ST22_dummy\n", "  - 1_test_data_ST22_dummy\n  - no_such_recipe\n")
    copy, _ = _copy_with_temp_places(tmp_path, text)
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    with pytest.raises(SystemExit):
        Bootloader()
    captured = capsys.readouterr()
    assert "no_such_recipe" in captured.out + captured.err


def test_a_list_that_is_not_a_list_is_refused(tmp_path, monkeypatch):
    text = DEMO.read_text().replace("listed_data_analysis_recipes:\n  - 1_test_data_ST22_dummy\n", "listed_data_analysis_recipes: 1_test_data_ST22_dummy\n")
    copy, _ = _copy_with_temp_places(tmp_path, text)
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    with pytest.raises(SystemExit):
        Bootloader()


def test_a_named_default_that_exists_but_is_not_listed_says_so(tmp_path, monkeypatch, capsys):
    """D-0872: the stop says the recipe exists and the list leaves it out, and what to do; it does not say "not found"."""
    copy, _ = _copy_with_temp_places(tmp_path)
    monkeypatch.setenv("SPARMVET_DEPLOYMENT", str(copy))
    monkeypatch.setenv("SPARMVET_DATA_ANALYSIS_RECIPE", "3_test_no_joins")
    with pytest.raises(SystemExit):
        Bootloader()
    captured = capsys.readouterr()
    text = captured.out + captured.err
    assert "does not include it" in text and "listed_data_analysis_recipes" in text
    assert "was not found" not in text
