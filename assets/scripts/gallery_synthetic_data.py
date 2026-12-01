#!/usr/bin/env python3
"""Regenerate the synthetic data files of ten Gallery examples.

WHY: the data of these examples is invented, and a file that cannot be made again
from git cannot be defended (same data and recipe must give the same picture). This
script is the one place that makes them. Every random file uses a fixed seed; the
small tables are written out here as they are (they are invented values, not draws).

Files made (one example_data.tsv for each example):
  area_simple, dumbbell, ecdf, freqpoly, tile_simple: fixed invented tables.
  boxplot_faceted, violin_faceted: 20 values per species x class cell (320 rows), seeded.
  heatmap_correlation: a correlation matrix computed from 200 invented isolates (seed
      20261201, 4 MIC variables with a fixed target correlation), rounded to 2 decimals.
  point_simple, point_faceted: 100 invented isolates (seed 20261203); day is days since
      1 January 2024.

Usage:
  ./.venv/bin/python assets/scripts/gallery_synthetic_data.py --out tmpAI/gallery_data_check
  ./.venv/bin/python assets/scripts/gallery_synthetic_data.py --out assets/gallery_data --only ecdf

--out    folder that holds one sub-folder per example (default: assets/gallery_data, so
         running it without options rewrites the committed files; with identical content
         nothing changes). The sub-folder of an example must exist.
--only   make only the named example(s); repeatable (default: all ten).
--list   print the example names and stop.
"""
import argparse
import pathlib
import sys

import numpy as np

SPECIES = ["E. coli", "K. pneumoniae", "P. aeruginosa", "S. aureus"]
CLASSES = ["Aminoglycoside", "Beta-lactam", "Fluoroquinolone", "Tetracycline"]

AREA_SIMPLE = """\
year	cumulative_resistant
2018	41
2019	85
2020	125
2021	177
2022	226
2023	284
2024	345
"""
DUMBBELL = """\
species	year_label	resistance_rate
E. coli	2015 (first)	12.3
E. coli	2023 (last)	27.2
K. pneumoniae	2015 (first)	8.5
K. pneumoniae	2023 (last)	23.9
S. aureus	2015 (first)	22.1
S. aureus	2023 (last)	31.5
E. faecalis	2015 (first)	18.4
E. faecalis	2023 (last)	35.8
P. aeruginosa	2015 (first)	15.6
P. aeruginosa	2023 (last)	29.4
A. baumannii	2015 (first)	28.3
A. baumannii	2023 (last)	47.6
"""
ECDF = """\
species	mic_value	log2_mic
E. coli	0.125	-3.0
E. coli	0.25	-2.0
E. coli	0.25	-2.0
E. coli	0.5	-1.0
E. coli	0.5	-1.0
E. coli	1.0	0.0
E. coli	2.0	1.0
E. coli	4.0	2.0
E. coli	8.0	3.0
E. coli	16.0	4.0
K. pneumoniae	0.5	-1.0
K. pneumoniae	1.0	0.0
K. pneumoniae	1.0	0.0
K. pneumoniae	2.0	1.0
K. pneumoniae	4.0	2.0
K. pneumoniae	8.0	3.0
K. pneumoniae	8.0	3.0
K. pneumoniae	16.0	4.0
K. pneumoniae	32.0	5.0
K. pneumoniae	64.0	6.0
S. aureus	0.062	-4.0
S. aureus	0.125	-3.0
S. aureus	0.25	-2.0
S. aureus	0.25	-2.0
S. aureus	0.5	-1.0
S. aureus	0.5	-1.0
S. aureus	1.0	0.0
S. aureus	1.0	0.0
S. aureus	2.0	1.0
S. aureus	4.0	2.0
"""
FREQPOLY = """\
species	mic_value	log2_mic
E. coli	0.25	-2.0
E. coli	0.25	-2.0
E. coli	0.5	-1.0
E. coli	0.5	-1.0
E. coli	0.5	-1.0
E. coli	1.0	0.0
E. coli	1.0	0.0
E. coli	1.0	0.0
E. coli	2.0	1.0
E. coli	2.0	1.0
E. coli	4.0	2.0
E. coli	4.0	2.0
E. coli	8.0	3.0
E. coli	8.0	3.0
E. coli	16.0	4.0
K. pneumoniae	1.0	0.0
K. pneumoniae	1.0	0.0
K. pneumoniae	2.0	1.0
K. pneumoniae	2.0	1.0
K. pneumoniae	4.0	2.0
K. pneumoniae	4.0	2.0
K. pneumoniae	4.0	2.0
K. pneumoniae	8.0	3.0
K. pneumoniae	8.0	3.0
K. pneumoniae	16.0	4.0
K. pneumoniae	16.0	4.0
K. pneumoniae	32.0	5.0
K. pneumoniae	32.0	5.0
K. pneumoniae	64.0	6.0
K. pneumoniae	64.0	6.0
S. aureus	0.12	-3.1
S. aureus	0.12	-3.1
S. aureus	0.25	-2.0
S. aureus	0.25	-2.0
S. aureus	0.25	-2.0
S. aureus	0.5	-1.0
S. aureus	0.5	-1.0
S. aureus	0.5	-1.0
S. aureus	1.0	0.0
S. aureus	1.0	0.0
S. aureus	2.0	1.0
S. aureus	2.0	1.0
S. aureus	2.0	1.0
S. aureus	4.0	2.0
S. aureus	8.0	3.0
"""
TILE_SIMPLE = """\
species	amr_class	mean_growth_index	isolates
E. coli	Aminoglycoside	50.5	13
E. coli	Beta-lactam	70.7	3
E. coli	Fluoroquinolone	59.3	7
E. coli	Tetracycline	56.4	10
K. pneumoniae	Aminoglycoside	42.2	7
K. pneumoniae	Beta-lactam	41.5	5
K. pneumoniae	Fluoroquinolone	79.6	11
K. pneumoniae	Tetracycline	48.9	3
P. aeruginosa	Aminoglycoside	68.4	4
P. aeruginosa	Beta-lactam	66.0	2
P. aeruginosa	Fluoroquinolone	56.0	8
P. aeruginosa	Tetracycline	83.9	6
S. aureus	Aminoglycoside	65.9	8
S. aureus	Beta-lactam	80.9	4
S. aureus	Fluoroquinolone	56.0	3
S. aureus	Tetracycline	56.0	6
"""


