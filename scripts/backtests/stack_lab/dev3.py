import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from slib import *
from mixlib import *
G=pd.read_pickle((LAB+'/g3.pkl')); D=G[G.season.isin([2020,2021])].copy().reset_index(drop=True); R=[]
for S in (2020,2021):
    tr,te=D[D.season!=S].copy(),D[D.season==S].copy(); te['ep']=curve(tr,te); R.append(te)
R=pd.concat(R); H=R[R.ep.notna()].copy()
print('squared-error change against today\'s blend by consensus weight (rows with a rank)')
print('w     all    2020   2021  |  QB     RB     WR     TE')
for w in np.arange(0,1.01,.1):
    d=((H.inc+w*(H.ep-H.inc)-H.ppr)**2-(H.inc-H.ppr)**2); print(f'{w:.1f} {d.mean():+.3f} {d[H.season==2020].mean():+.3f} {d[H.season==2021].mean():+.3f} | '+' '.join(f'{d[H.position==p].mean():+.3f}' for p in POS))
# weights on sleeper / ours / consensus: coarse simplex on dev, pooled over positions, to see the flat region
best=[]
for a in np.arange(0,1.01,.1):
    for b in np.arange(0,1.01-a,.1):
        c=1-a-b; pr=a*H.sl+b*H.oursf+c*H.ep; best.append((((pr-H.ppr)**2).mean()-((H.inc-H.ppr)**2).mean(),round(a,1),round(b,1),round(c,1)))
best.sort(); print('best sleeper/ours/consensus mixes pooled:',best[:8])
for p in POS:
    h=H[H.position==p]; bb=[]
    for a in np.arange(0,1.01,.1):
        for b in np.arange(0,1.01-a,.1): c=1-a-b; pr=a*h.sl+b*h.oursf+c*h.ep; bb.append((round(((pr-h.ppr)**2).mean()-((h.inc-h.ppr)**2).mean(),3),round(a,1),round(b,1),round(c,1)))
    bb.sort(); print(p,bb[:5])
