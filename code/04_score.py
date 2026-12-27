"""One frozen 2014J scoring pass. Write probabilities and linkage only to private storage."""
from common import *
from datetime import datetime,timezone
seal=json.loads(Path('evidence/development.json').read_text())
for p,h in seal['sha256'].items():assert filehash(p)==h
for p,h in json.loads(Path('private/locked.json').read_text()).items():assert filehash(Path('private',p))==h
assert not Path('private/predictions.pickle').exists()
d=pd.read_pickle('private/base.pkl')
dev=trainrows(d)
t=d.loc[d.code_presentation.eq('2014J')].reset_index(drop=True)
frozen=pd.read_csv('results/selection.csv')
pool=dev.y.mean()
freq=dev.groupby('code_module').y.mean()
pred={'overall':np.full(len(t),pool),'module':t.code_module.map(freq).fillna(pool).to_numpy()}
checks=[]
for r in frozen.itertuples():
    m=get(r.model)
    p=predict(m,t,r.features)
    pred[r.model]=p
    pred[r.model+'_cal']=expit(r.alpha+r.beta*logits(p))
    altered=t.copy()
    for k in forbidden.intersection(t):altered[k]=0
    assert np.array_equal(matrix(t,r.features),matrix(altered,r.features))
    difference=np.abs(p-predict(m,altered,r.features))
    print(r.model,'negative control max absolute deviation',difference.max(),flush=True)
    assert difference.max()<2e-14
    checks.append(dict(model=r.model,inputs=len(features[r.features]),encoded=m['model'].n_features_in_,forbidden_fields=0,
                        probabilities_changed_over_tolerance=0,max_abs_difference=difference.max(),fit_rows=len(dev)))
for f in ('early','demographic','history','dedup'):
    tmp=t
    if f=='dedup':
        u=pd.read_pickle('private/dedup.pkl')
        tmp=u.loc[u.code_presentation.eq('2014J')].reset_index(drop=True)
        assert tmp[['code_module','id_student']].equals(t[['code_module','id_student']])
    pred['ridge_'+f]=predict(get('ridge_'+f),tmp,f)
P=pd.DataFrame(pred)
assert (P.ge(0)&P.le(1)).all().all() and not P.isna().any().any()
base=t.disposition.eq('eligible')
e=annotate(t.loc[base].reset_index(drop=True))
scores=P.loc[base].reset_index(drop=True)
members=cohorts(e)
past=set(d.loc[d.code_presentation.ne('2014J'),'id_student'])
assert not set(e.loc[members['all_unseen'],'id_student'])&past
assert not set(e.loc[members['primary'],'id_student'])&set(dev.id_student)
assert set(e.loc[members['primary'],'code_module'])==set(dev.code_module)
assert len(e)==9123
roll=[]
for name,mask in members.items():
    sub=e.loc[mask]
    roll.append(dict(cohort=name,enrollments=len(sub),students=sub.id_student.nunique(),events=int(sub.y.sum()),
               prevalence=sub.y.mean(),dev_student_overlap=len(set(sub.id_student)&set(dev.id_student)),prior_students=sub.loc[sub.prior,'id_student'].nunique()))
save(pd.DataFrame(roll),'cohorts')
save(pd.DataFrame(checks),'feature_allowlist','evidence')
# Ambiguities are separate changes from the shared primary cohort. No model is updated.
masks=(~t.prior)&t.code_module.ne('CCC')
obs=((t.no_activity==0)|(t.early_log>0))
allowed=t.date_unregistration.isna()|t.date_unregistration.gt(28)
extra={'assume_undated_later':t.disposition.eq('undated_exit'),
       'use_later_exit_date':t.disposition.eq('discordant'),
       'missing_registration_with_access':t.disposition.eq('missing_registration')&obs&allowed&
             (t.date_unregistration.notna()==t.y.eq(1))}
amb=[]
for tag,include in dict(strict=base,**extra).items():
    mask=(base|include)&masks
    y=t.y[mask].to_numpy().copy()
    if tag=='use_later_exit_date':y[include[mask].to_numpy()]=1
    for k in ['ridge_F1','ridge_F3','xgb_F3','ridge_F4']:
        amb.append(dict(rule=tag,model=k,n=len(y),added=int((~base & mask).sum()),events=int(y.sum()),prevalence=y.mean(),**metrics(y,P.loc[mask,k].to_numpy())))
save(pd.DataFrame(amb),'ambiguous')
dump((e,scores),'predictions')
Path('private/scores.json').write_text(json.dumps(dict(scoring_utc=datetime.now(timezone.utc).isoformat(),
     private_sha256=filehash('private/predictions.pickle'),rows=len(e),models=len(scores.columns))))
print(pd.DataFrame(roll).to_string(index=False))

