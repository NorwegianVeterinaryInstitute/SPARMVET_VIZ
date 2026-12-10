import polars as pl, glob, re, sys, yaml, os
files = set()
for y in glob.glob('config/data_analysis_recipes/**/*.yaml', recursive=True):
    for m in re.finditer(r'path:\s*"?\.?/?([^\s"#]+\.tsv)', open(y).read()):
        files.add(m.group(1))
files |= set(glob.glob('assets/gallery_data/*/example_data.tsv'))
files |= set(glob.glob('assets/test_data/duplicated_1_test_data_ST22_dummy/*.tsv'))
files |= set(glob.glob('assets/test_data/1_test_replacement_data/*.tsv'))
files = sorted(f for f in files if os.path.exists(f))
CAND = ['sample_id','sample','sampleid','id','isolate','isolate_id','strain']
def idcol(cols):
    low = {c.lower().replace(' ','_'):c for c in cols}
    for c in CAND:
        if c in low: return low[c]
    return None
for f in files:
    try:
        df = pl.read_csv(f, separator='\t', infer_schema_length=0, quote_char=None, truncate_ragged_lines=True)
    except Exception as e:
        print(f, 'ERR', e); continue
    c = idcol(df.columns)
    if c is None:
        print(f"{f} | rows={df.height} | no id column ({df.columns[:4]})"); continue
    s = df[c]
    raw = s.to_list()
    def isempty(v): return v is None or v.strip() in ('','-','""','"-"')
    empt = [v for v in raw if isempty(v)]
    from collections import Counter
    ids = [v for v in raw if not isempty(v)]
    cnt = Counter(ids)
    rep = {k:n for k,n in cnt.items() if n>1}
    dup_rows = df.is_duplicated().sum()
    extra=''
    sc = [x for x in df.columns if x.lower()=='scheme']
    if sc and rep:
        pairs = Counter(zip(df[c].to_list(), df[sc[0]].to_list()))
        extra = ' | per(sample,scheme) repeats=' + str({k[0]+'/'+str(k[1]):n for k,n in pairs.items() if n>1 and not isempty(k[0])})
    print(f"{f} | rows={df.height} | idcol={c} | distinct={len(cnt)} | empty={len(empt)} {Counter(empt)} | repeated_ids={len(rep)} {dict(sorted(rep.items(), key=lambda x:-x[1])[:6])} | exact_dup_rows={dup_rows}{extra}")
