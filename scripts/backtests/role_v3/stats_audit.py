"""data/stats/<year>.json (what the page's usage score reads) against the raw nflverse files, every RB / WR / TE row."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import json, pandas as pd, numpy as np, sys, warnings; warnings.filterwarnings('ignore')
R=(REPO_+'/data/stats'); RAW=RAW_
ids=pd.read_csv(f'{RAW}/db_playerids.csv',low_memory=False).dropna(subset=['pfr_id','gsis_id']).drop_duplicates('pfr_id'); pl=pd.read_csv(f'{RAW}/players.csv',low_memory=False).dropna(subset=['pfr_id','gsis_id']).drop_duplicates('pfr_id')
m={**dict(zip(pl.pfr_id,pl.gsis_id)),**dict(zip(ids.pfr_id,ids.gsis_id))}
for y in [int(a) for a in sys.argv[1:]]:
    d=json.load(open(f'{R}/{y}.json')); C=d['cols']; rows=[]
    for pid,p in d['players'].items():
        for r in p['rows']: rows.append(dict(zip(C,r))|dict(pid=pid,pos=p['pos'],n=p['n']))
    S=pd.DataFrame(rows); S['week']=S.w
    s=pd.read_csv(f'{RAW}/stats_{y}.csv',low_memory=False); s=s[s.season_type=='REG']; s=s.rename(columns={'player_id':'pid'})
    a=S.merge(s[['pid','week','position','team','carries','targets','receptions','receiving_yards','rushing_yards','receiving_tds','rushing_tds','target_share','air_yards_share','receiving_air_yards','wopr','fantasy_points_ppr']],on=['pid','week'],how='left',indicator=True)
    a=a[a.pos.isin(['RB','WR','TE'])]; print(f'\n=== {y}: {len(a)} RB / WR / TE rows, weeks {S.w.min()}-{S.w.max()}; no raw row {int((a._merge!="both").sum())}')
    for c,r in [('car','carries'),('tgt','targets'),('rec','receptions'),('cy','receiving_yards'),('ry','rushing_yards'),('ctd','receiving_tds'),('rtd','rushing_tds'),('tsh','target_share'),('aysh','air_yards_share')]:
        g=(pd.to_numeric(a[c],errors='coerce').fillna(0)-a[r].fillna(0)).abs(); print(f'  {c:5s} differs (>0.002): {int((g>0.002).sum())}',end=';')
    ppr=0.04*a.py.fillna(0)+4*a.ptd.fillna(0)-2*a.int.fillna(0)+0.1*(a.ry.fillna(0)+a.cy.fillna(0))+6*(a.rtd.fillna(0)+a.ctd.fillna(0)+a.sttd.fillna(0))+a.rec.fillna(0)+2*(a.p2.fillna(0)+a.r2.fillna(0)+a.c2.fillna(0))-2*a.fl.fillna(0)
    g=(ppr-a.fantasy_points_ppr).abs(); print(f'\n  PPR points differ (>0.05): {int((g>0.05).sum())}')
    sn=pd.read_csv(f'{RAW}/snaps_{y}.csv',low_memory=False); sn=sn[sn.game_type=='REG']; sn['pid']=sn.pfr_player_id.map(m); sn=sn.dropna(subset=['pid']).groupby(['pid','week'],as_index=False)[['offense_snaps','offense_pct']].max()
    b=a.drop(columns=['_merge']).merge(sn,on=['pid','week'],how='left'); z=b.snpp.isna()|(b.snpp==0); t=b[z&(b.offense_snaps.fillna(0)>0)]; u=b[z&((b.car.fillna(0)+b.tgt.fillna(0))>0)]
    print(f'  rows with no snap share on the site: {int(z.sum())}; of those the raw snap file has offensive snaps for {len(t)}; rows with a touch but no snap share {len(u)}'); 
    if len(t): print('   ',t[['n','pos','week','offense_snaps','offense_pct','car','tgt']].head(10).to_string())
    g=(b.snpp.fillna(0)/100-b.offense_pct.fillna(0)).abs() if b.snpp.max()>1.5 else (b.snpp.fillna(0)-b.offense_pct.fillna(0)).abs(); print('  snap share differs by 1+ point:',int((g>0.011).sum()),'| site scale max',b.snpp.max())
    if len(u): print('   touch, no snaps:',u.groupby('n').size().sort_values(ascending=False).head(8).to_dict())
