import numpy as np, pm, engine as E, pandas as pd
FORM={'RB':(['rs','nf_d3','wyd_car'],2),'TE':(['ms','heavy'],0)}
for pos in ('RB','TE'):
    D=pm.load(pos); D=D[(D.status=='finished')&(D.yr>=2005)].reset_index(drop=True); M=pm.MARKS[pos]; h=pm.HEAD[pos]; ih=M.index(h); T=(D.yr>=2011).values; O=D[~T].reset_index(drop=True); A=D[T].reset_index(drop=True); cols,f=FORM[pos]; X=E.Data(D,cols,M); P,W=X.run(T,cols,f,1.,1); new=P[~T]
    print(f"{pos}: 2005-2010, {len(O)} drafted, {int((O.best>=h-1e-9).sum())} at {h}+; inputs known:",O[cols].notna().mean().round(2).to_dict()); F={'new':new,'draft slot':pm.slot(M)(A,O),'current':(pm.current_rb(M) if pos=='RB' else pm.current_te(M))(A,O),'January plan':pm.january(['lp','rs'] if pos=='RB' else ['lp','ms'],M)(A,O)}; G={n:pm.grade(O,p,M) for n,p in F.items()}
    for n,p in F.items(): print(f"   {n:13s} {h}+ {G[n][h].mean():.4f}  all {G[n]['all'].mean():.4f}  AUC {h}+ {pm.auc(O,p,M,h):.3f}  10+ {pm.auc(O,p,M,10):.3f}  order {pm.order(O,p[:,M.index(10)]):.3f}  said {100*p[:,ih].mean():.1f}% did {100*(O.best>=h-1e-9).mean():.1f}%")
    for n in list(F)[1:]:
        a,b=pm.compare(G['new'][h],G[n][h],O.yr.values),pm.compare(G['new']['all'],G[n]['all'],O.yr.values); print(f"      new vs {n:12s} {h}+ {100*a[0]/G[n][h].mean():+5.1f}% [{a[1]:+.4f},{a[2]:+.4f}] {a[3]}/{a[4]}   all {100*b[0]/G[n]['all'].mean():+5.1f}% [{b[1]:+.4f},{b[2]:+.4f}] {b[3]}/{b[4]}")
