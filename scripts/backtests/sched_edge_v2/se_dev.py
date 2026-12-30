import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
POS=['QB','RB','WR','TE']; E=pd.read_pickle((LAB+'/se.pkl')); E=E[E.t>=5].reset_index(drop=True).copy()
E['fpan']=E.fpa*E.n/(E.n+4); E['prevn']=E.prev*4/(E.n+4); E['spr_est']=E.me+E.med*-1-(E.omk-E.dmk)   # own strength minus theirs, from past lines
for c in E.columns:
    if c not in ('tm','opp','pos'): E[c]=pd.to_numeric(E[c],errors='coerce').astype(float)
E['homec']=E.home-.5; E['dspr']=E.imp-E.oimp
KEY=['yr','t','w','pos']
def rc(df,c):
    a=df.groupby(KEY)[c].rank(); b=df.groupby(KEY).res.rank(); t=pd.DataFrame({'a':a,'b':b}|{k:df[k] for k in KEY}); g=t.groupby(KEY); am=t.a-g.a.transform('mean'); bm=t.b-g.b.transform('mean'); s=pd.DataFrame({'ab':am*bm,'aa':am**2,'bb':bm**2}|{k:df[k] for k in KEY}).groupby(KEY).sum(); return (s.ab/np.sqrt(s.aa*s.bb)).dropna()
def dm(df,cs): return df[cs]-df.groupby(KEY)[cs].transform('mean')
def fitp(tr,te,cs,lam=2000.):
    o=pd.Series(0.,index=te.index); W={}
    for p in POS:
        a=tr[tr.pos==p]; X=dm(a,cs).values; sd=X.std(0)+1e-9; y=dm(a,['res']).values[:,0]; b=np.linalg.solve((X/sd).T@(X/sd)+lam*np.eye(len(cs)),(X/sd).T@y)/sd; m=te.pos==p; o[m]=dm(te[m],cs).values@b; W[p]=dict(zip(cs,b.round(3)))
    return o,W
NL={'fpa refit':['fpa'],'shrunk + last season':['fpan','prevn'],'ridge off/def':['rdg'],'line ratings':['fpa','dmk','homec'],'line all':['fpa','dmk','dmka','homec','spr_est'],
 'everything':['fpa','fpa4','rdg','prevn','qbd','dmk','dmka','homec','spr_est','dome','vcar','vatt'],'core':['fpa','rdg','prevn','dmk','homec','dome'],'core+qb':['fpa','rdg','prevn','qbd','dmk','homec','dome'],'core+vol':['fpa','rdg','prevn','dmk','homec','dome','vcar','vatt','spr_est']}
WL={'page form refit':['fpa','dimp'],'+spread':['fpa','dimp','dspr'],'+core':['fpa','rdg','prevn','dimp','homec','dome'],'+core+spread':['fpa','rdg','prevn','dimp','homec','dome','dspr'],'+all':['fpa','fpa4','rdg','prevn','qbd','dimp','homec','dome','dspr','vcar','vatt','dmk']}
if __name__=='__main__':
    DEV=list(range(2002,2014)); D=E[E.yr.isin(DEV)]
    for lab,sub,F,base in (('no line posted, 1-3 weeks ahead',D[D.ah>=1],NL,'fpa'),('next game, line posted',D[(D.ah==0)&D.dimp.notna()&D.dspr.notna()],WL,'page')):
        sub=sub.copy(); 
        if base=='page':
            SE={'QB':[.118,.469],'RB':[.225,.273],'WR':[.162,.617],'TE':[.180,.265]}; sub['page']=[SE[p][0]*a+SE[p][1]*b for p,a,b in zip(sub.pos,sub.fpa,sub.dimp)]
        b0=rc(sub,base); print(f"\n{lab}: {len(sub)} rows, dev 2002-2013; page now {b0.mean():.4f}  "+' '.join(f'{p} {b0.xs(p,level=3).mean():.3f}' for p in POS))
        for n,cs in F.items():
            o=pd.Series(0.,index=sub.index)
            for S in DEV: te=sub[sub.yr==S]; o[te.index]=fitp(sub[sub.yr!=S],te,cs)[0]
            sub['x']=o; r=rc(sub,'x'); d=(r-b0).groupby(level=0).mean(); print(f"  {n:22s} {r.mean():.4f} ({(r-b0).mean():+.4f}, {int((d>0).sum())}/{len(DEV)})  "+' '.join(f'{p} {r.xs(p,level=3).mean():.3f}' for p in POS))
    print('\nweights, no line, core+vol'); [print('  ',p,w) for p,w in fitp(D[D.ah>=1],D[D.ah>=1],NL['core+vol'])[1].items()]
