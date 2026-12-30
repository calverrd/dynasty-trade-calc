"""Procedures A-D of PLAN_RBTE.md, each scored as a whole with every class held out (every choice inside is remade without that class). python3 procs.py RB|TE  -> procs_<pos>.npz and a printed table"""
import sys, itertools, numpy as np, pandas as pd, pm, engine as E
from multiprocessing import Pool
SIGN={'RB':dict(rs=1,rec_adj=1,pts_adj=1,yds_adj=1,wyd_adj=1,wyd_car=1,tds_best=1,td_pg=1,seasons=-1,age=-1,ed3=1,wt=1,ss=1,no_forty=-1,nf_d3=-1,mates=1,log_hs=1,prog=1),
      'TE':dict(ms=1,ryd_adj=1,ryd_car=1,pts_adj=1,rs_best=1,seasons=-1,age=-1,ed3=1,wt=-1,ss=1,no_forty=-1,mates=1,log_hs=1,breakout_age=-1,prog=1)}
CS=(.1,.2,.5,1.); FORMS=(0,1,2); MAXN=3
lg=lambda p: np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6))); sg=lambda z: 1/(1+np.exp(-z))
def score(X,use,P,h): l=X.loss(P[use]) if False else -(X.Y[use]*np.log(np.clip(P[use],1e-4,1-1e-4))+(1-X.Y[use])*np.log(1-np.clip(P[use],1e-4,1-1e-4))); return l[:,h].mean(),l.mean(),l
def relevel(X,tr,Z):
    """odds from averaged log-odds, level reset on the training rows, never rising with the mark"""
    P=np.empty_like(Z)
    for j in range(Z.shape[1]):
        a=0.; t=max(X.Y[tr,j].sum(),.5)
        for _ in range(60): q=sg(a+Z[tr,j]); s=(q.sum()-t)/((q*(1-q)).sum()+1e-12); s=np.clip(s,-2,2); a-=s; 
        P[:,j]=sg(a+Z[:,j])
    return np.minimum.accumulate(P,1)
def stepwise(X,tr,h,sign,log=None):
    best=None
    for f in FORMS:
        for c in CS:
            a,b,l=score(X,tr,X.loco(tr,[],f,c),h)
            if best is None or (a+b)<best[0]: best=(a+b,a,b,l,f,c,[])
    while len(best[6])<4:
        cand=None; _,a0,b0,l0,f,c,cols=best
        for n in X.names:
            if n in cols: continue
            P,W=X.run(tr,cols+[n],f,c)
            if any(np.sign(W[h,1+i])!=sign[k] for i,k in enumerate(cols+[n])): continue
            a,b,l=score(X,tr,X.loco(tr,cols+[n],f,c),h); d=(l.mean(1)-l0.mean(1)); y=X.yr[tr]; w=np.mean([d[y==u].sum()<0 for u in np.unique(y)])
            if a<a0 and b<b0 and w>.5 and (cand is None or a+b<cand[0]): cand=(a+b,a,b,l,f,c,cols+[n])
        if cand is None: break
        best=cand
        for f in FORMS:                                                       # the draft form and C again with the new input in
            for c in CS:
                P,W=X.run(tr,best[6],f,c)
                if any(np.sign(W[h,1+i])!=sign[k] for i,k in enumerate(best[6])): continue
                a,b,l=score(X,tr,X.loco(tr,best[6],f,c),h)
                if a+b<best[0]: best=(a+b,a,b,l,f,c,best[6])
    P,_=X.run(tr,best[6],best[4],best[5]); return P,best[4:]
def average(X,tr,h,sign):
    S=[list(s) for k in range(MAXN+1) for s in itertools.combinations(X.names,k)]; n=tr.sum(); Z=[]; Ls=[]; keep=[]
    for s in S:
        for f in FORMS:
            for c in CS:
                P,W=X.run(tr,s,f,c)
                if any(np.sign(W[h,1+i])!=sign[k] for i,k in enumerate(s)): continue
                a,b,_=score(X,tr,X.loco(tr,s,f,c),h); keep.append((s,f,c)); Ls.append(b); Z.append(lg(P).astype(np.float32))
    Ls=np.array(Ls); w=np.exp(-n*(Ls-Ls.min())); w/=w.sum(); M=np.tensordot(w,np.stack(Z),1).astype(float); inc={k:float(sum(w[i] for i,(s,_,_) in enumerate(keep) if k in s)) for k in X.names}
    return relevel(X,tr,M),(inc,len(keep),float(1/(w**2).sum()),[ (keep[i],round(float(w[i]),3)) for i in np.argsort(-w)[:4]])
def everything(X,tr,h):
    best=min(((sum(score(X,tr,X.loco(tr,X.names,f,c,pen=[.5]*len(X.names)),h)[:2]),f,c) for f in FORMS for c in CS)); return X.run(tr,X.names,best[1],best[2],pen=[.5]*len(X.names))[0],best[1:]
def one(a):
    pos,cls=a; D=pm.load(pos); A,_=pm.split(D); X=E.Data(A,list(SIGN[pos]),pm.MARKS[pos]); h=pm.MARKS[pos].index(pm.HEAD[pos]); tr=np.ones(len(A),bool) if cls is None else A.yr.values!=cls; out={}
    out['A']=X.run(tr,['pts_adj','seasons'],1,.2)[0],None; out['B']=stepwise(X,tr,h,SIGN[pos]); out['D']=everything(X,tr,h); out['C']=average(X,tr,h,SIGN[pos]); return cls,out
if __name__=='__main__':
    pos=sys.argv[1]; D=pm.load(pos); A,_=pm.split(D); u=sorted(A.yr.unique()); M=pm.MARKS[pos]; P={k:np.full((len(A),len(M)),np.nan) for k in 'ABCD'}; info={}
    with Pool(int(sys.argv[2]) if len(sys.argv)>2 else 2) as p:
        for cls,o in p.imap_unordered(one,[(pos,c) for c in u]):
            for k in 'ABCD': P[k][A.yr.values==cls]=o[k][0][A.yr.values==cls]
            info[int(cls)]={k:o[k][1] for k in 'BCD'}; print(cls,'B',o['B'][1],'| D',o['D'][1],'| C top',o['C'][1][3][:2],'eff',round(o['C'][1][2],1),flush=True)
    np.savez(f'procs_{pos}.npz',**P); import json; json.dump({str(k):str(v) for k,v in info.items()},open(f'procs_{pos}.json','w'))
