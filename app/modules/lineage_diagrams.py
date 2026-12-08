"""The Data Lineage diagrams of the report, made to fit a page (D-1116; defect D3 of the Windows retest of 2026-12-08).

The report drew ONE Mermaid diagram for the whole recipe. With 20 plots that is a picture 3,076 x 10,394 pixels: in the PDF it was 13 x 45 inches on a page of 8.5 x 11, in the Word file 5.8 x 19.7 inches
in a text area about 9 inches tall, so the reader saw one corner. The web form of the report showed it whole (it scrolls and zooms), so the fault was seen only in the PDF and the Word file.

Now there is one diagram per analysis group, and a group with more than `PLOTS_PER_DIAGRAM` plots is cut into parts of that size (each part says it is a part): a diagram reads left to right, so its height grows
with its number of plots and its width with the number of steps between a data file and a plot (4), which are both small for a group. The nodes a plot needs are drawn in each diagram it is in (a table that two groups
read appears in both); the step summary table below the diagrams lists every node once. The spacing is tightened by an `init` line so that the text stays readable when the picture is scaled to the page.

Pure: no Shiny, no Quarto. Consumed by: app/handlers/export_handlers.py (the section "Data Lineage"), app/tests/test_lineage_diagrams.py (which also renders a real report when the release's Quarto is at hand).
If deleted: the report holds no Data Lineage diagram.
"""
from __future__ import annotations

# @deps
# provides: function:diagrams_for, function:cell_lines, function:estimated_width_px, function:fig_width_inches, constant:FIG_WIDTH_INCHES, constant:PLOTS_PER_DIAGRAM, constant:INIT_LINE, class:LineageDiagram
# consumes: app/modules/qmd_text.py (mermaid_label)
# consumed_by: app/handlers/export_handlers.py, app/tests/test_lineage_diagrams.py
# @end_deps

import re
from dataclasses import dataclass
from typing import Callable, Iterable, Mapping, Sequence

# The width of a diagram on the page, in inches. Quarto draws a Mermaid diagram as a picture 3,136 pixels wide whatever its content, and places it at that size in the PDF (10 inches on a page whose text
# is 6.9 inches wide: the right of every diagram was cut off, found by the Windows retest and reproduced with the release's own Quarto, Chromium and TinyTeX); `fig-width` sets the size it is placed at
# (the PDF, 482 pixels per inch) and Word fits the picture to the page by itself (5.8 inches). The page of the PDF holds 6.9 inches, the Word page 6.5.
FIG_WIDTH_INCHES = 6.5

PLOTS_PER_DIAGRAM = 6      # PROVISIONAL (the builder's): the most plots one diagram holds; a group of 7 plots is two diagrams of 4 and 3 (the parts are made equal)

# A diagram must also be low enough for the page (the text area of Word is 9 inches tall, of the PDF 9.4). Its height cannot be known before the browser draws it, so it is ESTIMATED from the
# graph and the group is cut into more parts while the estimate is above MAX_HEIGHT_INCHES. PROVISIONAL numbers (the builder's), the ENVELOPE of 16 diagrams drawn with the release's own Quarto and
# Chromium: 8 of the demo recipe (4 ranks wide, 2 to 8 rows) and 8 of a recipe where every plot has a file of its own and all share the metadata (3 ranks, 2 to 9 rows, the tallest kind). A diagram is
# about 650 pixels wide for each rank and 700 pixels high for each row of its widest rank, less 250; the estimate is above every one of the 16 (the demo's diagrams come out up to two times too tall,
# so a group of the demo is cut a little more than it needs). The smoke test checks the real size in the PDF and the Word file.
MAX_HEIGHT_INCHES = 8.0
PX_PER_RANK, PX_PER_ROW, PX_FIXED = 650, 700, -250


# Tighter than Mermaid's default (50 and 50), so that a diagram that is scaled to the width of a page keeps text that can be read. The font is FIXED (16 px, Mermaid's own default written out) so
# that no diagram has its own: Quarto draws every diagram at its natural size, so the text of a diagram of one small plot was drawn at the same size as a big one and then ENLARGED to the 6.5 inches
# of the page (the Windows retest round 3, observation 2: a huge font on a one-plot diagram). The width on the page now follows the natural width (`fig_width_inches`), so the text of every diagram
# has the same size on paper.
FONT_SIZE_PX = 16
INIT_LINE = ('%%{init: {"themeVariables": {"fontSize": "' + f"{FONT_SIZE_PX}px" + '"}, "flowchart": {"nodeSpacing": 18, "rankSpacing": 30, "padding": 6, "htmlLabels": true}}}%%')

