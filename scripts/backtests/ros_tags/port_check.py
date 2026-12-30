"""Port check (Dec 22 2026): ros_model.py with the redraft repo's own weights gives the redraft builder's no-expert output to three decimals.

Usage: python3 scripts/backtests/ros_tags/port_check.py RAW_DIR REDRAFT_REPO REDRAFT_OUTPUT.json
  REDRAFT_OUTPUT: its scripts/proj/build_ros.py run on the same files with an empty ROS_ECR_CSV and ROS_IDS_CSV (no ranks, so its "none" weights)
"""
import json,os,sys,numpy as np,pandas as pd
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','proj')); import ros_model as M
RAW,R,WANT=sys.argv[1:4]
M.MEAN_GAMES = 1      # as that builder does
C=json.load(open(f'{R}/scripts/proj/ros_coefficients.json')); want=json.load(open(WANT))
df,tg=M.load(RAW,range(2015,2027)); k=15
train=pd.concat([M.cutoff_frame(df,tg,s,c) for s in range(2016,2026) for c in M.CUTOFFS]); models=M.fit_models(train)
f=M.cutoff_frame(df,tg,2026,k,18); f['k0']=k; p=M.predict(models,f)
sid={r[5]:s for s,r in json.load(open(f'{R}/data/players.json'))['p'].items() if r[5]}
dep=json.load(open(f'{R}/data/depth.json')); dc=json.load(open(f'{R}/data/depth-chart.json')); tags={}
for rows in dc['teams'].values():
    for x in rows:
        if x[4]: tags[str(x[0])]=x[4]
for s,x in dep['inj'].items(): tags[str(s)]=x[0]
for s,x in dep.get('out',{}).items(): tags.setdefault(str(s),x)
n=0; bad=[]
for pos in M.POS:
    t=p[p.position==pos]; av,st=M.apply_stack({'avail':C['avail_stack'][pos],'stats':C['stat_stack'][pos]},t); w=C['consensus']['none'][pos]
    ppg=M.score({s:st[s] for s in M.PPR}); sc=M.pg_scale(w['pg'],ppg); ids=t.pid.map(sid); left=np.full(len(t),2.0); a2=M.tag_avail(w['avail'],av,ids.map(tags).fillna(''),left)
    for i,s in enumerate(ids):
        if not isinstance(s,str): continue
        q=want['players'].get(s)
        if not q: bad.append(('missing',s)); continue
        n+=1; mine=[round(float(st[c][i]*sc[i]),3) for c in M.OUT_STATS]
        if max(abs(a-b) for a,b in zip(mine,q['pg']))>0.0011 or abs(round(float(a2[i]),3)-q['avail'])>0.0011: bad.append((t.name.iloc[i],round(float(a2[i]),3),q['avail'],max(abs(a-b) for a,b in zip(mine,q['pg']))))
print(n,'players compared with the redraft builder\'s own no-expert file;',len(bad),'differ'); print(bad[:6])
sys.exit(1 if bad else 0)
