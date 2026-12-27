"""Independent enrollment, activity and submission audit directly from the authenticated flat files."""
from pathlib import Path
import csv,math,json
from collections import defaultdict, Counter
import pandas as pd,numpy as np
def records(t):
    with Path('private/source',t+'.csv').open(encoding='ascii',newline='') as f:
        it=csv.reader(f);next(it)
        yield from it
def numeric(v):return int(v) if v!='?' else None
C={(m,p):int(t) for m,p,t in records('courses')}
I={(r[0],r[1],int(r[2])):r[-1] for r in records('studentInfo')}
R={(m,p,int(s)):(numeric(a),numeric(b)) for m,p,s,a,b in records('studentRegistration')}
assert len(I)==len(R)==32593 and set(R)==set(I) and len(C)==22
a={i:(m,p) for m,p,i,*_ in records('assessments')}
v={(m,p,i):c for i,m,p,c,*_ in records('vle')}
assert len(v)==6364 and len(a)==206
rows=defaultdict(lambda:np.zeros(29,dtype=np.int64))
sites=defaultdict(set);activity=Counter();sub=defaultdict(list)
agg=Counter()
for m,p,s,site,t,h in records('studentVle'):
    key=m,p,int(s)
    typ=v[m,p,site]
    start,end=R[key]
    day=int(t);count=int(h)
    agg['interactions']+=1;agg['clicks']+=count
    if day>28 or (start is not None and (day<start or start>28)):continue
    if day<1:rows[key][0]+=count;continue
    rows[key][day]+=count;sites[key].add(site)
    if typ in ('forumng','quiz','externalquiz','oucontent'):
        activity[key,'quiz' if typ=='externalquiz' else typ]+=count
print(dict(agg),flush=True)
for ident,s,t,bank,g in records('studentAssessment'):
    m,p=a[ident]
    key=m,p,int(s);start,end=R[key]
    agg['assessment_rows']+=1
    if bank=='0' and max(1,start or 0)<=int(t)<=28:sub[key].append(int(t))
assert agg=={'interactions':10655280,'clicks':39605099,'assessment_rows':173912}
earlier={s for m,p,s in I if p!='2014J'}
accepted=set()
for key,outcome in I.items():
    m,p,s=key
    start,end=R[key]
    if start is None or start>28: continue
    if outcome=='Withdrawn':
        if end is None or not 28<end<=C[m,p]:continue
    elif end is not None:continue
    accepted.add(key)
d=pd.read_pickle('private/base.pkl')
assert set(map(tuple,d.loc[d.disposition.eq('eligible'),['code_module','code_presentation','id_student']].values))==accepted
worst=0;verified=0;n=0;primary=set()
for r in d.itertuples():
    k=m,p,s=r.code_module,r.code_presentation,r.id_student
    if k not in accepted:continue
    if p=='2014J' and s not in earlier and m!='CCC':primary.add(k)
    assert r.y==int(I[k]=='Withdrawn')
    h=rows[k];f=max(1,R[k][0]);e=29-f
    day=h[1:];total=sum(map(int,day));den=max(1,total)
    on=np.flatnonzero(day)+1
    seq=[f-1,*on,29]
    gap=max(y-x-1 for x,y in zip(seq,seq[1:]))
    v=dict(exposure=e,lead_log=math.log1p(max(0,-R[k][0])),click_log=math.log1p(total),active_fraction=len(on)/e,
        resource_log=math.log1p(len(sites[k])),days_since=28-max(on,default=0),no_activity=int(not total),
        late_share=sum(day[14:])/den,peak_share=max(day)/den,gap_fraction=gap/e,early_log=math.log1p(h[0]),
        decay_share=sum(h[t]*2**((t-28)/7) for t in range(1,29))/den,submitted_log=math.log1p(len(sub[k])),
        days_since_submit=28-max(sub[k],default=0),forum_share=activity[k,'forumng']/den,
        quiz_share=activity[k,'quiz']/den,content_share=activity[k,'oucontent']/den)
    for j in range(4):
        v[f'week{j+1}_log_rate']=math.log1p(sum(day[7*j:7*j+7])/max(1,min(e-(21-7*j),7)))
    worst=max(worst,max(abs(z-getattr(r,b)) for b,z in v.items()))
    verified+=len(v);n+=1
assert worst<1e-10 and n==len(accepted)
df=pd.read_csv('private/for_R.csv',usecols=['code_module','id_student','y'])
assert {(m,'2014J',s) for m,s in zip(df.code_module,df.id_student)}==primary
dev=d.loc[d.code_presentation.str.startswith('2013')&d.disposition.eq('eligible')]
assert set(dev.id_student).isdisjoint(df.id_student)
folds=pd.read_pickle('private/folds.pickle')
assert all(len(set(folds[dev.id_student.to_numpy()==s]))==1 for s in dev.id_student.unique())
result=dict(**agg,eligible=n,primary=len(primary),numeric_feature_checks=verified,max_error=float(worst),development_overlap=0,split_students=0)
print(result)
Path('evidence/independent_source.json').write_text(json.dumps(result,indent=2))
