"""
Bar chart of the lap time of each Track 2 tuning step (values from the
"Tuning journey" table in the README).

Usage (from the repository root):
    python3 scripts/plot_tuning_lap_times.py docs/media/tuning_lap_times.png
"""
import sys, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
steps=list(range(10))
t={2:99,3:53,5:39.5,7:55,8:47.5,9:38.8}
note={0:'crash\n~2 m',1:'crash\n1st corner',4:'crash\nS-curve',6:'stuck\nidx 147'}
extra={2:'1 lap',3:'10 laps',9:'10 laps\nbest'}
TP,TS,BLUE,GRID='#191919','#666666','#257de0','#e6e6e6'
fig,ax=plt.subplots(figsize=(9,4.6))
w=0.6
for s in steps:
    if s in t:
        ax.add_patch(FancyBboxPatch((s-w/2,0),w,t[s],boxstyle='round,pad=0,rounding_size=0.08',mutation_aspect=40,fc=BLUE if s!=9 else '#1757ac',ec='none'))
        lab=f'{t[s]:g} s'+('\n'+extra[s] if s in extra else '')
        ax.text(s,t[s]+2,lab,ha='center',va='bottom',fontsize=9,color=TP)
    else:
        ax.text(s,2,'✕\n'+note[s],ha='center',va='bottom',fontsize=8.5,color=TS)
ax.set_xlim(-0.6,9.6); ax.set_ylim(0,118)
ax.set_xticks(steps); ax.set_xticklabels([f'Step {s}' for s in steps],fontsize=9,color=TS)
ax.set_ylabel('Lap time [s]',color=TS)
ax.yaxis.grid(True,color=GRID,lw=0.8); ax.set_axisbelow(True)
for sp in ['top','right','left']: ax.spines[sp].set_visible(False)
ax.spines['bottom'].set_color('#bbbbbb'); ax.tick_params(colors=TS,length=0)
ax.set_title('Track 2 tuning: lap time per step (lower is better)',loc='left',color=TP,fontsize=12)
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=130)
