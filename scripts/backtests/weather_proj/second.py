"""Test 2 of PLAN.md worked out again with separate code: nothing imported from run.py, its own joins and least squares, and the live builder's own rule (scripts/proj/wx.py classes) for a forecast's kinds of weather.
Written after the verdict, as a check on it. python3 second.py WX_RAW LAB_DIR"""
import sys, numpy as np, pandas as pd, contextlib, io, runpy, os
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(HERE,'..','..'); RAW,LAB=sys.argv[1:3]
sys.path[:0]=[f'{R}/proj',f'{R}/backtests/weather_report']; import wx
from games import load
g,known,C,_=load(RAW); g=g.reset_index(drop=True)
T={"OAK":"LV","SD":"LAC","STL":"LA","LAR":"LA","JAC":"JAX","WSH":"WAS"}
S=pd.read_pickle(f'{LAB}/stack.pkl'); G=S[(S.season>=2018)&S.sl.notna()&S.onfield].copy(); B={"QB":.6,"RB":.25,"WR":.3,"TE":.45}
G['s']=G.sl+G.position.map(B)*(np.where(G.inpool,G.ours,G.sl)-G.sl); G['tm']=G.team.replace(T)
long=pd.concat([g.assign(tm=g.home_team.replace(T)),g.assign(tm=g.away_team.replace(T))])[['season','week','tm','game_id','roof','mm','wind_m','temp_m']]
print('rows',len(G),'| rows with s>0',(G.s>0).sum()); D=G[G.s>0].merge(long,on=['season','week','tm'],how='left'); print('no game found for',D.game_id.isna().sum())
# measured kinds, from the lab's class masks, by game
K={'little':C['A little rain'],'rain':C['Rain'],'heavy':C['Heavy rain'],'snow':C['Snow'],'deep':C['Heavy snow'],'w10':C['Wind 10-14']|C['Wind 15-19'],'w20':C['Wind 20+'],'cold':known&(g.temp_m>20)&(g.temp_m<=32),'bitter':known&(g.temp_m<=20),'hot':known&(g.temp_m>85)}
M=pd.DataFrame({k:v.astype(float).values for k,v in K.items()},index=g.game_id)
# forecast kinds by the live builder's classes(): four equal hours carrying the file's averages and sums
f=pd.read_csv(f'{RAW}/weather_hforecast.csv.gz').drop_duplicates('game_id').set_index('game_id'); F={}
for i,r in f[f.season>=2022].iterrows():
    if np.isnan(r.rain_mm) or np.isnan(r.wind_mph) or np.isnan(r.temp_f): continue
    sn=0 if np.isnan(r.snow_cm) else r.snow_cm; h={'temp':r.temp_f,'wind':r.wind_mph,'pop':None if np.isnan(r.pop_max) else r.pop_max,'mm':(r.rain_mm+sn/0.7)/4,'snow':sn/4}; F[i]=wx.classes([h]*4)[0]
out=g.roof.isin(['outdoors','open']).values; ids=g.game_id.values; has=pd.Series([i in F for i in ids],index=ids); FM=pd.DataFrame({k:[float(k in F.get(i,())) for i in ids] for k in K},index=ids); FM[~out]=0
FAM=wx.FAM; PARTS={}
# the count's parts, refit from scratch season by season: my own normal equations on the per-game sums
with contextlib.redirect_stdout(io.StringIO()):
    a=sys.argv; sys.argv=['lab.py',RAW]; L=runpy.run_path(f'{R}/backtests/weather_report/lab.py'); sys.argv=a
P=L['P']; P=P[P.pos.isin(['QB','RB','WR','TE'])]; ind=C['Indoors'].values
def parts(pos,S0):
    if (pos,S0) in PARTS: return PARTS[pos,S0]
    q=P[(P.pos==pos)&(P.season<S0)].groupby('game')[['pts','base']].sum(); q=q[(known.values|ind)[q.index]]
    X=np.c_[np.ones(len(q)),M.values[q.index],ind[q.index].astype(float)]; w=np.sqrt(q.base.values); b=np.linalg.lstsq(X*w[:,None],(q.pts/q.base-1).values*w,rcond=None)[0]; PARTS[pos,S0]=dict(zip(list(K)+['indoors'],b[1:])); return PARTS[pos,S0]
