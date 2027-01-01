"""Ages on the site (KeepTradeCut's) against nflverse and Sleeper birthdays. Usage: python ages.py ktc.json players.csv db_playerids.csv players_nfl.json"""
import json,csv,datetime as D,re,os,sys
K,N,I,SL=sys.argv[1:5]
k=json.load(open(K)); asof=D.date.fromisoformat(k['updatedAt'][:10])
nf={r['gsis_id']:r for r in csv.DictReader(open(N))}
ids={r['sleeper_id']:r for r in csv.DictReader(open(I)) if r['sleeper_id'] not in('','NA')}
sl=json.load(open(SL))
if isinstance(sl,list): sl={str(x['player_id']):x for x in sl}
def age(b):
    try: return (asof-D.date.fromisoformat(b)).days/365.25
    except Exception: return None
n=0;none=[];bad=[];noage=[];nosid=0
print(list(k['players'][0].keys()))
for p in k['players']:
    if p['position'] in('RDP','PICK'): continue
    n+=1
    sid=str(p.get('sleeperId') or ''); a=p.get('age')
    if not sid: nosid+=1
    s=(sl.get(sid) or {}).get('birth_date'); r=ids.get(sid) or {}
    g=nf.get(r.get('gsis_id') or '') or {}
    b=g.get('birth_date'); c=r.get('birthdate')
    v=p['superflexValues']['value']
    if not a: noage.append((p['playerName'],p['position'],v,s,b)); continue
    A=[age(x) for x in(s,b,c)]
    if all(x is None for x in A): none.append((p['playerName'],p['position'],v,a)); continue
    if any(x is not None and abs(x-float(a))>0.12 for x in A): bad.append((p['playerName'],p['position'],v,a,s,b,c,[x and round(x,2) for x in A]))
print('as of',asof,'players',n,'no sleeper id',nosid,'no age',len(noage),'no birthday to hold against',len(none),'differ',len(bad))
print('NO AGE',noage); print('NONE',none)
for x in bad: print(x)
