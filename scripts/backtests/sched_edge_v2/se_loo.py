"""As se_rel.py, but every defense rating used for an offense leaves that offense's own games out (points allowed and line ratings), for past AND coming opponents."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import numpy as np, pandas as pd
E=pd.read_pickle((LAB+'/se.pkl')).reset_index(drop=True); L=pd.read_pickle((LAB+'/se_lines.pkl'))
for c in E.columns:
    if c not in ('tm','opp','pos'): E[c]=pd.to_numeric(E[c],errors='coerce').astype(float)
E['homec']=E.home-.5; E['dspr']=E.imp-E.oimp
G=pd.read_pickle((LAB+'/se_games.pkl')); prev={}; out=[]
for y in range(1999,2027):
    Ly=L[L.yr==y].copy(); Gy=G[G.yr==y]; Ey=E[E.yr==y]
    for t in range(2,18):
        past=Ly[Ly.w<t]; e=Ey[Ey.t==t]
        if past.empty or e.empty: continue
        lp=past[past.imp.notna()].sort_values('w'); lgi=lp.imp.mean(); l6=lp.groupby('tm').tail(6)      # l6: each team's own last 6 lined games; oimp = its opponent's implied total
        ds=l6.groupby('tm').oimp.agg(['sum','size']); pr=l6.groupby(['tm','opp']).oimp.agg(['sum','size']); o6=l6.groupby('tm').imp.mean()-lgi; d6=ds['sum']/ds['size']-lgi
        def dmk(d,o):   # defense d's line rating without its games against offense o
            if d not in ds.index: return 0.
            s,n=ds.at[d,'sum'],ds.at[d,'size']
            if (d,o) in pr.index: s-=pr.at[(d,o),'sum']; n-=pr.at[(d,o),'size']
            return s/n-lgi if n>0 else 0.
        P=past[['tm','opp','home','dome','imp','oimp']]
        for p in ('QB','RB','WR','TE'):
            S=Gy[(Gy.w<t)&(Gy.pos==p)]; lg=S.fp.mean(); a=S.groupby('opp').fp.agg(['sum','size']); q=S.groupby(['opp','tm']).fp.agg(['sum','size'])
            asum,an=a['sum'].to_dict(),a['size'].to_dict(); qs,qn=q['sum'].to_dict(),q['size'].to_dict()
            def fpan(d,o):
                s,n=asum.get(d,0.)-qs.get((d,o),0.),an.get(d,0)-qn.get((d,o),0); return (s/n-lg)*n/(n+4) if n>0 else 0.
            def pv(d,o): n=an.get(d,0)-qn.get((d,o),0); return prev.get((y-1,p,d),0.)*4/(n+4)
            def add(X): 
                X=X.copy(); X['l_fpan']=[fpan(d,o) for d,o in zip(X.opp,X.tm)]; X['l_prevn']=[pv(d,o) for d,o in zip(X.opp,X.tm)]; X['l_dmk']=[dmk(d,o) for d,o in zip(X.opp,X.tm)]
                X['l_opp_o']=X.opp.map(o6).fillna(0); X['l_own_o']=X.tm.map(o6).fillna(0); X['l_own_d']=X.tm.map(d6).fillna(0); X['l_spr_est']=X.l_own_o-X.l_own_d-(X.l_opp_o-X.l_dmk); return X
            b=add(P); b['l_homec']=b.home-.5; b['l_dome']=b.dome; b['l_dspr']=b.imp-b.oimp; m=b.groupby('tm')[['l_fpan','l_prevn','l_dmk','l_homec','l_dome','l_spr_est','l_dspr']].mean()
            x=add(e[e.pos==p]); x['l_homec']=x.homec; x['l_dome']=x.dome; x['l_dspr']=x.dspr
            for c in m.columns: x['r_'+c[2:]]=x[c]-x.tm.map(m[c]).fillna(0)
            out.append(x)
    for p in ('QB','RB','WR','TE'):
        S=Gy[Gy.pos==p]; v=S.groupby('opp').fp.mean()-S.fp.mean()
        for d,z in v.items(): prev[(y,p,d)]=z
E2=pd.concat(out).reset_index(drop=True); E2.to_pickle((LAB+'/se_loo.pkl')); print(len(E2))
# how much of each rating is just the offense's own average so far (should be near zero for a schedule rating)
E1=pd.read_pickle((LAB+'/se_rel.pkl')); E2['ow']=E2.oavg-E2.lgavg; E1['ow']=E1.oavg-E1.lgavg
for n,X in (('own games counted',E1),('own games left out',E2)): print(n,'correlation of r_fpan with the offense\'s own average:',X.groupby('pos').apply(lambda g:round(g.r_fpan.corr(g.ow),3)).to_dict())
