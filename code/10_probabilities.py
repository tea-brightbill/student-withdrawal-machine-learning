"""Recover test probabilities from stored parameterizations, without calling pipeline.predict_proba."""
from common import *
import xgboost as xgb
from scipy.special import expit
from scipy.stats import rankdata
d,s=get('predictions')
dev=trainrows(pd.read_pickle('private/base.pkl'))
params=pd.read_csv('results/selection.csv').set_index('model')
checks=[]
def chk(k,rec,route,tol):
    difference=np.abs(rec-s[k].to_numpy())
    assert np.isfinite(difference).all() and difference.max()<tol,(k,difference.max())
    checks.append(dict(model=k,route=route,values=len(rec),max_error=difference.max(),tolerance=tol))
chk('overall',np.repeat(sum(dev.y)/len(dev),len(d)),'counts',1e-12)
mean=dev.groupby('code_module').y.agg(['size','sum'])
chk('module',np.array([mean.loc[m,'sum']/mean.loc[m,'size'] if m in mean.index else dev.y.mean() for m in d.code_module]),'counts',1e-12)
for k in s.columns:
    if k in ('module','overall') or k.endswith('_cal'):continue
    family,f=k.split('_',1)
    model=get(k)
    obs=testrows(pd.read_pickle('private/dedup.pkl')) if f=='dedup' else d
    # Build a fresh numerical design by category lookup and sample moments.
    tr=trainrows(pd.read_pickle('private/dedup.pkl')) if f=='dedup' else dev
    arrays=[]
    for field in features[f]:
        if field in category:
            for c in sorted(tr[field].unique()):
                arrays.append((obs[field]==c).to_numpy(dtype=float))
    for field in features[f]:
        if field in category:continue
        a=obs[field].to_numpy(dtype=float);b=tr[field].to_numpy(dtype=float)
        if field=='decay_share':a=a.round(10);b=b.round(10)
        if family in ('ridge','elastic'):
            sigma=b.std()
            a=(a-b.mean())/(sigma if sigma>0 else 1)
        arrays.append(a)
    z=np.column_stack(arrays)
    assert z.shape[1]==model['model'].n_features_in_
    m=model['model']
    if family in ('ridge','elastic'):
        p=expit((z*m.coef_[0]).sum(axis=1)+m.intercept_[0])
        chk(k,p,'manual design and inverse logit',1e-10)
    if family=='forest':
        res=[]
        for tree in m.estimators_:
            leaf=tree.apply(z)
            freq=tree.tree_.value[leaf,0,:]
            res.append(freq[:,1]/freq.sum(axis=1))
        p=np.stack(res).mean(axis=0)
        chk(k,p,'tree leaf fractions',1e-10)
    if family=='xgb':
        booster=m.get_booster()
        p=expit(booster.predict(xgb.DMatrix(z,nthread=1),output_margin=True).astype(float))
        chk(k,p,'native margins inverse logit',2e-7)
    if k in params.index:
        r=params.loc[k]
        alt=expit(r.alpha+r.beta*logits(s[k].to_numpy()))
        chk(k+'_cal',alt,'logit mapping',1e-10)
assert len(checks)==s.shape[1]
save(pd.DataFrame(checks),'probability_checks','evidence')
print(pd.DataFrame(checks).groupby('route').agg(values=('values','sum'),max_error=('max_error','max')))

