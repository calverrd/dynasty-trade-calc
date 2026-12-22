import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from role_dev1 import *
PRI=['py0','py_t','nopy','nopy_t','young','young_t','lp_y','lp_yt','lp_n','lp_nt']; TH=['thin']+[c+'_t' for c in RAW]; TR=['snpp_d','tsh_d','rsh_d']
A2=feats(A,4.); BASE=RAW+TH+PRI+TR
g=A2.sort_values(['player_id','season','week']).groupby(['player_id','season'],sort=False)
A2=A2.sort_values(['player_id','season','week'])
for c in ('snpp','tsh','rsh','aysh','ppr'):
    A2[c+'_e']=g[c].transform(lambda x:x.ewm(halflife=1.5,min_periods=1).mean()); A2[c+'_1d']=A2[c]-A2[c+'_s']
A2['miss']=(A2.week-A2.n).clip(lower=0)/A2.week; A2['bd']=pd.to_datetime(A2.birth_date,errors='coerce'); A2['age']=((pd.to_datetime(A2.season.astype(str)+'-09-01')-A2.bd).dt.days/365.25).fillna(25.); A2['age30']=(A2.age-27).clip(lower=0)
A2['snpp_sd']=g.snpp.transform(lambda x:x.rolling(4,min_periods=1).std()).fillna(0)
A2['imp']=g.implied_team_total.transform(lambda x:x.expanding().mean()).fillna(22.5)
for c in TR: A2[c+'n']=A2[c]*A2.thin
A2['snppsq']=(A2.snpp_s/100)**2; A2['pprsq']=A2.ppr_s**2/20
OPT={'base (full + trend)':BASE,'+ last-1 trend':BASE+['snpp_1d','tsh_1d','rsh_1d'],'weighted in place of last 4':[c for c in BASE if '_4' not in c]+['snpp_e','rsh_e','tsh_e','aysh_e','ppr_e'],'+ weighted':BASE+['snpp_e','rsh_e','tsh_e','aysh_e','ppr_e'],
 '+ games missed':BASE+['miss'],'+ age':BASE+['age','age30'],'+ team implied avg':BASE+['imp'],'+ curves':BASE+['snppsq','pprsq'],'+ trend x thin':BASE+[c+'n' for c in TR],'+ last-1, missed, age, curves':BASE+['snpp_1d','tsh_1d','rsh_1d','miss','age','age30','snppsq','pprsq']}
D=A2[A2.season.isin(DEV)]; out=[]
for S in DEV:
    for p in ('RB','WR','TE'):
        tr,te=D[(D.season!=S)&(D.position==p)],D[(D.season==S)&(D.position==p)].copy()
        for n,cs in OPT.items(): te[n]=rfit(tr,te,cs)
        h=hfit(tr,te,BASE+['n','miss','age']); te['base + boosting, averaged']=(te['base (full + trend)']+h)/2; te['all + boosting, averaged']=(te['+ last-1, missed, age, curves']+h)/2; out.append(te)
R=pd.concat(out); score(R,['live']+list(OPT)+['base + boosting, averaged','all + boosting, averaged'])
