import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from plib import *
LINE=['s_rec_tgt','s_rec','s_rec_yd','s_rec_td','s_rush_att','s_rush_yd','s_rush_td','s_pass_att','s_pass_yd','s_pass_td','s_int_']
def load():
    O=pd.read_pickle((LAB+'/stack.pkl')); G=O[(O.season>=2018)&O.sl.notna()&O.onfield].copy()
    for c in LINE: G[c]=G[c].fillna(0.0) if c!='s_rec_tgt' else G[c]
    G['ours0']=G.ours; G['has_ours']=G.inpool.astype(float)
    G['w']=G.position.map(BLEND); G['oursf']=np.where(G.inpool,G.ours,G.sl); G['inc']=G.sl+G.w*(G.oursf-G.sl)
    G['gap']=G.oursf-G.sl
    return G.reset_index(drop=True)
def inputs(d): return [c for c in d['F'] if c not in ()]
TIER={'QB':(8,16),'RB':(15,36),'WR':(20,48),'TE':(6,16)}
def ss(G,a,b):
    """start/sit: pairs inside the weekly tier (ranked by the average of the two numbers); share ordered right by a and by b, and points lost per pair"""
    ra=rb=n=0; la=lb=0.0
    for (s,w,p),g in G.groupby(['season','week','position']):
        lo,hi=TIER[p]; m=(g[a]+g[b])/2; r=m.rank(ascending=False,method='first'); g=g[(r>=lo)&(r<=hi)]
        y=g.ppr.values; A=g[a].values; B=g[b].values; i,j=np.triu_indices(len(g),1); dy=y[i]-y[j]; k=dy!=0; i,j,dy=i[k],j[k],dy[k]
        ca=np.sign(A[i]-A[j])==np.sign(dy); cb=np.sign(B[i]-B[j])==np.sign(dy); n+=len(dy); ra+=ca.sum(); rb+=cb.sum(); la+=np.abs(dy)[~ca].sum(); lb+=np.abs(dy)[~cb].sum()
    return ra/n,rb/n,n,la/n,lb/n
def bmae(G,a):
    e=G[a]-G.ppr; b=e.groupby(G.position).transform('mean'); return np.abs(e-b).mean()
def rep(G,cols,base='inc'):
    print(f"{'':14s} {'RMSE':>7s} {'dMSE':>8s} {'MAE':>7s} {'bmMAE':>7s} {'bias':>6s}   dMSE by position / by season")
    for c in cols:
        d=(G[c]-G.ppr)**2-(G[base]-G.ppr)**2
        print(f"{c:14s} {((G[c]-G.ppr)**2).mean()**.5:7.4f} {d.mean():+8.4f} {np.abs(G[c]-G.ppr).mean():7.4f} {bmae(G,c):7.4f} {(G[c]-G.ppr).mean():+6.2f}   "+' '.join(f'{p} {d[G.position==p].mean():+.3f}' for p in POS)+' | '+' '.join(f'{s} {d[G.season==s].mean():+.3f}' for s in sorted(G.season.unique())))