# The natural width of a diagram, ESTIMATED from its labels (the browser draws it later): a node is as wide as its text, up to the width at which Mermaid wraps the text, plus its padding; a
# diagram is as wide as its widest node in each rank, added up. PROVISIONAL numbers (the builder's): fitted to 12 single nodes drawn with the release's own Quarto and Chromium (a rectangle, a
# cylinder and a rhombus with 8, 16, 30 and 60 characters: 30.6 image pixels per character, the padding of each shape, the width where the text wraps) and checked on real diagrams (the estimate is
# 10 to 20 percent above the picture, which is the safe side: a diagram placed a little narrower than its picture only makes the text a little smaller). The smoke test measures the real result.
PX_PER_CHAR = 30.6
SHAPE_PADDING_PX = {"data_source": 107, "wrangling": 287, "join": 263, "plot_spec": 287}
SHAPE_CAP_PX = {"data_source": 924, "wrangling": 1104, "join": 1272, "plot_spec": 1104}
PX_PER_INCH = 460            # image pixels per inch on the page for text of 9 points with the font above (57 image pixels per 16 px text, 0.125 inch)
MIN_FIG_WIDTH_INCHES = 2.0

_SHAPES = {"data_source": ('[("', '")]'), "wrangling": ('("', '")'), "join": ('{"', '"}'), "plot_spec": ('["', '"]')}      # cylinder = source, rounded = wrangling, rhombus = join, rectangle = plot
_TYPE_LABELS = {"data_source": "source", "wrangling": "wrangling", "join": "join", "plot_spec": "plot"}


@dataclass(frozen=True)
class LineageDiagram:
    """One diagram: a title (the group, and the part when the group was cut), the plots in it and the Mermaid text (without the fence)."""
    title: str
    plot_ids: tuple
    mermaid: str
    fig_width: float = FIG_WIDTH_INCHES      # the width on the page, in inches


