"""TE round 4: the seal is open and the round 3 form failed it at 12+. All 19 finished classes (2005-2023, 275 TEs) are now used, each held out in turn. Exploration; January is the only clean test left."""
import numpy as np, pm, engine as E, sys, itertools
D=pm.load('TE'); D=D[(D.status=='finished')&(D.yr>=2005)].reset_index(drop=True); D['ms_w']=np.log(D.ms.clip(lower=0)+.05); D['ys_w']=np.log(D.ys_best+.05); M=pm.MARKS['TE']; h=12; ih,i10=M.index(h),M.index(10); yr=D.yr.values; new=(yr>=2011); ALL=np.ones(len(D),bool); u=np.unique(yr)
lg=lambda p: np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6))); sg=lambda z:1/(1+np.exp(-z))
B={'draft slot':pm.held_out(D,pm.slot(M)),'current':pm.held_out(D,pm.current_te(M)),'January':pm.held_out(D,pm.january(['lp','ms'],M))}; GS=pm.grade(D,B['draft slot'],M)
NAMES=['ms','ms_w','ys_best','ys_w','heavy','wt','ryd_adj','ryd_car','pts_adj','rs_best','seasons','ed3','age','breakout_age','ss','no_forty','mates','log_hs','prog']; X=E.Data(D,NAMES,M)
def show(n,P):
    g=pm.grade(D,P,M); a,b=pm.compare(g[h],GS[h],yr),pm.compare(g['all'],GS['all'],yr); s=lambda k,w: 100*(g[k][w].mean()/GS[k][w].mean()-1)
    print(f"  {n:36s} 12+ {g[h].mean():.4f} ({s(h,ALL):+5.1f}% vs slot, {a[3]:2d}/19; 05-10 {s(h,~new):+5.1f}, 11-23 {s(h,new):+5.1f})  all {g['all'].mean():.4f} ({s('all',ALL):+5.1f}%, {b[3]:2d}/19; {s('all',~new):+5.1f}, {s('all',new):+5.1f})  AUC {pm.auc(D,P,M,h):.3f} {pm.auc(D,P,M,10):.3f}  order {pm.order(D,P[:,i10]):.3f}",flush=True); return g
if __name__=='__main__':
    print(len(D),'TEs,',int((D.best>=12-1e-9).sum()),'at 12+,',int((D.best>=10-1e-9).sum()),'at 10+')
    for n,p in B.items(): show(n,p)
    avg=lambda *k: np.minimum.accumulate(sg(np.mean([lg(x) for x in k],0)),1); show('average of the three',avg(*B.values())); show('average January + current',avg(B['January'],B['current'])); show('average slot + January',avg(B['draft slot'],B['January']))
    for f in (0,2): show(f'draft only, form {f}',X.loco(ALL,[],f,1.,1))
    print(' one input, log pick, C 1, span 1'); 
    for c in NAMES: show('+ '+c,X.loco(ALL,[c],0,1.,1))
    print(' two'); 
    for c in (['ms','heavy'],['ms','wt'],['ms_w','heavy'],['ys_best','heavy'],['ys_w','heavy'],['ryd_adj','heavy'],['ryd_car','heavy'],['rs_best','heavy'],['ys_best','ed3'],['ys_best','seasons']): show('+ '+' + '.join(c),X.loco(ALL,c,0,1.,1))
