import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys,json; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from plib import *
from join import ids
R=REPO_
X=pd.read_pickle((LAB+'/stack.pkl')); X=X[(X.season==2026)&X.week.between(13,15)]; m={v:k for k,v in ids().items()}
gm=pd.read_csv((RAW_+'/games.csv'),low_memory=False); gm=gm[(gm.season==2026)&(gm.game_type=='REG')]
from datetime import datetime,timezone; from zoneinfo import ZoneInfo
ko={}
for r in gm.itertuples():
    t=datetime.fromisoformat(f'{r.gameday}T{r.gametime}').replace(tzinfo=ZoneInfo('America/New_York')).astimezone(timezone.utc)
    for tm in (r.home_team,r.away_team): ko[(r.week,tm)]=t
rows=[]
for w in (13,14,15):
    L=json.load(open(f'{R}/data/projlog/2026-w{w}.json')); print('week',w,'runs',[s['run'] for s in L['snaps']],'model',[s.get('model') for s in L['snaps']][-1])
    last={}
    for s in L['snaps']:
        t=datetime.fromisoformat(s['run'].replace('Z','+00:00'))
        for sid,v in s['p'].items():
            tm=v[5]
            if (w,tm) in ko and t<ko[(w,tm)] and tm in s['teams']: last[sid]=(v,s['run'])
    for sid,(v,run) in last.items(): rows.append(dict(week=w,player_id=m.get(sid),sid=sid,live=v[0],lsl=v[2],st=v[4],tm=v[5],pos=v[6],run=run))
L=pd.DataFrame(rows); Z=L.merge(X[['week','player_id','ours','sl','s_pts_ppr','ppr','position','inpool','has_stat','onfield']],on=['week','player_id'],how='inner')
z=Z[Z.live.notna()]; print('\nrows with a live number of ours and a rebuilt one:',len(z),'corr',round(z.live.corr(z.ours),4),'mean gap',round((z.live-z.ours).mean(),3),'mean |gap|',round((z.live-z.ours).abs().mean(),3))
print(z.groupby('week').apply(lambda g:pd.Series(dict(n=len(g),corr=round(g.live.corr(g.ours),4),bias=round((g.live-g.ours).mean(),2),absgap=round((g.live-g.ours).abs().mean(),2)))))
z=z.assign(gap=z.live-z.ours); print('\nlargest gaps'); print(z.reindex(z.gap.abs().sort_values(ascending=False).index).head(14)[['week','sid','tm','pos','live','ours','lsl','s_pts_ppr','ppr','st','run']].to_string())
print('\nSleeper: snapshot against the archive now'); y=Z[Z.lsl.notna()&Z.s_pts_ppr.notna()]; g=(y.lsl-y.s_pts_ppr); print('n',len(y),'same to 0.05',round((g.abs()<=0.05).mean(),3),'mean',round(g.mean(),3),'moved 2+',int((g.abs()>=2).sum()))
print('in the pool, on the field, but no live number of ours:',int((Z.inpool&Z.live.isna()&Z.onfield).sum()),'of',int((Z.inpool&Z.onfield).sum())); q=Z[Z.inpool&Z.live.isna()&Z.onfield]; print(q[['week','sid','tm','pos','ours','s_pts_ppr','ppr','st','run']].sort_values('ours',ascending=False).head(12).to_string())
