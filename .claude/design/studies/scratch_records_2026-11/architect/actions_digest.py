"""Digest of every registered action (code after the def line) for the Polars classification (2026-11-13)."""
import inspect
import transformer.actions  # noqa
from transformer.actions.base import AVAILABLE_WRANGLING_ACTIONS as A, ACTION_SCHEMAS as S
for name in sorted(A):
    f = A[name]
    sch = S.get(name, {})
    wraps = [".".join(w.get("attr_path", [])) for w in sch.get("wraps", [])]
    try:
        src = inspect.getsource(f).splitlines()
    except Exception:
        src = []
    start = next((i for i, l in enumerate(src) if l.lstrip().startswith("def ")), 0)
    code, in_doc = [], False
    for l in src[start + 1:]:
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith('"""') or s.startswith("'''"):
            if not (s.count('"""') == 2 or s.count("'''") == 2):
                in_doc = not in_doc
            continue
        if in_doc:
            continue
        code.append(s[:115])
    print(f"### {name} | wraps={wraps} | params={list(sch.get('params', {}))}")
    for l in code[:11]:
        print("   ", l)
