"""Run in an unmodified checkout with Python 3.11+. No network or private files."""
from pathlib import Path
from statistics import mean,stdev
import csv,json,re,hashlib,math,sys,base64
if not __debug__:raise RuntimeError('Run without -O')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def obj(p):return json.loads(Path(p).read_text(encoding='utf8'))
def rows(name,base='results'):
    with Path(base,name+'.csv').open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def eq(a,b,eps=2e-10):
    assert math.isclose(float(a),float(b),rel_tol=eps,abs_tol=eps),(a,b)
def unique(d,*keys):
    assert len({tuple(r[k] for k in keys) for r in d})==len(d)
def ci(values,r):
    v=sorted(values);n=len(v)
    def quant(t):
        x=t*(n-1);i=int(x)
        return v[i]+(x-i)*(v[i+1]-v[i])
    eq(n,r['draws'])
    for k,u in zip(['mean','sd','lo','hi'],[mean(v),stdev(v),quant(.025),quant(.975)]):eq(u,r[k])
mf=Path('MANIFEST.sha256')
entries=mf.read_text(encoding='ascii').splitlines()
files={s[66:]:s[:64] for s in entries}
assert len(entries)==len(files) and all(re.fullmatch('[0-9a-f]{64}  .+',s) for s in entries)
actual={p.as_posix() for p in Path('.').rglob('*') if p.is_file() and '.git' not in p.parts and p!=mf}
assert actual==set(files),actual^set(files)
for p,h in files.items():assert not Path(p).is_symlink() and sha(p)==h,p
print('Manifest and membership match:',len(files),'payload files')
for p in Path('.').rglob('*.md'):
    for link in re.findall(r'\]\(([^)\s]+)\)',p.read_text(encoding='utf8')):
        if link.startswith(('https://','#')):continue
        target=(p.parent/link.split('#')[0]).resolve()
        assert target.is_relative_to(Path.cwd()) and target.is_file(),(p,link)
reg=obj('evidence/registration.json');freeze=obj('evidence/development.json')
assert reg['utc']<freeze['utc']
for s in (reg,freeze):
    for p,h in s['sha256'].items():assert files[p]==h
source=obj('evidence/source.json')
assert len(source['members'])==8 and source['archive_bytes']==46748244
assert len(rows('relations'))==7 and len(rows('coverage'))==22
assert all(r['unmatched']=='0' and r['original']==r['matched'] for r in rows('links'))
assert sum(int(r['n']) for r in rows('coverage'))==10655280
assert sum(float(r['clicks']) for r in rows('coverage'))==39605099
assert all(r['covered_days']=='29' for r in rows('coverage'))
for r in rows('calendar'):
    assert (int(r['days_before_test'])>60)==r['code_presentation'].startswith('2013')
    assert int(r['module_presentation_length'])==28+int(r['horizon_days'])
flow=rows('flow')
assert sum(sum(int(v) for k,v in r.items() if k!='code_presentation') for r in flow)==32593
assert sum(int(r['eligible']) for r in flow)==27420
assert [int(r['eligible']) for r in flow]==[4117,7675,6505,9123]
cohorts={r['cohort']:r for r in rows('cohorts')}
a=cohorts['primary']
assert [int(a[k]) for k in ('enrollments','students','events','dev_student_overlap','prior_students')]==[6519,6517,987,0,0]
folds=rows('folds','evidence')
assert len(folds)==4 and all(r['overlap']=='0' for r in folds)
for k,n in [('validation',11792),('validation_students',11672),('validation_events',1999)]:eq(sum(int(r[k]) for r in folds),n)
grid=rows('search');choice=rows('selection')
assert len(grid)==50 and len(choice)==12
for r in choice:
    w=min((x for x in grid if x['model']==r['model']),key=lambda x:float(x['brier']))
    assert w['param']==r['param'];eq(r['oof_brier'],w['brier'])
assert all(int(r['forbidden_fields'])==int(r['probabilities_changed_over_tolerance'])==0 for r in rows('feature_allowlist','evidence'))
p=rows('performance');unique(p,'model','cohort')
assert len(p)==180
d={r['model']:r for r in p if r['cohort']=='primary'}
assert len(d)==30
for r in p:
    c=cohorts[r['cohort']];n=int(r['n'])
    for k in ['students','events','prevalence']:eq(c[k],r[k])
    eq(n,c['enrollments']);eq(int(r['events'])/n,r['prevalence'])
    for u,v in [('sum_pred','pred'),('sse','brier'),('nll','logloss')]:eq(float(r[u])/n,r[v])
    for k,b in [('skill_global','overall'),('skill_module','module')]:
        ref=next(z for z in p if z['cohort']==r['cohort'] and z['model']==b)
        eq(1-float(r['brier'])/float(ref['brier']),r[k])
