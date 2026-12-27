"""Refit sensitivity, using fixed penalties and two independently resampled student sets."""
from common import *
from resampling import indexer, band
e,pred=get('predictions')
dev=trainrows(pd.read_pickle('private/base.pkl'))
mask=cohorts(e)['primary']
d=e[mask].reset_index(drop=True);y=d.y.to_numpy()
selected=pd.read_csv('results/selection.csv',dtype=str).set_index('model')
sample_train=indexer(dev);sample_test=indexer(d)
res=[]
for b in range(200):
    path=Path('private',f'refit_{b}.json')
    if path.exists():
        res.append(json.loads(path.read_text()))
        continue
    a,c=np.random.SeedSequence([SEED,91,b]).spawn(2)
    t=dev.iloc[sample_train(np.random.default_rng(a))]
    ix=sample_test(np.random.default_rng(c))
    row=dict(draw=b,train_enrollments=len(t),test_enrollments=len(ix))
    for f in ['F1','F3']:
        clf=fit('ridge',f,selected.loc['ridge_'+f,'param'],t)
        row[f]=loss(y[ix],predict(clf,d,f)[ix])
    row['gain']=row['F1']-row['F3']
    path.write_text(json.dumps(row));res.append(row)
    if (b+1)%50==0:print('Refit pairs',b+1,flush=True)
res=pd.DataFrame(res)
save(res,'refit_draws')
obs=loss(y,pred.loc[mask,'ridge_F1'].to_numpy())-loss(y,pred.loc[mask,'ridge_F3'].to_numpy())
summary=band(res.gain,obs)
print(summary)
save(pd.DataFrame([summary]),'refit_interval')
