"""A source file opened from "Path of the data" to be seen, read-only (HOME-SOURCE-TABLE-READONLY-1; D-0842, D-0860, D-0632): the pure rules of `app/modules/source_view.py` and the
shown-item reader for a `DS:<table>` node.

Design: a source file can be SHOWN (the file as read) and is never a place for a step: Try refuses with one plain sentence, the graph refuses it as a place, and the shown item is not a
node of the lineage drawing.

Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_source_readonly.py -q

Mutation index (each seen failing): MUTATION R1 `_refusal` of audit_place_view stops accepting `DS:`; R2 `try_refusal` returns None; R3 `viewed` gives the tier of the node ("DS") instead of Source.
"""
import polars as pl
import pytest

from app.modules.audit_place_view import AUDIT, SOURCE, Readers, table_for, viewed
from app.modules.audit_shown import band_lines, request_to_show
from app.modules.cache_keys import clear_data_analysis_recipe_cache
from app.modules.source_view import BAND_LINE, TRY_REFUSAL, is_source_place, source_entries, source_name, try_refusal
from app.tests.test_audit_view import World
from utils.lineage_data import lineage_of


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    clear_data_analysis_recipe_cache()
    made = World(tmp_path_factory.mktemp("source_readonly"))
    made.lineage = lineage_of(made.loaded.raw, made.plans)
    yield made
    clear_data_analysis_recipe_cache()


def _readers(world):
    def boom(*_a):
        raise AssertionError("a source file is read through the source reader only")
    return Readers(source=lambda t: pl.LazyFrame({"table": [t]}), tier1=boom, tier2=boom, plot=boom, audited_table=boom, audited_plot=boom)


def test_every_original_table_has_a_source_entry_the_metadata_s_included(world):
    entries = source_entries(world.graph)
    assert entries and all(is_source_place(nid) and nid == f"DS:{name}" for nid, name in entries)
    assert "metadata_schema" in [n for _i, n in entries] or not world.lineage.metadata_table, "the metadata's file can be seen too (it is only seen)"


def test_a_source_file_can_be_shown_and_is_the_file_as_read(world):
    nid, table = source_entries(world.graph)[0]
    outcome = request_to_show(nid, [], world.graph, world.lineage)
    assert outcome.place == nid, outcome.problem
    shown = viewed(AUDIT, "T3", None, None, [nid], world.graph, world.lineage)
    assert shown.tier == SOURCE and shown.table == table and shown.place == nid and not shown.refused
    lf, facts = table_for(shown, _readers(world))
    assert lf.collect()["table"][0] == table, "read through the source reader, no tier, no audit copy"
    assert facts.state == "original" and facts.tier == SOURCE
    lines = band_lines(source_name(table), facts)
    assert BAND_LINE in lines[0] and "No audit step can be written here" in lines[0]


def test_a_source_file_shared_by_two_tables_is_one_entry_per_table_id(world):
    # two tables that read one data file have two source nodes (one per declared table): each is shown by its own id and gives its own table name
    names = [n for _i, n in source_entries(world.graph)]
    assert len(names) == len(set(names))
    for nid, table in source_entries(world.graph):
        assert viewed(AUDIT, "T3", None, None, [nid], world.graph, world.lineage).table == table


def test_a_source_file_is_never_a_place_for_a_step(world):
    nid, _t = source_entries(world.graph)[0]
    assert nid not in world.graph.places()
    assert world.graph.chosen_places_problem([nid]), "the graph refuses a step at the file as read"
    assert nid not in {n.id for n in world.lineage.nodes}, "it is not a node of the lineage drawing"
    assert try_refusal(nid) == TRY_REFUSAL and "No audit step" not in (try_refusal("T1:ResFinder") or "")
    assert "Nothing was tried" in TRY_REFUSAL


@pytest.mark.parametrize("place", ["T1:ResFinder", "T3:amr_heatmap", None, ""])
def test_try_is_not_refused_for_a_table_or_a_plot_or_nothing(place):
    assert try_refusal(place) is None


def test_a_stale_source_id_is_a_plain_sentence(world):
    outcome = request_to_show("DS:NoSuchTable", [], world.graph, world.lineage)
    assert outcome.place is None and "not a place of this recipe" in outcome.problem
