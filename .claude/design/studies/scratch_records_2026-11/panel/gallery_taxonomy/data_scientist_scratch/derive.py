import yaml,glob,os,collections
import polars as pl
AES={'x','y','color','fill','size','group','sample','xend','yend','ymin','ymax','label','alpha','shape'}
rows=[]
for f in sorted(glob.glob('assets/gallery_data/*/data_analysis_recipe.yaml')):
    r=yaml.safe_load(open(f)); d=os.path.dirname(f)
    ds=r['data_schemas']['example']; types={k:v['type'] for k,v in ds['input_fields'].items()}
    steps=ds.get('tier1',{}).get('steps',[])
    p=list(r['analysis_groups'].values())[0]['plots']; pn,pl_=list(p.items())[0]
    t=pl_['taxonomy']; m=pl_['mapping']
    cols=set(v for k,v in m.items() if isinstance(v,str) and v in types)
    num=[c for c in cols if types[c] in('Int64','Float64')]
    cat=[c for c in cols if types[c] not in('Int64','Float64')]
    lay=[l['name'] for l in pl_['layers']]
    geoms=[l for l in lay if l.startswith(('geom_','stat_'))]
    fac=[l for l in lay if l.startswith('facet_')]
    df=pl.read_csv(d+'/example_data.tsv',separator='\t')
    n=df.height
    # per-group n
    gmin=None
    if cat:
        gmin=df.group_by(cat).len()['len'].min()
    rows.append((pn,t['pattern'],t['sample_size'],t['difficulty'],len(geoms),len(fac),len(steps),n,gmin,sorted(num),sorted(cat),[types[c] for c in cols]))
for r in rows: print(r)
print('---- crude derived vs typed (nN,nC; year col counted as Year)')
import re
mis=0
for r in rows:
    pn,pat,*_=r; num=r[9]; cat=r[10]
    yr=[c for c in num if c in('year',)]
    nn=len([c for c in num if c not in yr]); 
    d=(f"{len(yr)} Year, " if yr else "")+f"{nn} Numeric"+(f", {len(cat)} Categorical" if cat else "")
    ok = pat.split(' (')[0]==d
    mis+= (not ok)
    print('OK ' if ok else 'DIFF', pn,'| typed:',pat,'| derived:',d)
print(mis,'of',len(rows))
