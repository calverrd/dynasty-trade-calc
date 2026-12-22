import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from slib import *
if __name__!="__main__": raise SystemExit
G=load(); E=pd.read_pickle((LAB+'/ecr.pkl')); E=E.dropna(subset=['player_id'])[['season','week','player_id','pos','ecr','sd','prank']].rename(columns={'sd':'ecr_sd','pos':'epos'})
G=G.merge(E,on=['season','week','player_id'],how='left'); G.loc[G.epos!=G.position,['ecr','prank','ecr_sd']]=np.nan
print('share of graded rows with a consensus rank'); print(G[G.season>=2020].groupby(['season','position']).ecr.apply(lambda s:round(s.notna().mean(),2)).unstack().to_string())
G.to_pickle((LAB+'/g3.pkl'))
def basis(r): r=np.asarray(r,float); return np.c_[np.ones(len(r)),np.log(r),r,np.sqrt(r)]
def curve(tr,te,col='ecr'):
    o=pd.Series(np.nan,index=te.index)
    for p in POS:
        t=tr[(tr.position==p)&tr[col].notna()]; m=(te.position==p)&te[col].notna(); A=basis(t[col]); b=np.linalg.solve(A.T@A+1e-3*len(t)*np.diag([0,1e-3,1e-3,1e-3]),A.T@t.ppr); o[m]=basis(te.loc[m,col])@b
    return o
def mix(tr,te,cols,ridge=0.0):
    """points = sum of weights x sources (weights sum to 1, no intercept), by position, least squares"""
    o=pd.Series(np.nan,index=te.index); W={}
    for p in POS:
        t=tr[tr.position==p].dropna(subset=cols); m=(te.position==p)&te[cols].notna().all(axis=1); b0=cols[0]; A=(t[cols[1:]].sub(t[b0],axis=0)).values; y=(t.ppr-t[b0]).values
        w=np.linalg.solve(A.T@A+ridge*np.eye(A.shape[1]),A.T@y); o[m]=te.loc[m,b0]+te.loc[m,cols[1:]].sub(te.loc[m,b0],axis=0).values@w; W[p]=[round(1-w.sum(),2)]+[round(x,2) for x in w]
    return o,W
D=G[G.season.isin([2020,2021])].copy().reset_index(drop=True); R=[]
for S in (2020,2021):
    tr,te=D[D.season!=S].copy(),D[D.season==S].copy(); tr['ep']=curve(tr,tr); te['ep']=curve(tr,te)
    te['two'],w2=mix(tr,te,['sl','oursf']); te['three'],w3=mix(tr,te,['sl','oursf','ep']); te['sl_ep'],w1=mix(tr,te,['sl','ep']); te['three']=te.three.fillna(te.two); te['sl_ep']=te.sl_ep.fillna(te.sl)
    te['avg3']=((te.sl+te.oursf+te.ep)/3).fillna(te.inc); te['inc_ep']=(0.6*te.inc+0.4*te.ep).fillna(te.inc); print(S,'weights sl/ours',w2,'| sl/ours/consensus',w3); R.append(te)
R=pd.concat(R); H=R[R.ep.notna()]; print('\nrows with a consensus rank',len(H)); rep(H,['inc','sl','oursf','ep','two','three','sl_ep','avg3','inc_ep'])
print('\nall rows',len(R)); rep(R,['inc','two','three','avg3','inc_ep'])
for c in ['two','three','inc_ep']: a,b,n,la,lb=ss(R,c,'inc'); print(c,'start/sit %.4f vs inc %.4f on %d pairs, points lost %.3f vs %.3f'%(a,b,n,la,lb))
