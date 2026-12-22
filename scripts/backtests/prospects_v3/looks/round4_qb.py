"""QB round 4, seal open: all 19 finished classes, each held out. Does rushing share or completion rate help in the older classes at all, once the model can learn from them?"""
import warnings; warnings.filterwarnings('ignore'); import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('sealed_qb.py').read().split("P_={'new'")[0])
yr=F.yr.values; new=yr>=2011; ALL=np.ones(len(F),bool); X=E.Data(F,['rush_share','cmp_adj','cmp_car','log_starts','age','aya_best','seasons'] if 'log_starts' in F else ['rush_share','cmp_adj'],M); B_={'draft slot':pm.held_out(F,pm.slot(M)),'current':pm.held_out(F,current)}; GS=pm.grade(F,B_['draft slot'],M)
def sh(n,P):
    g=pm.grade(F,P,M); s=lambda k,w:100*(g[k][w].mean()/GS[k][w].mean()-1); a,b=pm.compare(g[20],GS[20],yr),pm.compare(g['all'],GS['all'],yr)
    print(f"  {n:34s} 20+ {g[20].mean():.4f} ({s(20,ALL):+5.1f}% {a[3]:2d}/19; 05-10 {s(20,~new):+6.1f}, 11-23 {s(20,new):+5.1f})  all {g['all'].mean():.4f} ({s('all',ALL):+5.1f}% {b[3]:2d}/19; {s('all',~new):+5.1f}, {s('all',new):+5.1f})  AUC old 16+ {pm.auc(F[~new],P[~new],M,16):.3f} 12+ {pm.auc(F[~new],P[~new],M,12):.3f} | new 20+ {pm.auc(F[new],P[new],M,20):.3f}")
for n,p in B_.items(): sh(n,p)
for c in ([],['rush_share'],['cmp_adj'],['rush_share','cmp_adj'],['rush_share','cmp_adj','log_starts'],['cmp_adj','log_starts'],['log_starts'],['rush_share','log_starts']): sh('log pick '+' '.join('+ '+k for k in c),X.loco(ALL,c,0,.5,1))
lg=lambda p: np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6))); av=np.minimum.accumulate(1/(1+np.exp(-(lg(B_['draft slot'])+lg(B_['current'])+lg(X.loco(ALL,['rush_share','cmp_adj'],0,.5,1)))/3)),1); sh('average of slot, current, new',av)
# level-free: each player's place inside his class
from scipy.stats import spearmanr
for n,p in (('draft slot',B_['draft slot']),('current',B_['current']),('new',X.loco(ALL,['rush_share','cmp_adj'],0,.5,1))): o=lambda w: np.nanmean([spearmanr(p[yr==y][:,M.index(16)],F.best[yr==y])[0] for y in np.unique(yr[w])]); print(f"  order inside a class, {n}: 2005-2010 {o(~new):.3f}, 2011-2023 {o(new):.3f}")
