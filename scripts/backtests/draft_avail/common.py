"""Shared by the labs in this folder: drafts, lists, the race (race.c) and the fits. RAW = the folder crawl.py and the archived lists are in."""
import os, csv, json, ctypes, bisect, collections, datetime as dt, numpy as np
from scipy.optimize import minimize
RAW=os.environ.get('RAW','/home/claude/lab/raw'); SO=os.environ.get('RACE_SO','/home/claude/lab/race.so')
LIB=ctypes.CDLL(SO); D_=np.ctypeslib.ndpointer
LIB.run.restype=ctypes.c_long
CS=np.array([0,3,6,9,12,18,24,30],np.int32); MS=np.array([3,6,10,15,22],np.int32); NX=30; CAP=700; SEED=20261224
END={2021:'2021-05-01',2022:'2022-04-30',2023:'2023-04-29',2024:'2024-04-27',2025:'2025-04-26',2026:'2026-04-25'}   # last day of each NFL draft
CT=dt.timezone(dt.timedelta(hours=-5)); day=lambda s:dt.datetime.fromisoformat(s).replace(tzinfo=CT)
PL=json.load(open(f'{RAW}/players.json')); RY={k:(v.get('metadata') or {}).get('rookie_year') for k,v in PL.items()}
POS={k:v.get('position') for k,v in PL.items()}

def drafts(kind='dyn'):
    out=[]
    for l in open(f'{RAW}/drafts.jsonl'):
        try: d=json.loads(l)
        except ValueError: continue   # the last line while the crawl is writing
        if d['kind']!=kind: continue
        if kind=='dyn':
            y=d['season']; p=[q for q in d['picks'] if q[1]]
            if not p or not d['start'] or (d['teams'] or 0)<8 or not 3<=(d['rounds'] or 0)<=6: continue
            if np.mean([q[4] in('0',0) or str(RY.get(q[1]))==str(y) for q in p])<.9: continue
            st=dt.datetime.fromtimestamp(d['start']/1000,CT); en=dt.datetime.fromtimestamp((d['last'] or d['start'])/1000,CT)
            if st<day(END[y])+dt.timedelta(hours=12) or st>day(f'{y}-09-15'): continue
            d.update(st=st,en=max(st,en),sf=d['f']['sf']>0 or d['f']['qb']>1,T=max(q[0] for q in p),pick={q[1]:q[0] for q in p})
        out.append(d)
    seen=set(); return [d for d in out if not (d['id'] in seen or seen.add(d['id']))]

def lists():
    """{(season, sf): [(date, [player ids in order])]}: the class's rookies in each archived list."""
    fp={r['fantasypros_id']:r['sleeper_id'] for r in csv.DictReader(open(f'{RAW}/db_playerids.csv')) if r['sleeper_id'] not in('','NA')}
    byname=collections.defaultdict(list)
    norm=lambda s:''.join(c for c in s.lower().replace(' jr','').replace(' sr','').replace(' iii','').replace(' ii','') if c.isalpha())
    for k,v in PL.items():
        if v.get('position') in('QB','RB','WR','TE'): byname[(norm(v.get('full_name') or ''),v['position'])].append(k)
    raw=collections.defaultdict(list)
    for r in csv.DictReader(open(f'{RAW}/ecr_sel.csv')):
        if r['type'] in('drk','dsf'): raw[(r['type'],r['date'])].append((float(r['ecr']),r['fp'],r['player'],r['pos']))
    miss=collections.Counter(); L=collections.defaultdict(list)
    def sid(f,n,p,y):
        k=fp.get(f)
        if k and str(RY.get(k))==str(y): return k
        c=[k for k in byname.get((norm(n),p),[]) if str(RY.get(k))==str(y)]
        return c[0] if len(c)==1 else None
    for (t,d),rows in sorted(raw.items(),key=lambda a:a[0][1]):
        y=int(d[:4])
        if not 2021<=y<=2025: continue
        o=[]
        for e,f,n,p in sorted(rows):
            if p not in('QB','RB','WR','TE'): continue
            k=sid(f,n,p,y)
            if k is None:
                if t=='drk' and e<=40: miss[(y,n)]+=1
                continue
            if k not in o: o.append(k)
        if len(o)>=20: L[(y,t)].append((d,o))
    # superflex: the class in the superflex list's order, then those only on the rookie list
    out={}
    for y in range(2021,2026):
        rk=dict(L[(y,'drk')]); out[(y,False)]=sorted(rk.items()); sf=[]
        for d,o in L[(y,'dsf')]:
            r=rk.get(d,[]); sf.append((d,o+[k for k in r if k not in o]))
        out[(y,True)]=sorted(sf)
    return out,miss

