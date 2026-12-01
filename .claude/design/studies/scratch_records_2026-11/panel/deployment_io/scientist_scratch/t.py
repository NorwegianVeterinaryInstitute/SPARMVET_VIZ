import sys,tempfile,pathlib
sys.path.insert(0,'.')
from app.modules.cache_keys import dataset_file_hashes,batch_hash_of
from ingestion.ingestor import find_dataset_file
d=pathlib.Path(tempfile.mkdtemp());a=d/'shared';b=d/'own';a.mkdir();b.mkdir()
(a/'ds1.tsv').write_text('x\n1\n');(b/'ds1.tsv').write_text('x\n1\n')
h=lambda p:batch_hash_of(dataset_file_hashes({'ds1':p}))
print('same bytes two places same hash:',h(a/'ds1.tsv')==h(b/'ds1.tsv'))
(b/'ds1.tsv').write_text('x\r\n1\r\n');print('CRLF differs:',h(a/'ds1.tsv')!=h(b/'ds1.tsv'))
print('missing:',dataset_file_hashes({'ds1':d/'nope.tsv'}))
(a/'DS1.tsv').write_text('x\n');print('case:',find_dataset_file(a,'ds1'),find_dataset_file(a,'ds 1'))
(a/'ds1.parquet').write_text('x')
try: find_dataset_file(a,'ds1')
except Exception as e: print('both ->',type(e).__name__)
