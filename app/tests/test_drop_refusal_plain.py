"""A refused column drop says why in one short sentence the user can read (demo walk 2026-12-05, finding 7; D-0861, D-0782 point b, D-0358, D-0460).

# @deps
# consumes: libs/utils/src/utils/key_drop.py (DropGate.plain_refusal, problem, later_use_problem), app/tests/test_audit_view.py (World)
# consumed_by: -
# doc: .claude/knowledge/decision_ledger.md (D-0861, D-0782, D-0358, D-0460), .claude/rules/ui_implementation_contract.md#2
# @end_deps

What the design expects (stated before the run, D-0561), on the demo `1_test_data_ST22_dummy` with its real plan book:
- the refusal is the same DECISION as before (a drop is refused by `plain_refusal` exactly when `problem` or `later_use_problem` refuses it): only the words changed;
- the words name the column, the table and its tier, the tables and plots by the names the user sees, and carry no node id (`T1:ST22_Anchor`) and no step number ("step 8 of");
- the sentence is one sentence, short (the old one was several hundred characters and listed every join step);
- the counts of the walk: at the ResFinder table (tier 1) 7 columns, 6 refused with a real reason (1 join key, 5 read by a later step or drawn by a plot), 1 not refused;
- a plot that draws the column is named; a join key names the tables whose join needs it.

Mutation index (each seen failing): MUTATION P1 `plain_refusal` returns None for a certain join need; MUTATION P2 the sentence is built with the node id instead of the shown name.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_drop_refusal_plain.py -q
"""
import re

import pytest

from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.tests.test_audit_view import World
from utils import key_drop
from utils.lineage_data import lineage_of

NODE_ID = re.compile(r"\bT[123]:\w")
STEP_NUMBER = re.compile(r"\bstep \d+ of\b")


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    made = World(tmp_path_factory.mktemp("plain_refusal"))
    made.lineage = lineage_of(made.loaded.raw, made.plans)
    made.gate = key_drop.DropGate(made.loaded.raw, made.plans)
    yield made
    clear_data_analysis_recipe_cache()


def columns_at(world, place):
    return [name for name, _ in world.lineage.node(place).columns]


def old_refusal(world, place, column):
    return world.gate.problem(place, [column]) or world.gate.later_use_problem(place, [column])


@pytest.mark.parametrize("place", ["T1:ResFinder", "T1:ST22_Anchor", "T2:ST22_Anchor", "T3:amr_heatmap", "T1:QA_AMR_per_sample"])
def test_the_same_columns_are_refused_as_before_only_the_words_changed(world, place):
    """The rules of refusal are not changed: for every column of the place `plain_refusal` and the two long sentences agree on whether the drop is refused."""
    for column in columns_at(world, place):
        old, new = old_refusal(world, place, column), world.gate.plain_refusal(place, [column])
        assert (old is None) == (new is None), (place, column, old, new)


def test_at_the_resfinder_table_six_of_seven_columns_are_refused_each_with_a_real_reason(world):
    """The count of the walk: 1 join key, 5 columns a later step reads or a plot draws, 1 free column (the marker of the ids)."""
    place = "T1:ResFinder"
    found = {c: world.gate.plain_refusal(place, [c]) for c in columns_at(world, place)}
    assert len(found) == 7
    refused = {c: s for c, s in found.items() if s}
    assert sorted(set(found) - set(refused)) == ["ResFinder_not_in_original_data"]
    assert "key of a later join" in refused["sample_id"]
    for column in ("gene", "predicted_phenotype", "identity", "overlap", "status"):
        assert "read by a later step" in refused[column], (column, refused[column])
    assert "the plot AMR Heatmap" in refused["gene"] and "the plot Virulence Variants" in refused["status"], "a plot that draws the column is named by its name"


def test_the_words_are_one_short_sentence_with_the_names_the_user_sees(world):
    for place in ("T1:ResFinder", "T1:ST22_Anchor"):
        for column in columns_at(world, place):
            sentence = world.gate.plain_refusal(place, [column])
            if not sentence:
                continue
            assert sentence.startswith(f"Cannot drop {column!r} at ") and sentence.endswith(".") and sentence.count(". ") == 0, sentence
            assert not NODE_ID.search(sentence) and not STEP_NUMBER.search(sentence), f"no node id and no step number: {sentence}"
            assert len(sentence) < 260, (len(sentence), sentence)
            assert len(sentence) < len(old_refusal(world, place, column)), "shorter than the old sentence"


def test_the_table_and_tier_are_named_as_the_lineage_panel_names_them(world):
    assert world.gate.plain_refusal("T1:ResFinder", ["sample_id"]).startswith("Cannot drop 'sample_id' at ResFinder (Table, T1): it is the key of a later join (")


def test_several_columns_are_named_each_with_its_reason(world):
    sentence = world.gate.plain_refusal("T1:ST22_Anchor", ["sample_id", "Selected_Virulence_Genes", "status"])
    assert sentence.startswith("Cannot drop 'sample_id', 'Selected_Virulence_Genes', 'status' at ST22 Anchor (Table, T1): ")
    assert "'Selected_Virulence_Genes' is drawn by the plot Virulence Variants" in sentence and not NODE_ID.search(sentence)


def test_a_column_nothing_reads_is_not_refused_and_a_non_list_is_not_judged(world):
    assert world.gate.plain_refusal("T1:ResFinder", ["ResFinder_not_in_original_data"]) is None
    assert world.gate.plain_refusal("T1:ResFinder", "sample_id") is None
    assert world.gate.plain_refusal("T1:ResFinder", []) is None
    assert world.gate.plain_refusal("T1:no_such_table", ["x"]) is None
