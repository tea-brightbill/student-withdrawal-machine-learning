"""Separate labels and exposure-safe predictors. The only link is the complete enrollment key."""
from pathlib import Path
import pandas as pd,numpy as np,duckdb,json,hashlib
from datetime import date,timedelta
import calendar
db=duckdb.connect('private/study.duckdb')
q=db.execute
q("set threads=2; set memory_limit='750MB'; set preserve_insertion_order=false")
for p,h in json.loads(Path('evidence/registration.json').read_text())['sha256'].items():
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
def write(df,f):df.to_csv('results/'+f+'.csv',index=False,lineterminator='\n')
K="code_module,code_presentation,id_student"
keys=K.split(',')
# Calendar bounds are deliberately conservative, allowing the full duration after day zero.
d=q('select * from courses order by 2,1').df()
def start(p,last):
    y=int(p[:4]);m={'J':10,'B':2}[p[-1]]
    return date(y,m,calendar.monthrange(y,m)[1] if last else 1)
origin=start('2014J',False)+timedelta(days=28)
d['earliest_landmark']=d.code_presentation.map(lambda p:start(p,False)+timedelta(days=28))
d['latest_finish']=[start(p,True)+timedelta(days=int(n)) for p,n in zip(d.code_presentation,d.module_presentation_length)]
d['days_before_test']=d.latest_finish.map(lambda x:(origin-x).days)
d['mature']=d.days_before_test>60
d['horizon_days']=d.module_presentation_length-28
assert (d.mature==d.code_presentation.str.startswith('2013')).all()
write(d,'calendar')
q(f"""create or replace table endpoints as
select {K},case when date_registration is null then 'missing_registration'
when date_registration>28 then 'late_registration'
when date_unregistration<=28 then 'exit_through_28'
when final_result='Withdrawn' and date_unregistration is null then 'undated_exit'
when date_unregistration>module_presentation_length then 'outside_duration'
when final_result<>'Withdrawn' and date_unregistration is not null then 'discordant'
else 'eligible' end as disposition, final_result,
(final_result='Withdrawn')::int as y, date_unregistration,
min(code_presentation) over(partition by id_student)<code_presentation as prior
from enrolled""")
# Primary predictors do not read endpoints. Treat missing registration as day 0 only in sensitivity.
q(f"""create or replace table entry as select {K},right(code_presentation,1) as season,
highest_education, date_registration, num_of_prev_attempts, studied_credits,
gender,age_band,disability,coalesce(imd_band,'Unknown') area,
greatest(1,coalesce(date_registration,0)) as firstday
from studentInfo join studentRegistration using({K})
where coalesce(date_registration,0)<=28""")
weeks=[]
for w in range(1,5):
    lo=7*w-6;hi=w*7
    weeks.append(f'coalesce(sum(hits) filter(where day_no between {lo} and {hi}),0) w{w}')
