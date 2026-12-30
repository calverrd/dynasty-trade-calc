"""Report for the version that ships by default (consensus switched off): the frozen E+ model with every rank missing, against Sleeper alone and
today's fixed blend. Squared error and start/sit pairs, ranges by week cluster and by player, the wider one kept."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from slib import *
Z=pd.read_pickle((LAB+'/nocons.pkl')).reset_index(drop=True); rng=np.random.default_rng(11); A='E+ model, ranks missing'
def weekly(G,a,b):
    R=[]
    for (s,w,p),g in G.groupby(['season','week','position']):
        lo,hi=TIER[p]; r=((g[a]+g[b])/2).rank(ascending=False,method='first'); g=g[(r>=lo)&(r<=hi)]; y=g.ppr.values; X=g[a].values; B=g[b].values; i,j=np.triu_indices(len(g),1); d=y[i]-y[j]; k=d!=0; R.append((s,w,p,k.sum(),(np.sign(X[i]-X[j])==np.sign(d))[k].sum(),(np.sign(B[i]-B[j])==np.sign(d))[k].sum()))
    return pd.DataFrame(R,columns=['s','w','p','n','a','b'])
def boot(G,a,b):
    d=(G[a]-G.ppr)**2-(G[b]-G.ppr)**2; out=[]
    for key in ('gsis_id',['season','week']):
        t=pd.DataFrame({'d':d}).groupby([G[k] for k in ([key] if isinstance(key,str) else key)]).d.agg(['sum','size']).values; ix=rng.integers(0,len(t),(3000,len(t))); q=t[ix].sum(1); m=q[:,0]/q[:,1]; out.append((np.percentile(m,2.5),np.percentile(m,97.5)))
    lo,hi=max(out,key=lambda x:x[1]-x[0]); return d.mean(),lo,hi
idc='gsis_id' if 'gsis_id' in Z else [c for c in Z.columns if 'id' in c][0]; Z=Z.rename(columns={idc:'gsis_id'})
for lab,G in (('2022-2025',Z[Z.season<=2025]),('2026 W1-15',Z[Z.season==2026]),('2022-2026',Z)):
    print(f"## {lab}: {len(G)} player-games, RMSE new {np.sqrt(((G[A]-G.ppr)**2).mean()):.3f}, old mix {np.sqrt(((G.inc-G.ppr)**2).mean()):.3f}, Sleeper {np.sqrt(((G.sl-G.ppr)**2).mean()):.3f}")
    for b in ('sl','inc'):
        m,lo,hi=boot(G,A,b); T=weekly(G,A,b); W=T.groupby(['s','w'])[['n','a','b']].sum().values; ix=rng.integers(0,len(W),(3000,len(W))); q=W[ix].sum(1); d=100*(q[:,1]-q[:,2])/q[:,0]; se=T.groupby('s')[['n','a','b']].sum(); t=T[['n','a','b']].sum(); sq=[boot(g,A,b)[0]<0 for _,g in G.groupby('season')]
        print(f"  vs {b:4s} squared error {m:+.3f} [{lo:+.3f}, {hi:+.3f}], seasons better {sum(sq)}/{len(sq)} | pairs right {100*t.a/t.n:.2f}% vs {100*t.b/t.n:.2f}%  {100*(t.a-t.b)/t.n:+.2f} [{np.percentile(d,2.5):+.2f}, {np.percentile(d,97.5):+.2f}] seasons better {int((se.a>se.b).sum())}/{len(se)}  "+' '.join(f"{p} {100*(x.a.sum()-x.b.sum())/x.n.sum():+.1f}" for p,x in T.groupby('p')))
