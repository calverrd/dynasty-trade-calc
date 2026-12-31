"""checker: S4 with the ranks as they stood on each weekday, from DynastyProcess's git history of fp_latest_weekly.csv. Model and rows are the builder's; only the test season's ranks change."""
import sys,os,json; S=int(sys.argv[1]); T=sys.argv[2]; sys.argv=['x','check']
sys.path.insert(0,T+'/lab/scripts/backtests/proj_dec28'); import cons as C, numpy as np, pandas as pd
sys.path.insert(0,T+'/pristine/scripts/proj'); import fetch_fp_ecr as FE
G,F=C.rows(); FN=["sl","oursf","gap","has_ours"]+C.LINE+F+C.TC.NEW; FE1=FN+C.CONS
g=pd.read_csv(os.path.expanduser('~/dec22_raw/games.csv'),low_memory=False); g=g[(g.game_type=='REG')&(g.season==S)]
g['ko']=pd.to_datetime(g.gameday+' '+g.gametime).dt.tz_localize('America/New_York').dt.tz_convert('UTC')
A=pd.concat([g[['week','ko','home_team','away_team']].set_axis(['week','ko','team','opp'],axis=1),g[['week','ko','away_team','home_team']].set_axis(['week','ko','team','opp'],axis=1)]); A['team']=A.team.replace(FE.TEAM); A['opp']=A.opp.replace(FE.TEAM)
SCH={(w,t):(k,o) for w,k,t,o in A.itertuples(index=False)}
ids=pd.read_csv(os.path.expanduser('~/dec22_raw/db_playerids.csv'),low_memory=False); m={str(int(a)):b for a,b in zip(pd.to_numeric(ids.fantasypros_id,errors='coerce'),ids.gsis_id) if pd.notna(a) and isinstance(b,str)}
R=[];info=[]
for s,w,lab,when,sha in json.load(open(T+'/ecr/plan.json')):
    if s!=S or lab not in('wed','thu','fri','sun'): continue
    rows=FE.parse(open(f'{T}/ecr/f/{sha}.csv',encoding='utf-8').read()); rows=[r for r in rows if r['pos'] in C.POS]
    ok=[ (w,r['team']) in SCH and FE.TEAM.get(str(r['opp']).split()[-1],str(r['opp']).split()[-1])==SCH[(w,r['team'])][1] for r in rows if r['opp']]
    fresh=np.mean(ok) if ok else 0
    info.append((w,lab,when,rows[0]['scrape_date'] if rows else None,round(float(fresh),2)))
    if fresh<.5: continue
    sun=max(A[A.week==w].ko); 
    b=pd.Timestamp(when).normalize()+pd.Timedelta(hours=14,minutes=23)
    for r in rows:
        k=SCH.get((w,r['team']))
        if k and k[0]>b and r['ecr'] is not None and m.get(str(r['fp_id'])): R.append((lab,w,m[str(r['fp_id'])],r['pos'],r['ecr'],r['sd']))
R=pd.DataFrame(R,columns=['lab','week','player_id','p2','e','s']).drop_duplicates(['lab','week','player_id'])
tr,te=G[G.season<S].copy(),G[(G.season==S)&((S<2026)|(G.week<=15))].copy(); tc=tr[tr.season>=2020]; h=(te.has_ours>0).values
def put(x,base,fit): return (x[base]+np.where(h,fit(x),0)).clip(lower=0).values
def prep(x): x['ep']=C.curve(tc,x); x['E']=(x.inc+C.WE*(x.ep-x.inc)).fillna(x.inc); x['epgap']=x.ep-x.sl; return x
prep(tr); prep(te); f4=C.Fit(tr,FE1,base='E'); fl=C.Fit(tr,FN)
o=te[['season','week','player_id','position','team','ppr','sl','inc','has_ours','ecr']].copy(); o['live']=put(te,'inc',fl); o['S4']=put(te,'E',f4)
for lab in('wed','thu','fri','sun'):
    q=te[['week','player_id','position']].merge(R[R.lab==lab],on=['week','player_id'],how='left'); assert len(q)==len(te)
    bad=(q.p2!=q.position).values; x=te.copy(); x['ecr']=np.where(bad,np.nan,q.e.values.astype(float)); x['ecr_sd']=np.where(bad,np.nan,q.s.values.astype(float)); prep(x); o['e_'+lab]=x.ecr.values; v=put(x,'E',f4)
    has=x.groupby('week').ecr.transform(lambda z:z.notna().any()).values; o['b_'+lab]=np.where(has,v,o.live)
k=A.merge(g[['week']].drop_duplicates()); d=A.assign(dow=A.ko.dt.tz_convert('America/New_York').dt.day_name())[['week','team','dow']]; o['tm']=o.team.replace({'LAR':'LA','JAC':'JAX','OAK':'LV'}); o=o.merge(d,left_on=['week','tm'],right_on=['week','team'],how='left',suffixes=('','_y'))
o.to_pickle(f'{T}/thu_{S}.pkl'); json.dump(info,open(f'{T}/info_{S}.json','w')); print(S,'done',len(o))
