import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from plib import *
def sleeper():
    d=pd.read_pickle((RAW_+'/sleeper_all.pkl')); d=d[d.spos.isin(['QB','RB','WR','TE','FB'])].copy()
    g=lambda c: d['s_'+c].fillna(0) if 's_'+c in d else pd.Series(0.0,index=d.index)
    d['s_int_']=d['s_pass_int'].fillna(d.get('s_int')).fillna(d.get('s_idp_int').where(d.spos=='QB')).fillna(0)
    d['sl_line']=0.04*g('pass_yd')+4*g('pass_td')+0.1*(g('rush_yd')+g('rec_yd'))+6*(g('rush_td')+g('rec_td'))+g('rec')+2*(g('pass_2pt')+g('rush_2pt')+g('rec_2pt'))-2*g('fum_lost')-2*d.s_int_
    d['sl']=np.where(d.spos=='QB',d.sl_line,d.s_pts_ppr)   # QBs at -2 an interception from their own line (NOTES R30-02); others as stored
    return d[d.s_pts_ppr.fillna(0)>0].drop_duplicates(['season','week','sid'])
def ids():
    i=pd.read_csv((RAW_+'/db_playerids.csv'),low_memory=False)
    return {g:str(int(s)) for g,s in zip(i.gsis_id,pd.to_numeric(i.sleeper_id,errors='coerce')) if isinstance(g,str) and pd.notna(s)}
if __name__=='__main__':
    B=pd.read_pickle((LAB+'/base_oof.pkl')); S=sleeper(); m=ids(); B['sid']=B.player_id.map(m)
    X=B.merge(S.drop(columns=['steam','sopp','inj','upd','sdate','spos']),on=['season','week','sid'],how='left')
    X.to_pickle((LAB+'/joined.pkl'))
    print('share of our rows with a Sleeper projection by season'); print(X[X.season>=2018].groupby(['season','position']).sl.apply(lambda s:round(s.notna().mean(),3)).unstack())
    J=X[X.sl.notna()].copy(); J['w']=J.position.map(BLEND); J['bl']=J.sl+J.w*(J.proj-J.sl)
    print('\nMAE / RMSE / bias: ours, Sleeper, blend'); 
    for s,g in J.groupby('season'):
        f=lambda c:'%.3f/%.3f/%+.2f'%(np.abs(g[c]-g.ppr).mean(),((g[c]-g.ppr)**2).mean()**.5,(g[c]-g.ppr).mean()); print(s,len(g),f('proj'),f('sl'),f('bl'))
    grid=np.arange(0,1.01,.05)
    print('\nbest weight on ours by squared error / by MAE, per season and position')
    for p in POS:
        r=[]
        for s,g in J[J.position==p].groupby('season'):
            e=[(((g.sl+w*(g.proj-g.sl))-g.ppr)**2).mean() for w in grid]; a=[np.abs((g.sl+w*(g.proj-g.sl))-g.ppr).mean() for w in grid]; r.append(f'{s}:{grid[int(np.argmin(e))]:.2f}/{grid[int(np.argmin(a))]:.2f}')
        print(p,'  '.join(r))
