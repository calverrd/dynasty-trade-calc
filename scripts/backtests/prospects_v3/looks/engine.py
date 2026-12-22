import ctypes as ct, numpy as np, os, subprocess, tempfile
# fast.c does the fits (needs gcc); built once into the temp folder
SO=os.path.join(tempfile.gettempdir(),'prospects_v3_fast.so'); SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fast.c')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(SRC): subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',SO,SRC,'-lm'],check=True)
L=ct.CDLL(SO); d=ct.POINTER(ct.c_double); i4=ct.POINTER(ct.c_int); u1=ct.POINTER(ct.c_ubyte)
D=lambda a: a.ctypes.data_as(d); I=lambda a: a.ctypes.data_as(i4); U=lambda a: a.ctypes.data_as(u1)
class Data:
    """rows of one position; candidate columns by name; the first three raw columns are the draft ones"""
    def __init__(s,F,names,marks):
        s.names=list(names); s.R=np.ascontiguousarray(F[['lp','lr','sq']+s.names].astype(float).values); s.best=np.ascontiguousarray(F.best.fillna(0).astype(float).values); s.m=np.array(marks,float); s.yr=F.yr.values; u=np.unique(s.yr); s.cls=np.ascontiguousarray(np.searchsorted(u,s.yr).astype(np.int32)); s.K=len(u); s.n,s.r=s.R.shape; s.marks=list(marks)
        s.Y=np.column_stack([s.best>=k-1e-9 for k in marks]).astype(float)
    def _c(s,cols): return np.array([3+s.names.index(c) for c in cols] or [0],np.int32)
    def run(s,tr,cols,form=1,C=.2,span=2,pen=None):
        P=np.zeros((s.n,len(s.m))); p=len(cols)+1; W=np.zeros((len(s.m),p)); pn=np.ones(p) if pen is None else np.array([1.]+list(pen)); t=np.ascontiguousarray(tr.astype(np.uint8)); c=s._c(cols)
        L.run(s.n,s.r,D(s.R),D(s.best),len(s.m),D(s.m),U(t),form,len(cols),I(c),ct.c_double(C),span,D(pn),D(P),D(W)); return P,W*pn
    def loco(s,use,cols,form=1,C=.2,span=2,pen=None):
        P=np.full((s.n,len(s.m)),np.nan); p=len(cols)+1; pn=np.ones(p) if pen is None else np.array([1.]+list(pen)); t=np.ascontiguousarray(use.astype(np.uint8)); c=s._c(cols)
        L.loco(s.n,s.r,D(s.R),D(s.best),len(s.m),D(s.m),U(t),I(s.cls),s.K,form,len(cols),I(c),ct.c_double(C),span,D(pn),D(P)); return P
    def loss(s,P): p=np.clip(P,1e-4,1-1e-4); return -(s.Y*np.log(p)+(1-s.Y)*np.log(1-p))