bins=rows('calibration')
assert min(int(r['n']) for r in bins)>=30
for r in bins:
    eq(float(r['sum_pred'])/int(r['n']),r['mean_pred']);eq(int(r['events'])/int(r['n']),r['observed'])
for r in rows('metric_components'):
    k=r['model'];z=d[k];b=[v for v in bins if v['model']==k]
    for u in ['n','events','sum_pred','sse','nll']:eq(sum(float(v[u]) for v in b),z[u])
    eq(r['pairs'],987*(6519-987));eq(float(r['auc_credit'])/int(r['pairs']),z['auc'])
    eq(float(r['ap_precision_total'])/987,z['ap'])
    if k=='overall':assert not z['intercept'] and not z['slope']
    else:
        for j in '01':eq(r['calibration_score_'+j],0,2e-7)
draws=rows('brier_draws');extra=rows('metric_draws');pairs=rows('contrasts')
assert len(draws)==1000 and len(extra)==1500 and len(pairs)==31
for r in rows('intervals'):
    k=r['model'];m=r['metric']
    eq(r['estimate'],d[k][m])
    ci([float(v[k]) for v in draws] if m=='brier' else [float(v[m]) for v in extra if v['model']==k],r)
for r in pairs:
    u,v=r['reference'],r['candidate']
    eq(float(d[u]['brier'])-float(d[v]['brier']),r['estimate'])
    eq(float(r['sum_loss_difference'])/6519,r['estimate'])
    ci([float(b[u])-float(b[v]) for b in draws],r)
assert (pairs[0]['reference'],pairs[0]['candidate'])==('ridge_F1','ridge_F3')
ri=rows('refit_interval')[0];rd=rows('refit_draws')
eq(ri['estimate'],pairs[0]['estimate'])
assert list(map(lambda r:int(r['draw']),rd))==list(range(200))
for b in rd:eq(float(b['F1'])-float(b['F3']),b['gain'])
ci([float(v['gain']) for v in rd],ri)
print('PASS. Cohorts, time bounds, 50 settings, 180 metric rows, 31 paired gains and bootstrap summaries')
groups=rows('subgroups');caps=rows('capacity');sc=rows('subgroup_capacity')
unique(groups,'model','attribute','level');unique(sc,'model','attribute','level','capacity');unique(caps,'model','capacity')
assert (len(groups),len(caps),len(sc))==(540,120,1800)
for r in groups:
    n,e=int(r['n']),int(r['events']);ok=(n>=150 and min(e,n-e)>=25)
    assert ok==(r['supported']=='True')==bool(r['brier'])
    eq(e/n,r['prevalence'])
for r in caps+sc:
    n,e,k,tp=[int(r[x]) for x in ['n','events','selected','captured']]
    if 'attribute' not in r:assert n==6519 and e==987 and k==n*int(r['capacity'])//100
    eq(k/n,r['selection']);eq(tp/e,r['recall']);eq(1-tp/e,r['fnr']);eq((k-tp)/(n-e),r['fpr'])
    if k:eq(tp/k,r['precision']);eq(tp*n/(k*e),r['lift'])
    else:assert not r['precision'] and not r['lift']
for k,z in d.items():
    for label in {r['attribute'] for r in groups}:
        v=[r for r in groups if r['attribute']==label and r['model']==k]
        assert sum(int(r['n']) for r in v)==6519 and sum(int(r['events']) for r in v)==987
        if all(r['supported']=='True' for r in v):
            for metric in ['brier','logloss','pred']:eq(sum(float(r[metric])*int(r['n']) for r in v)/6519,z[metric])
            for t in (r for r in caps if r['model']==k):
                w=[r for r in sc if r['attribute']==label and r['model']==k and r['capacity']==t['capacity']]
                for col in ['selected','captured']:eq(sum(int(r[col]) for r in w),t[col])
for key in ['independent_R','probability_checks']:
    assert all(float(r['max_error'])<float(r['tolerance']) for r in rows(key,'evidence'))
assert sum(int(r['values']) for r in rows('probability_checks','evidence'))==273690
print('PASS. Group support, capacity, denominators, independent numerical checks')
from check_bi import verify_bi
verify_bi()
import runpy
runpy.run_path('code/14_modules.py')['run'](check=True)
html=Path('report/Study.html').read_text(encoding='utf8')
assert html.count('<section id=')==21 and Path('report/Study.pdf').read_bytes().startswith(b'%PDF')
assert set(re.findall(r'href="#p(\d+)"',html))==set(re.findall(r'<section id="p(\d+)"',html))==set(map(str,range(1,22)))
img=re.findall('base64,([^"]+)',html)
assert len(img)==9
for a,b in zip(sorted(Path('figures').glob('*.png')),img):assert a.read_bytes()==base64.b64decode(b)
print('PASS. Report structure, navigation targets and figure content. No model fitting performed.')


