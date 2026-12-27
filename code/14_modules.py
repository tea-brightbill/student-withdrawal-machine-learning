"""Post-protocol description of the six familiar modules. Uses only aggregate tables."""
from pathlib import Path
from decimal import Decimal as D, localcontext
import csv, io, argparse

MODULES=('AAA','BBB','DDD','EEE','FFF','GGG')
MODELS=('ridge_F1','ridge_F3','xgb_F3')
OUT=Path('exploratory')

def read(name):
    with Path('results',name+'.csv').open(encoding='utf8',newline='') as stream:
        return list(csv.DictReader(stream))

def close(a,b):
    if abs(D(a)-D(b))>D('1e-12'):
        raise ValueError((a,b))

def one(rows):
    [r]=rows
    return r

def compute():
    # Use source decimal strings. Student counts are not additive across modules.
    cells=read('module_results')
    perf=[r for r in read('performance') if r['cohort']=='primary']
    contrasts=read('contrasts')
    def overall(model):return one(r for r in perf if r['model']==model)
    def paired(a,b):
        return one(r for r in contrasts if (r['reference'],r['candidate'])==(a,b))
    def score(k):return D(overall(k)['brier'])
    rows=[]
    for module in MODULES:
        group=[one(r for r in cells if r['model']==k and r['module']==module) for k in MODELS]
        n,events=one({(int(r['n']),int(r['events'])) for r in group})
        a,b,c=[D(r['brier']) for r in group]
        rows.append(dict(module=module,n=n,events=events,ridge_F1=a,ridge_F3=b,xgb_F3=c,
                         behavior_gain=a-b,algorithm_gain=b-c,
                         behavior_sse_reduction=n*(a-b),algorithm_sse_reduction=n*(b-c)))
    total=sum(r['n'] for r in rows)
    for k in MODELS:
        if {r['module'] for r in cells if r['model']==k}!=set(MODULES):raise ValueError(k)
        close(total,overall(k)['n'])
        close(sum(r['events'] for r in rows),overall(k)['events'])
        close(sum(r['n']*r[k] for r in rows),overall(k)['sse'])
    reduction=sum(r['behavior_sse_reduction'] for r in rows)
    for r in rows:
        r.update(enrollment_share=D(r['n'])/total,
                 behavior_contribution=r['behavior_sse_reduction']/reduction,
                 behavior_brier_component=r['behavior_sse_reduction']/total,
                 algorithm_brier_component=r['algorithm_sse_reduction']/total)
    # The algorithm contrast stays in loss units. Do not divide by a small net gain.
    close(sum(r['behavior_contribution'] for r in rows),1)
    mix=[]
    def summarize(label,omitted=(),equal=False):
        left=[r for r in rows if r['module'] not in omitted]
        n=sum(r['n'] for r in left)
        w=[D(1)/len(left) if equal else D(r['n'])/n for r in left]
        def avg(key):return sum(u*r[key] for u,r in zip(w,left))
        out=dict(scenario=label,omitted='+'.join(omitted) or 'none',
                 weighting='module' if equal else 'enrollment',modules=len(left),
                 n=n,events=sum(r['events'] for r in left))
        out.update({k:avg(k) for k in (*MODELS,'behavior_gain','algorithm_gain')})
        close(out['ridge_F1']-out['ridge_F3'],out['behavior_gain'])
        close(out['ridge_F3']-out['xgb_F3'],out['algorithm_gain'])
        mix.append(out)
    summarize('pooled')
    summarize('equal_modules',equal=True)
    for j in MODULES:summarize('omit_'+j,(j,))
    summarize('post_result_omit_DDD_FFF',('DDD','FFF'))
    a,b,c=MODELS
    for label,k,l in [('behavior',a,b),('algorithm',b,c)]:
        g=mix[0][label+'_gain']
        close(g,paired(k,l)['estimate'])
        close(g,score(k)-score(l))
        close(g*total,paired(k,l)['sum_loss_difference'])
        close(g,sum(r[label+'_brier_component'] for r in rows))
    f2=score('ridge_F2')
    close(score(a)-f2,paired(a,'ridge_F2')['estimate'])
    joint=[r for r in rows if r['module'] in ('DDD','FFF')]
    gain=score(a)-score(b)
    summary=dict(n=total,behavior_gain=mix[0]['behavior_gain'],accepted_gain=D(paired(a,b)['estimate']),
        behavior_sse_reduction=reduction,algorithm_gain=mix[0]['algorithm_gain'],
        algorithm_sse_reduction=sum(r['algorithm_sse_reduction'] for r in rows),
        DDD_FFF_n=sum(r['n'] for r in joint),DDD_FFF_share=sum(r['enrollment_share'] for r in joint),
        DDD_FFF_contribution=sum(r['behavior_contribution'] for r in joint),
        F2_fraction_of_gain=(score(a)-f2)/gain,behavior_to_algorithm_ratio=gain/(score(b)-score(c)),
        relative_to_F1=gain/score(a),relative_to_global=1-score(b)/score('overall'))
    close(summary['relative_to_global'],overall(b)['skill_global'])
    return {'module_gains':rows,'evaluation_mix':mix,'reconciliation':[summary]}

def run(check=False):
    with localcontext() as ctx:
        ctx.prec=40
        tables=compute()
    if not check:OUT.mkdir(exist_ok=True)
    for name,rows in tables.items():
        s=io.StringIO()
        w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:format(v,'.18g') if isinstance(v,D) else v for k,v in r.items()})
        p=OUT/(name+'.csv')
        data=s.getvalue().encode('ascii')
        if check:
            if p.read_bytes()!=data:raise ValueError(f'Aggregate mismatch in {p}')
        else:p.write_bytes(data)
    print('Post-protocol reconciliation passed for six modules, two comparisons and nine evaluation summaries.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Compare in memory without writing.')
    run(parser.parse_args().check)
