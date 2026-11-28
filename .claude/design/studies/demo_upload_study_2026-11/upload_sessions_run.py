"""Scratch: Data Import check, sessions and keys on the scratch recipe. Everything under tmpAI/demo_upload_study/work."""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path
from app.modules.orchestrator import DataOrchestrator
from app.modules.data_import_check import Candidate, apply_import
from app.modules.session_manager import SessionManager
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--base", default="tmpAI/demo_upload_study")
a = ap.parse_args()
B = Path(a.base); W = B/"work"
recipes = W/"recipes_both"; raw = W/"raw"
def sh(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:10]
subprocess.run([sys.executable, str(B/"make_data.py"), "--n", "12", "--out", str(raw/"small"), "--seed", "1"], check=True)
subprocess.run([sys.executable, str(B/"make_data.py"), "--n", "40", "--out", str(W/"staging_large"), "--seed", "2"], check=True)
small_backup = W/"small_backup"; shutil.rmtree(small_backup, ignore_errors=True); shutil.copytree(raw/"small", small_backup)
orch = DataOrchestrator(recipes, raw)
rid = "cg_mlst_demo"
place = {d: orch.file_place(rid, d, s) for d, s in orch.dataset_schemas(rid).items()}
print("PLACES", {k: str(v) for k, v in place.items()})
sm = SessionManager(W/"user"/"_sessions")
rpath = recipes/f"{rid}.yaml"
def keys():
    files = orch.get_source_files(rid)
    msig = sm.compute_data_analysis_recipe_sha256(rpath); dbh = sm.compute_data_batch_hash(files)
    return files, msig, dbh, sm.compute_session_key(msig, dbh)
files, msig, dbh, key_small = keys()
print("SMALL key", key_small, "data hash", dbh[:12])
sm.write_assembly_ghost(key_small, rid, msig, dbh, {k: str(v) for k, v in files.items()}, {}, label="small")
sm.write_t3_ghost(key_small, rid, msig, dbh, t3_audit_steps_by_plot={"__places__": [{"id":"s1","node_type":"filter_row","place":"T1:hamming","params":{"column":"hamming","op":"gt","value":100},"reason":"scratch"}]})
# 1. bad file: header renamed -> nothing written
bad = W/"staging_large"/"bad_hamming.tsv"
txt = (W/"staging_large"/"hamming_distance.tsv").read_text().replace("Isolate2", "IsolateTwo", 1)
bad.write_text(txt)
before = {k: sh(v) for k, v in place.items()}
good_info = W/"staging_large"/"20261101_Ecoli_additional_information.tsv"
shutil.copy(W/"staging_large"/"additional_information.tsv", good_info)
out = apply_import(orch, rid, [Candidate("20261101_Ecoli_hamming_distance.tsv", bad, "hamming"), Candidate(good_info.name, good_info, "additional_information")])
print("BAD ok?", out.ok, "written", out.written)
for v in out.verdicts: print("  verdict", v.name, "->", v.ds_id, "ok" if v.ok else "REFUSED: "+v.error[:160])
print("unchanged after refusal:", before == {k: sh(v) for k, v in place.items()})
# 2. good pair of files with dated names
good_h = W/"staging_large"/"20261101_Ecoli_hamming_distance.tsv"; shutil.copy(W/"staging_large"/"hamming_distance.tsv", good_h)
out = apply_import(orch, rid, [Candidate(good_h.name, good_h, "hamming"), Candidate(good_info.name, good_info, "additional_information")])
print("GOOD ok?", out.ok, "written", [str(p) for p in out.written])
print("sha now equals large:", sh(place["hamming"]) == sh(W/"staging_large"/"hamming_distance.tsv"))
files, msig2, dbh2, key_large = keys()
print("LARGE key", key_large, "data hash", dbh2[:12], "differs:", key_large != key_small)
print("restore_t1t2 with large data on disk:", sm.restore_t1t2(rpath, files)["status"])
sm.write_assembly_ghost(key_large, rid, msig2, dbh2, {k: str(v) for k, v in files.items()}, {}, label="large")
sessions, bad_s = sm.scan_sessions()
print("SESSION LIST:", [(s["session_key"], s.get("label"), s.get("data_batch_hash","")[:8], s.get("t3_count")) for s in sessions])
# 3. go back: hand re-upload of byte-identical small file
for n in ("hamming_distance.tsv", "additional_information.tsv"):
    c = Candidate(n, small_backup/n, "hamming" if "hamming" in n else "additional_information")
cands = [Candidate("hamming_distance.tsv", small_backup/"hamming_distance.tsv", "hamming"), Candidate("additional_information.tsv", small_backup/"additional_information.tsv", "additional_information")]
out = apply_import(orch, rid, cands); print("RE-UPLOAD small ok?", out.ok)
files, m3, d3, k3 = keys(); print("key after re-upload == old small key:", k3 == key_small)
print("restore_t1t2:", sm.restore_t1t2(rpath, files)["status"])
# 4. one changed byte (an extra trailing newline-free change: a trailing blank line)
p = Path(place["hamming"]); orig = p.read_bytes(); p.write_bytes(orig + b"\n")
files, m4, d4, k4 = keys(); print("one added byte -> key differs from small:", k4 != key_small, "data hash", d4[:12])
p.write_bytes(orig.replace(b"\t", b"\t", 1).replace(b"\n", b"\r\n"))   # CRLF line endings
files, m5, d5, k5 = keys(); print("CRLF line endings -> key differs:", k5 != key_small)
p.write_bytes(orig)
# 5. file absent: restore_t1t2
p.rename(str(p)+".away"); files = orch.get_source_files(rid)
print("restore_t1t2 file absent:", sm.restore_t1t2(rpath, files)["status"]); Path(str(p)+".away").rename(p)