def ch(tab,gid,pos,S0): b=parts(pos,S0); return np.stack([tab.loc[gid,list(FAM[f])].values@np.array([b[k] for k in FAM[f]]) for f in FAM],1)
D['seen']=pd.Series((known.values|~out),index=ids).reindex(D.game_id).values; D['has']=(has|pd.Series(~out,index=ids)).reindex(D.game_id).values
tot=[]
for S0 in range(2022,2027):
    tr=D[(D.season<S0)&D.seen.astype(bool)]; X=[]; Xm=np.zeros((len(tr),3)); pos=tr.position.values
    for p in B: m=pos==p; Xm[m]=ch(M,tr.game_id.values[m],p,S0)
    A=np.c_[np.stack([tr.s.values*(pos==p) for p in B],1),Xm*tr.s.values[:,None]]; left=np.clip(np.linalg.lstsq(A,(tr.ppr-tr.s).values,rcond=None)[0][-3:],0,1)
    oth=[i for i,y,k,o in zip(ids,g.season,known.values,out) if k and o and i in F and y!=S0]   # held: the other seasons' games, on the passing game's parts
    def pas(tab):   # QB, WR and TE pooled
        key=('pass',S0)
        if key not in PARTS:
            q=P[P.pos.isin(['QB','WR','TE'])&(P.season<S0)].groupby('game')[['pts','base']].sum(); q=q[(known.values|ind)[q.index]]; XX=np.c_[np.ones(len(q)),M.values[q.index],ind[q.index].astype(float)]; w=np.sqrt(q.base.values); PARTS[key]=dict(zip(list(K)+['indoors'],np.linalg.lstsq(XX*w[:,None],(q.pts/q.base-1).values*w,rcond=None)[0][1:]))
        bb=PARTS[key]; return np.stack([tab.loc[oth,list(FAM[f])].values@np.array([bb[k] for k in FAM[f]]) for f in FAM],1)
    x,y=pas(FM),pas(M); held=np.clip((x*y).sum(0)/(x*x).sum(0),0,1)
    te=D[(D.season==S0)&D.has.astype(bool)]; Z=np.zeros(len(te)); pos=te.position.values
    for p in B: m=pos==p; Z[m]=ch(FM,te.game_id.values[m],p,S0)@(left*held)
    n=te.s.values*(1+Z); d=(n-te.ppr.values)**2-(te.s.values-te.ppr.values)**2; tot.append(pd.DataFrame({'gid':te.game_id.values,'pos':te.position.values,'s':te.s.values,'n':n,'y':te.ppr.values,'d':d,'S':S0,'mv':np.abs(Z)>=.005,'e0':te.s.values-te.ppr.values,'e1':n-te.ppr.values})); print(S0,'left',left.round(2),'held',held.round(2),'squared error %+.3f'%d.mean(),len(te))
t=pd.concat(tot); print('all %+.4f on %d rows; moved %d; too high before %+.2f after %+.2f'%(t.d.mean(),len(t),t.mv.sum(),t.e0[t.mv].mean(),t.e1[t.mv].mean()))

print('\nby kind of forecast (a game can be in several): rows, games, Proj minus actual before / after, squared error change, change in points for players at 8+')
for k in K:
    m=FM[k].reindex(t.gid).values>0; q=t[m]
    if len(q): b=q[q.s>=8]; print(f"{k:7s} {len(q):5d} {q.gid.nunique():4d}  {q.e0.mean():+.2f} / {q.e1.mean():+.2f}   {q.d.mean():+.3f}   8+ points: {b.e0.mean():+.2f} / {b.e1.mean():+.2f} ({len(b)})")
q=t[~t.gid.isin(FM.index[FM.sum(1)>0])]; print(f"none    {len(q):5d} {q.gid.nunique():4d}  {q.e0.mean():+.2f}")
print('\nbiggest moves: the ten games the forecast hit hardest'); u=t.assign(z=t.n/t.s-1); w=u.groupby('gid').agg(z=('z','mean'),proj=('s','sum'),moved=('n','sum'),real=('y','sum'),n=('s','size')).sort_values('z').head(10).round(2); w['kinds']=['+'.join(F[i]) for i in w.index]; print(w.to_string())
