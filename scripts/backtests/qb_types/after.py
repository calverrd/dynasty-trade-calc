"""J160, after the result was seen (a description, not a test): who the nine are whose best season differs from the tab's file, and whether the runners' very bad weeks are games they left early. python after.py"""
import os, sys; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, numpy as np, pandas as pd
D,_=lab.L.frame('QB'); A,lp,sh,y,yr=lab.men(D); t=lab.tag(sh); S0,K=lab.weeks_read(); k=lab.seasons(K)
at={(i,s):p for i,s,p in zip(k.player_id,k.season,k.ppg)}; mine=np.array([max([at.get((i,c+n),0.) for n in range(3)]) for i,c in zip(A.gsis,A.yr)])
for j in np.where(np.abs(mine-y)>.05)[0]: print('differs',A.n[j],A.yr[j],'files',round(mine[j],2),'tab',round(y[j],2),t[j])
S,_=lab.others(S0); T=dict(zip(A.gsis,t)); S['t']=S.id.map(T); q=S.groupby('season').pts.transform(lambda x:x.quantile(.1)); S['vb']=S.pts<=q
R=pd.concat([pd.read_csv(f'{lab.RAW}/stats_{s}.csv',low_memory=False,usecols=['player_id','season','week','season_type','attempts','carries','sacks_suffered']) for s in range(2011,2026)]); R=R[R.season_type=='REG'].rename(columns={'player_id':'id','carries':'car'}); S=S.merge(R,on=['id','season','week'],how='left').fillna({'attempts':0,'car':0,'sacks_suffered':0}); S['plays']=S.attempts+S.car+S.sacks_suffered
S['short']=S.plays<20
print(S.groupby('t').agg(starts=('pts','size'),men=('id','nunique'),avg=('avg','mean'),vb=('vb','mean'),short=('short','mean'),vb_full=('vb',lambda v:(v&~S.loc[v.index,'short']).mean()),vb_short=('vb',lambda v:(v&S.loc[v.index,'short']).mean())).round(3))
for nm in ('Konami',):
    g=S[S.t==nm].groupby('id').agg(n=('pts','size'),avg=('avg','mean'),vb=('vb','mean')); g['name']=g.index.map(dict(zip(A.gsis,A.n))); print(g.sort_values('n',ascending=False).round(2).to_string(index=False))
F=S[~S.short].reset_index(drop=True); F=F[F.t.notna()].reset_index(drop=True); F['Konami']=(F.t=='Konami')*1.; F['Scramble']=(F.t=='Scramble')*1.; r,_,_=lab.week_by_week(F,'id',['Konami','Scramble'],np.random.default_rng(5),300)
for kk,(a,b,qq) in r.items():
    if kk[1]=='Konami': print('full games only',kk[0],round(a,3),round(b,3),[round(x,3) for x in lab.span(qq,99)])
m=(sh<.05)&(A.yr<=2023); print('under 5%',int(m.sum()),'picks',sorted(A.pick[m].astype(int))[:12],'best',sorted(y[m])[-4:]); N=D[D.yr>=2024]; z=np.stack(N.X.values)[:,1]; print('2024-27 under 5%',[(a,b) for a,b in zip(N.n[z<.05],N.yr[z<.05])]); print('Konami with a 20+ season',[a for a,b,c in zip(A.n,t,y) if b=='Konami' and c>=20])
