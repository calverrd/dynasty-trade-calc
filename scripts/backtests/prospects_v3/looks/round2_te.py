"""TE round 2, after seeing round 1 (no procedure beat January's plan). Exploration on 2011-2023 only, each look printed. 2005-2010 stays sealed."""
import numpy as np, pm, engine as E
D=pm.load('TE'); A,_=pm.split(D); M=pm.MARKS['TE']; h=12; yr=A.yr.values; ih=M.index(h); i10=M.index(10); lg=lambda p: np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6))); sg=lambda z:1/(1+np.exp(-z)); ALL=np.ones(len(A),bool)
base={'draft slot':pm.held_out(A,pm.slot(M)),'current':pm.held_out(A,pm.current_te(M)),'January':pm.held_out(A,pm.january(['lp','ms'],M))}; Z=np.load('procs_TE.npz'); J=pm.grade(A,base['January'],M)
def show(n,P): g=pm.grade(A,P,M); a,b=pm.compare(g[h],J[h],yr),pm.compare(g['all'],J['all'],yr); print(f"  {n:46s} 12+ {g[h].mean():.4f} ({100*a[0]/J[h].mean():+5.1f}%, {a[3]}/13)  all {g['all'].mean():.4f} ({100*b[0]/J['all'].mean():+5.1f}%, {b[3]}/13)  AUC {pm.auc(A,P,M,h):.3f} {pm.auc(A,P,M,10):.3f}  order {pm.order(A,P[:,i10]):.3f}  top7/22/36 {pm.top(A,P[:,ih],7,h)}/{pm.top(A,P[:,ih],22,h)}/{pm.top(A,P[:,ih],36,h)}"); return g
for n,p in base.items(): show(n,p)
avg=lambda *k: np.minimum.accumulate(sg(np.mean([lg(x) for x in k],0)),1)
show('average: January + current',avg(base['January'],base['current'])); show('average: January + current + draft slot',avg(*base.values())); show('average: January + current + C',avg(base['January'],base['current'],Z['C']))
X=E.Data(A,['ms','heavy','ms_cap','wt','seasons','pts_adj','ryd_adj','ryd_car','rs_best','ys_best','prog','mates','log_hs','ss','ed3','age','breakout_age','no_forty'],M)
print('January inputs in the receiver form, by span and C'); 
for sp in (0,1,2,4):
    for c in (.5,1.,2.): show(f'log pick + yard share, span {sp}, C {c}',X.loco(ALL,['ms'],0,c,sp))
print('one input added to log pick + yard share (span 1, C 1)'); 
for c in ('heavy','seasons','ed3','age','pts_adj','ryd_adj','ryd_car','rs_best','breakout_age','prog','mates','log_hs','ss','no_forty'): show('+ '+c,X.loco(ALL,['ms',c],0,1.,1))
