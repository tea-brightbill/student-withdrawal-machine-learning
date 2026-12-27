"""Build a portable Power BI project. Only curated aggregate cells enter M."""
import json,uuid,hashlib
from pathlib import Path
import pandas as pd
root=Path('PowerBI')
model=root/'Withdrawal.SemanticModel'
report=root/'Withdrawal.Report'
tbl=model/'definition'/'tables'
pgs=report/'definition'/'pages'
urls=['https://developer.microsoft.com/json-schemas/fabric/'+x+'/schema.json' for x in ["pbip/pbipProperties/1.0.0","item/semanticModel/definitionProperties/1.0.0","item/report/definitionProperties/2.0.0","item/report/definition/versionMetadata/1.0.0","item/report/definition/report/2.1.0","item/report/definition/pagesMetadata/1.0.0","item/report/definition/page/2.0.0","item/report/definition/visualContainer/2.1.0"]]
def write(p,t):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(t+'\n',encoding='utf8')
def obj(p,index,**v):write(p,json.dumps({'$schema':urls[index],**v},indent=2,ensure_ascii=False))
def uid(k):return str(uuid.uuid5(uuid.NAMESPACE_URL,'urn:study06:'+k))
def read(k):return pd.read_csv('results/'+k+'.csv')
obj(root/'Day28.pbip',0,version='1.0',artifacts=[{'report':{'path':'Withdrawal.Report'}}],settings={'enableAutoRecovery':True})
obj(model/'definition.pbism',1,version='4.0',settings={})
obj(report/'definition.pbir',2,version='4.0',datasetReference={'byPath':{'path':'../Withdrawal.SemanticModel'}})
obj(report/'definition/version.json',3,version='2.0.0')
obj(report/'definition/report.json',4,themeCollection={},settings={'useStylableVisualContainerHeader':True,'exportDataMode':'AllowSummarized'})
write(tbl.parent/'database.tmdl','database\n\tcompatibilityLevel: 1604')
tables={}
meas={}
def table(t,rows,fields):
    tables[t]=len(rows)
    names=list(rows[0])
    types={key:('string' if isinstance(v,str) else 'int64' if isinstance(v,int) else 'double') for key,v in rows[0].items()}
    def mtype(x):return dict(string='text',int64='Int64.Type',double='number')[types[x]]
    data=',\n\t\t\t\t'.join('{'+', '.join(json.dumps(row[k],ensure_ascii=False,allow_nan=False) for k in names)+'}' for row in rows)
    src='let\n\t\t\t\tCells = #table(type table ['+', '.join(k+' = '+mtype(k) for k in names)+'], {\n\t\t\t\t'+data+'\n\t\t\t\t})\n\t\t\tin\n\t\t\t\tCells'
    string=f'table {t}\n\tlineageTag: {uid(t)}\n'
    for nm,col,fmt in fields:
        string+=f"\n\tmeasure '{nm}' = IF(COUNTROWS('{t}') = 1, SELECTEDVALUE('{t}'[{col}]), BLANK())\n\t\tformatString: {fmt}\n\t\tlineageTag: {uid(t+nm)}\n"
        meas[t+'.'+nm]=col
    for x in names:
        hidden='\t\tisHidden\n' if x.endswith('Key') or types[x]!='string' else ''
        string+=f'\n\tcolumn {x}\n\t\tdataType: {types[x]}\n{hidden}\t\tlineageTag: {uid(t+x)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {x}\n'
    string+=f'\n\tpartition {t} = m\n\t\tmode: import\n\t\tsource =\n\t\t\t{src}'
    write(tbl/(t+'.tmdl'),string)
    write(Path('private/bi')/(t+'.json'),json.dumps(rows,ensure_ascii=False,allow_nan=False))
    assert len({tuple(r[n] for n in names if n.endswith('Key')) for r in rows})==len(rows)
    assert all(list(r)==names for r in rows)
# All sources are public aggregates. One row per model and evaluation cell.
labels={'ridge_F1':'1  Entry | Ridge','ridge_F2':'2  Activity | Ridge','ridge_F3':'3  Weekly | Ridge',
        'xgb_F3':'4  Weekly | XGB','ridge_F4':'5  Submissions | Ridge','xgb_F4':'6  Submissions | XGB'}
idx={k:j+1 for j,k in enumerate(labels)}
P=read('performance')
table('Estimators',[dict(ModelKey=idx[k],Estimator=v) for k,v in labels.items()],[])
pct='0.0%';dec='0.000';num='#,0'
primary=P[P.cohort.eq('primary') & P.model.isin(idx)]
assert len(primary)==6
table('Forecasts',[dict(ModelKey=idx[x.model],Vloss=x.brier,Vmean=x.pred,Vauc=x.auc,Vap=x.ap,Vslope=x.slope,Vskill=x.skill_global) for x in primary.itertuples()],
      [('Brier','Vloss','0.00000'),('Predicted','Vmean',pct),('ROC area','Vauc',dec),('Avg precision','Vap',dec),('Cal slope','Vslope',dec),('Skill','Vskill','0.00%')])
