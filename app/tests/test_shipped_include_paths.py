"""The include list and the sibling map agree on the demo recipe; the demo recipe includes the file of each of its plots.

Moved from libs/blueprint_arch/tests/test_include_paths.py (D-0801, M751 point 2a): these tests read the shipped app recipes, data or examples, so they belong to the app and not to the library.
"""
from pathlib import Path
import pytest
import yaml
from blueprint_arch.data_analysis_recipe_navigator import build_sibling_map, include_paths

DEMO = Path(__file__).resolve().parents[2] / "config" / "data_analysis_recipes" / "pipelines" / "1_test_data_ST22_dummy.yaml"


def test_every_file_a_recipe_registers_is_in_its_includes():
    """The map of the files (build_sibling_map) and the list of includes must agree: a file of the map missing here cannot open."""
    registered = {rel for rel in build_sibling_map(str(DEMO)) if rel.endswith(".yaml") and "/" in rel}
    assert registered, "the demo recipe registers no file"
    assert registered <= set(include_paths(DEMO.read_text(encoding="utf-8")))


def test_the_demo_recipe_includes_the_file_of_each_of_its_20_plots():   # 17 until RECIPES-CONSOLIDATE-ST22 (2026-11-29)
    found = set(include_paths(DEMO.read_text(encoding="utf-8")))
    plot_files = {rel for rel in found if "/plots/" in rel}
    assert len(plot_files) == 20
    assert all((DEMO.parent / rel).is_file() for rel in plot_files)
