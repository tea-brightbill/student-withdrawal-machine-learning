"""Validate the released Power BI sources, relationships, roles and numeric cells offline."""
from pathlib import Path
import json,re,csv,math
def obj(p):return json.loads(Path(p).read_text(encoding='utf8'))
def read(name):
    with Path('results',name+'.csv').open(encoding='utf8') as f:return list(csv.DictReader(f))
def verify_bi():
    bi=Path('PowerBI')
    assert obj(bi/'Day28.pbip')['artifacts'][0]['report']['path']=='Withdrawal.Report'
    report=bi/'Withdrawal.Report'
    assert obj(report/'definition.pbir')['datasetReference']['byPath']['path']=='../Withdrawal.SemanticModel'
    model=bi/'Withdrawal.SemanticModel/definition'
    rel=(model/'relationships.tmdl').read_text(encoding='utf8')
    assert sorted(re.findall(r'fromColumn: (\w+).ModelKey',rel))==['Forecasts','Support','Transfer']
    assert rel.count('toColumn: Estimators.ModelKey')==3
    spec=obj('evidence/bi_inventory.json')
    m=['ridge_F1','ridge_F2','ridge_F3','xgb_F3','ridge_F4','xgb_F4']
    slices=['primary','unseen_CCC','returning','all_eligible']
    tables={}
    for name,n in spec['rows'].items():
        t=(model/'tables'/(name+'.tmdl')).read_text(encoding='utf8')
        assert '#table(' in t and not any(s in t for s in ['Web.','File.','Folder.','Odbc.','Sql.'])
        cols=re.findall(r'\n\tcolumn (\w+)',t)
        data=[json.loads('['+row+']') for row in re.findall(r'^\s*\{([^{}\n]+)\},?$',t,re.M)]
        assert len(data)==n and all(len(r)==len(cols) for r in data)
        tables[name]=[dict(zip(cols,r)) for r in data]
        assert len({tuple(r[x] for x in cols if x.endswith('Key')) for r in tables[name]})==n
        for full,value in spec['measures'].items():
            if full.startswith(name+'.'):
                measure=full.split('.')[1]
                assert f"measure '{measure}' = IF(COUNTROWS('{name}') = 1, SELECTEDVALUE('{name}'[{value}]), BLANK())" in t
    assert [r['ModelKey'] for r in tables['Estimators']]==list(range(1,7))
    per={(r['cohort'],r['model']):r for r in read('performance')}
    cap={(int(r['capacity']),r['model']):r for r in read('capacity')}
    audit={i:r for i,r in enumerate(read('subgroup_capacity')) if r['model']=='ridge_F3' and r['capacity']=='10'}
    bands=[r for r in read('activity_bands') if r['cohort'] in ('development','primary')]
    fields={'Forecasts':'brier pred auc ap slope skill_global','Support':'selected captured precision recall lift',
            'Transfer':'n prevalence pred auc brier','Audit':'n events selection recall fpr fnr','Patterns':'n events prevalence'}
    checked=0
    for tab,fs in fields.items():
        for v in tables[tab]:
            if 'ModelKey' in v:k=m[v['ModelKey']-1]
            if tab=='Forecasts':exp=per['primary',k]
            if tab=='Transfer':exp=per[slices[v['SliceKey']],k]
            if tab=='Support':exp=cap[v['RateKey'],k]
            if tab=='Audit':
                exp=audit[v['CellKey']]
                assert v['Segment'].endswith(' / '+exp['level'])
            if tab=='Patterns':
                exp=bands[v['BinKey']]
                assert v['Activity']==str(1+v['BinKey']%5)+'   /   '+exp['click_band']+' clicks'
            values=[z for k,z in v.items() if k.startswith('V')]
            assert len(values)==len(fs.split())
            for x,f in zip(values,fs.split()):
                assert math.isclose(x,float(exp[f]),abs_tol=2e-12)
                checked+=1
    assert checked==396 and len(spec['measures'])==25
    pg=report/'definition/pages'
    assert obj(pg/'pages.json')['pageOrder']==spec['pages']
    for page,n in zip(spec['pages'],spec['visuals']):
        meta=obj(pg/page/'page.json')
        visuals=list((pg/page).glob('visuals/*/visual.json'))
        assert len(visuals)==n
        for path in visuals:
            visual=obj(path);p=visual['position']
            assert 0<=p['x']<p['x']+p['width']<=meta['width'] and 0<=p['y']<p['y']+p['height']<=meta['height']
            for role in visual['visual'].get('query',{}).get('queryState',{}).values():
                for field in role['projections']:
                    ref=field['queryRef'];t,k=ref.split('.')
                    if 'Measure' in field['field']:assert ref in spec['measures']
                    else:assert isinstance(tables[t][0][k],str)
    with Path('evidence/live_dax.csv').open(encoding='utf-8-sig') as f:live=list(csv.DictReader(f))
    assert sum(int(r['Values']) for r in live)==checked and all(r['TotalsBlank']=='True' and float(r['MaxAbsError'])<1e-9 for r in live)
    print('PASS. Power BI source, relationships, 396 values, 25 measures, 37 visuals and live check record')
if __name__=='__main__':verify_bi()
