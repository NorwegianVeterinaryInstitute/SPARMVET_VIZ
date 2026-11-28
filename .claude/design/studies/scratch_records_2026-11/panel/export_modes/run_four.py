"""Scratch: produce the export zips of the cases for EXPORT-MODES-COMPARE-1.
usage: run_four.py <case> <box on|off> <out.zip>
cases: explored | audited | audited_removed (audit steps added then all removed: empty step list)"""
import sys, tempfile, zipfile, io
sys.path.insert(0, "tmpAI/panel/verification/scratch4b")
from drive import *

N1 = node("n1", "filter_row", {"column": "source", "op": "in", "value": ["Broiler", "Layer"], "dtype": "String", "na": "remove"}, "keep poultry sources")
N2 = node("n2", "filter_row", {"column": "sequence_type", "op": "ne", "value": ["57"], "dtype": "String", "na": "remove"}, "ST57 is a contaminant")
N3 = node("n3", "drop_column", {"column": "scheme"}, "constant column")
case, box, out = sys.argv[1], sys.argv[2] == "on", sys.argv[3]
nodes = {"explored": {}, "audited": {"subtab_mlst_bar": [N1, N3, N2]}, "audited_removed": {"subtab_mlst_bar": []}}[case]
ud = tempfile.mkdtemp(prefix="ud_em_", dir="tmpAI/panel/export_modes")
fn, orch, cfg, bl = make(ud, nodes, inputs={"export_include_reproducibility": box})
data = run(fn)
open(out, "wb").write(data)
z = zipfile.ZipFile(io.BytesIO(data))
print(case, box, "files", len(z.namelist()), "NOTES", NOTES)
