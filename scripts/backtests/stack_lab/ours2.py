"""ours_v2: the live recipe trained on every on-field game (no stat line = 0 points), with the same inputs. Lags unchanged here (only training rows change), so it is the smallest version of the January snap-rows idea. Dev use."""
import sys; sys.path.insert(0,'/home/claude/lab')
from plib import *
d=frame(); T=d['train']; T=T.loc[:,~T.columns.duplicated()]
X=pd.read_pickle('/home/claude/lab/xframe.pkl'); X=X[X.implied_team_total.notna()].copy()
# component targets for the TE split; zero rows have zero parts
c=T[['player_id','season','week','c_rec']]; X=X.merge(c,on=['player_id','season','week'],how='left'); X['c_rec']=X.c_rec.fillna(0.0)
TR=X[X.onfield]; out=[]
for S in range(2016,2027):
    te=X[X.season==S]; p=predict_ppr(TR[TR.season<S],te,d); out.append(te[['player_id','season','week']].assign(ours2=p)); print(S,flush=True)
pd.concat(out).to_pickle('/home/claude/lab/ours2.pkl')
