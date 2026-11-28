import sys,os,tempfile,shutil
sys.path.insert(0,'.')
from app.modules.cache_keys import data_analysis_recipe_fileset_hash as H, load_data_analysis_recipe as L
src='config/data_analysis_recipes/pipelines/1_test_data_ST22_dummy.yaml'
d=tempfile.mkdtemp()
a=os.path.join(d,'x.yaml'); shutil.copy(src,a)
b=os.path.join(d,'x_2026-11-17.yaml'); shutil.copy(src,b)
print('same bytes, other name:',H([a],d)[:12],H([b],d)[:12])
d2=tempfile.mkdtemp(); c=os.path.join(d2,'x.yaml'); shutil.copy(src,c)
print('same bytes, other folder, same name:',H([a],d)[:12],H([c],d2)[:12])
# comment edit
open(c,'a').write('\n# typo fixed in comment\n')
print('comment edit file hash:',H([c],d2)[:12])
