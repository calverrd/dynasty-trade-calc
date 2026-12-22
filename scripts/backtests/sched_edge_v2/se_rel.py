"""Adds each input's average over the games the offense has already played (rated as of week t) to the lab rows."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import numpy as np, pandas as pd
E=pd.read_pickle((LAB+'/se.pkl')).reset_index(drop=True); L=pd.read_pickle((LAB+'/se_lines.pkl'))
for c in E.columns:
    if c not in ('tm','opp','pos'): E[c]=pd.to_numeric(E[c],errors='coerce').astype(float)
E['fpan']=E.fpa*E.n/(E.n+4); E['prevn']=E.prev*4/(E.n+4); E['homec']=E.home-.5; E['spr_est']=E.me-E.med-(E.omk-E.dmk); E['dspr']=E.imp-E.oimp
# ratings of each defense as of (yr, t): any row where it is the opponent; defenses not on the next-4 slate are filled from the season tables below
G=pd.read_pickle((LAB+'/se_games.pkl')); out=[]
prev={}
for y in range(1999,2027):
    Ly=L[L.yr==y].copy(); Ly['spr']=Ly.imp-Ly.oimp; Gy=G[G.yr==y]
    for t in range(2,18):
        past=Ly[Ly.w<t]; 
        if past.empty: continue
        lp=past[past.imp.notna()].sort_values('w'); lgi=lp.imp.mean(); d6=lp.groupby('tm').tail(6).groupby('tm').oimp.mean()-lgi; o6=lp.groupby('tm').tail(6).groupby('tm').imp.mean()-lgi
        base=past[['tm','opp','home','dome','spr']].copy(); base['dmk']=base.opp.map(d6).fillna(0); base['spr_est']=base.tm.map(o6).fillna(0)-base.tm.map(d6).fillna(0)-(base.opp.map(o6).fillna(0)-base.opp.map(d6).fillna(0)); base['homec']=base.home-.5
        for p in ('QB','RB','WR','TE'):
            S=Gy[(Gy.w<t)&(Gy.pos==p)]; g=S.groupby('opp').fp; n=g.size(); f=(g.mean()-S.fp.mean())*n/(n+4); pv={d:prev.get((y-1,p,d),0.)*4/(n.get(d,0)+4) for d in set(base.opp)}
            b=base.assign(fpan=base.opp.map(f).fillna(0),prevn=base.opp.map(pv).fillna(0)); m=b.groupby('tm')[['fpan','prevn','dmk','homec','dome','spr_est','spr']].mean().add_prefix('m_').reset_index(); m['yr']=y; m['t']=t; m['pos']=p; out.append(m)
    for p in ('QB','RB','WR','TE'):
        S=Gy[Gy.pos==p]; v=S.groupby('opp').fp.mean()-S.fp.mean()
        for d,x in v.items(): prev[(y,p,d)]=x
M=pd.concat(out); E=E.merge(M,on=['yr','t','tm','pos'],how='left')
for c in ('fpan','prevn','dmk','homec','dome','spr_est'): E['r_'+c]=E[c]-E['m_'+c].fillna(0)
E['r_dspr']=E.dspr-E.m_spr.fillna(0); E.to_pickle((LAB+'/se_rel.pkl')); print(len(E),E[['r_fpan','r_dome','r_homec','r_dspr']].describe().loc[['mean','std']].round(3).to_string())
