import subprocess, sys
from pathlib import Path
PY = "/home/evezeyl/Documents/Insync/gdrive/OBSWORK/20_GITS/SPARMVET_VIZ/.venv/bin/python"
M = "libs/utils/src/utils/engine_keys_migration.py"
S = "assets/scripts/migrate_recipe_engine_keys.py"
B = [
 ("tier content lost (tail dropped)", M, 'new = f"{pad}{tier}:\\n{pad}{\' \' * u}steps:{tail}\\n"', 'new = f"{pad}{tier}:\\n{pad}{\' \' * u}steps:\\n"'),
 ("tier1 not added to a table without tier", M, 'elif _find(parent, "tier1") is None and _block(parent):', 'elif False and _block(parent):'),
 ("split fragment overwrites one file", M, 'new_name = target.name if len(pieces) == 1 else f"{target.stem}_{key}{target.suffix}"', 'new_name = target.name'),
 ("shared fragment rewritten again", M, '        if target in self.fragments:\n            return self.fragments[target]', '        if False:\n            return self.fragments[target]'),
 ("entry key order reversed", M, '        for key in order:\n            _, kn, vn, start, end = by_key[key]', '        for key in reversed(order):\n            _, kn, vn, start, end = by_key[key]'),
 ("plot file content not written", M, '            self.put(target, new0)\n            key_text', '            key_text'),
 ("group label not renamed", M, 'self.rename_key(path, ["analysis_groups", gk], "label", "ui_label", f"analysis_groups.{gk}")', 'pass'),
 ("pending info label always renamed", M, 'if self.label_keys.get("info") == "ui_label":', 'if True:'),
 ("title pair kept", M, '        a, b = _ls(text, tkey.start_mark.index), _pair_end(text, tkey, tval)\n        text = text[:a] + text[b:]', '        a, b = 0, 0\n        text = text[:a] + text[b:]'),
 ("labs title kept when present", M, 'text = text[:a] + f"{\' \' * pcol}title: {shown}\\n" + text[b:]', 'text = text'),
 ("ui_title not written", M, '        if _find(root, "ui_title") is None:\n            lab = _find(root, "ui_label")', '        if False:\n            lab = _find(root, "ui_label")'),
 ("dead keys not removed", M, '        dead = [] if pd is None or not _block(pd[1]) else [(k, v) for k, v in pd[1].value if k.value in self.removed_keys]', '        dead = []'),
 ("old value not printed", M, 'removed (old value {_src(text, v) if not _is_null(v) else \'empty\'}) in recipe', 'removed in recipe'),
 ("partial theme counted as complete", M, 'return isinstance(name, str) and name.startswith("theme_") and not self.partial_theme(name)', 'return isinstance(name, str) and name.startswith("theme_")'),
 ("default theme written although plot_defaults has one", M, 'need_theme = bool(lacking) and not self._complete_theme(defaults)', 'need_theme = bool(lacking)'),
 ("untouched texts reported as changed", M, '        elif text != unit.disk.get(path, text):', '        elif True:'),
 ("lone unknown file silently skipped", M, '        if real in explicit:\n', '        if False:\n'),
 ("include quotes dropped", M, 'written = _src(text, vn)[len("!include"):].strip()', 'written = include'),
 ("shared plot file guard off", M, 'if target in self.plot_files and self.plot_files[target] != (path, where):', 'if False:'),
 ("orphans not listed", M, '        else:\n            unit.event("refused", real, "", f"this is {names[kind]} and no recipe', '        elif False:\n            unit.event("refused", real, "", f"this is {names[kind]} and no recipe'),
 ("orphan fragments always rewritten", M, '        elif kind == "tier_fragment" and orphan_fragments:', '        elif kind == "tier_fragment":'),
 ("script check mode writes", S, '    if args.apply:\n        for path, text in result.texts.items():', '    if True:\n        for path, text in result.texts.items():'),
 ("script exit code of check always 0", S, 'return 1 if (result.would_change and not args.apply) else 0', 'return 0'),
]
only = sys.argv[1:]
bad = 0
for name, f, old, new in B:
    if only and not any(o in name for o in only): continue
    p = Path(f); orig = p.read_text()
    if orig.count(old) != 1:
        print("NOT FOUND", name, orig.count(old)); bad += 1; continue
    p.write_text(orig.replace(old, new))
    try:
        r = subprocess.run([PY, "-m", "pytest", "libs/utils/tests/test_engine_keys_migration.py", "app/tests/test_migrate_recipe_engine_keys.py", "-q", "-x", "-p", "no:cacheprovider"],
                           capture_output=True, text=True, env={"PYTHONPATH": ".:" + ":".join(str(x) for x in sorted(Path("libs").glob("*/src"))), "PATH": "/usr/bin:/bin", "HOME": "/tmp"})
        out = r.stdout.strip().splitlines()
        failed = [l for l in out if l.startswith("FAILED")]
        print(("FAILS " if failed or r.returncode else "NO FAIL (!)"), name, "|", failed[0][:110] if failed else out[-1] if out else r.stderr[-200:])
        if not (failed or r.returncode): bad += 1
    finally:
        p.write_text(orig)
print("breakages that no test caught:", bad)
