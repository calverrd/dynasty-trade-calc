"""Tests 1, 2 and 4 of PLAN.md. usage: lab_list.py dev | confirm | early | when"""
import sys; from common import *
rng=np.random.default_rng(SEED); mode=sys.argv[1]; F={0:'G',1:'N',2:'L'}
DR=drafts(); L,miss=lists()
def bunch(y,when=None):
    it=[]; ds=[d for d in DR if d['season']==y]; ds=[ds[i] for i in rng.permutation(len(ds))]
    for d in ds:
        o=listfor(L,y,d['sf'],when or d['st'],14 if when is None else 21)
        if not o: continue
        it.append((d['id'],d['T'],np.arange(1,len(o)+1),np.arange(1,len(o)+1),[d['pick'].get(k,0) for k in o],None))
        if len(it)>=CAP: break
    return Bunch(it) if it else None
def B0(b,q=None):
    """Ghost picks: the m best left by list place are gone. q = (odds for 'gone', odds for 'stays')."""
    _,_,(P,Y,Dn,C,M,R)=b.run(1,.5,.4,True)
    # place among those left at c
    g=np.zeros(len(Y),bool); key=(Dn.astype(np.int64)<<12)|(C.astype(np.int64)<<6)|M; o=np.lexsort((R,key)); k=key[o]; st=np.r_[0,np.flatnonzero(np.diff(k))+1]; pos=np.arange(len(k))-np.repeat(st,np.diff(np.r_[st,len(k)])); g[o]=pos<M[o]
    return g,(Y[g].mean(),Y[~g].mean())
def B1fit(bs):
    from scipy.special import ndtr
    rows=[b.run(1,.5,.4,True)[2] for b in bs]
    def pr(r,sd): t0=r[3]+.5; t1=r[3]+r[4]+.5; return np.clip(ndtr((r[5]-t1)/sd)/np.maximum(ndtr((r[5]-t0)/sd),1e-9),.005,.995)
    best=min((np.mean([loss(pr(r,sd),r[1]==1).mean() for r in rows]),sd) for sd in np.arange(2,16,.5)); return best[1],pr
if mode=='when':
    print('Test 4. Real rookie drafts finished by noon CT on the Sunday after the NFL draft, and by the days after (drafts in this sample; superflex in brackets)')
    for y in range(2021,2027):
        a=[d for d in DR if d['season']==y]; s=day(END[y])+dt.timedelta(days=1,hours=12)
        n=lambda h:(sum(d['en']<=s+dt.timedelta(hours=h) for d in a),sum(d['en']<=s+dt.timedelta(hours=h) and d['sf'] for d in a))
        print(y,'all',len(a),*(f'{k}: {n(h)[0]} ({n(h)[1]})' for k,h in(('Sun noon',0),('Sun midnight',12),('Tue',48),('Fri',120),('+2 weeks',336))),'| started by Sunday midnight',sum(d['st']<=s+dt.timedelta(hours=12) for d in a))
    sys.exit()
print('names in the top 40 not matched:',dict(miss.most_common(8)))
BU={y:bunch(y) for y in range(2021,2026)}; print({y:(b.D if b else 0) for y,b in BU.items()},'drafts used')
def report(b,p,name,q0,sd1,pr):
    _,_,(P,Y,Dn,C,M,R)=b.run(*p,True); y=Y==1; g,_=B0(b); r=(P,Y,Dn,C,M,R); l=loss(P,y); l0=loss(np.where(g,q0[0],q0[1]),y); l1=loss(pr(r,sd1),y)
    lo,hi=boot(l-l0,Dn,b.D); lo1,hi1=boot(l-l1,Dn,b.D)
    print(f'{name}: rows {len(y)}, log loss race {l.mean():.4f} | ghosts {l0.mean():.4f} (gap {l.mean()-l0.mean():+.4f} [{lo:+.4f},{hi:+.4f}]) | plain spread {l1.mean():.4f} (gap {l.mean()-l1.mean():+.4f} [{lo1:+.4f},{hi1:+.4f}]) | Brier {((P-y)**2).mean():.4f} vs {((np.where(g,q0[0],q0[1])-y)**2).mean():.4f} | right side of 50%: {((P>.5)==y).mean():.1%} vs {(~g==y).mean():.1%}')
    return P,y
dev=[2021,2022,2023,2024]
if mode=='dev':
    tot={}
    for f in F:
        out=[]
        for y in dev:
            a,s,_=fit([BU[k] for k in dev if k!=y],f); l,c=BU[y].run(f,a,s); out.append((l.sum()/c.sum(),a,s))
        tot[f]=np.mean([o[0] for o in out]); print(F[f],f'{tot[f]:.5f}',[f'{y}: {o[0]:.4f} (a {o[1]:.2f} s {o[2]:.3f})' for y,o in zip(dev,out)])
    f=min(tot,key=tot.get); print('shape:',F[f]); PP=[];YY=[]
    for y in dev:
        tr=[BU[k] for k in dev if k!=y]; a,s,_=fit(tr,f); q0=np.mean([B0(b)[1] for b in tr],0); sd,pr=B1fit(tr); P,Y=report(BU[y],(f,a,s),str(y),q0,sd,pr); PP.append(P);YY.append(Y)
    print('calibration, the four held-out classes together (bin, share of rows, said, happened):'); [print(f'  {b:.0%}  {w:.1%}  {p:.1%}  {h:.1%}') for b,w,p,h in calib(np.concatenate(PP),np.concatenate(YY))]
    a,s,_=fit([BU[k] for k in dev],f); print(f'FROZEN for 2025: shape {F[f]} a {a:.4f} s {s:.4f}')
if mode=='confirm':
    f,a,s=int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); tr=[BU[k] for k in dev]; q0=np.mean([B0(b)[1] for b in tr],0); sd,pr=B1fit(tr)
    P,Y=report(BU[2025],(f,a,s),'2025',q0,sd,pr); [print(f'  {b:.0%}  {w:.1%}  {p:.1%}  {h:.1%}') for b,w,p,h in calib(P,Y)]
    a2,s2,l2=fit([BU[k] for k in range(2021,2026)],f); print(f'all five classes: a {a2:.4f} s {s2:.4f} (log loss {l2:.4f})')
if mode=='early':
    f=int(sys.argv[2])
    for md in('02-20','03-15','04-15'):
        bs=[]
        for y in range(2021,2026):
            b=bunch(y,day(f'{y}-{md}')); 
            if b: bs.append((y,b))
        a,s,l=fit([b for _,b in bs],f); al,sl,_=fit([BU[y] for y,_ in bs],f); own=[b.run(f,a,s) for _,b in bs]; asis=[b.run(f,al,sl) for _,b in bs]
        print(md,'classes',[y for y,_ in bs],f'a {a:.3f} s {s:.3f} log loss {l:.4f}; with the draft-day spread {np.mean([x.sum()/c.sum() for x,c in asis]):.4f}; by class',[f'{x.sum()/c.sum():.3f}' for x,c in own])
