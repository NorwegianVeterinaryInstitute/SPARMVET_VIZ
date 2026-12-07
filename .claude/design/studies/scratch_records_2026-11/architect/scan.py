"""Static architecture scan of app/ and libs/*/src (scratch, not committed). Prints lines that start with RESULT.

Measures: module and function size, nesting of closures in define_server, import graph and cycles between app modules,
layer violations (libs importing app, domain libs importing each other, shiny in libs), module-level mutable state,
broad excepts, print vs logging, risky calls (eval, exec, subprocess, zipfile extract, yaml.load).
"""
import ast
import collections
import re
import sys
from pathlib import Path

ROOT = Path(".").resolve()
APP = ROOT / "app"
LIBS = sorted((ROOT / "libs").glob("*/src"))
UTILS = "utils"


def py_files(base: Path):
    return [p for p in base.rglob("*.py") if "/tests/" not in p.as_posix() and "__pycache__" not in p.as_posix()]


def top_imports(tree):
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def full_imports(tree):
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            out.add(node.module)
    return out


def func_lengths(tree):
    rows = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            end = getattr(node, "end_lineno", node.lineno)
            rows.append((end - node.lineno + 1, node.name, node.lineno))
    return rows


def depth(node, level=0):
    kinds = (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.AsyncWith, ast.AsyncFor)
    best = level
    for child in ast.iter_child_nodes(node):
        best = max(best, depth(child, level + 1 if isinstance(child, kinds) else level))
    return best


