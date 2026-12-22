import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from slib import *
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
