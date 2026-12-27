"""Tune only within 2013 data. Checkpoint each completed family and information set."""
from common import *
from sklearn.model_selection import StratifiedGroupKFold
from datetime import datetime,timezone
import psutil,time
dev=trainrows(pd.read_pickle('private/base.pkl'))
assert len(dev)==11792
assert not Path('private/locked.json').exists(), 'Rebuild only in a clean working copy.'
y=dev.y.to_numpy()
splits=list(StratifiedGroupKFold(n_splits=4,shuffle=True,random_state=SEED).split(dev,y,dev.id_student))
foldnum=np.full(len(dev),-1);audit=[]
for j,(tr,va) in enumerate(splits):
    assert set(dev.id_student.iloc[tr]).isdisjoint(dev.id_student.iloc[va])
    foldnum[va]=j
    audit.append(dict(fold=j+1,train=len(tr),train_students=dev.id_student.iloc[tr].nunique(),validation=len(va),
              validation_students=dev.id_student.iloc[va].nunique(),validation_events=int(y[va].sum()),overlap=0))
assert (foldnum>=0).all()
save(pd.DataFrame(audit),'folds','evidence')
dump(foldnum,'folds')
search={'ridge':([*groups],['0.001','0.01','0.1','1','10']),
        'elastic':(['F3'],['0.01','0.1','1']),
        'forest':(['F3','F4'],['5','20','60']),
        'xgb':(['F1','F2','F3','F4'],['2/70','2/180','4/70','4/180'])}
rows=[];chosen=[];coefs=[]
start=time.time()
for fam,(sets,grid) in search.items():
    for f in sets:
        tag=fam+'_'+f
        for param in grid:
            path='oof_'+tag+'_'+param.replace('/','-')
            if not Path('private',path+'.pickle').exists():
                p=np.full(len(y),np.nan)
                for tr,va in splits:
                    m=fit(fam,f,param,dev.iloc[tr])
                    p[va]=predict(m,dev.iloc[va],f)
                assert np.isfinite(p).all()
                dump(p,path)
            p=get(path)
            rows.append(dict(model=tag,param=param,n=len(y),events=int(y.sum()),brier=loss(y,p),
                **{'fold'+str(i+1):loss(y[v],p[v]) for i,(_,v) in enumerate(splits)}))
        winner=min(rows[-len(grid):],key=lambda r:r['brier'])
        param=winner['param']
        oof=get('oof_'+tag+'_'+param.replace('/','-'))
        alpha,beta=cal(y,oof)
        assert beta>0
        chosen.append(dict(model=tag,family=fam,features=f,param=param,oof_brier=winner['brier'],alpha=alpha,beta=beta))
        if not Path('private',tag+'.pickle').exists():dump(fit(fam,f,param,dev),tag)
        clf=get(tag)
        if fam in ('ridge','elastic'):
            labels=clf['transform'].get_feature_names_out()
            coefs.extend(dict(model=tag,feature=l,coefficient=b) for l,b in zip(['intercept',*labels],[clf['model'].intercept_[0],*clf['model'].coef_[0]]))
        print(tag,param,winner['brier'],alpha,beta,'sec',round(time.time()-start,1),flush=True)
c=next(r['param'] for r in chosen if r['model']=='ridge_F3')
for f in ('demographic','history','early','dedup'):
    dx=dev if f!='dedup' else trainrows(pd.read_pickle('private/dedup.pkl'))
    assert dx[['code_module','id_student','code_presentation','y']].equals(dev[['code_module','id_student','code_presentation','y']])
    dump(fit('ridge',f,c,dx),'ridge_'+f)
save(pd.DataFrame(rows),'search');save(pd.DataFrame(chosen),'selection')
save(pd.DataFrame(coefs),'coefficients')
freq=dev.groupby('code_module').y.agg(['size','sum','mean']).reset_index()
save(freq,'module_baseline')
filelist=['code/03_train.py','code/common.py','code/02_features.py','results/search.csv','results/selection.csv','results/module_baseline.csv','docs/Protocol.md']
freeze=dict(utc=datetime.now(timezone.utc).isoformat(),stage='development complete, before scoring 2014J',
            students=int(dev.id_student.nunique()),enrollments=len(y),events=int(y.sum()),parameters=len(rows),folds=4,
            sha256={p:filehash(p) for p in filelist})
Path('private/locked.json').write_text(json.dumps({p.name:filehash(p) for p in Path('private').glob('*.pickle')},indent=2))
with Path('evidence/development.json').open('x') as w:json.dump(freeze,w,indent=2)
print(freeze,flush=True)
