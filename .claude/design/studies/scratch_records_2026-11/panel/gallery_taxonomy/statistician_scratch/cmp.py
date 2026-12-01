import yaml,glob,os,re
R='/home/evezeyl/Documents/Insync/gdrive/OBSWORK/20_GITS/SPARMVET_VIZ/assets/gallery_data/'
NUM={'Float64','Int64'}
ok=0;bad=[]
for f in sorted(glob.glob(R+'*/data_analysis_recipe.yaml')):
    r=yaml.safe_load(open(f)); ex=f.split('/')[-2]
    sch=list(r['data_schemas'].values())[0]; ty={k:(v['type'] if isinstance(v,dict) else v) for k,v in sch['input_fields'].items()}
    p=list(list(r['analysis_groups'].values())[0]['plots'].values())[0]
    m=p['mapping']; cols=set(v for k,v in m.items() if k in('x','y','color','fill','size','sample') and isinstance(v,str))
    for l in p['layers']:
        if l['name'].startswith('facet'):
            for v in l['params'].values():
                for s in (v if isinstance(v,list) else [v]):
                    if s in ty: cols.add(s)
    n=sum(ty.get(c) in NUM for c in cols); c=sum(c in ty and ty[c] not in NUM for c in cols)
    t=p['taxonomy']['pattern']; mm=re.match(r'(\d) Numeric(?:, (\d) Categorical)?',t)
    if t.startswith('1 Year'): tn=1+ (0); tc=1 if 'Categorical' in t else 0; tn=2; 
    elif mm: tn=int(mm.group(1)); tc=int(mm.group(2) or 0)
    else: tn,tc=3,0
    if (n,c)==(tn,tc): ok+=1
    else: bad.append((ex,t,(n,c)))
print(ok,len(bad))
for b in bad: print(b)
