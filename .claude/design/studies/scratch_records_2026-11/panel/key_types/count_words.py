import re, os, collections, json
roots = ["app","docs","libs","config","assets","README.md",".claude/rules","CLAUDE.md"]
skip = ("/_site/","/build/","/.venv/","/tests/","/__pycache__/","/.claude/worktrees/","/.quarto/","/site_libs/","/_freeze/", "/tmp/")
words = {
 "primary key": re.compile(r"primary[ _-]?keys?", re.I),
 "entity key": re.compile(r"entity[ _-]?keys?", re.I),
 "is_entity_key": re.compile(r"is_entity_key"),
 "join key": re.compile(r"join[ _-]?keys?", re.I),
 "sample id (prose)": re.compile(r"sample[ _]id", re.I),
}
def group(p):
    if p.startswith(".claude/rules") or p=="CLAUDE.md": return "agent rules"
    if p.startswith("docs/"): return "docs (.qmd/.yaml, user)"
    if p.endswith("README.md"): return "READMEs (developer)"
    if p.startswith("libs/utils/src/utils/recipe_check.py"): return "checker messages and code"
    if p.startswith("app/handlers") or p.startswith("app/src") or p.startswith("app/modules"): return "app code (UI texts + comments)"
    if p.startswith("config/"): return "recipes and config"
    if p.startswith("assets/"): return "scripts and gallery"
    return "libs code and comments"
res = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.Counter()))
ex = collections.defaultdict(lambda: collections.defaultdict(list))
for r in roots:
    paths=[]
    if os.path.isfile(r): paths=[r]
    else:
        for d,_,fs in os.walk(r):
            for f in fs: paths.append(os.path.join(d,f))
    for p in paths:
        pp="/"+p
        if any(s in pp for s in skip): continue
        if not p.endswith((".py",".md",".qmd",".yaml",".yml",".txt",".css",".html",".json")): continue
        try: lines=open(p,encoding="utf-8").read().splitlines()
        except Exception: continue
        for i,l in enumerate(lines,1):
            for w,rx in words.items():
                n=len(rx.findall(l))
                if n:
                    g=group(p); res[w][g][p]+=n
                    if len(ex[w][g])<3: ex[w][g].append(f"{p}:{i}: {l.strip()[:110]}")
out={}
for w in words:
    print("=====",w, "TOTAL", sum(sum(c.values()) for c in res[w].values()))
    for g,c in sorted(res[w].items()):
        top=c.most_common(3)
        print(f"  {g}: {sum(c.values())} in {len(c)} files; top {top}")
        for e in ex[w][g][:2]: print("      ",e)