def _mmd_id(node_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", node_id)


def _node_text(node: Mapping, label: Callable[[str], str]) -> str:
    """The text of a node: its label (one line, spaces collapsed), then its type, once: a label that already says ` / <type>` (the wrangling label of the lineage does) is not given it twice."""
    kind = node["type"]
    text = " ".join(label(node["label"]).split())
    type_label = _TYPE_LABELS.get(kind, kind)
    return text if f" / {type_label}" in text else f"{text} / {type_label}"


def estimated_width_px(keep: set, edges: Iterable[tuple[str, str]], nodes: Mapping[str, Mapping], label: Callable[[str], str]) -> float:
    """The estimated natural width, in image pixels, of the diagram of the nodes `keep` (see PX_PER_CHAR): the widest node of each rank, added up."""
    parents: dict[str, list[str]] = {n: [] for n in keep}
    for source, target in edges:
        if source in keep and target in keep:
            parents[target].append(source)
    depth: dict[str, int] = {}

    def of(node: str, path: frozenset = frozenset()) -> int:
        if node not in depth:
            depth[node] = 0 if (not parents[node] or node in path) else 1 + max(of(p, path | {node}) for p in parents[node])
        return depth[node]

    widest: dict[int, float] = {}
    for node_id in keep:
        kind = nodes[node_id]["type"]
        text = _node_text(nodes[node_id], label)
        width = min(PX_PER_CHAR * len(text) + SHAPE_PADDING_PX.get(kind, 287), SHAPE_CAP_PX.get(kind, 1104))
        widest[of(node_id)] = max(widest.get(of(node_id), 0.0), width)
    return sum(widest.values())


def fig_width_inches(width_px: float) -> float:
    """The width on the page: the natural width at the fixed scale (PX_PER_INCH), never wider than the page (FIG_WIDTH_INCHES) and never narrower than MIN_FIG_WIDTH_INCHES."""
    return round(max(MIN_FIG_WIDTH_INCHES, min(FIG_WIDTH_INCHES, width_px / PX_PER_INCH)), 1)


def estimated_height_inches(keep: set, edges: Iterable[tuple[str, str]]) -> float:
    """The estimated height, in inches, of the diagram of the nodes `keep` placed `FIG_WIDTH_INCHES` wide: the ranks (the longest path from a node with no parent) give its width, and the most
    populated rank (the number of rows) its height."""
    parents: dict[str, list[str]] = {n: [] for n in keep}
    for source, target in edges:
        if source in keep and target in keep:
            parents[target].append(source)
    depth: dict[str, int] = {}

    def of(node: str, path: frozenset = frozenset()) -> int:
        if node not in depth:
            depth[node] = 0 if (not parents[node] or node in path) else 1 + max(of(p, path | {node}) for p in parents[node])
        return depth[node]

    ranks: dict[int, int] = {}
    for node in keep:
        ranks[of(node)] = ranks.get(of(node), 0) + 1
    if not ranks:
        return 0.0
    width = len(ranks) * PX_PER_RANK
    height = max(300, max(ranks.values()) * PX_PER_ROW + PX_FIXED)
    return height / width * FIG_WIDTH_INCHES


def _parts(plot_ids: Sequence[str], count: int) -> list[list[str]]:
    """The plots cut into `count` parts, made as equal as possible (7 into 2 parts: 4 + 3, not 6 + 1)."""
    count = max(1, min(count, len(plot_ids)))
    base, extra = divmod(len(plot_ids), count)
    parts, start = [], 0
    for n in range(count):
        end = start + base + (1 if n < extra else 0)
        parts.append(list(plot_ids[start:end]))
        start = end
    return parts


def cell_lines(diagram: LineageDiagram, yaml_string: Callable[[str], str]) -> list[str]:
    """The lines of the Quarto cell of one diagram: its caption (under the picture, so the title and the picture stay together on a page) and its width on the page, then the Mermaid text.
    `yaml_string` makes the caption a safe double-quoted YAML text."""
    return ["```{mermaid}", f"%%| fig-cap: {yaml_string(diagram.title)}", f"%%| fig-width: {diagram.fig_width:g}", *diagram.mermaid.split("\n"), "```", ""]


def diagram_text(nodes: Mapping[str, Mapping], edges: Iterable[tuple[str, str]], keep: set, label: Callable[[str], str]) -> str:
    """The Mermaid text of the nodes `keep` (ids of `nodes`) and the edges between them, left to right. `label` makes a node label safe for the quotes of Mermaid."""
    lines = [INIT_LINE, "flowchart LR"]
    for node_id, node in nodes.items():
        if node_id not in keep:
            continue
        opener, closer = _SHAPES.get(node["type"], ('["', '"]'))
        lines.append(f"    {_mmd_id(node_id)}{opener}{_node_text(node, label)}{closer}")
    for source, target in sorted(edges):
        if source in keep and target in keep:
            lines.append(f"    {_mmd_id(source)} --> {_mmd_id(target)}")
    return "\n".join(lines)


def diagrams_for(nodes: Mapping[str, Mapping], edges: Iterable[tuple[str, str]], per_plot: Mapping[str, Sequence[str]],
                 groups: Sequence[tuple[str | None, Sequence[str]]], label: Callable[[str], str], size: int = PLOTS_PER_DIAGRAM) -> list[LineageDiagram]:
    """The diagrams of a report: `nodes` {id: {type, label, ...}}, `edges` (from, to), `per_plot` {plot id: node ids of its lineage}, `groups` [(group label, [plot ids])] in the order of the recipe.

    A group with no plot that has a lineage gives no diagram. A recipe with no groups (label None) is one group named "all plots"."""
    edge_list = list(edges)
    out: list[LineageDiagram] = []
    for group_label, plot_ids in groups:
        drawn = [p for p in plot_ids if per_plot.get(p)]
        if not drawn:
            continue
        name = " ".join((group_label or "all plots").split())      # an emoji dropped from the name leaves two spaces: one space only
        parts = _parts(drawn, -(-len(drawn) // size))          # the fewest parts of at most `size` plots
        while len(parts) < len(drawn):        # more, smaller parts while one of them would be taller than the page (a part of one plot is the last resort)
            heights = [estimated_height_inches({n for p in part for n in per_plot[p]}, edge_list) for part in parts]
            if max(heights) <= MAX_HEIGHT_INCHES:
                break
            parts = _parts(drawn, len(parts) + 1)
        for number, part in enumerate(parts, 1):
            keep = {node_id for p in part for node_id in per_plot[p]}
            title = name if len(parts) == 1 else f"{name} (part {number} of {len(parts)})"
            out.append(LineageDiagram(title=title, plot_ids=tuple(part), mermaid=diagram_text(nodes, edge_list, keep, label),
                                      fig_width=fig_width_inches(estimated_width_px(keep, edge_list, nodes, label))))
    return out
