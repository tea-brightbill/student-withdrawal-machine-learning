"""Common, deterministic definitions. Run from the repository root."""
from pathlib import Path
import hashlib,json,warnings,pickle
import numpy as np,pandas as pd
from scipy.special import expit,logit
from scipy.optimize import minimize
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import roc_auc_score,average_precision_score
from xgboost import XGBClassifier

SEED=61028
groups={'F0':['code_module','season'],'F1':['highest_education','lead_log','exposure'],
        'F2':['click_log','active_fraction','resource_log','days_since','no_activity'],
        'F3':['week1_log_rate','week2_log_rate','week3_log_rate','week4_log_rate','late_share','peak_share','gap_fraction','decay_share','forum_share','quiz_share','content_share'],
        'F4':['submitted_log','days_since_submit']}
features={k:sum([v for key,v in groups.items() if key<=k],[]) for k in groups}
sensitive=['age_band','gender','disability','area']
for k,fields in dict(demographic=sensitive,history=['num_of_prev_attempts','studied_credits'],early=['early_log'],dedup=[]).items():
    features[k]=features['F3']+fields
category=['code_module','season','highest_education']+sensitive
forbidden={'id_student','code_presentation','y','prior','final_result','date_unregistration','disposition','score','date_submitted','is_banked'}
def matrix(d,f):
    names=features[f]
    assert not forbidden.intersection(names) and len(names)==len(set(names))
    x=d[names].copy()
    if 'decay_share' in x:x['decay_share']=x.decay_share.round(10)
    assert x.notna().all().all()
    return x
def trainrows(d):
    return d.loc[d.code_presentation.isin(['2013B','2013J']) & d.disposition.eq('eligible')].reset_index(drop=True)
def predict(clf,d,f):
    assert list(clf.feature_names_in_)==features[f]
    return clf.predict_proba(matrix(d,f))[:,1].astype(float)
def estimator(family,f,param):
    cat=[k for k in features[f] if k in category]
    num=[k for k in features[f] if k not in category]
    transform=ColumnTransformer([('category',OneHotEncoder(handle_unknown='ignore',sparse_output=False),cat),
         ('continuous',StandardScaler() if family in ['ridge','elastic'] else 'passthrough',num)],remainder='drop')
    if family=='ridge':model=LogisticRegression(C=float(param),solver='lbfgs',max_iter=2000,tol=1e-8)
    elif family=='elastic':model=LogisticRegression(C=float(param),l1_ratio=0.5,solver='saga',max_iter=18000,tol=1e-5,random_state=SEED)
    elif family=='forest':model=RandomForestClassifier(n_estimators=220,min_samples_leaf=int(param),max_features='sqrt',n_jobs=2,random_state=SEED)
    elif family=='xgb':
        depth,n=map(int,param.split('/'))
        model=XGBClassifier(tree_method='hist',learning_rate=.05,min_child_weight=10,reg_lambda=2,subsample=.85,colsample_bytree=.85,
                      objective='binary:logistic',n_jobs=2,random_state=SEED,max_depth=depth,n_estimators=n)
    else:raise KeyError(family)
    return Pipeline([('transform',transform),('model',model)])
def fit(family,f,param,d):
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning)
        clf=estimator(family,f,param).fit(matrix(d,f),d.y.to_numpy())
    assert list(clf.feature_names_in_)==features[f]
    return clf
def logits(p):return logit(np.clip(p,1e-7,1-1e-7))
def cal(y,p):
    # Joint intercept and slope in an unpenalized logistic calibration model.
    x=logits(p)
    if np.ptp(x)<1e-9 or len(np.unique(y))<2:return np.nan,np.nan
    z=np.column_stack((np.ones(len(x)),x))
    b=np.array([0.,1.])
    for i in range(50):
        m=expit(z@b);g=z.T@(m-y)
        if abs(g).max()<1e-7:return tuple(b)
        step=np.linalg.solve(z.T@(z*(m*(1-m))[:,None]),g)
        b-=step/max(1,np.max(abs(step))/3)
    raise ArithmeticError('Calibration did not converge')
def filehash(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(df,name,where='results'):
    df.to_csv(Path(where,name+'.csv'),index=False,lineterminator='\n')
def dump(obj,name):
    dest=Path('private',name+'.pickle')
    tmp=dest.with_suffix('.partial')
    with tmp.open('wb') as f:pickle.dump(obj,f,protocol=5)
    tmp.replace(dest)
def get(name):
    with Path('private',name+'.pickle').open('rb') as f:return pickle.load(f)
def loss(y,p):return np.mean((y-p)**2)
def tie_order(d):
    # Identity-independent random tie key assigned in a reproducibly sorted cohort.
    return np.random.default_rng(SEED).permutation(len(d))
def rank(p,tie):return np.lexsort((tie,-p))
def riskbands(p):return np.searchsorted([.05,.1,.15,.20,.25,.30,.40,.50],p,side='right')
def metrics(y,p):
    a,b=cal(y,p)
    c=np.clip(p,1e-7,1-1e-7)
    return dict(brier=loss(y,p),logloss=-np.mean(y*np.log(c)+(1-y)*np.log1p(-c)),
       auc=roc_auc_score(y,p),ap=average_precision_score(y,p),pred=p.mean(),intercept=a,slope=b)
def cohorts(d):
    common=d.code_module.ne('CCC')
    new=~d.prior
    return dict(primary=common&new,unseen_CCC=(~common)&new,returning=common&~new,all_common=common,
                all_unseen=new,all_eligible=common|~common)
def testrows(d):
    return d.loc[d.code_presentation.eq('2014J') & d.disposition.eq('eligible')].reset_index(drop=True)
def annotate(d):
    t=d.copy()
    t['deprivation']=d.area.map(lambda s:'Unknown' if s=='Unknown' else ['0–20','20–40','40–60','60–80','80–100'][int(s.split('-')[0])//20])
    return t
facets=['age_band','gender','disability','deprivation','highest_education']
rates=(5,10,20,30)

