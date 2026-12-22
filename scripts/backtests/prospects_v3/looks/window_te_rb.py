"""Does training on 2005-2010 as well help on 2011-2023? Each class held out."""
import numpy as np, pm, engine as E, pandas as pd
z=lambda s: (s-s.mean())/s.std()
for pos,cols,f,c in (('TE',['recv','heavy'],2,.5),('RB',['rs','nf_d3','wyd_car'],2,1.)):
    D=pm.load(pos); D=D[(D.status=='finished')&(D.yr>=2005)].reset_index(drop=True); M=pm.MARKS[pos]; h=pm.HEAD[pos]; ih=M.index(h); yr=D.yr.values; new=yr>=2011
    if pos=='TE': D['recv']=pd.concat([z(D.ms),z(D.ryd_adj),z(D.rs_best)],axis=1).mean(axis=1)
    X=E.Data(D,cols,M); A=D[new].reset_index(drop=True); a=X.loco(np.ones(len(D),bool),cols,f,c,1)[new]; b=X.loco(new,cols,f,c,1)[new]; Ga,Gb=pm.grade(A,a,M),pm.grade(A,b,M)
    S={'2005 on':a,'2011 on':b}|{n:pm.held_out(A,g) for n,g in (('slot',pm.slot(M)),('current',pm.current_te(M) if pos=='TE' else pm.current_rb(M)),('January',pm.january(['lp','ms'] if pos=='TE' else ['lp','rs'],M)))}
    print(pos); 
    for n,p in S.items(): g=pm.grade(A,p,M); print(f"   {n:9s} {h}+ {g[h].mean():.4f} all {g['all'].mean():.4f} AUC {pm.auc(A,p,M,h):.3f} {pm.auc(A,p,M,10):.3f} order {pm.order(A,p[:,M.index(10)]):.3f}")
    for k in (h,'all'): d=pm.compare(Ga[k],Gb[k],A.yr.values); print(f"   2005 start minus 2011 start, {k}: {d[0]:+.4f} [{d[1]:+.4f},{d[2]:+.4f}] {d[3]}/{d[4]}")
    for n in ('slot','current','January'):
        G=pm.grade(A,S[n],M); q,r=pm.compare(Gb[h],G[h],A.yr.values),pm.compare(Gb['all'],G['all'],A.yr.values); print(f"   2011 start vs {n:8s} {h}+ {100*q[0]/G[h].mean():+5.1f}% [{q[1]:+.4f},{q[2]:+.4f}] {q[3]}/13   all {100*r[0]/G['all'].mean():+5.1f}% [{r[1]:+.4f},{r[2]:+.4f}] {r[3]}/13")
    # forward in time from 2015, from 2011 on
    fw=lambda cols_: None; P=np.full((len(D),len(M)),np.nan)
    for y in range(2015,2024): p,_=X.run((yr<y)&new,cols,f,c,1); P[yr==y]=p[yr==y]
    ok=yr>=2015; F=D[ok].reset_index(drop=True); g=pm.grade(F,P[ok],M); print(f"   forward 2015 on: new {g[h].mean():.4f} {g['all'].mean():.4f} | "+' | '.join(f"{n} {pm.grade(F,pm.held_out(A,q,2015)[A.yr.values>=2015],M)[h].mean():.4f} {pm.grade(F,pm.held_out(A,q,2015)[A.yr.values>=2015],M)['all'].mean():.4f}" for n,q in (('slot',pm.slot(M)),('current',pm.current_te(M) if pos=='TE' else pm.current_rb(M)),('January',pm.january(['lp','ms'] if pos=='TE' else ['lp','rs'],M)))))
