"""Dump the text of the HOME target diagrams from docs/UML/app.mdj (read-only, scratch). Lines start with D:."""
import json, sys
from pathlib import Path
data = json.loads(Path("docs/UML/app.mdj").read_text(encoding="utf-8"))
byid = {}
def walk(o, parent=None):
    if isinstance(o, dict):
        if "_id" in o:
            byid[o["_id"]] = o
        for v in o.values():
            walk(v, o)
    elif isinstance(o, list):
        for v in o:
            walk(v, parent)
walk(data)
def ref(r):
    return byid.get(r.get("$ref")) if isinstance(r, dict) else None
want = sys.argv[1:]
for d in [e for e in byid.values() if str(e.get("_type", "")).endswith("Diagram")]:
    name = d.get("name", "")
    if not any(name.startswith(w) for w in want):
        continue
    print(f"D: ===== {d['_type']} {name}")
    for v in d.get("ownedViews", []):
        m = ref(v.get("model")) if v.get("model") else None
        texts = []
        for src in (m or v,):
            for k in ("name", "text", "documentation", "label"):
                val = src.get(k)
                if isinstance(val, str) and val.strip():
                    texts.append(val.replace("\n", " | "))
        # wireframe / flowchart views may carry their own text
        for k in ("text", "name"):
            val = v.get(k)
            if isinstance(val, str) and val.strip() and val not in texts:
                texts.append(val.replace("\n", " | "))
        if texts:
            print("D:  ", v["_type"], "->", " // ".join(dict.fromkeys(texts))[:400])
    doc = d.get("documentation")
    if doc:
        print("D:  documentation:", doc.replace("\n", " | ")[:600])
