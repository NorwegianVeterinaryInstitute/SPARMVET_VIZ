"""The right panel of Audit mode per tier (`app/modules/audit_tiers.py`; ledger D-0779): which tiers the item shown has, and the recipe's own steps of each, on the real demo recipe.

Mutation index (each seen failing): MUTATION K1 `tiers_of` gives a table shown at T1 the tier 2 too; MUTATION K2 `recipe_lines` reads the tier 1 for the tier 2.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_audit_tiers.py -q

# @deps
# consumes: app/modules/audit_tiers.py, app/modules/cache_keys.py (load_data_analysis_recipe)
# doc: .claude/knowledge/decision_ledger.md (D-0779)
# @end_deps
"""
from pathlib import Path

import pytest

from app.modules.audit_tiers import recipe_lines, tier_title, tiers_of
from app.modules.cache_keys import load_data_analysis_recipe


@pytest.fixture(scope="module")
def raw():
    return load_data_analysis_recipe(Path(__file__).resolve().parents[2] / "config" / "data_analysis_recipes" / "pipelines" / "1_test_data_ST22_dummy.yaml").raw


def test_a_table_shown_at_tier_1_has_its_tier_1_only_and_at_tier_2_the_tiers_1_and_2():
    assert tiers_of("T1:ResFinder", "", None) == ("ResFinder", ("T1",))
    assert tiers_of("T2:ResFinder", "", None) == ("ResFinder", ("T1", "T2"))


def test_a_plot_shown_has_the_tiers_of_the_table_it_reads_and_its_own_tier_3_and_nothing_shown_has_none():
    assert tiers_of("", "amr_heatmap", "AMR_Profile_Joint") == ("AMR_Profile_Joint", ("T1", "T2", "T3"))
    assert tiers_of("", "", None) == (None, ())
    assert tiers_of("T1:X", "some_plot", "Y") == ("X", ("T1",)), "a table shown wins over the plot that was open"


def test_the_titles_count_the_recipe_and_the_audit_steps():
    assert tier_title("T1", 3, 1) == "Tier 1 (3 recipe steps, 1 audit step)"
    assert tier_title("T3", 0, 0) == "Tier 3 (the plot) (0 recipe steps, 0 audit steps)"


def test_the_recipe_lines_of_a_tier_are_the_recipes_own_steps(raw):
    lines = recipe_lines(raw, "T1", "ResFinder", "")
    assert lines, "the demo's ResFinder has tier 1 steps"
    assert all(": " in line for line in lines)
    assert recipe_lines(raw, "T1", "ResFinder", "") != recipe_lines(raw, "T2", "ResFinder", "") or recipe_lines(raw, "T2", "ResFinder", "") == [], "MUTATION K2: the tier 2 is not the tier 1"


def test_an_unknown_table_a_missing_table_or_a_plot_without_tier_3_give_no_line(raw):
    assert recipe_lines(raw, "T1", "NoSuchTable", "") == []
    assert recipe_lines(raw, "T1", None, "") == []
    assert recipe_lines(raw, "T3", None, "") == []
    assert recipe_lines(raw, "T3", "ResFinder", "no_such_plot") == []
