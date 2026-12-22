"""Grade procedures A-D against the comparison models: python3 evalp.py RB|TE"""
import sys, numpy as np, pandas as pd, pm
pos=sys.argv[1]; D=pm.load(pos); A,O=pm.split(D); M=pm.MARKS[pos]; h=pm.HEAD[pos]; Z=np.load(f'procs_{pos}.npz'); yr=A.yr.values
F={'draft slot':pm.slot(M),'current':pm.current_rb(M) if pos=='RB' else pm.current_te(M),'January plan':pm.january(['lp','rs'] if pos=='RB' else ['lp','ms'],M)}
P={n:pm.held_out(A,f) for n,f in F.items()}|{k:Z[k] for k in 'ABCD'}; G={n:pm.grade(A,p,M) for n,p in P.items()}; J=G['January plan']; i10,ih=M.index(10),M.index(h); tops=(8,22,62) if pos=='RB' else (7,22,36)
print(f'{pos}: {len(A)} drafted 2011-2023, {int((A.best>=h-1e-9).sum())} at {h}+; every class held out'); NAME={'A':'A transfer','B':'B stepwise','C':'C average','D':'D everything, shrunk'}
for n,p in P.items():
    g=G[n]; s=.5*(g[h].mean()/J[h].mean()+g['all'].mean()/J['all'].mean()); print(f"  {NAME.get(n,n):22s} {h}+ {g[h].mean():.4f}  all {g['all'].mean():.4f}  score {s:.3f}  AUC {h}+ {pm.auc(A,p,M,h):.3f} 10+ {pm.auc(A,p,M,10):.3f}  order {pm.order(A,p[:,i10]):.3f}  top {'/'.join(map(str,tops))}: {'/'.join(str(pm.top(A,p[:,ih],t,h)) for t in tops)}")
for k in 'ABCD':
    for n in F:
        a,b=pm.compare(G[k][h],G[n][h],yr),pm.compare(G[k]['all'],G[n]['all'],yr); print(f"    {NAME[k]:22s} vs {n:12s} {h}+ {100*a[0]/G[n][h].mean():+5.1f}% [{a[1]:+.4f},{a[2]:+.4f}] {a[3]}/{a[4]}   all {100*b[0]/G[n]['all'].mean():+5.1f}% [{b[1]:+.4f},{b[2]:+.4f}] {b[3]}/{b[4]}")
