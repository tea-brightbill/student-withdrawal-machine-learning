"""Evaluation only. Single rows have a unique cohort, model and (where relevant) stratum or capacity."""
from common import *
from scipy.stats import rankdata
from scipy.special import xlogy
e,scores=get('predictions')
dev=annotate(trainrows(pd.read_pickle('private/base.pkl')))
sets=cohorts(e)
def count(g):
    return dict(n=len(g),students=g.id_student.nunique(),events=int(g.y.sum()),prevalence=g.y.mean())
performance=[];bands=[];modules=[];group=[];cap=[];subcap=[];sufficient=[]
def sums(y,p):
    return dict(sum_pred=p.sum(),sse=((y-p)**2).sum(),nll=-(xlogy(y,np.clip(p,1e-7,1-1e-7))+xlogy(1-y,np.clip(1-p,1e-7,1-1e-7))).sum())
def binned(y,p):
    for b in np.unique(riskbands(p)):
        j=riskbands(p)==b
        yield dict(band=b,n=int(j.sum()),events=int(y[j].sum()),mean_pred=p[j].mean(),observed=y[j].mean(),**sums(y[j],p[j]))
def support(y):return len(y)>=150 and min(y.sum(),len(y)-y.sum())>=25
def flag_stats(y,chosen):
    tp=int(y[chosen].sum());n=int(chosen.sum());ne=int(y.sum())
    return dict(selected=n,captured=tp,selection=n/len(y),recall=tp/ne,fnr=1-tp/ne,fpr=(n-tp)/(len(y)-ne),
         precision=tp/n if n else np.nan,lift=tp/n/y.mean() if n else np.nan)
for scope,mask in sets.items():
    d=e[mask].reset_index(drop=True);y=d.y.to_numpy();pframe=scores.loc[mask].reset_index(drop=True)
    for k in scores:
        p=pframe[k].to_numpy()
        info=dict(cohort=scope,model=k,**count(d))
        v=metrics(y,p)
        performance.append(dict(**info,**v,**sums(y,p),skill_global=1-v['brier']/loss(y,pframe.overall),
                          skill_module=1-v['brier']/loss(y,pframe.module)))
        if scope!='primary':continue
        for b in binned(y,p):bands.append(dict(model=k,**b))
        # Pairwise credit for AUC, unnormalised AP and score equations for joint calibration.
        W=rankdata(p)[y==1].sum()-y.sum()*(y.sum()+1)/2
        z=logits(p);res=y-expit(v['intercept']+v['slope']*z)
        sufficient.append(dict(model=k,auc_credit=W,pairs=int(y.sum()*(len(y)-y.sum())),ap_precision_total=v['ap']*y.sum(),
           calibration_score_0=res.sum(),calibration_score_1=res@z,n_unique=len(np.unique(p))))
        order=rank(p,tie_order(d))
        selections={}
        for pct in rates:
            j=np.zeros(len(y),bool);j[order[:len(y)*pct//100]]=True
            selections[pct]=j
            threshold=p[order[j.sum()-1]]
            cap.append(dict(model=k,capacity=pct,**count(d),**flag_stats(y,j),
                people=int(d.id_student[j].nunique()),tied_at_cut=int((p==threshold).sum()),ties_selected=int((j&(p==threshold)).sum())))
        for name in facets:
            for label,sub in d.groupby(name):
                ix=sub.index.to_numpy();a=y[ix];c=p[ix]
                keep=support(a)
                fields=dict(model=k,attribute=name,level=label,**count(sub),supported=keep)
                group.append(dict(**fields,**(metrics(a,c) if keep else {})))
                if keep:
                    for pct,j in selections.items():
                        subcap.append(dict(**fields,capacity=pct,**flag_stats(a,j[ix])))
        for m,sub in d.groupby('code_module'):
            ix=sub.index.to_numpy()
            modules.append(dict(model=k,module=m,**count(sub),**metrics(y[ix],p[ix])))
for name,records in [('performance',performance),('calibration',bands),('module_results',modules),('subgroups',group),('capacity',cap),
                    ('subgroup_capacity',subcap),('metric_components',sufficient)]:
    if name=='calibration':save(pd.DataFrame(records),'calibration_unpooled','private')
    else:save(pd.DataFrame(records),name)
# Assess distribution and drift separately from model comparisons. Use all 2013 OOF labels for descriptive references.
shift=[];engage=[];mix=[];outcomes=[]
for label,d in [('development',dev)]+[(s,e[mask]) for s,mask in sets.items()]:
    for f in ['code_module','final_result',*facets]:
        for level,w in d.groupby(f):
            shift.append(dict(cohort=label,attribute=f,level=level,n=len(w),share=len(w)/len(d)))
    for field,series in [('clicks',np.expm1(d.click_log)),('resources',np.expm1(d.resource_log)),('active_fraction',d.active_fraction),
                      ('since',d.days_since),('no_recorded_activity',d.no_activity),('late_registration',d.exposure.lt(28).astype(float)),
                      ('registration_lead_days',np.expm1(d.lead_log.astype(float))),('any_submission',d.submitted_log.gt(0).astype(float)),
                      ('imd_unknown',d.area.eq('Unknown').astype(float))]:
        engage.append(dict(cohort=label,feature=field,n=len(d),mean=series.mean(),q25=series.quantile(.25),
                     median=series.median(),q75=series.quantile(.75)))
    for m,w in d.groupby('code_module'):mix.append(dict(cohort=label,module=m,share=len(w)/len(d),**count(w)))
    for b,w in d.groupby(pd.cut(np.rint(np.expm1(d.click_log)),[-1,0,25,100,300,1e7],labels=['0','1–25','26–100','101–300','301+']),observed=True):
        outcomes.append(dict(cohort=label,click_band=b,**count(w)))
for name,records in [('composition',shift),('engagement',engage),('module_mix',mix),('activity_bands',outcomes)]:
    save(pd.DataFrame(records),name)
primary=e[sets['primary']]
D=pd.DataFrame(mix)
a=D.query("cohort=='development'").set_index('module')
b=D.query("cohort=='primary'").set_index('module')
rate=(a.prevalence*b.share).sum()
save(pd.DataFrame([dict(development=dev.y.mean(),standardized=rate,primary=primary.y.mean(),
            mix_component=rate-dev.y.mean(),within_component=primary.y.mean()-rate)]),'shift')
drift=[]
for m in ('ridge_F1','ridge_F3','ridge_F4','xgb_F3','xgb_F4'):
    prm=pd.read_csv('results/selection.csv',dtype=str).set_index('model').loc[m,'param']
    v=get('oof_'+m+'_'+prm.replace('/','-'))
    for season,ix in [('both',np.ones(len(dev),bool)),('2013B',dev.season.eq('B')),('2013J',dev.season.eq('J'))]:
        drift.append(dict(model=m,development_wave=season,**count(dev[ix]),**metrics(dev.loc[ix,'y'].to_numpy(),v[ix])))
save(pd.DataFrame(drift),'internal')
# Private input for a separate R implementation. Never publish.
mask=sets['primary']
v=e.loc[mask,['id_student','code_module','y',*facets]].copy()
v['tie']=tie_order(v)
pd.concat([v,scores[mask]],axis=1).to_csv('private/for_R.csv',encoding='utf8',index=False)
print(pd.DataFrame(performance).query("cohort=='primary'")[['model','brier','auc','ap','intercept','slope','pred']].round(5).to_string(index=False))
print('Primary mix adjustment',rate)

