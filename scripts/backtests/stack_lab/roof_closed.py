"""Retractable roofs, the honest version: does reading a coming game there as closed make the number better, or only shift it? Games at a retractable-roof
stadium, 2018-2026, players with a stat line. Our number three ways (outdoors, as the build read it until Dec 22; closed, the change; as played), alone and inside the shown
number (step 1, Sleeper + w x (ours - Sleeper)). Squared error with week-cluster ranges, average miss, miss after each is shifted to the actual mean, bias."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw'))
import sys; sys.path[:0]=[_HERE]
from plib import *
rng=np.random.default_rng(3)
d=frame(); T=d['train']; T=T.loc[:,~T.columns.duplicated()].copy(); gm=pd.read_csv(RAW_+'/games.csv',low_memory=False); gm=gm[gm.game_type=='REG']
rt=gm[gm.roof.isin(['open','closed'])]; k=set(zip(rt.season,rt.week,rt.home_team))|set(zip(rt.season,rt.week,rt.away_team)); T['ret']=[(a,b,c) in k for a,b,c in zip(T.season,T.week,T.team)]
R=[]
for S in range(2018,2027):
    tr,te=T[T.season<S],T[(T.season==S)&T.ret]; o=te[['player_id','season','week','position','ppr']].copy(); o['known']=predict_ppr(tr,te,d); o['open']=predict_ppr(tr,te.assign(is_dome=0.),d); o['closed']=predict_ppr(tr,te.assign(is_dome=1.),d); R.append(o)
R=pd.concat(R); S=pd.read_pickle(LAB+'/stack.pkl')[['player_id','season','week','sl']].drop_duplicates(['player_id','season','week']); R=R.merge(S,on=['player_id','season','week'],how='left')
def show(X,a,b,lab):
    q=(X[a]-X.ppr)**2-(X[b]-X.ppr)**2; t=pd.DataFrame({'q':q}).groupby([X.season,X.week]).q.agg(['sum','size']).values; ix=rng.integers(0,len(t),(3000,len(t))); z=t[ix].sum(1); m=z[:,0]/z[:,1]; bm=lambda c:np.abs(X[c]-(X[c]-X.ppr).mean()-X.ppr).mean(); ses=q.groupby(X.season).mean()
    print(f"  {lab:18s} n {len(X):5d} | squared {q.mean():+.3f} [{np.percentile(m,2.5):+.3f}, {np.percentile(m,97.5):+.3f}] seasons better {(ses<0).sum()}/{len(ses)} | miss {np.abs(X[b]-X.ppr).mean():.3f} -> {np.abs(X[a]-X.ppr).mean():.3f} | mean-matched {bm(b):.3f} -> {bm(a):.3f} | bias {(X[b]-X.ppr).mean():+.2f} -> {(X[a]-X.ppr).mean():+.2f}")
print('OURS alone: read as closed, against outdoors (as it was)'); show(R,'closed','open','all'); [show(g,'closed','open',p) for p,g in R.groupby('position')]
print('OURS alone: roof as played (an oracle), against outdoors'); show(R,'known','open','all')
X=R[R.sl.notna()&(R.sl>0)].copy(); w=X.position.map(BLEND)
for c in ('open','closed','known'): X['b_'+c]=X.sl+w*(X[c]-X.sl)
print('SHOWN (step 1): closed against outdoors'); show(X,'b_closed','b_open','all'); [show(g,'b_closed','b_open',p) for p,g in X.groupby('position')]
print('and against every game elsewhere: our bias there (same seasons, players with a stat line)')
O=pd.read_pickle(LAB+'/base_oof.pkl'); O=O[O.season.between(2018,2026)].merge(T[['player_id','season','week','ret']].drop_duplicates(['player_id','season','week']),on=['player_id','season','week']); print('  ',O[~O.ret].groupby('position').apply(lambda g:round((g.proj-g.ppr).mean(),2)).to_dict())
