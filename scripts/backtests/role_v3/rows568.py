import json, pandas as pd, numpy as np
R='/home/claude/calverrd/dynasty-trade-calc/data/stats'; out=[]
for y in range(2012,2027):
    d=json.load(open(f'{R}/{y}.json')); C=d['cols']; rows=[dict(zip(C,r))|dict(pid=pid,pos=p['pos'],n=p['n']) for pid,p in d['players'].items() for r in p['rows']]
    S=pd.DataFrame(rows); S=S[S.pos.isin(['RB','WR','TE'])]; z=(S.car.fillna(0)+S.tgt.fillna(0)+S.att.fillna(0)==0); s0=z&(S.snp.fillna(0)>0); raw=pd.read_csv(f'/home/claude/raw/stats_{y}.csv',usecols=['player_id','week','season_type'],low_memory=False); k=set(zip(raw[raw.season_type=='REG'].player_id,raw[raw.season_type=='REG'].week)); nr=pd.Series([(p,w) not in k for p,w in zip(S.pid,S.w)],index=S.index)
    out.append(dict(season=y,built=d['built'],rows=len(S),no_raw_row=int(nr.sum()),of_those_with_snaps=int((nr&s0).sum()),zero_touch_rows=int(z.sum()),share_no_raw=round(nr.mean(),3)))
print(pd.DataFrame(out).to_string(index=False))
d=json.load(open(f'{R}/2026.json')); C=d['cols']; rows=[dict(zip(C,r))|dict(pid=pid,pos=p['pos'],n=p['n']) for pid,p in d['players'].items() for r in p['rows']]; S=pd.DataFrame(rows); raw=pd.read_csv('/home/claude/raw/stats_2026.csv',usecols=['player_id','week','season_type'],low_memory=False); k=set(zip(raw.player_id,raw.week)); q=S[[ (p,w) not in k for p,w in zip(S.pid,S.w)]]; print(q.pos.value_counts().to_dict()); print(q[['n','pos','w','tm','snp','snpp','car','tgt','rec','cy','xfp','tsh','aysh']].sample(8,random_state=1).to_string())
