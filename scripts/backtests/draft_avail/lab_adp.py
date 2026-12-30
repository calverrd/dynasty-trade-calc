"""Test 3 of PLAN.md: real drafts (ADP), mixed with the list. usage: lab_adp.py dev <f> <a_list> <s_list> | confirm <f> <a_list> <s_list> <a> <s> <k> | y2026 <f> <a> <s> <k>"""
import sys; from common import *
rng=np.random.default_rng(SEED); mode=sys.argv[1]; F='GNL'
DR=drafts(); L,_=lists() if mode!='y2026' else ({},None); L=L or {}
def prior(y):
    """For each draft: what the same format's drafts that ended before it started (last 21 days) say. {id: (n, {player: mean log pick}, [(T, picks)])}"""
    out={}
    for sf in(True,False):
        a=sorted([d for d in DR if d['season']==y and d['sf']==sf],key=lambda d:d['en'])
        for d in a:
            p=[q for q in a if q['en']<d['st'] and d['st']-q['en']<=dt.timedelta(days=21)]; c=collections.defaultdict(lambda:[0.,0]); base=sum(np.log(1.25*q['T']) for q in p)
            for q in p:
                u=np.log(1.25*q['T'])
                for k,v in q['pick'].items(): c[k][0]+=np.log(v)-u; c[k][1]+=1
            out[d['id']]=(len(p),{k:(base+v[0])/len(p) for k,v in c.items()} if p else {},p)
    return out
def build(y,need_list=True,least=0):
    pr=prior(y); it=[]; ds=[d for d in DR if d['season']==y]; ds=[ds[i] for i in rng.permutation(len(ds))]
    for d in ds:
        n,lg,p=pr[d['id']]
        if n<least: continue
        o=listfor(L,y,d['sf'],d['st']) if need_list else sorted(lg,key=lg.get)
        if not o: continue
        nd=np.mean([np.log(1.25*q['T']) for q in p]) if p else 0
        it.append(dict(id=d['id'],T=d['T'],n=n,o=o,rk=np.arange(1,len(o)+1),lg=np.array([lg.get(k,nd) for k in o]),pick=[d['pick'].get(k,0) for k in o],p=p))
        if len(it)>=CAP: break
    return it
def bunch(it,al,sl,a,s,k,need_list=True):
    z=[]
    for i in it:
        w=i['n']/(i['n']+k) if i['n'] or k else 0; w=1 if not need_list else w
        x=np.exp(w*i['lg']+(1-w)*np.log(i['rk']+al)) if i['n'] else i['rk']+al; sd=np.sqrt(w*s*s+(1-w)*sl*sl); x=x+w*a
        z.append((i['id'],i['T'],np.maximum(x,.2),i['rk'],i['pick'],np.full(len(x),sd)))
    return Bunch(z)
def fit3(sets,f,al,sl,need_list=True):
    def Lo(v):
        a,s,k=v[0],np.exp(v[1]),np.exp(v[2]) if need_list else 0
        if not -.6<a<10 or not .02<s<3: return 9
        t=0
        for it in sets: l,c=bunch(it,al,sl,a,s,k,need_list).run(f,0,1); t+=l.sum()/c.sum()
        return t/len(sets)
    v=np.array([.1,np.log(.3),np.log(4)][:3 if need_list else 2]); r=minimize(Lo,v,method='Nelder-Mead',options=dict(xatol=.01,fatol=3e-6,maxiter=130,initial_simplex=np.vstack([v]+[v+d*np.eye(len(v))[i] for i,d in enumerate((.6,-.4,.8)[:len(v)])]))); return r.x[0],np.exp(r.x[1]),np.exp(r.x[2]) if need_list else 0,r.fun
