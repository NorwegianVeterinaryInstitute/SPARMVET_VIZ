"""The right panel of HOME in Audit mode, per tier (ledger D-0779; AUDIT-ENTRY-REDESIGN, HOME-RIGHT-PANEL-OPEN-1, HOME-PLACE-ACCORDION-1): the pure rules, no Shiny.

The panel shows the recipe's own steps of each tier (one accordion per tier, as the panels of the left side) with the audit steps written at that tier in another colour, and it follows the item SHOWN in
the centre (D-0779, D-0782 point a: not the set of chosen places, whose change ends a trial). This module answers two questions the screen asks:

- which tiers does the item shown have, and which table and plot do they belong to (`tiers_of`): a table shown at T1 has the tier 1 of that table; at T2 the tiers 1 and 2; a plot shown has the tiers 1 and 2
  of the table it reads and its own tier 3;
- what are the recipe's own steps of a tier, in words (`recipe_lines`): the action and its label, as the old list of "Inherited (Tier 2)" wrote them.

An audit step is listed under the tier of its PLACE (`T1:`, `T2:`, `T3:`): a step written at a table above the item shown (a table the shown table is built from) is listed under its own tier, and its card says
where it is written.

PROVISIONAL (the builder's words and choices; the owner reads them): the titles of the tiers, that every tier is open when the panel is drawn, that a step of a table above the shown one is listed under its own tier number.

# @deps
# provides: function:tiers_of, function:recipe_lines, function:tier_title, constant:TIER_NAMES
# consumes: libs/utils/src/utils/recipe_tiers.py (step_list, collection_body, tier3_steps)
# consumed_by: app/handlers/audit_stack.py, app/tests/test_audit_tiers.py
# doc: .claude/rules/ui_implementation_contract.md#2, .claude/knowledge/decision_ledger.md (D-0779)
# @end_deps
"""
from __future__ import annotations

from typing import Any, List, Optional, Tuple

from app.modules.sidebar_open_panels import open_panels_after_redraw
from utils import recipe_tiers

TIER_NAMES = {"T1": "Tier 1", "T2": "Tier 2", "T3": "Tier 3 (the plot)"}      # PROVISIONAL


def tiers_of(shown_table_place: str, plot_id: str, plot_table: Optional[str]) -> Tuple[Optional[str], Tuple[str, ...]]:
    """(the table the tiers belong to, the tiers to show) for the item shown.

    `shown_table_place`: "T1:<table>" or "T2:<table>" when a table is shown, else "". `plot_id`: the plot shown or open, else "". `plot_table`: the `target_dataset` of that plot.
    A table at T1: its tier 1. At T2: its tiers 1 and 2. A plot: the tiers 1 and 2 of the table it reads and its own tier 3. Nothing shown: no table and no tier."""
    if shown_table_place:
        tier, _, table = shown_table_place.partition(":")
        return table, (("T1",) if tier == "T1" else ("T1", "T2"))
    if plot_id:
        return plot_table, ("T1", "T2", "T3")
    return None, ()


def tier_title(tier: str, recipe_count: int, audit_count: int) -> str:
    """The title of one accordion: "Tier 2 (3 recipe steps, 1 audit step)". PROVISIONAL words."""
    def many(n: int, one: str, plural: str) -> str:
        return f"{n} {one if n == 1 else plural}"
    return f"{TIER_NAMES[tier]} ({many(recipe_count, 'recipe step', 'recipe steps')}, {many(audit_count, 'audit step', 'audit steps')})"


def _line(step: Any) -> str:
    if not isinstance(step, dict):
        return str(step)[:60]
    action = step.get("action", "unknown")
    label = step.get("label") or step.get("right_ingredient") or action
    return f"{action}: {label}"


def recipe_lines(raw: dict, tier: str, table: Optional[str], plot_id: str) -> List[str]:
    """The recipe's own steps of one tier of the item shown, one line each ("action: label"); empty when there is none (T2 equal to T1 and a plot with no tier 3 own none)."""
    if tier in ("T1", "T2") and table:
        body = recipe_tiers.collection_body(raw, table)
        return [_line(s) for s in recipe_tiers.step_list(body, "tier1" if tier == "T1" else "tier2")]       # the open recipe is the ORIGINAL: its audit lists are empty, the audit steps are the cards
    if tier == "T3" and plot_id:
        return [_line(s) for s in recipe_tiers.tier3_steps(raw, plot_id)]
    return []


def tier_value(tier: str) -> str:
    """The value of the accordion panel of a tier (its id on the page)."""
    return f"audit_tier_{tier}"


def tiers_open(shown: Tuple[str, ...], previous_existing: Optional[List[str]], user_open: Optional[List[str]]) -> List[str]:
    """The tier panels to draw OPEN when the right panel is drawn again (D-0502 for the left panel, the same rule): a tier that was there at the last draw keeps what the user did with it (folded stays
    folded); a tier that is new (another item shown has another set of tiers, or the first draw) opens. `previous_existing` is the panels of the last draw (None at the first), `user_open` the panels the
    page says are open (None when it has not said yet). PROVISIONAL (D-0779 says one accordion per tier; it does not say which are open)."""
    existing = [tier_value(t) for t in shown]
    return open_panels_after_redraw(existing, existing, previous_existing, user_open)
