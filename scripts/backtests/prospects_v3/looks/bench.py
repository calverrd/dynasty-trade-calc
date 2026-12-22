import pm, numpy as np
for pos in ('RB','TE'):
    D=pm.load(pos); A,O=pm.split(D); M=pm.MARKS[pos]; h=pm.HEAD[pos]; cur=pm.current_rb(M) if pos=='RB' else pm.current_te(M); jan=pm.january(['lp','rs'] if pos=='RB' else ['lp','ms'],M)
    F={'draft slot (log pick)':pm.slot(M),'draft mix (rank + sqrt pick)':pm.model([],M),'draft mix, log pick, form v3':pm.model([],M,form='lp'),'current':cur,'January plan':jan}
    print(f'\n== {pos}: {len(A)} drafted 2011-2023, hits at {h}+ {int((A.best>=h-1e-9).sum())}; 2005-2010 {len(O)}, hits {int((O.best>=h-1e-9).sum())}')
    for n,f in F.items():
        p=pm.held_out(A,f); q=f(A,O); g,k=pm.grade(A,p,M),pm.grade(O,q,M); w=pm.held_out(A,f,2015); ok=~np.isnan(w[:,0]); aa=A[ok].reset_index(drop=True); gw=pm.grade(aa,w[ok],M)
        print(f"  {n:30s} {h}+ loss {g[h].mean():.4f}  all {g['all'].mean():.4f}  AUC {h}+ {pm.auc(A,p,M,h):.3f}  10+ {pm.auc(A,p,M,10):.3f}  order {pm.order(A,p[:,M.index(10)]):.3f} | forward {gw[h].mean():.4f} {gw['all'].mean():.4f} | 2005-10 {k[h].mean():.4f} {k['all'].mean():.4f} AUC {pm.auc(O,q,M,h):.3f} | top 8/22/62: {pm.top(A,p[:,M.index(h)],8,h)}/{pm.top(A,p[:,M.index(h)],22,h)}/{pm.top(A,p[:,M.index(h)],62,h)}")
