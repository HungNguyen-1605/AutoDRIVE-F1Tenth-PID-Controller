"""
Plot the planner output vs the final shifted path on Track 2 and report the
minimum wall clearance in the shifted segments.

Usage (from the repository root):
    python3 scripts/plot_path_shift.py . docs/media/track2_path_shift.png
"""
import sys, csv, os, yaml, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from scipy.ndimage import distance_transform_edt
R=sys.argv[1]
meta=yaml.safe_load(open(f'{R}/src/f1tenth_global_planner/maps/track2.yaml'))
img=np.array(Image.open(f'{R}/src/f1tenth_global_planner/maps/'+meta['image']).convert('L'))
res=meta['resolution']; ox,oy=meta['origin'][:2]; H,W=img.shape
occ=img<128  # occupied (dark)
dist=distance_transform_edt(~occ)*res
def load(p):
    r=list(csv.DictReader(open(p))); return np.array([[float(a['x']),float(a['y'])] for a in r])
A=load(f'{R}/waypoints/track2_smoothed.csv'); B=load(f'{R}/waypoints/smoothed_path.csv')
def clr(P):
    c=((P[:,0]-ox)/res).astype(int); r=(H-1-((P[:,1]-oy)/res)).astype(int)
    return dist[np.clip(r,0,H-1),np.clip(c,0,W-1)]
cA,cB=clr(A),clr(B)
segs=[(125,155),(300,340)]
for s,e in segs: print(f'{s}-{e}: min clearance before {cA[s:e+1].min():.2f} after {cB[s:e+1].min():.2f}')
print('whole lap min clearance before %.2f after %.2f'%(cA.min(),cB.min()))
ext=[ox,ox+W*res,oy,oy+H*res]
fig,axs=plt.subplots(1,3,figsize=(13,6.5))
titles=['Full Track 2','Narrow section (idx 125–155)','S-curve (idx 300–340)']
for k,ax in enumerate(axs):
    ax.imshow(img,cmap='gray',extent=ext,origin='upper')
    ax.plot(A[:,0],A[:,1],'--',color='0.45',lw=1.6,label='Planner output (track2_smoothed.csv)')
    ax.plot(B[:,0],B[:,1],'-',color='#1f6fd1',lw=2,label='Final shifted path (smoothed_path.csv)')
    if k>0:
        s,e=segs[k-1]; pad=0.8
        P=np.vstack([A[s:e+1],B[s:e+1]])
        ax.set_xlim(P[:,0].min()-pad,P[:,0].max()+pad); ax.set_ylim(P[:,1].min()-pad,P[:,1].max()+pad)
        ax.plot(B[[s,e],0],B[[s,e],1],'o',color='#d1541f',ms=5)
        ax.set_title(f'{titles[k]}\nmin wall clearance {cA[s:e+1].min():.2f} m → {cB[s:e+1].min():.2f} m',fontsize=11)
    else:
        P=np.vstack([A,B]); ax.set_xlim(P[:,0].min()-1,P[:,0].max()+1); ax.set_ylim(P[:,1].min()-1,P[:,1].max()+1)
        for s,e in segs: ax.plot(B[s:e+1,0],B[s:e+1,1],color='#d1541f',lw=4,alpha=.6)
        ax.set_title(titles[0]+'\n(shifted segments in orange)',fontsize=11)
    ax.set_xlabel('x [m]'); ax.set_ylabel('y [m]'); ax.set_aspect('equal')
h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc='lower center',ncol=2,frameon=False)
plt.tight_layout(rect=(0,0.06,1,1)); plt.savefig(sys.argv[2],dpi=130,bbox_inches='tight')
