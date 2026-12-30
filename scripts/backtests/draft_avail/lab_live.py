"""Test 5 of PLAN.md. usage: lab_live.py <f> <a_list> <s_list> <a> <s> <k> [<e> <kap>]   (list and ADP numbers from tests 1 and 3; e, kap for shape M: list e kap then ADP e kap are the same)"""
import sys; from common import *
f=int(sys.argv[1]); al,sl,a,s,k=map(float,sys.argv[2:7]); 
if len(sys.argv)>7: LIB.mix(ctypes.c_double(float(sys.argv[7])),ctypes.c_double(float(sys.argv[8])))
DR=drafts(); L,_=lists(); G=[]; W=[]
PACE=float(os.environ.get("PACE",1)); SELF=os.environ.get("RULE")=="self"   # after the first result: fewer picks in than an even pace says; his place taken from the drafts themselves (what the site's builder can do without the list)
def made(q,t):   # picks in by t, spread evenly from start to last pick
    if q['en']<=t: return q['T']
    if q['st']>=t: return 0
    return int(PACE*q['T']*(t-q['st'])/(q['en']-q['st']))
for y in range(2021,2026):
    lo=day(END[y])+dt.timedelta(hours=12); hi=day(END[y])+dt.timedelta(days=3); D=[d for d in DR if d['season']==y and lo<=d['st']<=hi]; A=dict(list=[],done=[],live=[]); inh=[]
    for d in D:
        o=listfor(L,y,d['sf'],d['st'])
        if not o: continue
        rk=np.arange(1,len(o)+1); base=np.log(rk+al); oth=[(q,made(q,d['st'])) for q in DR if q['season']==y and q['sf']==d['sf'] and q['id']!=d['id']]; fin=[q for q,c in oth if c==q['T']]; und=[(q,c) for q,c in oth if 0<c<q['T']]; inh.append((len(fin),len(und)))
        def mixed(use):
            S=np.zeros(len(o)); N=np.zeros(len(o)); pl=rk.astype(float)
            if SELF and use:
                Z=np.array([[np.log(q['pick'][z]) if q['pick'].get(z,9999)<=c else np.nan for z in o] for q,c in use]); h=np.isfinite(Z).any(0); pl=np.where(h,np.exp(np.nansum(np.where(np.isfinite(Z),Z,0),0)/np.maximum(np.isfinite(Z).sum(0),1)),9999)
            for q,c in use:
                p=np.array([q['pick'].get(z,9999) for z in o]); t=p<=c; S[t]+=np.log(p[t]); N[t]+=1
                out=~t&((c>=q['T'])|(1.25*pl<c)); S[out]+=np.log(1.25*c); N[out]+=1
            w=N/(N+k); g=np.where(N>0,S/np.maximum(N,1),0); return np.exp(w*g+(1-w)*base)+w*a,np.sqrt(w*s*s+(1-w)*sl*sl)
        pk=[d['pick'].get(z,0) for z in o]
        for n,use in(('list',[]),('done',[(q,q['T']) for q in fin]),('live',[(q,q['T']) for q in fin]+und)): x,sd=mixed(use); A[n].append((d['id'],d['T'],x,rk,pk,sd))
    r={n:Bunch(v).run(f,0,1,True)[2] for n,v in A.items()}; Y=r['list'][1]==1; l={n:loss(v[0],Y) for n,v in r.items()}; D_n=len(A['list']); g=l['live']-l['list']; e=boot(g,r['list'][2],D_n); inh=np.array(inh)
    G.append(np.bincount(r['list'][2],g,D_n)); W.append(np.bincount(r['list'][2],minlength=D_n))
    print(f"{y}: {D_n} drafts started Sat noon to Mon; in hand on average {inh[:,0].mean():.1f} finished, {inh[:,1].mean():.1f} under way | list {l['list'].mean():.4f} | + finished {l['done'].mean():.4f} | + under way {l['live'].mean():.4f} | gap to the list {g.mean():+.4f} [{e[0]:+.4f},{e[1]:+.4f}]",flush=True)
R=np.random.default_rng(2); v=[np.mean([(lambda i:G[j][i].sum()/W[j][i].sum())(R.integers(0,len(G[j]),len(G[j]))) for j in range(len(G))]) for _ in range(2000)]; print('all five, classes alike:',f'{np.mean([g.sum()/w.sum() for g,w in zip(G,W)]):+.4f}',np.percentile(v,[5,95]).round(4))
