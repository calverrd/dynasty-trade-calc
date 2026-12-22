import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from plib import *
from join import sleeper, ids
d=frame(); T=d['train']; T=T.loc[:,~T.columns.duplicated()].copy()
X=pd.read_pickle((LAB+'/xframe.pkl'))
out=[]
for S in range(2016,2027):
    te=X[(X.season==S)&X.implied_team_total.notna()]; p=predict_ppr(T[T.season<S],te,d); out.append(te.assign(ours=p)); print(S,len(te),flush=True)
O=pd.concat(out); O['sid']=O.player_id.map(ids())
S=sleeper(); keep=['season','week','sid','sl','sl_line','s_pts_ppr','s_int_']+[c for c in S.columns if c in ['s_rec_tgt','s_rec','s_rec_yd','s_rec_td','s_rush_att','s_rush_yd','s_rush_td','s_pass_att','s_pass_cmp','s_pass_yd','s_pass_td','s_fum_lost','s_bonus_rec_te']]
O=O.merge(S[keep],on=['season','week','sid'],how='left')
# parity: ours on stat rows equals the base run
B=pd.read_pickle((LAB+'/base_oof.pkl')); Z=O[O.has_stat==1].merge(B[['player_id','season','week','proj']],on=['player_id','season','week']); print('ours vs base run, largest gap',float((Z.ours-Z.proj).abs().max()),'on',len(Z))
O.to_pickle((LAB+'/stack.pkl'))
G=O[(O.season>=2018)&O.sl.notna()&O.onfield]; print(G.groupby(['season','position']).size().unstack()); print('no stat line share',G.groupby('position').apply(lambda g:round((g.has_stat==0).mean(),3)).to_dict(),'ours missing (not in pool)',round((~G.inpool).mean(),3))
