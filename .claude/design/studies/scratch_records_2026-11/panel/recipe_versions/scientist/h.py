import sys,yaml,json,hashlib
sys.path.insert(0,'app')
from modules.cache_keys import canonical_hash, hash_text
a="""info: {label: x, version: '1.0'}
# join on id
steps:
  - {op: join, by: sample_id}
  - {op: filter, expr: 'x > 5'}
"""
b=a.replace("# join on id","# join on the id column")             # comment only
c=a.replace("sample_id","Sample_ID")                                  # does something else
d=a.replace("x > 5","x >  5")                                         # whitespace in a string expr
e=a.replace("'1.0'","'1.1'")                                          # version only
for n,t in [('a',a),('b comment',b),('c join key',c),('d expr spacing',d),('e version only',e)]:
    print(n,hash_text(t)[:8],canonical_hash(yaml.safe_load(t))[:8])
