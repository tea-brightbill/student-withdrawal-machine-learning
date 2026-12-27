"""Figure 9. Additive contributions to the two pooled Brier differences."""
from pathlib import Path
import csv
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
with Path('exploratory/module_gains.csv').open(encoding='ascii',newline='') as f:
    rows=list(csv.DictReader(f))
assert [r['module'] for r in rows]==['AAA','BBB','DDD','EEE','FFF','GGG']
ink='#193651';teal='#00796e';orange='#b54b18';grid='#d6e3e8'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':ink,
                     'xtick.color':ink,'ytick.color':ink,'font.size':11.5,'svg.hashsalt':'study06modules'})
fig,ax=plt.subplots(figsize=(9.6,3.65),layout='constrained')
ax.set_axisbelow(True)
ax.grid(axis='x',color=grid,lw=.8)
for spine in ax.spines.values():spine.set_visible(False)
ax.tick_params(length=0,pad=5)
y=list(range(5,-1,-1))
ax.set_yticks(y,[r['module'] for r in rows],fontweight='bold')
for name,label,col,offset in [('behavior','Behavior   /   Ridge F1 to F3',teal,.19),
                              ('algorithm','Algorithm   /   Ridge to XGBoost at F3',orange,-.19)]:
    values=[float(r[name+'_brier_component'])*1000 for r in rows]
    yy=[k+offset for k in y]
    ax.barh(yy,values,height=.305,label=label,color=col)
    for pos,v in zip(yy,values):
        direction=1 if v>=0 else -1
        ax.text(v+.019*direction,pos,f'{v:+.3f}',ha='left' if v>=0 else 'right',
                va='center',color=ink,fontsize=10)
ax.axvline(0,color=ink,lw=1.1)
ax.set(ylim=(-.55,5.55),xlim=(-.31,1.35),xticks=[-.25,0,.25,.50,.75,1,1.25],
       xlabel='Contribution to the pooled Brier reduction  ×  1,000')
ax.xaxis.set_major_formatter(FormatStrFormatter('%.2f'))
ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False,fontsize=11,borderaxespad=0)
for ext in ['png','svg']:
    fig.savefig('figures/09_module_contributions.'+ext,dpi=235,
                metadata={'Date':None} if ext=='svg' else {})
plt.close(fig)