def listfor(L,y,sf,when,stale=14):
    a=L[(y,sf)]; i=bisect.bisect_right([d for d,_ in a],when.strftime('%Y-%m-%d'))-1
    if i<0 or (when-day(a[i][0])).days>stale: return None
    return a[i][1]

class Bunch:
    """Drafts flattened for race.c: x (place), rk (which rows count), pick, optional per-player spread."""
    def __init__(s,items):   # items: (tag, T, x[], rk[], pick[], sg[] or None)
        s.tag=[i[0] for i in items]; s.D=len(items); s.off=np.r_[0,np.cumsum([len(i[2]) for i in items])].astype(np.int32)
        s.T=np.array([i[1] for i in items],np.int32); c=lambda k,t:np.concatenate([np.asarray(i[k],t) for i in items])
        s.x=c(2,float); s.rk=c(3,float); s.pick=c(4,np.int32); s.sg=c(5,float) if items[0][5] is not None else None
    def run(s,f,a,sd,full=False):
        ll=np.zeros(s.D); cn=np.zeros(s.D,ctypes.c_long); p=lambda z:z.ctypes.data_as(ctypes.c_void_p) if z is not None else None
        n=s.D*len(CS)*len(MS)*75 if full else 0; o=[np.zeros(n,t) for t in(float,np.uint8,np.int32,np.int16,np.int16,np.float32)] if full else [None]*6
        r=LIB.run(s.D,p(s.off),p(s.T),p(s.x),p(s.sg),p(s.rk),p(s.pick),NX,f,ctypes.c_double(a),ctypes.c_double(sd),p(CS),len(CS),p(MS),len(MS),*[p(z) for z in o],p(ll),p(cn))
        return (ll,cn,[z[:r] for z in o]) if full else (ll,cn)

def fit(bs,f,x0=(.5,.45),w=None):
    """(a, s) with the lowest log loss, classes weighted alike."""
    def L(v):
        a=np.exp(v[0])-.5; s=np.exp(v[1]); t=0
        if a<-.4 or a>30 or s<.02 or s>5: return 9
        for b in bs: l,c=b.run(f,a,s); t+=l.sum()/c.sum()
        return t/len(bs)
    v=np.array([np.log(x0[0]+.5),np.log(x0[1])])   # the simplex is given: scipy's default step for a start of 0 (a = 0.5) is 0.00025, and a never moved (found after the first dev run)
    r=minimize(L,v,method='Nelder-Mead',options=dict(xatol=.004,fatol=2e-6,maxiter=120,initial_simplex=np.array([v,v+[.6,0],v+[0,-.4]]))); return np.exp(r.x[0])-.5,np.exp(r.x[1]),r.fun

loss=lambda p,y:-np.where(y,np.log(np.clip(p,.005,.995)),np.log(1-np.clip(p,.005,.995)))
def boot(g,dn,D,seed=1,B=2000):
    """90% range of the mean of g (a row's gap), resampling drafts."""
    s=np.bincount(dn,g,D); c=np.bincount(dn,minlength=D); r=np.random.default_rng(seed); i=r.integers(0,D,(B,D)); v=s[i].sum(1)/c[i].sum(1); return np.percentile(v,[5,95])
def calib(p,y,bins=10):
    b=np.minimum((p*bins).astype(int),bins-1); return [(k/bins,float((b==k).mean()),float(p[b==k].mean()),float(y[b==k].mean())) for k in range(bins) if (b==k).any()]
