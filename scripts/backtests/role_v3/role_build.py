"""Role Forecast windows on ONE definition of a game (1+ offensive snap, or a touch / points), 2013-2026, RB / WR / TE.
A forecast after every game from his first; target = PPR a game over his next 1-4 games that season. Also flags the old
population (8+ games, 4th game on, 4 games left) and carries the same inputs on the OLD game definition (stat rows only)."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from plib import frame
X=pd.read_pickle((LAB+'/xframe.pkl')); X=X[X.position.isin(['RB','WR','TE'])]
S=pd.concat([pd.read_csv((RAW_+f'/stats_{y}.csv'),low_memory=False,usecols=['player_id','season','week','season_type','target_share','air_yards_share','carries','targets','receptions','receiving_yards','receiving_tds','rushing_yards','rushing_tds','fantasy_points_ppr']) for y in range(2012,2027)]); S=S[S.season_type=='REG'].drop_duplicates(['player_id','season','week'])
D=frame()['df']; D=D.loc[:,~D.columns.duplicated()][['player_id','season','week','carry_share','xfp']]
R=X[['player_id','season','week','team','opp','position','ppr','has_stat','offense_pct','offense_snaps','touch','onfield','implied_team_total','is_home']].merge(S[['player_id','season','week','target_share','air_yards_share','carries','targets','receptions']],on=['player_id','season','week'],how='left').merge(D,on=['player_id','season','week'],how='left')
for c in ['target_share','air_yards_share','carry_share','xfp','offense_pct','carries','targets','receptions']: R[c]=R[c].fillna(0.0)
R['snpp']=R.offense_pct*100; R['tsh']=R.target_share; R['aysh']=R.air_yards_share; R['rsh']=R.carry_share
UW={"RB":(1.6999,[0.03253,6.84395,12.65552,0.15887,0.33757]),"WR":(0.6621,[0.03233,13.87153,21.65826,-1.26954,0.33745]),"TE":(0.4853,[0.0296,27.69977,22.58976,7.82827,0.17684])}
W2={"RB":(0.4047,0.6311,-0.1918),"WR":(0.2547,0.7902,-0.3386),"TE":(0.3579,0.7084,-0.341)}
IN=['snpp','rsh','tsh','aysh','ppr']
def windows(R,mask,tag):
    A=R[mask].sort_values(['player_id','season','week']).reset_index(drop=True); g=A.groupby(['player_id','season'],sort=False)
    A['n']=g.cumcount()+1; A['N']=g.week.transform('size')
    for c in IN+['xfp','carries','targets']:
        A[f'{c}_4']=g[c].transform(lambda x:x.rolling(4,min_periods=1).mean()); A[f'{c}_s']=g[c].transform(lambda x:x.expanding().mean())
    A['ppr_l1']=A.ppr; A['snpp_1']=A.snpp
    A['snpp_2']=g.snpp.transform(lambda x:x.rolling(2,min_periods=1).mean()); A['tsh_2']=g.tsh.transform(lambda x:x.rolling(2,min_periods=1).mean()); A['rsh_2']=g.rsh.transform(lambda x:x.rolling(2,min_periods=1).mean())
    f=np.column_stack([g.ppr.shift(-k).values for k in (1,2,3,4)]); cnt=np.isfinite(f).sum(1); A['nf']=cnt; A['nxt']=np.where(cnt>0,np.nansum(f,1)/np.maximum(cnt,1),np.nan)
    def v1(s): 
        b0=A.position.map(lambda p:UW[p][0]); return b0+sum(A.position.map(lambda p,i=i:UW[p][1][i])*A[f'{c}_{s}'] for i,c in enumerate(IN))
    A['v4']=v1('4'); A['vs']=v1('s'); a,b,c=[A.position.map(lambda p,i=i:W2[p][i]) for i in range(3)]; A['live']=(c+a*A.v4+b*A.vs).clip(lower=0); A['old_pop']=(A.N>=8)&(A.n>=4)&(A.nf==4); A['def']=tag
    return A
new=windows(R,R.onfield,'new'); old=windows(R,R.has_stat==1,'old')
# last season (on the new definition), years in the league and draft slot
ps=R[R.onfield].groupby(['player_id','season']).agg(py_ppg=('ppr','mean'),py_g=('ppr','size'),py_xfp=('xfp','mean'),py_snp=('snpp','mean')).reset_index(); ps['season']+=1
pl=pd.read_csv((RAW_+'/players.csv'),low_memory=False)[['gsis_id','rookie_season','draft_pick','draft_round','birth_date']].rename(columns={'gsis_id':'player_id'}).drop_duplicates('player_id')
for A in (new,old):
    pass
new=new.merge(ps,on=['player_id','season'],how='left').merge(pl,on='player_id',how='left'); old=old.merge(ps,on=['player_id','season'],how='left').merge(pl,on='player_id',how='left')
for A in (new,old): A['yr']=(A.season-A.rookie_season+1).clip(lower=1); A['pick']=A.draft_pick.fillna(262)
new.to_pickle((LAB+'/role_new.pkl')); old.to_pickle((LAB+'/role_old.pkl'))
print('games: new definition',len(new),'old (stat rows)',len(old)); 
def show(A,m,l):
    for p in ['RB','WR','TE']:
        g=A[m&(A.position==p)]; e=g.live-g.nxt; print(f"  {l:44s} {p} n {len(g):6d} miss {np.abs(e).mean():.3f} bias {e.mean():+.3f}",end=' |')
    print()
s=lambda A:(A.season.between(2016,2025))
print('\nthe live formula, 2016-2025'); show(old,s(old)&old.old_pop,'as tested (old games, 8+ games, 4 left)'); show(new,s(new)&new.old_pop,'as used now (new games), same kind of windows'); show(new,s(new)&(new.nf>=1),'as used now, every forecast the page shows'); show(new,s(new)&(new.nf>=1)&(new.n<=3),'   of those, after 1-3 games')
m=s(new)&(new.nf>=1)
print('\nsaid vs did, live formula on new games, every forecast shown'); q=new[m].assign(b=pd.cut(new[m].live,[-1,2,4,6,8,10,12,15,40])); print(q.groupby(['position','b']).agg(n=('nxt','size'),said=('live','mean'),did=('nxt','mean')).round(2).unstack(0).to_string())
