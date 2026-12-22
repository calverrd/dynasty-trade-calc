"""Report: the new number in 6-point passing-TD scoring (QBs), and players with no number of ours."""
import sys; sys.path.insert(0,'/home/claude/lab')
from slib import *
d=frame(); T=d['train']; T=T.loc[:,~T.columns.duplicated()]; X=pd.read_pickle('/home/claude/lab/xframe.pkl'); Q=X[(X.position=='QB')&X.implied_team_total.notna()]; o=[]
for S in range(2022,2027):
    tr=T[(T.season<S)&(T.position=='QB')]; te=Q[Q.season==S]; o.append(te[['player_id','season','week']].assign(ours6=np.clip(fit(tr,te,d['F'],'qb6'),0,None)))
O6=pd.concat(o); act=T[T.position=='QB'][['player_id','season','week','qb6']]
Z=pd.read_pickle('/home/claude/lab/nocons.pkl').reset_index(drop=True); q=Z[Z.position=='QB'].merge(O6,on=['player_id','season','week']).merge(act,on=['player_id','season','week'],how='left'); q['qb6']=q.qb6.fillna(0.)
S=pd.read_pickle('/home/claude/raw/sleeper_all.pkl'); S['f']=S.get('s_fum_lost',0); fl=S.set_index(['season','week','sid']).s_fum_lost
q['sl6']=.04*q.s_pass_yd+6*q.s_pass_td-4*q.s_int_+.1*q.s_rush_yd+6*q.s_rush_td-2*q.s_fum_lost.fillna(0)
q['today6']=np.where(q.inpool,q.sl6+.6*(q.ours6-q.sl6),q.sl6); q['dl']=q['E+']-q.sl; q['k']=(q.sl6/q.sl).clip(.8,1.6); q['new6 (same points)']=q.sl6+q.dl; q['new6 (scaled)']=q.sl6+q.dl*q.k
print('QBs, 6-point passing TDs and -4 INT',len(q)); 
for lab,g in (('2022-2025',q[q.season<=2025]),('2026',q[q.season==2026])):
    print(lab,' '.join(f"{c}: RMSE {((g[c]-g.qb6)**2).mean()**.5:.3f} miss {np.abs(g[c]-g.qb6).mean():.3f} bias {(g[c]-g.qb6).mean():+.2f} |" for c in ('sl6','today6','new6 (same points)','new6 (scaled)')))
n=Z[~Z.inpool]; print('\nno number of ours:',len(n),'rows;',' '.join(f"{c} RMSE {((n[c]-n.ppr)**2).mean()**.5:.3f}" for c in ('sl','E','E+')))
m=Z.copy(); m['x']=np.where(m.inpool,m['E+'],m.E); print('all rows, E+ everywhere vs E+ only where we have a number:',round(((m['E+']-m.ppr)**2).mean(),4),round(((m.x-m.ppr)**2).mean(),4))
print('size of the learned change on top of the mix:',(Z['E+']-Z.E).describe(percentiles=[.01,.05,.5,.95,.99]).round(2).to_dict()); print('points added to Sleeper:',(Z['E+']-Z.sl).describe(percentiles=[.01,.05,.5,.95,.99]).round(2).to_dict())
