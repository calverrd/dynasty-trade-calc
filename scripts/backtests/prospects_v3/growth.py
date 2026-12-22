"""Outcome-free constants for RB and TE production: (1) credit per point of schedule strength, from players who changed schools; (2) growth per year of college, within player. No draft or NFL data."""
import sys
import numpy as np, pandas as pd, wr_build_inputs as B
P=pd.read_parquet('pool.parquet'); P=P[P.fbs&(P.gp>=5)].copy()
for c in ('rec','ryd','rtd','car','uyd','utd'): P[c]=P[c].fillna(0)
pl=(P.t_att+P.t_car)/P.tg*P.gp; at=P.t_att/P.tg*P.gp; cm=P.t_cmp/P.tg*P.gp
P['m_rs']=np.log(P.rec/cm+.02); P['m_ry']=np.log((P.ryd/at).clip(0)+.10); P['m_tot']=np.log(((P.uyd+P.ryd)/pl).clip(0)+.15); P['m_fp']=np.log(((P.rec+.1*(P.uyd+P.ryd)+6*(P.utd+P.rtd))/pl).clip(0)+.03); P['m_ppa']=np.log(((P.rec+.1*(P.uyd+P.ryd)+6*(P.utd+P.rtd))/at).clip(0)+.035)
kind=np.where(P.car>=2*P.rec,'RB','REC'); P['kind']=kind; P=P[(P.car+P.rec)/P.gp>=2]
R=B.recruits(B.Raw(sys.argv[1] if len(sys.argv)>1 else 'raw'),2026); HS=B.high_school_class(P,R); P['hs']=P.athlete_id.map(HS); P['y']=(P.season-P.hs).clip(0,5)
P=P.sort_values(['athlete_id','season']); g=P.groupby('athlete_id')
for c in ['season','team_id','sos','y','kind','hs']+[c for c in P if c.startswith('m_')]: P['p_'+c]=g[c].shift(1)
Q=P[(P.season==P.p_season+1)&(P.kind==P.p_kind)]
for k,ms in (('RB',['m_rs','m_ry','m_tot','m_fp']),('REC',['m_ry','m_ppa'])):
    q=Q[Q.kind==k]; mv=q[q.team_id!=q.p_team_id]; st=q[q.team_id==q.p_team_id]; print(k,'pairs',len(q),'changed school',len(mv))
    for m in ms:
        d=mv[m]-mv['p_'+m]; x=mv.sos-mv.p_sos; X=np.column_stack([np.ones(len(x)),x]); b=np.linalg.lstsq(X,d,rcond=None)[0]; e=d-X@b; se=np.sqrt(e.var()*np.linalg.inv(X.T@X)[1,1])
        gr=[(st[st.p_y==y][m]-st[st.p_y==y]['p_'+m]).agg(['mean','median','size']).round(2).tolist() for y in range(4)]; print(f'   {m}: per point of schedule {b[1]:+.4f} (se {se:.4f}); growth from college year 0,1,2,3 to the next [mean, median, n]:',gr)