B_=[(0,0),(1,5),(6,20),(21,60),(61,9999)]
def compare(y,it,b,b0,f,lab0):
    r=b.run(f,0,1,True)[2]; r0=b0.run(*lab0[0],True)[2]; Y=r[1]==1; g=loss(r[0],Y)-loss(r0[0],Y); lo,hi=boot(g,r[2],b.D); n=np.array([i['n'] for i in it])[r[2]]
    print(f'{y}: {b.D} drafts, mixed {loss(r[0],Y).mean():.4f} | {lab0[1]} {loss(r0[0],Y).mean():.4f} | gap {g.mean():+.4f} [{lo:+.4f},{hi:+.4f}] | by drafts in hand:',*[f'{u}-{v if v<999 else ""}: {g[(n>=u)&(n<=v)].mean():+.4f} ({len(set(r[2][(n>=u)&(n<=v)]))})' for u,v in B_ if ((n>=u)&(n<=v)).any()]); return r
if mode=='dev':
    f,al,sl=int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); S={y:build(y) for y in range(2021,2025)}
    for y in S:
        a,s,k,_=fit3([S[q] for q in S if q!=y],f,al,sl); print(f'  fit without {y}: a {a:.2f} s {s:.3f} k {k:.1f}'); compare(y,S[y],bunch(S[y],al,sl,a,s,k),Bunch([(i['id'],i['T'],i['rk'],i['rk'],i['pick'],None) for i in S[y]]),f,((f,al,sl),'list alone'))
    a,s,k,l=fit3(list(S.values()),f,al,sl); print(f'FROZEN: a {a:.4f} s {s:.4f} k {k:.3f} ({l:.4f})')
if mode=='confirm':
    f,al,sl,a,s,k=int(sys.argv[2]),*map(float,sys.argv[3:8]); it=build(2025); r=compare(2025,it,bunch(it,al,sl,a,s,k),Bunch([(i['id'],i['T'],i['rk'],i['rk'],i['pick'],None) for i in it]),f,((f,al,sl),'list alone')); [print(f'  {b:.0%}  {w:.1%}  {p:.1%}  {h:.1%}') for b,w,p,h in calib(r[0],r[1]==1)]
    a2,s2,k2,l2=fit3([build(y) for y in range(2021,2026)],f,al,sl); print(f'all five: a {a2:.4f} s {s2:.4f} k {k2:.3f} ({l2:.4f})')
if mode=='y2026':
    # the ADP form alone, 20+ drafts in hand, fitted on 2021-2025, then 2026 once against the plain lookup of past drafts
    f=int(sys.argv[2]); a,s,_,_=fit3([build(y,False,20) for y in range(2022,2026)],f,0,1,False); print(f'fitted on 2022-2025 (2021 has too few): a {a:.4f} s {s:.4f}')
    for y in(2022,2023,2024,2025,2026):
        it=build(y,False,20); b=bunch(it,0,1,a,s,0,False); r=b.run(f,0,1,True)[2]; P,Y,Dn,C,M,R=r; Y=Y==1; e=np.zeros(len(P))
        for d in np.unique(Dn):
            i=it[d]; G=np.array([[q['pick'].get(k,999) for q in i['p']] for k in i['o']]); z=np.flatnonzero(Dn==d); rk=R[z].astype(int)-1; c=C[z]; t=c+M[z]
            S=lambda u:((G[rk]>u[:,None]).sum(1)+.5)/(G.shape[1]+1); e[z]=np.clip(S(t)/np.maximum(S(c),1e-9),.005,.995)
        g=loss(P,Y)-loss(e,Y); lo,hi=boot(g,Dn,b.D); mid=C>=6; print(f'{y}: {b.D} drafts | race {loss(P,Y).mean():.4f} | lookup {loss(e,Y).mean():.4f} | gap {g.mean():+.4f} [{lo:+.4f},{hi:+.4f}] | from pick 1 {g[C==0].mean():+.4f}, after 6+ picks {g[mid].mean():+.4f} | right side of 50% {((P>.5)==Y).mean():.1%} vs {((e>.5)==Y).mean():.1%}')
        if y==2026: [print(f'  {b_:.0%}  {w:.1%}  {p:.1%}  {h:.1%}') for b_,w,p,h in calib(P,Y)]
