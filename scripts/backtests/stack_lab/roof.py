import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from plib import *
d=frame(); T=d['train']; T=T.loc[:,~T.columns.duplicated()].copy(); gm=pd.read_csv((RAW_+'/games.csv'),low_memory=False); gm=gm[gm.game_type=='REG']
rt=gm[gm.roof.isin(['open','closed'])]; k=set(zip(rt.season,rt.week,rt.home_team))|set(zip(rt.season,rt.week,rt.away_team)); T['ret']=[(a,b,c) in k for a,b,c in zip(T.season,T.week,T.team)]
R=[]
for S in range(2020,2027):
    tr,te=T[T.season<S],T[(T.season==S)&T.ret]; a=predict_ppr(tr,te,d); l=te.copy(); l['is_dome']=0.; b=predict_ppr(tr,l,d); R.append(te[['season','position','ppr']].assign(known=a,live=b))
R=pd.concat(R); g=R.groupby('position'); print('\nretractable-roof games 2020-2026: our number with the roof known vs as the live build sees it (outdoors)'); print(pd.DataFrame({'n':g.size(),'mean change':g.apply(lambda x:(x.live-x.known).mean()).round(3),'miss known':g.apply(lambda x:np.abs(x.known-x.ppr).mean()).round(3),'miss live':g.apply(lambda x:np.abs(x.live-x.ppr).mean()).round(3),'bias known':g.apply(lambda x:(x.known-x.ppr).mean()).round(3),'bias live':g.apply(lambda x:(x.live-x.ppr).mean()).round(3)}).to_string())
