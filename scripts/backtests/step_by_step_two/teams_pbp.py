"""team-game table from the play-by-play: how fast and how often each team throws when the game is close, its starter, and the weather. One season a call."""
import sys, os, re, pandas as pd, numpy as np
y=int(sys.argv[1]); R=os.path.expanduser('~/dec22_raw/pbp'); U=['game_id','season','week','season_type','posteam','defteam','qtr','half_seconds_remaining','game_seconds_remaining','down','play_type','no_huddle','qb_dropback','qb_scramble','sack','wp','pass_oe','fixed_drive','rush_attempt','pass_attempt','two_point_attempt','passer_player_id','weather','temp','wind','roof','order_sequence','play_id']
h=pd.read_csv(f'{R}/pbp_{y}.csv.gz',nrows=0).columns; d=pd.read_csv(f'{R}/pbp_{y}.csv.gz',usecols=[c for c in U if c in h],low_memory=False); d=d[(d.season_type=='REG')&d.posteam.notna()]
s=d[d.play_type.isin(['pass','run'])&(d.two_point_attempt.fillna(0)==0)].sort_values(['game_id','play_id']).copy()
s['near']=s.wp.between(.2,.8)&(s.half_seconds_remaining>120)
g=s.groupby(['game_id','fixed_drive']); s['gap']=s.game_seconds_remaining-g.game_seconds_remaining.shift(-1); s.loc[~s.gap.between(5,60),'gap']=np.nan
n=s[s.near]; K=['season','week','game_id','posteam','defteam']
a=s.groupby(K).agg(plays=('play_id','size'),drop=('qb_dropback','sum'),scr=('qb_scramble','sum'),sacks=('sack','sum'),nh=('no_huddle','mean'),poe=('pass_oe','mean')); b=n.groupby(K).agg(n_near=('play_id','size'),near_pass=('qb_dropback','mean'),near_sec=('gap','mean')); a=a.join(b).reset_index()
w=d.groupby('game_id').agg(weather=('weather','first'),temp=('temp','first'),wind=('wind','first'),roof=('roof','first')).reset_index(); t=w.weather.fillna('').str.split('Temp:').str[0].str.lower()
w['rain']=(t.str.contains(r'rain|shower|drizzle|storm|wet')&~t.str.contains(r'chance|no rain|possible|zero|0%')).astype(float); w['snow']=(t.str.contains(r'snow|flurr|sleet|wintry|ice')&~t.str.contains('chance|possible|no snow')).astype(float); w['said']=t.str.slice(0,60)
i=w.roof.isin(['dome','closed']); w.loc[i,['rain','snow','wind']]=0; w.loc[i,'temp']=70; w['wind']=w.wind.fillna(pd.to_numeric(w.weather.fillna('').str.extract(r'[Ww]ind:?\D*(\d+)')[0]))
a.merge(w.drop(columns='weather'),on='game_id',how='left').to_pickle(os.environ['TMPDIR']+f'/pbpt_{y}.pkl'); print(y,len(a),'team games; rain',int(a.game_id.isin(w[w.rain>0].game_id).sum()/2),'snow',int(w.snow.sum()),'| sec/play',round(a.near_sec.mean(),1),'neutral pass',round(a.near_pass.mean(),3),'| temp known',round(w.temp.notna().mean(),2),'wind',round(w.wind.notna().mean(),2))
