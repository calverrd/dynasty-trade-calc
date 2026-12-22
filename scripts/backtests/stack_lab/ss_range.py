"""Report: start/sit pairs ordered right, the shown number against Sleeper alone and against the old fixed mix, with week-cluster ranges."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from slib import *
Z=pd.read_pickle((LAB+'/nocons.pkl')).reset_index(drop=True); rng=np.random.default_rng(5)
def weekly(G,a,b):
    R=[]
    for (s,w,p),g in G.groupby(['season','week','position']):
        lo,hi=TIER[p]; r=((g[a]+g[b])/2).rank(ascending=False,method='first'); g=g[(r>=lo)&(r<=hi)]; y=g.ppr.values; A=g[a].values; B=g[b].values; i,j=np.triu_indices(len(g),1); d=y[i]-y[j]; k=d!=0; R.append((s,w,p,k.sum(),(np.sign(A[i]-A[j])==np.sign(d))[k].sum(),(np.sign(B[i]-B[j])==np.sign(d))[k].sum()))
    return pd.DataFrame(R,columns=['s','w','p','n','a','b'])
for lab,G in (('2022-2025',Z[Z.season<=2025]),('2026 W1-15',Z[Z.season==2026]),('2022-2026',Z)):
    for a,b in (('E+','sl'),('E+','inc'),('E+ model, ranks missing','inc'),('inc','sl')):
        T=weekly(G,a,b); W=T.groupby(['s','w'])[['n','a','b']].sum().values; ix=rng.integers(0,len(W),(3000,len(W))); q=W[ix].sum(1); d=100*(q[:,1]-q[:,2])/q[:,0]; se=T.groupby('s')[['n','a','b']].sum(); t=T[['n','a','b']].sum()
        print(f"{lab:11s} {a:24s} {100*t.a/t.n:.2f}% vs {b:4s} {100*t.b/t.n:.2f}%  {100*(t.a-t.b)/t.n:+.2f} [{np.percentile(d,2.5):+.2f}, {np.percentile(d,97.5):+.2f}] seasons better {int((se.a>se.b).sum())}/{len(se)}  "+' '.join(f"{p} {100*(x.a.sum()-x.b.sum())/x.n.sum():+.1f}" for p,x in T.groupby('p')))
