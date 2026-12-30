"""python3 college_pool.py RAW -> pool.parquet, read by pos_build_inputs.py and qb_build_inputs.py. One row per player, season and team (ESPN box scores, 2004-2026): receiving, rushing, returns, passing, team totals, games, schedule strength.
Same rules as wr_build_inputs.college_seasons (which it calls for games played, schedule strength and FBS), with the rushing, passing and completion totals RB, TE and QB inputs need."""
import sys
import numpy as np, pandas as pd, wr_build_inputs as B
raw=B.Raw(sys.argv[1] if len(sys.argv)>1 else 'raw'); num=B.num; LAST=2026
P,fbs=B.college_seasons(raw,LAST); k=['season','game_id','team_id','athlete_id']; t=k[:3]; TG=[]; PG=[]; RG=[]
for y in range(B.FIRST_COLLEGE,LAST+1):
    p=raw.csv('',f'player_box_{y}.csv'); p=p[p.athlete_id.notna()&p.team_id.notna()].astype({'athlete_id':'int64','team_id':'int64'})
    pa=p[p.category=='passing'].copy(); ca=pa['completions/passingAttempts'].astype(str).str.extract(r'(\d+)\D+(\d+)'); pa['cmp'],pa['patt']=num(ca[0]),num(ca[1])
    PG.append(pa.assign(pyd=num(pa.passingYards),ptd=num(pa.passingTouchdowns),pint=num(pa.interceptions)).groupby(k)[['cmp','patt','pyd','ptd','pint']].max().reset_index())
    ru=p[p.category=='rushing']; re=p[p.category=='receiving']; rt=p[p.category.isin(['puntReturns','kickReturns'])]
    a=pd.concat([ru.assign(t_car=num(ru.rushingAttempts),t_ruyd=num(ru.rushingYards),t_rutd=num(ru.rushingTouchdowns)).groupby(t)[['t_car','t_ruyd','t_rutd']].sum(),
                 re.assign(t_rec=num(re.receptions),t_retd=num(re.receivingTouchdowns)).groupby(t)[['t_rec','t_retd']].sum(),
                 pa.groupby(t)[['cmp']].sum().rename(columns={'cmp':'t_cmp1'})],axis=1)
    b=raw.csv('',f'team_box_{y}.csv'); b=b[b.team_id.notna()].astype({'team_id':'int64'}); c=b.completionAttempts.astype(str).str.extract(r'(\d+)\D+(\d+)'); b['t_cmp2'],b['t_car2'],b['t_ruyd2']=num(c[0]),num(b.rushingAttempts),num(b.rushingYards)
    a=a.join(b.groupby(t)[['t_cmp2','t_car2','t_ruyd2']].max(),how='outer').reset_index(); a['t_cmp']=np.where(a.t_cmp2>0,a.t_cmp2,a.t_cmp1.fillna(a.t_rec)); a['t_car']=np.where(a.t_car2>0,a.t_car2,a.t_car); a['t_ruyd']=a.t_ruyd2.where(a.t_ruyd2.notna(),a.t_ruyd)
    TG.append(a[(a.t_car.fillna(0)>0)|(a.t_cmp.fillna(0)>0)]); print(y,len(a),flush=True)
T=pd.concat(TG).groupby(['season','team_id'])[['t_cmp','t_rec','t_retd','t_car','t_ruyd','t_rutd']].sum().reset_index(); Q=pd.concat(PG).groupby(['season','team_id','athlete_id'])[['cmp','patt','pyd','ptd','pint']].agg('sum').reset_index()
g=pd.concat(PG); g=g[g.patt>=15].groupby(['season','team_id','athlete_id']).size().rename('starts').reset_index()
P=P.merge(T,on=['season','team_id'],how='left').merge(Q,on=['season','team_id','athlete_id'],how='left').merge(g,on=['season','team_id','athlete_id'],how='left')
P.to_parquet('pool.parquet'); print(len(P),'rows')