def _cells(seed, centre, sd, col_order):
    rng = np.random.default_rng(seed)
    rows = []
    for si, s in enumerate(SPECIES):
        for ci, c in enumerate(CLASSES):
            vals = np.clip(rng.normal(centre(si, ci), sd, 20), 2, 127)
            rows += [{"species": s, "amr_class": c, "mic_value": round(float(v), 2)} for v in vals]
    order = rng.permutation(len(rows))
    lines = ["\t".join(["id"] + col_order)]
    lines += [f"REC_{i:03d}\t" + "\t".join(str(rows[j][c]) for c in col_order) for i, j in enumerate(order)]
    return "\n".join(lines) + "\n"


def boxplot_faceted():
    return _cells(20261201, lambda si, ci: 25 + 12 * si + 8 * ci, 10, ["amr_class", "mic_value", "species"])


def violin_faceted():
    return _cells(20261202, lambda si, ci: 20 + 10 * si + 12 * ci, 12, ["species", "mic_value", "amr_class"])


def heatmap_correlation():
    rng = np.random.default_rng(20261201)
    target = np.array([[1.0, 0.8, 0.4, -0.1], [0.8, 1.0, 0.5, 0.0], [0.4, 0.5, 1.0, 0.3], [-0.1, 0.0, 0.3, 1.0]])
    x = rng.multivariate_normal(np.zeros(4), target, size=200)
    r = np.corrcoef(x, rowvar=False)
    r = np.round((r + r.T) / 2, 2)
    np.fill_diagonal(r, 1.0)
    if not (np.allclose(r, r.T) and np.linalg.eigvalsh(r).min() > 0):
        raise ValueError("the matrix is not a valid correlation matrix")
    names = ["MIC_A", "MIC_B", "MIC_C", "MIC_D"]
    lines = ["id\tvar1\tvar2\tcorrelation"]
    lines += [f"CORR\t{names[i]}\t{names[j]}\t{r[i, j]:.2f}" for i in range(4) for j in range(4)]
    return "\n".join(lines) + "\n"


def _isolates(with_class):
    rng = np.random.default_rng(20261203)
    lines = ["id\tday\tgrowth_index\tspecies" + ("\tamr_class" if with_class else "")]
    for i in range(100):
        day = int(rng.integers(0, 400))
        gi = round(float(rng.uniform(0, 100)), 2)
        sp = SPECIES[int(rng.integers(0, 4))]
        cl = CLASSES[int(rng.integers(0, 4))]
        lines.append(f"REC_{i:03d}\t{day}\t{gi}\t{sp}" + (f"\t{cl}" if with_class else ""))
    return "\n".join(lines) + "\n"


MAKERS = {
    "area_simple": lambda: AREA_SIMPLE,
    "boxplot_faceted": boxplot_faceted,
    "violin_faceted": violin_faceted,
    "heatmap_correlation": heatmap_correlation,
    "tile_simple": lambda: TILE_SIMPLE,
    "dumbbell": lambda: DUMBBELL,
    "ecdf": lambda: ECDF,
    "freqpoly": lambda: FREQPOLY,
    "point_simple": lambda: _isolates(False),
    "point_faceted": lambda: _isolates(True),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="assets/gallery_data", help="folder with one sub-folder per example (default: assets/gallery_data)")
    ap.add_argument("--only", action="append", choices=sorted(MAKERS), help="make only this example (repeatable)")
    ap.add_argument("--list", action="store_true", help="print the example names and stop")
    a = ap.parse_args(argv)
    if a.list:
        print("\n".join(MAKERS))
        return 0
    out = pathlib.Path(a.out)
    for name in a.only or list(MAKERS):
        folder = out / name
        if not folder.is_dir():
            print(f"Missing folder: {folder}", file=sys.stderr)
            return 1
        (folder / "example_data.tsv").write_text(MAKERS[name](), newline="")
        print(f"wrote {folder / 'example_data.tsv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