def main():
    files = [(p, "app") for p in py_files(APP)]
    for lib in LIBS:
        files += [(p, lib.parent.name) for p in py_files(lib)]
    sizes, funcs, nest = [], [], []
    broad_except = collections.Counter()
    prints = collections.Counter()
    logging_use = collections.Counter()
    risky = collections.defaultdict(list)
    module_state = []
    sys_path = []
    libs_names = {lib.parent.name for lib in LIBS}
    # python package name of each lib = directory under src
    pkg_of_lib = {}
    for lib in LIBS:
        for d in lib.iterdir():
            if d.is_dir() and (d / "__init__.py").exists():
                pkg_of_lib[d.name] = lib.parent.name
    layer = []
    shiny_in_libs = []
    app_imports = collections.defaultdict(set)
    app_mod_names = {}
    for p, owner in files:
        rel = p.relative_to(ROOT).as_posix()
        text = p.read_text(errors="replace")
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        n_lines = text.count("\n") + 1
        sizes.append((n_lines, rel))
        for ln, name, start in func_lengths(tree):
            funcs.append((ln, f"{rel}:{start} {name}"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nest.append((depth(node), f"{rel}:{node.lineno} {node.name}"))
        imps = top_imports(tree)
        if owner != "app":
            if "shiny" in imps or "htmltools" in imps:
                shiny_in_libs.append(rel)
            if "app" in imps:
                layer.append(f"{rel} imports app")
            mine = {k for k, v in pkg_of_lib.items() if v == owner}
            for other, lib_owner in pkg_of_lib.items():
                if lib_owner != owner and other in imps and other != UTILS and lib_owner != "utils":
                    layer.append(f"{rel} (lib {owner}) imports lib {lib_owner} ({other})")
        else:
            for imp in full_imports(tree):
                if imp.startswith("app."):
                    app_imports[rel].add(imp)
        app_mod_names[rel] = rel[:-3].replace("/", ".")
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                if node.type is None or (isinstance(node.type, ast.Name) and node.type.id in ("Exception", "BaseException")):
                    body_pass = len(node.body) == 1 and isinstance(node.body[0], (ast.Pass, ast.Continue))
                    broad_except[owner] += 1
                    if body_pass:
                        broad_except[owner + ":silent"] += 1
            if isinstance(node, ast.Call):
                f = node.func
                name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
                if name == "print" and isinstance(f, ast.Name):
                    prints[owner] += 1
                if name in ("eval", "exec"):
                    risky[name].append(f"{rel}:{node.lineno}")
                if name in ("run", "Popen", "check_output", "call") and isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "subprocess":
                    risky["subprocess"].append(f"{rel}:{node.lineno}")
                if name in ("extractall", "extract"):
                    risky["zip-extract"].append(f"{rel}:{node.lineno}")
                if name == "load" and isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "yaml":
                    risky["yaml.load"].append(f"{rel}:{node.lineno}")
                if name == "system" and isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "os":
                    risky["os.system"].append(f"{rel}:{node.lineno}")
                if isinstance(f, ast.Attribute) and f.attr in ("insert", "append") and isinstance(f.value, ast.Attribute) and f.value.attr == "path":
                    sys_path.append(f"{rel}:{node.lineno}")
        if "logging" in imps:
            logging_use[owner] += 1
        for node in tree.body:
            if isinstance(node, ast.Assign):
                v = node.value
                if isinstance(v, (ast.Dict, ast.List, ast.Set)) or (isinstance(v, ast.Call) and getattr(v.func, "id", "") in ("dict", "list", "set", "defaultdict", "Counter", "OrderedDict")):
                    names = [t.id for t in node.targets if isinstance(t, ast.Name)]
                    if names and not all(n.isupper() or n.startswith("__") for n in names):
                        module_state.append(f"{rel}:{node.lineno} {','.join(names)}")
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id[:1].isupper():
                names = [t.id for t in node.targets if isinstance(t, ast.Name)]
                module_state.append(f"{rel}:{node.lineno} singleton {','.join(names)} = {node.value.func.id}()")

    sizes.sort(reverse=True)
    funcs.sort(reverse=True)
    nest.sort(reverse=True)
    print(f"RESULT files scanned: {len(files)}; total lines {sum(s for s, _ in sizes)}")
    print("RESULT largest modules:")
    for s, r in sizes[:12]:
        print(f"RESULT   {s:5d} {r}")
    print("RESULT longest functions (nested ones included, so define_server counts its closures):")
    for s, r in funcs[:12]:
        print(f"RESULT   {s:5d} {r}")
    over100 = sum(1 for s, _ in funcs if s > 100)
    over50 = sum(1 for s, _ in funcs if s > 50)
    print(f"RESULT functions: {len(funcs)}; longer than 50 lines {over50}; longer than 100 lines {over100}")
    print("RESULT deepest control-flow nesting:")
    for d, r in nest[:6]:
        print(f"RESULT   depth {d} {r}")
    print(f"RESULT broad 'except Exception/bare' by area: {dict(broad_except)}")
    print(f"RESULT print() calls by area: {dict(prints)}; modules importing logging: {dict(logging_use)}")
    print(f"RESULT shiny/htmltools imported in libs/*/src: {shiny_in_libs or 'none'}")
    print(f"RESULT layer violations (libs): {layer or 'none'}")
    print(f"RESULT sys.path edits: {sys_path or 'none'}")
    for k, v in risky.items():
        print(f"RESULT risky call {k}: {len(v)}: {', '.join(v[:8])}")
    print(f"RESULT module-level mutable state / singletons ({len(module_state)}):")
    for m in module_state[:40]:
        print(f"RESULT   {m}")

    # import graph between app modules (by module file) and cycles
    mod_by_dotted = {v: k for k, v in app_mod_names.items()}
    graph = collections.defaultdict(set)
    for src, imps in app_imports.items():
        for imp in imps:
            target = imp
            while target and target not in mod_by_dotted:
                target = target.rpartition(".")[0]
            if target and mod_by_dotted[target] != src:
                graph[src].add(mod_by_dotted[target])
    # Tarjan SCC
    index, low, onstack, stack, sccs, counter = {}, {}, set(), [], [], [0]

    def strong(v):
        index[v] = low[v] = counter[0]; counter[0] += 1
        stack.append(v); onstack.add(v)
        for w in graph.get(v, ()):
            if w not in index:
                strong(w); low[v] = min(low[v], low[w])
            elif w in onstack:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop(); onstack.discard(w); comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                sccs.append(comp)

    sys.setrecursionlimit(10000)
    for v in list(graph):
        if v not in index:
            strong(v)
    print(f"RESULT app import graph: {len(graph)} modules with imports; cycles (strongly connected sets): {len(sccs)}")
    for c in sccs:
        print("RESULT   cycle:", ", ".join(sorted(x.replace('app/', '') for x in c)))
    fan_in = collections.Counter(t for s in graph.values() for t in s)
    print("RESULT most imported app modules:", ", ".join(f"{k.replace('app/', '')}({v})" for k, v in fan_in.most_common(8)))
    # handlers importing handlers, modules importing handlers
    bad = [(s, t) for s, ts in graph.items() for t in ts if s.startswith("app/modules/") and t.startswith("app/handlers/")]
    print(f"RESULT modules importing handlers (direction violation): {bad or 'none'}")
    hh = [(s, t) for s, ts in graph.items() for t in ts if s.startswith("app/handlers/") and t.startswith("app/handlers/")]
    print(f"RESULT handlers importing other handlers: {hh or 'none'}")
    shiny_in_modules = []
    for p, owner in files:
        if owner == "app" and "/modules/" in p.as_posix():
            if "shiny" in top_imports(ast.parse(p.read_text(errors='replace'))):
                shiny_in_modules.append(p.relative_to(ROOT).as_posix())
    print(f"RESULT app/modules importing shiny: {len(shiny_in_modules)}: {', '.join(m.replace('app/modules/', '') for m in shiny_in_modules)}")


if __name__ == "__main__":
    main()