coh={'primary':'Common / new','unseen_CCC':'CCC / new','returning':'Common / returning','all_eligible':'All eligible'}
rs=[dict(ModelKey=idx[x.model],SliceKey=list(coh).index(x.cohort),Population=coh[x.cohort],Vn=int(x.n),Vobs=x.prevalence,Vpred=x.pred,Va=x.auc,Vb=x.brier) for x in P.itertuples() if x.model in idx and x.cohort in coh]
table('Transfer',rs,[('Test n','Vn',num),('Observed risk','Vobs',pct),('Estimated risk','Vpred',pct),('Test AUROC','Va',dec),('Test Brier','Vb','0.00000')])
rs=[dict(ModelKey=idx[x.model],RateKey=int(x.capacity),Budget='%02d%%'%x.capacity,Vn=int(x.selected),Vevents=int(x.captured),Vppv=x.precision,Vrec=x.recall,Vlift=x.lift) for x in read('capacity').itertuples() if x.model in idx]
table('Support',rs,[('Reviewed','Vn',num),('Withdrawals','Vevents',num),('Precision','Vppv',pct),('Recall','Vrec',pct),('Lift','Vlift','0.00')])
features={'age_band':'Age','gender':'Gender','disability':'Disability','deprivation':'Area band','highest_education':'Education'}
rs=[dict(CellKey=i,Attribute=features[x.attribute],Segment=features[x.attribute]+' / '+x.level,Vn=int(x.n),Vevent=int(x.events),Vsel=x.selection,Vrec=x.recall,Vfp=x.fpr,Vfn=x.fnr)
    for i,x in enumerate(read('subgroup_capacity').itertuples()) if x.model=='ridge_F3' and x.capacity==10]
table('Audit',rs,[('Eligible','Vn',num),('Later exits','Vevent',num),('Flag rate','Vsel',pct),('Coverage','Vrec',pct),('False positive','Vfp',pct),('False negative','Vfn',pct)])
rs=[dict(BinKey=i,Activity=str(1+i%5)+'   /   '+x.click_band+' clicks',Period='2013 training' if x.cohort=='development' else '2014J test',Vn=int(x.n),Vevents=int(x.events),Vy=x.prevalence)
     for i,x in enumerate(read('activity_bands').itertuples()) if x.cohort in ['development','primary']]
table('Patterns',rs,[('Enrollments','Vn',num),('Events','Vevents',num),('Exit rate','Vy',pct)])
write(tbl.parent/'model.tmdl','model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n\n'+'\n'.join('ref table '+k for k in tables))
write(tbl.parent/'relationships.tmdl','\n\n'.join(f'relationship {uid(t)}\n\tfromColumn: {t}.ModelKey\n\ttoColumn: Estimators.ModelKey' for t in ['Forecasts','Transfer','Support']))
def lit(x):return {'expr':{'Literal':{'Value':x}}}
def js(s):return lit("'"+s.replace("'","''")+"'")
def color(s):return {'solid':{'color':js(s)}}
def proj(x):
    t,k=x.split('.')
    kind='Measure' if x in meas else 'Column'
    return dict(field={kind:{'Expression':{'SourceRef':{'Entity':t}},'Property':k}},queryRef=x,nativeQueryRef=k)
pages=[]
counts=[]
def item(typ,pos,title='',roles=None,objects=None):
    count=counts[-1];counts[-1]+=1
    name=uid(pages[-1]+str(count)).replace('-','')[:16]
    v=dict(visualType=typ,drillFilterOtherVisuals=True)
    if roles:
        q={k:dict(projections=[proj(x) for x in props]) for k,props in roles.items()}
        v['query']={'queryState':q}
    if title:
        v['visualContainerObjects']=dict(title=[dict(properties=dict(show=lit('true'),text=js(title),fontSize=lit('13D'),bold=lit('true'),fontColor=color('#123756')))],border=[dict(properties=dict(show=lit('true'),color=color('#D3E0E6')))])
    if objects:v['objects']=objects
    x,y,w,h=pos
    obj(pgs/pages[-1]/'visuals'/name/'visual.json',7,name=name,position=dict(x=x,y=y,width=w,height=h,z=count*100,tabOrder=count),visual=v)
def line(pos,txt,sz=13,col='#16405A',bold=False):
    style={'fontFamily':'Segoe UI','fontSize':str(sz)+'pt','color':col,'fontWeight':'bold' if bold else 'normal'}
    item('textbox',pos,objects={'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':txt,'textStyle':style}]}]}}]})
def page(short,heading,sub):
    id=uid(short).replace('-','')[:16]
    pages.append(id);counts.append(0)
    obj(pgs/id/'page.json',6,name=id,displayName=short,displayOption='FitToPage',width=1340,height=780)
    line((24,9,1290,40),'STUDY 06     /     OPEN UNIVERSITY     /     DAY 28                                          '+short.upper(),12,'#037D78',True)
    line((24,46,1290,57),heading,24,'#103551',True)
    line((24,104,1290,54),sub,13)
