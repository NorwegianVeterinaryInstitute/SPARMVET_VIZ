import polars as pl, numpy as np
from scipy import stats
G='assets/gallery_data/'
def rd(n): return pl.read_csv(G+n+'/example_data.tsv',separator='\t')
pl.Config.set_tbl_rows(60); pl.Config.set_tbl_cols(20)
print("== bar_simple"); d=rd('bar_simple'); print(d.group_by('species').len().sort('species')); print(d['value'].describe())
print(d.group_by(['species','amr_class']).len().sort(['species','amr_class']).pivot(on='amr_class',index='species',values='len'))
print("== bubble"); d=rd('bubble'); print(d); print(np.corrcoef(d['sample_size'],d['mean_resistance'])[0,1])
print("== connected"); print(rd('connected_scatter'))
d=rd('connected_scatter')
for k,g in d.group_by('drug_class'):
    print(k, np.corrcoef(g['resistance_rate'],g['consumption_ddd'])[0,1])
print("== dumbbell"); print(rd('dumbbell'))
print("== line_grouped"); print(rd('line_grouped').pivot(on='species',index='year',values='mean_resistance'))
print("== line_simple"); print(rd('line_simple'))
print("== step"); print(rd('step_chart'))
print("== scatter_smooth");d=rd('scatter_smooth')
print(d.group_by('species').agg(pl.len(), pl.col('year').min().alias('y0'), pl.col('year').max().alias('y1')))
for k,g in d.group_by('species'):
    r=stats.linregress(g['year'],g['resistance_rate']); print(k,r.slope,r.rvalue**2,r.pvalue)
print("== stacked_area"); print(rd('stacked_area').pivot(on='species',index='year',values='count'))
print("== stacked_bar"); print(rd('stacked_bar').pivot(on='amr_class',index='species',values='count'))
print("== proportion"); print(rd('proportion_bar').pivot(on='amr_class',index='species',values='count'))
print("== error_bar"); d=rd('error_bar'); print(d.with_columns(((pl.col('ci_high')-pl.col('mean_mic'))-(pl.col('mean_mic')-pl.col('ci_low'))).alias('asym')))
print("== lollipop"); print(rd('lollipop_advanced'))
print("== tile"); d=rd('tile_simple'); print(d.group_by(['species','amr_class']).len().sort('len').head(5)); print(d.group_by(['species','amr_class']).len()['len'].describe()); 
print(d.group_by(['species','amr_class']).len().shape, d['species'].n_unique(), d['amr_class'].n_unique())
