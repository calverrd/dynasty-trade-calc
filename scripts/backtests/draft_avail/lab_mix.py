"""Test 1b of PLAN.md: shape M (usually sharp, now and then way off) against L. usage: lab_mix.py dev | confirm <aL> <sL> <a> <s> <e> <k> | early"""
import sys, common as K; from common import *
K.MS=np.array([1,2,3,6,10,15,22],np.int32); mode=sys.argv[1]; rng=np.random.default_rng(SEED); DR=drafts(); L,_=lists(); FITN=260   # drafts a class in the fits, for time; every score uses up to CAP
def items(y,when=None,n=CAP):
    it=[]; ds=[d for d in DR if d['season']==y]; ds=[ds[i] for i in np.random.default_rng([SEED,y]).permutation(len(ds))]
    for d in ds:
        o=listfor(L,y,d['sf'],when or d['st'],14 if when is None else 21)
        if o: it.append((d['id'],d['T'],np.arange(1,len(o)+1),np.arange(1,len(o)+1),[d['pick'].get(k,0) for k in o],None))
        if len(it)>=n: break
    return it
def run(b,p,full=False):
    f,a,s,*q=p
    if q: LIB.mix(ctypes.c_double(q[0]),ctypes.c_double(q[1]))
    return b.run(f,a,s,full)
def fitm(bs,f):
    def Lo(v):
        a,s=np.exp(v[0])-.5,np.exp(v[1]); q=(1/(1+np.exp(-v[2])),1+np.exp(v[3])) if f==3 else ()
        if a<-.4 or a>30 or not .01<s<3 or (q and (q[1]>60)): return 9
        return np.mean([(lambda l,c:l.sum()/c.sum())(*run(b,(f,a,s,*q))) for b in bs])
    v=np.array([1.2,np.log(.14)]+([np.log(.12/.88),np.log(4)] if f==3 else [])); st=[.7,-.4,.8,.7][:len(v)]
    r=minimize(Lo,v,method='Nelder-Mead',options=dict(xatol=.01,fatol=4e-6,maxiter=170,initial_simplex=np.vstack([v]+[v+np.eye(len(v))[i]*st[i] for i in range(len(v))]))); v=r.x
    return (f,np.exp(v[0])-.5,np.exp(v[1]),*((1/(1+np.exp(-v[2])),1+np.exp(v[3])) if f==3 else ())),r.fun
def top(sets,ps):
    """first three places from pick 1: said and happened, classes alike"""
    cs,ms=K.CS,K.MS; K.CS=np.array([0],np.int32); K.MS=np.array([1,2,3,5,8,12],np.int32); out=[]
    for it,p in zip(sets,ps): P,Y,Dn,C,M,R=run(Bunch(it),p,True)[2]; out.append([[(P[(M==m)&(R==k)].mean(),Y[(M==m)&(R==k)].mean()) for m in K.MS] for k in(1,2,3)])
    K.CS,K.MS=cs,ms; z=np.mean(out,0); return z,np.abs(z[...,0]-z[...,1]).mean()
show=lambda z:[f'place {k+1}: '+' | '.join(f'{m}: {100*a:.0f}/{100*b:.0f}' for m,(a,b) in zip((1,2,3,5,8,12),z[k])) for k in range(3)]
fm=lambda p:'LM'[p[0]-2]+f' a {p[1]:.4f} s {p[2]:.4f}'+(f' e {p[3]:.4f} k {p[4]:.3f}' if len(p)>3 else '')
if mode in('dev','confirm'):
    ys=(2021,2022,2023,2024) if mode=='dev' else (2025,); I={y:items(y) for y in((2021,2022,2023,2024) if mode=='dev' else (2025,))}; B={y:Bunch(i) for y,i in I.items()}; F={y:Bunch(items(y,n=FITN)) for y in I} if mode=='dev' else {}
    PL_,PM=[],[]
    for y in ys:
        if mode=='dev': pl,pm=fitm([F[q] for q in ys if q!=y],2)[0],fitm([F[q] for q in ys if q!=y],3)[0]
        else: v=list(map(float,sys.argv[2:8])); pl,pm=(2,*v[:2]),(3,*v[2:])
        PL_.append(pl); PM.append(pm); a=run(B[y],pl,True)[2]; b=run(B[y],pm,True)[2]; Y=a[1]==1; g=loss(b[0],Y)-loss(a[0],Y); lo,hi=boot(g,a[2],B[y].D)
        print(f'{y}: L {loss(a[0],Y).mean():.4f} ({fm(pl)}) | M {loss(b[0],Y).mean():.4f} ({fm(pm)}) | gap {g.mean():+.5f} [{lo:+.5f},{hi:+.5f}]',flush=True)
    for n,ps in(('L',PL_),('M',PM)): z,e=top([I[y] for y in ys],ps); print(n,f'first three places from pick 1, mean gap {100*e:.1f} points; after m picks, said/happened'); [print('   ',x) for x in show(z)]
    c=[run(B[y],p,True)[2] for y,p in zip(ys,PM)]; print('calibration of M (bin, share, said, happened):'); [print(f'  {b:.0%}  {w:.1%}  {p:.1%}  {h:.1%}') for b,w,p,h in calib(np.concatenate([x[0] for x in c]),np.concatenate([x[1] for x in c]))]
    if mode=='dev': print('FROZEN for 2025:',fm(fitm(list(F.values()),2)[0]),'|',fm(fitm(list(F.values()),3)[0]))
if mode=='final': print('all five classes, M:',*fitm([Bunch(items(y,n=FITN)) for y in range(2021,2026)],3))
if mode=='early':
    for md in('02-20','03-15','04-15'):
        bs=[(y,items(y,day(f'{y}-{md}'),FITN)) for y in range(2021,2026)]; bs=[(y,i) for y,i in bs if i]; p,l=fitm([Bunch(i) for _,i in bs],3); z,e=top([i for _,i in bs],[p]*len(bs)); print(md,[y for y,_ in bs],fm(p),f'log loss {l:.4f}; first three places, mean gap {100*e:.1f}',flush=True); [print('   ',x) for x in show(z)]
