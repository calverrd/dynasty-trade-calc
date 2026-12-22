"""Role Forecast v3 from the site's own 2026 stats file (as the page will compute it) against the lab's fitted predictions, every RB / WR / TE game."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, json; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from role_confirm import *
W=json.load(open((LAB+'/role_w3.json'))); F=json.load(open((REPO_+'/data/stats/2026.json'))); c=F['cols']; ix={k:i for i,k in enumerate(c)}
tc={}
for p in F['players'].values():
    for r in p['rows']: tc[(r[ix['w']],r[ix['tm']])]=tc.get((r[ix['w']],r[ix['tm']]),0)+(r[ix['car']] or 0)
def pts(r):   # STATS_STD_SC: full PPR, 4-pt pass TD, -2 INT and fumble lost, 2-pt 2, special-teams TD 6
    g=lambda k:r[ix[k]] or 0
    return .04*g('py')+4*g('ptd')-2*g('int')+2*g('p2')+.1*g('ry')+6*g('rtd')+2*g('r2')+g('rec')+.1*g('cy')+6*g('ctd')+2*g('c2')-2*g('fl')+6*g('sttd')
rows=[]
for gid,p in F['players'].items():
    if p['pos'] not in ('RB','WR','TE'): continue
    for r in sorted(p['rows'],key=lambda r:r[ix['w']]): t=tc.get((r[ix['w']],r[ix['tm']])); rows.append((gid,p['pos'],r[ix['w']],r[ix['snpp']] or 0,(r[ix['car']] or 0)/t if t else 0,r[ix['tsh']] or 0,r[ix['aysh']] or 0,pts(r)))
D=pd.DataFrame(rows,columns=['player_id','position','week','snpp','rsh','tsh','aysh','ppr']); D['season']=2026
A0=pd.read_pickle((LAB+'/role_new.pkl')); g=D.groupby('player_id',sort=False); D['n']=g.cumcount()+1; D['N']=g.week.transform('size')
for k in ['snpp','rsh','tsh','aysh','ppr']: D[k+'_4']=g[k].transform(lambda x:x.rolling(4,min_periods=1).mean()); D[k+'_s']=g[k].transform(lambda x:x.expanding().mean())
for k in ('snpp','tsh','rsh'): D[k+'_2']=g[k].transform(lambda x:x.rolling(2,min_periods=1).mean())
L=A0[A0.season==2026][['player_id','week','py_ppg','py_g','py_xfp','yr','pick','n','ppr','live']+[f'{k}_{h}' for k in ('snpp','rsh','tsh','aysh','ppr') for h in ('4','s')]]
J=D.merge(L,on=['player_id','week'],how='outer',suffixes=('','_lab'),indicator=True); print('rows',J._merge.value_counts().to_dict(),'file thru week',F['weeks'],'lab thru',L.week.max())
only=J[(J._merge!='both')&(J.week<=F['weeks'])]; print('in one source only, by week:',only.groupby(['_merge','week'],observed=True).size().unstack(0).fillna(0).astype(int).T.to_string())
J=J[J._merge=='both'].copy()
def use(J,suf=''):
    X=J.copy()
    if suf:
        for k in ('snpp','rsh','tsh','aysh','ppr'):
            for h in ('4','s'): X[f'{k}_{h}']=J[f'{k}_{h}_lab']
    X=full(X); out={}
    for m in ('RF3','US3'):
        v=np.zeros(len(X))
        for p in ('RB','WR','TE'): k=(X.position==p).values; v[k]=np.clip(W['pos'][p][m][0]+X.loc[k,W['order'][m]].values.astype(float)@np.array(W['pos'][p][m][1:]),0,None)
        out[m]=v
    return out
a=use(J); lab=pd.read_pickle((LAB+'/role_confirm_2026.pkl'))[['player_id','week','RF3','US3']].rename(columns={'RF3':'L_RF3','US3':'L_US3'}); J['RF3'],J['US3']=a['RF3'],a['US3']; K=J.merge(lab,on=['player_id','week'])
for m in ('RF3','US3'): d=(K[m]-K['L_'+m]).abs(); print(m,'page inputs vs lab: n',len(K),'mean gap',round(d.mean(),4),'over 0.1:',int((d>.1).sum()),'over 0.5:',int((d>.5).sum()),'largest',round(d.max(),2))
K['d']=(K.RF3-K.L_RF3).abs(); K['nm']=K.player_id.map(lambda i:F['players'][i]['n']); print(K.sort_values('d',ascending=False).head(12)[['nm','position','week','n','n_lab','ppr','ppr_lab','snpp_s','snpp_s_lab','tsh_s','tsh_s_lab','RF3','L_RF3']].round(3).to_string(index=False))