def end(credit):
    line((24,710,1294,60),credit,11,'#4B6173')
def sl(pos,title,k):item('slicer',pos,title,{'Values':[k]})
def tb(pos,title,cols):item('tableEx',pos,title,{'Values':cols})
def chart(pos,title,cat,y,series=None,bar=False):
    roles={'Category':[cat],'Y':y}
    if series:roles['Series']=[series]
    item('clusteredBarChart' if bar else 'clusteredColumnChart',pos,title,roles)
m='Estimators.Estimator'
page('01   Signals','What does digital behavior add?','6,519 enrollments from 6,517 first-observed students in six returning modules. 987 later withdrawals (15.14%). All estimates below use raw probabilities.')
sl((26,165,272,245),'Feature set and method',m)
chart((315,165,996,245),'Brier skill relative to the 2013 withdrawal rate   /   Higher is better',m,['Forecasts.Skill'],bar=True)
tb((26,426,1285,272),'Identical test enrollments   /   Lower Brier loss is better',[m]+['Forecasts.'+x for x in ['Brier','Skill','Predicted','ROC area','Avg precision','Cal slope']])
end('Activity adds aggregate VLE measures. Weekly adds patterns over time. Submissions adds participation without grades. XGB is XGBoost. Use the slicer or click a bar to inspect an estimate. Totals are blank across distinct cells.')
page('02   Transfer','A new module changes the prediction problem','All eligible combines the three distinct subgroups shown here with returning students in CCC. Each population has its own denominator.')
sl((26,165,245,230),'Population','Transfer.Population')
chart((288,165,1023,230),'Mean predicted withdrawal probability by population',m,['Transfer.Estimated risk'],'Transfer.Population')
sl((26,415,245,275),'Model',m)
tb((288,415,1023,275),'Select a population to compare models or scroll for all combinations',[m,'Transfer.Population']+['Transfer.'+k for k in ['Test n','Observed risk','Estimated risk','Test AUROC','Test Brier']])
end('Common modules appeared in 2013. CCC had no development data. New means no earlier appearance in this dataset. Ranking ability can coexist with a serious underestimate of average risk.')
page('03   Capacity','Who would fall inside a limited review budget?','Each review slot is an enrollment. Captured events are flagged enrollments that later withdrew. No intervention effect was measured.')
sl((26,165,245,230),'Budget','Support.Budget')
chart((288,165,1023,230),'Share of subsequent withdrawals captured',m,['Support.Recall'],'Support.Budget')
sl((26,415,245,275),'Model',m)
tb((288,415,1023,275),'Capacity scenarios   /   Lift compares precision with 15.14% prevalence',[m,'Support.Budget']+['Support.'+k for k in ['Reviewed','Withdrawals','Precision','Recall','Lift']])
end('Budgets are rounded down. One seeded random ordering breaks ties. More coverage comes at the cost of reviewing more enrollments. No individual scores appear in this project.')
page('04   Groups','A common 10% cutoff produces unequal selection','Weekly ridge, primary test. Each attribute partitions the same cohort. Filter to one attribute to avoid comparing overlapping populations.')
sl((26,165,210,255),'Attribute','Audit.Attribute')
chart((254,165,1057,255),'Percentage selected under the global budget','Audit.Segment',['Audit.Flag rate'],bar=True)
tb((26,435,1285,260),'Supported groups only   /   Coverage is recall',['Audit.Segment']+['Audit.'+k for k in ['Eligible','Later exits','Flag rate','Coverage','False positive','False negative']])
end('At least 150 enrollments and 25 of each outcome are required. Labels reflect historical fields. Disability is self-declared. Area bands describe neighborhoods. Differences require investigation and do not establish causes.')
page('05   Participation','Withdrawal rates by recorded activity','Course days 1 to 28, from registration onward. The test population excludes earlier students and the new module.')
sl((26,165,235,225),'Population','Patterns.Period')
chart((278,165,1033,225),'Observed withdrawal rate   /   Interpretation depends on course design','Patterns.Activity',['Patterns.Exit rate'],'Patterns.Period')
tb((26,410,1285,285),'Enrollment counts and subsequent withdrawals',['Patterns.Period','Patterns.Activity','Patterns.Enrollments','Patterns.Events','Patterns.Exit rate'])
end('Record counts are not study time. Zero means no activity was recorded. Prediction does not establish whether adding clicks would change outcomes. Source  /  Kuzilek, Hlosta and Zdrahal, OULAD (UCI 349), CC BY 4.0.')
obj(pgs/'pages.json',5,pageOrder=pages,activePageName=pages[0])
print(tables,len(meas),counts)
write(Path('evidence/bi_inventory.json'),json.dumps(dict(rows=tables,measures=meas,pages=pages,visuals=counts),indent=2))


