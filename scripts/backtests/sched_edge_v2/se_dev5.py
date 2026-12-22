import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from se_dev import rc,fitp,POS,KEY
import numpy as np,pandas as pd
E=pd.read_pickle((LAB+'/se_loo.pkl')); DEV=list(range(2002,2014)); D=E[E.yr.isin(DEV)].reset_index(drop=True)
F={'A: opponents absolute; home, dome, spread relative':(['l_fpan','l_prevn','l_dmk','r_homec','r_dome','r_spr_est'],['l_fpan','l_prevn','dimp','r_dspr','r_homec','r_dome']),
 'B: line rating relative too':(['l_fpan','l_prevn','r_dmk','r_homec','r_dome','r_spr_est'],['l_fpan','l_prevn','dimp','r_dspr','r_homec','r_dome']),
 'C: A without spread':(['l_fpan','l_prevn','l_dmk','r_homec','r_dome'],['l_fpan','l_prevn','dimp','r_homec','r_dome']),
 'D: one form for all games (no line inputs)':(['l_fpan','l_prevn','l_dmk','r_homec','r_dome','r_spr_est'],['l_fpan','l_prevn','l_dmk','r_homec','r_dome','r_spr_est'])}
SE={'QB':[.118,.469],'RB':[.225,.273],'WR':[.162,.617],'TE':[.180,.265]}
def window(X,cs): W=X.groupby(['yr','t','tm','pos']).agg(res=('res','mean'),ng=('w','size'),**{c:(c,'mean') for c in cs}).reset_index(); W=W[W.ng>=3]; W['w']=W.t; return W
D['page1']=[SE[p][0]*x+SE[p][1]*y for p,x,y in zip(D.pos,D.fpa,D.dimp)]
for n,(cn,cl) in F.items():
    D[n]=np.nan
    for S in DEV:
        for m,cs in ((D.ah>=1,cn),((D.ah==0)&D.dimp.notna()&D.dspr.notna(),cl)): te=D[(D.yr==S)&m]; D.loc[te.index,n]=fitp(D[(D.yr!=S)&m],te,cs)[0]
W=window(D,['fpa']+list(F))
def show(X,base,c): b,r=rc(X,base),rc(X,c); d=(r-b).groupby(level=0).mean(); return f"{r.mean():.4f} ({(r-b).mean():+.4f}, {int((d>0).sum())}/12)"
b=rc(W,'fpa'); print('page now',round(rc(D[D.ah>=1],'fpa').mean(),4),round(rc(D[(D.ah==0)&D.page1.notna()],'page1').mean(),4),round(b.mean(),4))
for n in F: r=rc(W,n); print(f"{n:52s} no line {show(D[D.ah>=1],'fpa',n)} | line {show(D[(D.ah==0)&D.page1.notna()&D[n].notna()],'page1',n)} | next 4 {show(W,'fpa',n)}  "+' '.join(f'{p} {b.xs(p,level=3).mean():.3f}->{r.xs(p,level=3).mean():.3f}' for p in POS))
