import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from se_dev import *
E=pd.read_pickle((LAB+'/se.pkl')).reset_index(drop=True)
for c in E.columns:
    if c not in ('tm','opp','pos'): E[c]=pd.to_numeric(E[c],errors='coerce').astype(float)
E['fpan']=E.fpa*E.n/(E.n+4); E['prevn']=E.prev*4/(E.n+4); E['homec']=E.home-.5; E['spr_est']=E.me-E.med-(E.omk-E.dmk); E['dspr']=E.imp-E.oimp; E['dmkn']=E.dmk*np.minimum(E.t-1,6)/6
DEV=list(range(2002,2014)); D=E[E.yr.isin(DEV)]
NL={'core+vol (raw)':['fpa','rdg','prevn','dmk','homec','dome','vcar','vatt','spr_est'],'shrunk in place of raw':['fpan','rdg','prevn','dmk','homec','dome','vcar','vatt','spr_est'],'no ridge':['fpan','prevn','dmk','homec','dome','vcar','vatt','spr_est'],'no raw':['rdg','prevn','dmk','homec','dome','vcar','vatt','spr_est'],
 'no volume':['fpan','rdg','prevn','dmk','homec','dome','spr_est'],'no line ratings':['fpan','rdg','prevn','homec','dome','vcar','vatt'],'no home / dome':['fpan','rdg','prevn','dmk','vcar','vatt','spr_est'],'no last season':['fpan','rdg','dmk','homec','dome','vcar','vatt','spr_est'],'compact: shrunk, last, line, home, dome':['fpan','prevn','dmk','homec','dome'],'compact + spread':['fpan','prevn','dmk','homec','dome','spr_est']}
WL={'page refit':['fpa','dimp'],'raw core':['fpa','rdg','prevn','dimp','homec','dome'],'shrunk core':['fpan','rdg','prevn','dimp','homec','dome'],'no ridge':['fpan','prevn','dimp','homec','dome'],'no home / dome':['fpan','prevn','dimp'],'no ridge + spread':['fpan','prevn','dimp','dspr','homec','dome'],'no ridge + vol':['fpan','prevn','dimp','homec','dome','vcar','vatt']}
def run(sub,F,base):
    b0=rc(sub,base)
    for n,cs in F.items():
        o=pd.Series(0.,index=sub.index)
        for S in DEV: te=sub[sub.yr==S]; o[te.index]=fitp(sub[sub.yr!=S],te,cs)[0]
        sub['x']=o; r=rc(sub,'x'); d=(r-b0).groupby(level=0).mean(); e=(r-b0); t=e.index.get_level_values(1); print(f"  {n:40s} {r.mean():.4f} ({(r-b0).mean():+.4f}, {int((d>0).sum())}/{len(DEV)})  "+' '.join(f'{p} {r.xs(p,level=3).mean():.3f}' for p in POS)+f"  | weeks 2-4 {r[t<5].mean():.3f} (now {b0[b0.index.get_level_values(1)<5].mean():.3f}), 5-9 {r[(t>=5)&(t<10)].mean():.3f} (now {b0[(b0.index.get_level_values(1)>=5)&(b0.index.get_level_values(1)<10)].mean():.3f}), 10+ {r[t>=10].mean():.3f} (now {b0[b0.index.get_level_values(1)>=10].mean():.3f})")
a=D[D.ah>=1].copy(); print('no line, 1-3 weeks ahead, as-of weeks 2-17; page now %.4f'%rc(a,'fpa').mean()); run(a,NL,'fpa')
SE={'QB':[.118,.469],'RB':[.225,.273],'WR':[.162,.617],'TE':[.180,.265]}; b=D[(D.ah==0)&D.dimp.notna()&D.dspr.notna()].copy(); b['page']=[SE[p][0]*x+SE[p][1]*y for p,x,y in zip(b.pos,b.fpa,b.dimp)]
print('\nnext game with a line; page now %.4f'%rc(b,'page').mean()); run(b,WL,'page')
