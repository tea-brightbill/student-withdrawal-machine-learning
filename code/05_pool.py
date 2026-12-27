"""Release grouped calibration only. Merge sparse neighboring bins without conditioning on outcomes."""
from pathlib import Path
import pandas as pd
source=Path('private/calibration_unpooled.csv')
d=pd.read_csv(source)
def combine(g):
    cells=[];chunk=[];n=0
    for r in g.sort_values('band').itertuples():
        chunk.append(r);n+=r.n
        if n>=30:
            cells.append(chunk);n=0;chunk=[]
    if chunk:cells[-1]+=chunk
    for c in cells:
        row={k:sum(getattr(r,k) for r in c) for k in ('n','events','sum_pred','sse','nll')}
        yield dict(model=c[0].model,band_first=c[0].band,band_last=c[-1].band,**row,
                   mean_pred=row['sum_pred']/row['n'],observed=row['events']/row['n'])
z=pd.DataFrame([v for _,g in d.groupby('model') for v in combine(g)])
assert z.n.min()>=30 and (z.groupby('model').n.sum()==6519).all()
z.to_csv('results/calibration.csv',index=False,lineterminator='\n')
print('Smallest pooled calibration cell',z.n.min())
