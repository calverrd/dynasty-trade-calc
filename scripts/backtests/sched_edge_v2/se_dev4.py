import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from se_dev import rc,fitp,POS,KEY
import numpy as np,pandas as pd
E=pd.read_pickle((LAB+'/se_loo.pkl')); E['fpan']=E.l_fpan; E['prevn']=E.l_prevn; E['dmk']=E.l_dmk; E['spr_est']=E.l_spr_est; E['own']=E.oavg-E.lgavg; DEV=list(range(2002,2014)); D=E[E.yr.isin(DEV)].reset_index(drop=True)
A=['fpan','prevn','dmk','homec','dome','spr_est']; R=['r_'+c for c in A]; AL=['fpan','prevn','dimp','dspr','homec','dome']; RL=['r_fpan','r_prevn','dimp','r_dspr','r_homec','r_dome']
F={'absolute (first look)':(A,AL),'relative':(R,RL),'relative, no spread':([c for c in R if 'spr' not in c],[c for c in RL if 'spr' not in c]),'both':(R+['fpan','prevn'],RL+['fpan','prevn']),'relative, dome absolute':([c for c in R if c!='r_dome']+['dome'],[c for c in RL if c!='r_dome']+['dome']),'fpan absolute, rest relative':(['fpan','prevn']+R[2:],['fpan','prevn','dimp','r_dspr','r_homec','r_dome']),'points allowed only, relative':(['r_fpan'],['r_fpan','dimp']),'relative dome/home, absolute rest':(['fpan','prevn','dmk','r_homec','r_dome','spr_est'],['fpan','prevn','dimp','dspr','r_homec','r_dome']),'(own average alone)':(['own'],['own']),'(own average + relative)':(['own']+R,['own']+RL)}
SE={'QB':[.118,.469],'RB':[.225,.273],'WR':[.162,.617],'TE':[.180,.265]}
def window(X,cs): W=X.groupby(['yr','t','tm','pos']).agg(res=('res','mean'),ng=('w','size'),**{c:(c,'mean') for c in cs}).reset_index(); W=W[W.ng>=3]; W['w']=W.t; return W
D['page1']=[SE[p][0]*x+SE[p][1]*y for p,x,y in zip(D.pos,D.fpa,D.dimp)]
for n,(cn,cl) in F.items():
    D[n]=np.nan
    for S in DEV:
        for m,cs in ((D.ah>=1,cn),((D.ah==0)&D.dimp.notna()&D.dspr.notna(),cl)): te=D[(D.yr==S)&m]; D.loc[te.index,n]=fitp(D[(D.yr!=S)&m],te,cs)[0]
W=window(D,['fpa']+list(F)); 
def show(X,base,c,lab): b,r=rc(X,base),rc(X,c); d=(r-b).groupby(level=0).mean(); return f"{r.mean():.4f} ({(r-b).mean():+.4f}, {int((d>0).sum())}/12)"
print(f"{'':32s} no line, 1-3 ahead         next game, line            next 4 weeks     by position, next 4"); b=rc(W,'fpa'); print(f"{'page now':32s} {rc(D[D.ah>=1],'fpa').mean():.4f}                     {rc(D[(D.ah==0)&D.page1.notna()],'page1').mean():.4f}                    {b.mean():.4f}   "+' '.join(f'{p} {b.xs(p,level=3).mean():.3f}' for p in POS))
for n in F: r=rc(W,n); print(f"{n:32s} {show(D[D.ah>=1],'fpa',n,''):26s} {show(D[(D.ah==0)&D.page1.notna()&D[n].notna()],'page1',n,''):26s} {show(W,'fpa',n,'')}   "+' '.join(f'{p} {r.xs(p,level=3).mean():.3f}' for p in POS))
