"""Weekly consensus ranks -> (season, week, player_id). Friday scrape; teams that had already played are left out; the page's PPR lists."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
import pandas as pd, numpy as np
from datetime import timedelta
RAW=RAW_
TF={"JAC":"JAX","LAR":"LA","OAK":"LV","LVR":"LV","SD":"LAC","STL":"LA","WSH":"WAS"}
def load():
    F=pd.read_parquet(f'{RAW}/fpecr.parquet',columns=['fp_page','page_type','player','id','pos','team','ecr','sd','best','worst','ecr_type','scrape_date'])
    F=F[(F.ecr_type=='wp')&F.pos.isin(['QB','RB','WR','TE'])&F.page_type.isin(['weekly-qb','weekly-rb','weekly-wr','weekly-te','weekly-offense'])].copy()
    F['d']=pd.to_datetime(F.scrape_date.astype(str)); F['team']=F.team.map(lambda t:TF.get(str(t),str(t))); F['ecr']=pd.to_numeric(F.ecr,errors='coerce'); F['sd']=pd.to_numeric(F.sd,errors='coerce')
    G=pd.read_csv(f'{RAW}/games.csv',low_memory=False); G=G[G.game_type=='REG'].copy(); G['gd']=pd.to_datetime(G.gameday)
    tg=pd.concat([G[['season','week','gd','home_team']].rename(columns={'home_team':'team'}),G[['season','week','gd','away_team']].rename(columns={'away_team':'team'})]); tg['team']=tg.team.map(lambda t:TF.get(str(t),str(t)))
    wk={}
    for d in sorted(F.d.unique()):
        d=pd.Timestamp(d); g=G[(G.gd>d)&(G.gd<=d+timedelta(days=4))]
        if len(g): wk[d]=(int(g.season.mode()[0]),int(g.week.mode()[0]))
    F['season']=F.d.map(lambda d:wk.get(pd.Timestamp(d),(None,None))[0]); F['week']=F.d.map(lambda d:wk.get(pd.Timestamp(d),(None,None))[1]); F=F.dropna(subset=['season','week','ecr']); F['season']=F.season.astype(int); F['week']=F.week.astype(int)
    F=F.merge(tg,on=['season','week','team'],how='left'); F=F[F.gd.isna()|(F.gd>F.d)]
    # the latest scrape before the week's games when there are two; position rank within the page (the overall "offense" page of early 2020 is re-ranked within position)
    F=F.sort_values(['season','week','d']); last=F.groupby(['season','week']).d.transform('max'); F=F[F.d==last]
    ids=pd.read_csv(f'{RAW}/db_playerids.csv',low_memory=False); m={str(int(a)):b for a,b in zip(pd.to_numeric(ids.fantasypros_id,errors='coerce'),ids.gsis_id) if pd.notna(a) and isinstance(b,str)}
    F['player_id']=F.id.astype(str).map(m); F=F.sort_values('ecr').drop_duplicates(['season','week','pos','id'])
    F['prank']=F.groupby(['season','week','pos']).ecr.rank(method='first'); F['src']=F.page_type
    return F
if __name__=='__main__':
    F=load(); print(len(F),'rows; matched',round(F.player_id.notna().mean(),3)); print(F.groupby('season').agg(weeks=('week','nunique'),rows=('id','size'),matched=('player_id',lambda s:round(s.notna().mean(),3)))); print(F[F.player_id.isna()&(F.prank<=30)].groupby('player').size().sort_values(ascending=False).head(12)); print(F.groupby(['season']).week.unique().to_string()); F.to_pickle((LAB+'/ecr.pkl'))
