"""Schedule Edge lab rows: every offense x position x (as-of week t, game week w = t..t+3), 1999-2026. Ratings frozen before week t."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import json, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
R=(REPO_+'/data/stats'); POS=['QB','RB','WR','TE']; FIX={'OAK':'LV','SD':'LAC','STL':'LA','LAR':'LA','JAC':'JAX'}
rows=[]
for y in range(1999,2027):
    d=json.load(open(f'{R}/{y}.json')); C=d['cols']
    for pid,p in d['players'].items():
        if p['pos'] not in POS: continue
        for r in p['rows']:
            o=dict(zip(C,[0 if v is None else v for v in r])); rows.append((y,o['w'],FIX.get(o['tm'],o['tm']),FIX.get(o['opp'],o['opp']),p['pos'],o['rec']+.1*(o['ry']+o['cy'])+6*(o['rtd']+o['ctd'])+2*(o['r2']+o['c2'])-2*o['fl']+.04*o['py']+4*o['ptd']-2*o['int']+2*o['p2'],o['car'],o['tgt'],o['att']))
D=pd.DataFrame(rows,columns=['yr','w','tm','opp','pos','fp','car','tgt','att']); G=D.groupby(['yr','w','tm','opp','pos'],as_index=False)[['fp','car','tgt','att']].sum()
tg=G[['yr','w','tm','opp']].drop_duplicates(); V=tg.groupby(['yr','w','tm','opp'],as_index=False)[[]].sum()
vol=G.groupby(['yr','w','tm'],as_index=False)[['car','tgt','att']].sum().rename(columns={'car':'tcar','att':'tatt'})
G=tg.merge(pd.DataFrame({'pos':POS}),how='cross').merge(G,how='left').fillna(0).merge(vol[['yr','w','tm','tcar','tatt']],on=['yr','w','tm'])
gm=pd.read_csv((RAW_+'/games.csv'),low_memory=False); gm=gm[(gm.season>=1999)&(gm.game_type=='REG')]; L=[]
for r in gm.itertuples():
    h,a=FIX.get(r.home_team,r.home_team),FIX.get(r.away_team,r.away_team); ok=pd.notna(r.total_line) and pd.notna(r.spread_line); dm=float(r.roof in('dome','closed'))
    L.append((r.season,r.week,h,a,1.,r.total_line/2+r.spread_line/2 if ok else np.nan,r.total_line/2-r.spread_line/2 if ok else np.nan,dm)); L.append((r.season,r.week,a,h,0.,r.total_line/2-r.spread_line/2 if ok else np.nan,r.total_line/2+r.spread_line/2 if ok else np.nan,dm))
L=pd.DataFrame(L,columns=['yr','w','tm','opp','home','imp','oimp','dome']); G=G.merge(L.drop(columns='opp'),on=['yr','w','tm'],how='left')
G.to_pickle((LAB+'/se_games.pkl')); L.to_pickle((LAB+'/se_lines.pkl'))
def ridge2(g,col,lam):
    T=sorted(set(g.tm)|set(g.opp)); ix={t:i for i,t in enumerate(T)}; n=len(T); X=np.zeros((len(g),2*n)); X[np.arange(len(g)),[ix[a] for a in g.tm]]=1; X[np.arange(len(g)),[n+ix[a] for a in g.opp]]=1; y=g[col].values-g[col].mean(); b=np.linalg.solve(X.T@X+lam*np.eye(2*n),X.T@y); return {t:b[n+ix[t]] for t in T}
out=[]; prev={}
for y in range(1999,2027):
    Ly=L[L.yr==y]; maxw=int(G[G.yr==y].w.max())
    for t in range(2,18):
        P=G[(G.yr==y)&(G.w<t)]; lp=Ly[(Ly.w<t)&Ly.imp.notna()].sort_values('w')
        if P.w.nunique()<1: continue
        off6=lp.groupby('tm').tail(6).groupby('tm').imp.mean(); def6=lp.groupby('tm').tail(6).groupby('tm').oimp.mean(); lgi=lp.imp.mean(); own=lp.groupby('tm').imp.mean(); offa=lp.groupby('tm').imp.mean(); defa=lp.groupby('tm').oimp.mean()
        F=Ly[(Ly.w>=t)&(Ly.w<t+4)&(Ly.w<=maxw)]
        vd=P[P.pos=='QB'].groupby('opp')[['tcar','tatt']].mean(); vl=P[P.pos=='QB'][['tcar','tatt']].mean()
        for p in POS:
            S=P[P.pos==p]; lg=S.fp.mean(); gd=S.groupby('opp').fp; n=gd.size(); fs=gd.mean()-lg; f4=S.sort_values('w').groupby('opp').tail(4).groupby('opp').fp.mean()-lg; rd=ridge2(S,'fp',6.) if len(S)>=32 else {}; oa=S.groupby('tm').fp.mean()
            qb=(P[P.pos=='QB'].groupby('opp').fp.mean()-P[P.pos=='QB'].fp.mean()); g0=G[(G.yr==y)&(G.pos==p)&(G.w>=t)&(G.w<t+4)][['w','tm','opp','fp']]
            f=F.merge(g0,on=['w','tm','opp'],how='inner')
            f=f.assign(yr=y,t=t,pos=p,n=f.opp.map(n).fillna(0),fpa=f.opp.map(fs).fillna(0),fpa4=f.opp.map(f4).fillna(0),rdg=f.opp.map(rd).fillna(0) if rd else 0.,prev=f.opp.map(lambda d:prev.get((y-1,p,d),0.)),qbd=f.opp.map(qb).fillna(0),
              dmk=f.opp.map(def6-lgi).fillna(0),dmka=f.opp.map(defa-lgi).fillna(0),omk=f.opp.map(off6-lgi).fillna(0),me=f.tm.map(off6-lgi).fillna(0),med=f.tm.map(def6-lgi).fillna(0),vcar=f.opp.map(vd.tcar-vl.tcar).fillna(0),vatt=f.opp.map(vd.tatt-vl.tatt).fillna(0),ownimp=f.tm.map(own),oavg=f.tm.map(oa),lgavg=lg)
            out.append(f)
    for p in POS:
        S=G[(G.yr==y)&(G.pos==p)]; v=S.groupby('opp').fp.mean()-S.fp.mean()
        for d_,x in v.items(): prev[(y,p,d_)]=x
E=pd.concat(out); E=E[E.oavg.notna()]; E['res']=E.fp-E.oavg; E['ah']=E.w-E.t; E['dimp']=E.imp-E.ownimp; E.to_pickle((LAB+'/se.pkl')); print(len(E),E.groupby('yr').size().to_dict())
