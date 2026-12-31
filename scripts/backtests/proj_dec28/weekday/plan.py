import json,datetime as D,csv,os,sys
C=[]
for p in range(1,17):
    d=json.load(open(f'c{p}.json'))
    if isinstance(d,list): C+=[(c['commit']['committer']['date'],c['sha']) for c in d]
C.sort(); print(len(C),C[0][0],C[-1][0])
g=[r for r in csv.DictReader(open(os.path.expanduser('~/dec22_raw/games.csv'))) if r['game_type']=='REG' and 2022<=int(r['season'])<=2026 and not(r['season']=='2026' and int(r['week'])>15)]
W={}
for r in g: W.setdefault((int(r['season']),int(r['week'])),[]).append(r['gameday'])
out=[]
for (s,w),ds in sorted(W.items()):
    # the week's Sunday: the most common gameday; Thursday / Friday builds before it, at the cron's 14:23 UTC
    sun=D.date.fromisoformat(max(set(ds),key=ds.count))
    if sun.weekday()!=6: sun=sun+D.timedelta(days=(6-sun.weekday()))
    for lab,b in (('tue',5),('wed',4),('thu',3),('fri',2),('sat',1),('sun',0)):
        t=(D.datetime.combine(sun-D.timedelta(days=b),D.time(14,23))).strftime('%Y-%m-%dT%H:%M:%SZ')
        c=[x for x in C if x[0]<=t]
        if c and (D.datetime.fromisoformat(t[:-1])-D.datetime.fromisoformat(c[-1][0][:-1])).total_seconds()<36*3600: out.append((s,w,lab,c[-1][0],c[-1][1]))
json.dump(out,open('plan.json','w')); import collections; print(collections.Counter((o[0],o[2]) for o in out))
