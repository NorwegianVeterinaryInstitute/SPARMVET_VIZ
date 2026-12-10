"""Every combination of the five gating flags through the real validator and the bootloader cascade (scratch).

Flags: interactivity (I), sandbox = audit (S), comparison (C), sessions (M), export (X). 32 combinations.
For each: fatal errors from AppFeaturesValidator, warnings, the effective flags after the runtime cascade, and whether a
shipped file has this combination. Prints lines that start with RESULT.
"""
import contextlib
import io
import itertools
from pathlib import Path

import yaml

from app.modules.app_features_validator import AppFeaturesValidator

ROOT = Path(".").resolve()


class _Loader(yaml.SafeLoader):
    pass


_Loader.add_constructor("!include", lambda loader, node: loader.construct_scalar(node))
SHIPPED = {}
for f in sorted((ROOT / "config/app_features").glob("*.yaml")):
    flags = (yaml.load(f.read_text(), Loader=_Loader) or {}).get("flags", {})
    key = tuple(bool(flags.get(k, False)) for k in (
        "interactivity_enabled", "t3_sandbox_enabled", "comparison_mode_enabled", "session_management_enabled", "export_enabled"))
    SHIPPED.setdefault(key, []).append(f.stem)

BASE = {  # every other required flag, off
    "gallery_enabled": False, "blueprint_enabled": False, "test_lab_enabled": False, "import_helper_enabled": False,
    "metadata_ingestion_enabled": False, "data_ingestion_enabled": False, "data_analysis_recipe_edit_enabled": False,
    "blueprint_agent_enabled": False,
}


def effective(flags):
    out = dict(flags)
    if not out["interactivity_enabled"]:
        for child in ("t3_sandbox_enabled", "comparison_mode_enabled", "session_management_enabled"):
            out[child] = False
    return out


rows = []
for combo in itertools.product([False, True], repeat=5):
    names = ("interactivity_enabled", "t3_sandbox_enabled", "comparison_mode_enabled", "session_management_enabled", "export_enabled")
    flags = {**BASE, **dict(zip(names, combo))}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        errors = AppFeaturesValidator().validate({"name": "probe", "flags": flags}, "probe.yaml")
    warn = [l.split("WARNING: ")[1][:70] for l in buf.getvalue().splitlines() if "WARNING" in l and "missing" not in l]
    eff = effective(flags)
    eff_combo = tuple(eff[n] for n in names)
    rows.append((combo, bool(errors), warn, eff_combo))

letters = "ISCMX"
def label(c):
    return "".join(l if v else "-" for l, v in zip(letters, c))

print("RESULT legend: I interactivity, S sandbox(audit), C comparison, M sessions, X export; '-' = off")
fatal = [r for r in rows if r[1]]
warned = [r for r in rows if not r[1] and r[2]]
clean = [r for r in rows if not r[1] and not r[2]]
print(f"RESULT 32 combinations: {len(clean)} clean, {len(warned)} warn only (soft cascade), {len(fatal)} fatal")
print("RESULT clean combinations and the shipped files that use them:")
for c, _, _, _ in clean:
    print(f"RESULT   {label(c)}  shipped: {', '.join(SHIPPED.get(c, [])) or '-'}")
print("RESULT shipped files whose combination is not in the clean list:", [(label(k), v) for k, v in SHIPPED.items() if k not in [r[0] for r in clean]])
print("RESULT fatal examples (Rule 6: audit needs comparison, sessions, export):")
for c, _, _, _ in [r for r in fatal][:6]:
    print(f"RESULT   {label(c)}")
# the combinations that matter for the filter question
interesting = {
    "no interactivity (static)": (False, False, False, False, True),
    "preview only": (True, False, False, False, True),
    "preview only, no export": (True, False, False, False, False),
    "audit without Compare (decided design 3: 'Off: the audited plot uses the full width')": (True, True, False, True, True),
    "audit with Compare": (True, True, True, True, True),
    "audit without sessions": (True, True, True, False, True),
    "audit without export": (True, True, True, True, False),
}
print("RESULT combinations that matter for the filter and audit gating:")
for name, c in interesting.items():
    r = next(x for x in rows if x[0] == c)
    status = "FATAL" if r[1] else ("warn" if r[2] else "clean")
    print(f"RESULT   {label(c)} {status:5} {name}")
