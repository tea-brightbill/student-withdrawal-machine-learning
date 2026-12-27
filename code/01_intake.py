"""Validate every source relation. Keep raw and linked tables local."""
import duckdb,json
from pathlib import Path
import pandas as pd
db=duckdb.connect('private/study.duckdb')
db.execute("set threads=2;set memory_limit='750MB';set preserve_insertion_order=false")
q=db.execute
def val(s):return q(s).fetchone()[0]
def table(s):return q(s).df()
def write(df,f):df.to_csv('results/'+f+'.csv',index=False,lineterminator='\n')
cm="code_module,code_presentation"
ek=cm+',id_student'
sk=cm+',id_site'
ak='id_student,id_assessment'
keys=dict(courses=cm,studentInfo=ek,studentRegistration=ek,assessments="id_assessment",studentAssessment=ak,vle=sk,studentVle=ek+',id_site,date')
rows=[];miss=[]
for t,key in keys.items():
    q(f"""create or replace table {t} as select * from read_csv('private/source/{t}.csv',header=true,nullstr='?',sample_size=50000,strict_mode=true)""")
    cols=[r[0] for r in q('describe '+t).fetchall()]
    total=val(f"select count(*) from {t}")
    null=q("select "+",".join(f'count(*)-count({c})' for c in cols)+" from "+t).fetchone()
    for name,n in zip(cols,null):
        assert not (n and name in key.split(','))
        miss.append(dict(relation=t,field=name,missing=n))
    # Count surplus rows per key, then exact row duplicates. Bound memory by presentation.
    def extra(fields):
        parts=[''] if t!='studentVle' else [f"where code_presentation='{p}' and code_module='{m}'" for m,p in q('select '+cm+' from courses').fetchall()]
        return sum(val(f"select count(*)-count(distinct ({fields})) from {t} {part}") for part in parts)
    dup=extra(key)
    exact=extra(','.join(cols)) if dup else 0
    rows.append(dict(relation=t,rows=total,fields=len(cols),missing=sum(null),extra_keys=dup,extra_exact=exact))
    print(rows[-1],flush=True)
    assert t=='studentVle' or dup==0
write(pd.DataFrame(rows),'relations');write(pd.DataFrame(miss),'missing')
assert val('select count(distinct id_student) from studentInfo')==28785
assert val("select count(distinct code_module) from courses")==7
assert val("select count(*) from studentInfo")==32593 and val("select count(*) from studentVle")==10655280
q(f"""create or replace table enrolled as select * from studentInfo join studentRegistration using({ek}) join courses using({cm})""")
q("create or replace table submissions as select * from studentAssessment join assessments using(id_assessment)")
joins=[]
for child,parent,key in [('studentInfo','courses',cm),('studentRegistration','studentInfo',ek),('studentInfo','studentRegistration',ek),('assessments','courses',cm),('vle','courses',cm),('studentAssessment','assessments','id_assessment'),('submissions','enrolled',ek),('studentVle','vle',sk),('studentVle','enrolled',ek)]:
    n=val('select count(*) from '+child)
    matched=val(f'select count(*) from {child} join {parent} using ({key})')
    assert matched<=n
    joins.append(dict(child=child,parent=parent,original=n,matched=matched,unmatched=n-matched))
assert not any(x['unmatched'] for x in joins)
write(pd.DataFrame(joins),'links')
s="select count(*) n, sum(sum_click) clicks, min(sum_click) min_clicks, max(sum_click) max_clicks, min(date) earliest,max(date) latest, count(distinct date) filter(where date between 0 and 28) covered_days,count(*) filter(where date<0) precourse, count(*) filter(where date between 0 and 28) through28 from studentVle"
write(table('select '+cm+','+s.split('select ')[1]+' group by all order by 1,2'),'coverage')
stats=table(s).astype('int64').iloc[0].to_dict()
for k,s in dict(students="count(distinct id_student) from enrolled",sites="count(distinct id_site) from vle",negative_duration="count(*) from enrolled where date_registration>date_unregistration",no_reg="count(*) from enrolled where date_registration is null",late="count(*) from enrolled where date_registration>28",no_withdrawal_day="count(*) from enrolled where final_result='Withdrawn' and date_unregistration is null",nonwithdrawal_dated="count(*) from enrolled where final_result!='Withdrawn' and date_unregistration is not null",after_end="count(*) from enrolled where date_unregistration>module_presentation_length",at28="count(*) from enrolled where date_unregistration=28",max_reg="max(date_registration) from enrolled",max_unregistration="max(date_unregistration) from enrolled",submission_min="min(date_submitted) from submissions",submission_max="max(date_submitted) from submissions",banked="count(*) from submissions where is_banked=1",score_min="min(score) from submissions",score_max="max(score) from submissions",prior_vle="count(*) from studentVle join enrolled using("+ek+") where date<date_registration",after_exit_vle="count(*) from studentVle join enrolled using("+ek+") where date>date_unregistration",early_nonbanked="count(*) from submissions where date_submitted<=28 and is_banked=0",pre_reg_submission="count(*) from submissions join enrolled using("+ek+") where date_submitted<date_registration and is_banked=0").items():stats[k]=val("select "+s)
print(stats,flush=True)
Path('evidence/intake.json').write_text(json.dumps(stats,indent=2))
print(table('select final_result,count(*) n, count(*) filter(where date_unregistration<=28) by28, count(*) filter(where date_unregistration is null) missing_exit, count(*) filter(where date_registration is null) missing_reg, count(*) filter(where date_unregistration>module_presentation_length) beyond from enrolled group by all'))
print(table("select code_module,code_presentation,module_presentation_length,count(*) n,max(date_registration) lastreg,max(date_unregistration) lastexit from enrolled group by all order by 2,1").to_string(index=False))
print(table("select activity_type,count(*) n from vle group by all").to_string(index=False))
print(table("select distinct imd_band from enrolled order by 1"))
db.close()
