"""Paired resampling in the primary cohort. Percentiles always refer to students."""
from common import *
import time
e,pred=get('predictions')
primary=cohorts(e)['primary']
d=e[primary].reset_index(drop=True); y=d.y.to_numpy()
p=pred[primary].reset_index(drop=True)
pairs=[('ridge_F1','ridge_F3'),('ridge_F1','ridge_F2'),('ridge_F2','ridge_F3'),('ridge_F3','ridge_F4'),
       ('xgb_F1','xgb_F3'),('xgb_F1','xgb_F2'),('xgb_F2','xgb_F3'),('xgb_F3','xgb_F4'),
       ('ridge_F3','elastic_F3'),('ridge_F3','forest_F3'),('ridge_F4','forest_F4')]
pairs+=[('ridge_F'+str(i),'xgb_F'+str(i)) for i in range(1,5)]
pairs+=[(k,k+'_cal') for k in p if k+'_cal' in p]
pairs+=[('ridge_F3','ridge_'+s) for s in ['early','dedup','demographic','history']]
from resampling import indexer, band
draw=indexer(d)
rng=np.random.default_rng(SEED+1)
squared=(p.to_numpy()-y[:,None])**2
obs=pd.Series(squared.mean(axis=0),index=p.columns)
fixed=[];detail=[]
for b in range(1000):
    j=draw(rng)
    fixed.append(squared[j].mean(axis=0))
    if b<500:
        for m in ['ridge_F1','ridge_F3','xgb_F3']:
            detail.append(dict(model=m,draw=b,**metrics(y[j],p[m].to_numpy()[j])))
fixed=pd.DataFrame(fixed,columns=p.columns)
detail=pd.DataFrame(detail)
save(fixed,'brier_draws')
save(detail,'metric_draws')
out=[dict(model=k,metric='brier',**band(fixed[k],obs[k])) for k in p]
for k,g in detail.groupby('model'):
    for metric,v in metrics(y,p[k].to_numpy()).items():
        if metric!='brier':out.append(dict(model=k,metric=metric,**band(g[metric],v)))
save(pd.DataFrame(out),'intervals')
paired=[]
for ref,cand in pairs:
    diff=squared[:,p.columns.get_loc(ref)]-squared[:,p.columns.get_loc(cand)]
    paired.append(dict(reference=ref,candidate=cand,n=len(y),students=d.id_student.nunique(),
                  **band(fixed[ref]-fixed[cand],obs[ref]-obs[cand]),sum_loss_difference=diff.sum()))
save(pd.DataFrame(paired),'contrasts')
print('Fixed predictions complete',paired[0],flush=True)

