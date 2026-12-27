"""Aggregate figures for the day-28 study, in numerical order of appearance."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
navy='#193651';teal='#00796e';red='#b54b18';gray='#516879';light='#d6e3e8'
mpl.rcParams.update({'figure.facecolor':'white','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
'axes.edgecolor':light,'axes.labelcolor':navy,'axes.titlecolor':navy,'text.color':navy,'font.size':12,'axes.titleweight':'bold',
'xtick.color':gray,'ytick.color':navy,'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True,
'legend.frameon':False,'legend.fontsize':11,'svg.hashsalt':'study06','font.family':'DejaVu Sans'})
out=Path('figures');out.mkdir(exist_ok=True)
def read(k):return pd.read_csv('results/'+k+'.csv')
def draw(height,axis='x',panels=1):
    f,ax=plt.subplots(1,panels,figsize=(9.6,height),layout='constrained')
    for a in np.atleast_1d(ax):a.grid(axis=axis,c=light,lw=.85)
    return f,ax
def save(n):
    for ext in ('png','svg'):
        f.savefig(out/(n+'.'+ext),dpi=235,metadata={'Date':None} if ext=='svg' else {})
    plt.close(f)
def pct(a,axis='x'):getattr(a,axis+'axis').set_major_formatter(PercentFormatter(1,decimals=0))
def head(a,s):a.set_title(s,loc='left',fontsize=13,pad=12)
def leg(a,n=2):a.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=n,borderaxespad=0)
d=read('contrasts')
f,a=draw(3.4)
for j,(u,v,label) in enumerate([('ridge_F1','ridge_F3','All activity  /  F1 to F3'),('ridge_F1','ridge_F2','Aggregates  /  F1 to F2'),('ridge_F2','ridge_F3','Weekly patterns  /  F2 to F3'),('ridge_F3','xgb_F3','Boosting  /  same F3'),('ridge_F3','ridge_F4','Submissions  /  F3 to F4')]):
    m=d[(d.reference==u)&(d.candidate==v)].iloc[0]
    y=4-j;c=teal if j==0 else navy
    a.plot([m.lo*1e3,m.hi*1e3],[y,y],color=c,lw=3)
    a.scatter(m.estimate*1e3,y,c=c,s=95,edgecolor='white',zorder=3)
    a.text(-.06,y,label,ha='right',va='center',transform=a.get_yaxis_transform(),fontweight='bold' if j==0 else 'normal')
a.set(yticks=[],ylim=(-.55,4.55),xlim=(-.6,4.2),xlabel='Reduction in mean squared probability error  ×  1,000')
a.axvline(0,c=red,ls='--',lw=1.4);save('01_gains')
f,a=draw(3.15,'y')
d=read('activity_bands')
for j,(k,l,c) in enumerate([('development','2013 development',navy),('primary','2014J primary test',teal)]):
    g=d[d.cohort==k];x=np.arange(len(g))+(j-.5)*.36
    a.bar(x,g.prevalence,width=.335,color=c,label=l)
    for b,v in zip(x,g.prevalence):a.text(b,v+.005,f'{v:.1%}',ha='center',fontsize=10)
a.set(xticks=np.arange(len(g)),xticklabels=g.click_band,ylim=(0,.29),ylabel='Withdrawal rate',xlabel='Recorded clicks on course days 1–28')
pct(a,'y');leg(a);save('02_clicks')
f,a=draw(3.25,'y')
d=read('performance');d=d[d.cohort=='primary'].set_index('model')
for k,l,m,c in [('ridge','Ridge','o',teal),('xgb','XGBoost','s',navy)]:
    g=d.loc[[k+'_F'+str(i) for i in range(1,5)]]
    a.plot(range(4),g.brier,label=l,marker=m,markersize=8,lw=2.4,color=c)
a.axhline(d.loc['overall','brier'],color=red,ls='--',label='2013 constant')
a.set(xticks=range(4),xticklabels=['F1   Entry','F2   Aggregate','F3   Weekly','F4   Submissions'],ylabel='Brier score',ylim=(.1229,.1294),xlim=(-.22,3.22))
leg(a,3);save('03_models')
d=read('calibration')
f,axs=draw(3.55,'both',2)
lim=max(.45,np.ceil(d[d.model.isin(['ridge_F3','xgb_F4'])][['mean_pred','observed']].to_numpy().max()*10)/10)
for j,(a,k,l) in enumerate(zip(axs,['ridge_F3','xgb_F4'],['Ridge   /   F3','XGBoost   /   F4'])):
    g=d[d.model==k]
    a.plot([0,lim],[0,lim],ls='--',lw=1.5,c=gray)
    a.plot(g.mean_pred,g.observed,color=navy,lw=1.5)
    a.scatter(g.mean_pred,g.observed,s=32+g.n*.13,c=teal,edgecolor='white',zorder=3)
    a.set(xlim=(0,lim+.015),ylim=(0,lim+.015),xlabel='Mean prediction')
    if not j:a.set_ylabel('Observed rate')
    pct(a);pct(a,'y');head(a,l)
save('04_reliability')
d=read('module_results').query('model=="ridge_F3"')
q=read('performance').query('model=="ridge_F3" and cohort=="unseen_CCC"').assign(module='CCC  /  new')
d=pd.concat((d,q));y=np.arange(len(d))[::-1]
f,a=draw(4.1)
a.hlines(y,d.pred,d.prevalence,color='#93a8b4',lw=3)
a.scatter(d.pred,y,color=navy,s=78,label='Predicted',zorder=2)
a.scatter(d.prevalence,y,color=red,s=82,marker='D',label='Observed',zorder=3,edgecolor='white')
a.set(yticks=y,yticklabels=[f'{k}    (n = {n:,})' for k,n in zip(d.module,d.n)],xlim=(0,.303),ylim=(-.6,6.6),xlabel='Subsequent withdrawal probability')
pct(a);leg(a);save('05_transport')
d=read('coefficients').query("model=='ridge_F3'")
s=d[d.feature.str.startswith('continuous__')].set_index('feature').coefficient
s.index=s.index.str.replace('continuous__','')
labs={'click_log':'Total clicks (log)','resource_log':'Distinct resources (log)','active_fraction':'Active fraction','week2_log_rate':'Week 2 click rate (log)','late_share':'Second-half share','week4_log_rate':'Week 4 click rate (log)','week1_log_rate':'Week 1 click rate (log)','days_since':'Days since last activity'}
sel=s.abs().nlargest(8).index
assert set(sel)==set(labs)
f,a=draw(3.8);y=np.arange(8)[::-1]
a.barh(y,s[sel],color=[teal if v<0 else navy for v in s[sel]],height=.58)
a.set(yticks=y,yticklabels=[labs[k] for k in sel],xlabel='Conditional log-odds coefficient per development standard deviation',xlim=(-.27,.43))
a.axvline(0,c=gray,lw=1);save('06_coefficients')
d=read('subgroup_capacity').query("model=='ridge_F3' and capacity==10")
f,axs=draw(5.45,'x',2)
labels=['Age 0–35','Age 35–55','Gender F','Gender M','Disability N','Disability Y','Area 0–20','Area 20–40','Area 40–60','Area 60–80','Area 80–100','Area unknown','A level or equivalent','Higher education','Below A level']
assert d.level.tolist()==['0-35','35-55','F','M','N','Y','0–20','20–40','40–60','60–80','80–100','Unknown','A Level or Equivalent','HE Qualification','Lower Than A Level']
y=np.arange(len(labels))[::-1]
for a,k,t,c,b in zip(axs,['selection','recall'],['Share flagged','Share of exits captured'],[teal,navy],[651/6519,177/987]):
    a.barh(y,d[k],height=.6,color=c)
    a.axvline(b,ls='--',c=red,lw=1.5)
    a.set(yticks=y,yticklabels=labels if k=='selection' else ['']*len(y),xlim=(0,.31),ylim=(-.65,len(y)-.35))
    for i in [2,4,6,12]:a.axhline(len(y)-i-.5,c=light,lw=.9)
    head(a,t);pct(a)
save('07_groups')
f,a=draw(3.75,'both')
d=read('capacity')
for k,l,m,c in [('ridge_F1','Entry ridge','^',gray),('ridge_F3','Weekly ridge','o',teal),('xgb_F4','XGBoost + submissions','s',navy)]:
    g=d[d.model==k];a.plot(g.selection,g.recall,label=l,marker=m,markersize=8,lw=2.2,c=c)
a.plot([0,.32],[0,.32],ls='--',lw=1.3,c=red)
a.text(.313,.278,'Random',c=red,ha='right',fontsize=10)
a.set(xlim=(0,.32),ylim=(0,.53),xticks=[0,.05,.10,.20,.30],xlabel='Share of eligible enrollments reviewed',ylabel='Share of exits captured')
pct(a);pct(a,'y');leg(a,3);save('08_capacity')
print('Eight figures, PNG and SVG')