qweeks=','.join(weeks)
def rebuild(mode):
    cut='where date<=28' if mode=='removed' else ''
    clicks='case when date>28 then sum_click+100000 else sum_click end' if mode=='changed' else 'sum_click'
    scut='where date_submitted<=28' if mode=='removed' else ''
    banked='case when date_submitted>28 then 1-is_banked else is_banked end' if mode=='changed' else 'is_banked'
    # These views pass all dates in the base and changed cases. Future dates are excluded inside construction.
    q(f"create or replace temp view interaction as select {K},id_site,date as day_no,{clicks} as hits from studentVle {cut}")
    q(f"create or replace temp view submit as select {K},date_submitted,{banked} as banked from submissions {scut}")
    unique='distinct' if mode=='dedup' else ''
    q(f"""create or replace temp table observed as select {unique} {K},id_site,day_no,hits
      from interaction join entry using({K}) where day_no<=28 and day_no>=coalesce(date_registration,-1000)""")
    q(f"""create or replace temp table daily as select {K},day_no,sum(hits)::bigint as hits
      from observed where day_no between 1 and 28 group by all""")
    q(f"""create or replace temp table act as select {K},sum(hits)::bigint as clicks,count(*) as active,
      28-max(day_no) as recency, max(hits) as peak,
      sum(hits*pow(0.5,(28-day_no)/7.0)) as decay,
      max(gap) as maxgap,{qweeks}
      from (select *,day_no-lag(day_no,1,firstday-1) over(partition by {K} order by day_no)-1 gap
      from daily join entry using({K})) group by all""")
    q(f"""create or replace temp table kinds as select {K},
      count(distinct id_site) filter(where day_no>=1) sites,
      sum(hits) filter(where day_no>=1 and activity_type='forumng') forum,
      sum(hits) filter(where day_no>=1 and activity_type in ('quiz','externalquiz')) quiz,
      sum(hits) filter(where day_no>=1 and activity_type='oucontent') content,
      sum(hits) filter(where day_no<1) early
      from observed join vle using(code_module,code_presentation,id_site) group by all""")
    q(f"""create or replace temp table part as select {K}, count(*) submissions,28-max(date_submitted) lastsubmit
      from submit join entry using({K}) where banked=0 and date_submitted between firstday and 28 group by all""")
    q(f"""create or replace temp table tall as select e.*,coalesce(clicks,0) total,coalesce(active,0) days_on,
      coalesce(recency,28) since,coalesce(peak,0) max_hits,coalesce(decay,0) discounted,
      greatest(maxgap,recency) longest,coalesce(sites,0) breadth,coalesce(forum,0) forum,
      coalesce(quiz,0) quiz,coalesce(content,0) content,coalesce(early,0) early,
      coalesce(submissions,0) submitted,coalesce(lastsubmit,28) since_submit,
      coalesce(w1,0) w1,coalesce(w2,0) w2,coalesce(w3,0) w3,coalesce(w4,0) w4
      from entry e left join act using({K}) left join kinds using({K}) left join part using({K})""")
    raw=q('select * from tall order by '+K).df()
    exposed=29-raw.firstday
    assert len(raw)==q("select count(*) from entry").fetchone()[0] and not raw.duplicated(keys).any()
    assert (raw.total==raw[['w1','w2','w3','w4']].sum(axis=1)).all()
    assert raw.total.sum()==q('select sum(hits) from observed where day_no>=1').fetchone()[0]
    assert (raw.days_on<=exposed).all()
    x=raw[keys+'season highest_education gender age_band disability area num_of_prev_attempts studied_credits'.split()].copy()
    x['lead_log']=np.log1p((-raw.date_registration.fillna(0)).clip(lower=0))
    x['exposure']=exposed
    x['click_log']=np.log1p(raw.total.astype(float))
    x['active_fraction']=raw.days_on/exposed
    x['resource_log']=np.log1p(raw.breadth)
    x['days_since']=raw.since
    x['no_activity']=(raw.total==0).astype(int)
    for w in range(1,5):
        at_risk=(w*7-raw.firstday+1).clip(0,7)
        x[f'week{w}_log_rate']=np.log1p(raw[f'w{w}'].astype(float)/at_risk.clip(lower=1))
    x['late_share']=(raw.w3+raw.w4)/raw.total.clip(lower=1)
    x['peak_share']=raw.max_hits/raw.total.clip(lower=1)
    x['gap_fraction']=raw.longest.fillna(exposed)/exposed
    x['decay_share']=raw.discounted/raw.total.clip(lower=1)
    for name in ('forum','quiz','content'):x[name+'_share']=raw[name]/raw.total.clip(lower=1)
    x['submitted_log']=np.log1p(raw.submitted)
    x['days_since_submit']=raw.since_submit
    x['early_log']=np.log1p(raw.early.astype(float))
    assert x.notna().all().all()
    checks=dict(rows=len(x),active=int(raw.days_on.gt(0).sum()),clicks=int(raw.total.sum()),submissions=int(raw.submitted.sum()),
                max_day=q('select max(day_no) from observed').fetchone()[0])
    print(mode,checks,flush=True)
    return x,checks
x,checks=rebuild('base')
for mode in ('removed','changed'):
    alt,check=rebuild(mode)
    pd.testing.assert_frame_equal(x,alt,check_exact=False,rtol=0,atol=1e-12)
    assert checks==check
    print('Largest absolute change',float((x.select_dtypes('number')-alt.select_dtypes('number')).abs().max().max()))
reduced,duplicate_check=rebuild('dedup')
assert reduced[keys].equals(x[keys])
checks.update(dedup_clicks=duplicate_check['clicks'],invariance=['removed','changed'],tolerance=1e-12)
endpoint=q('select * from endpoints').df()
assert len(endpoint)==32593 and not endpoint.duplicated(keys).any()
flow=endpoint.groupby(['code_presentation','disposition']).size().unstack(fill_value=0).reset_index()
write(flow,'flow')
write(q('select final_result,count(*) as enrollments,count(date_unregistration) as dated,count(*) filter(where date_unregistration<=28) as through28,count(*) filter(where date_registration is null) as no_registration from enrolled group by 1 order by 1').df(),'outcomes')
for frame,key in [(x,'base'),(reduced,'dedup')]:
    linked=frame.merge(endpoint,on=keys,validate='1:1')
    assert len(linked)==len(frame)
    linked.to_pickle('private/'+key+'.pkl')
Path('evidence/feature_checks.json').write_text(json.dumps(checks,indent=2))
print(flow.to_string(index=False));print('Input rows by period before outcome filtering',x.code_presentation.value_counts().to_dict())
db.close()
