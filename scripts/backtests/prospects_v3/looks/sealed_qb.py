import warnings; warnings.filterwarnings('ignore'); import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    src=open('round3_qb.py').read().split("if __name__=='__main__':\n    for c in")[0]; exec(src)
F=load(); F=F[(F.status=='finished')&(F.yr>=2005)].reset_index(drop=True); F[['cmp_adj','cmp_car','cmp_best']]=[feats(a,y) for a,y in zip(F.aid,F.yr)]; T=(F.yr>=2011).values; O=F[~T].reset_index(drop=True); A2=F[T].reset_index(drop=True); X=E.Data(F,['rush_share','cmp_adj'],M)
P_={'new':X.run(T,['rush_share','cmp_adj'],0,.5,1)[0][~T],'draft slot':pm.slot(M)(A2,O),'current':current(A2,O)}; G={n:pm.grade(O,p,M) for n,p in P_.items()}
print('QB 2005-2010:',len(O),'drafted;',{k:int((O.best>=k-1e-9).sum()) for k in (12,14,16,20)},'; inputs known',O[['rush_share','cmp_adj']].notna().mean().round(2).to_dict())
for n,p in P_.items(): print(f"  {n:11s} all {G[n]['all'].mean():.4f}  16+ {G[n][16].mean():.4f}  14+ {G[n][14].mean():.4f}  12+ {G[n][12].mean():.4f}  AUC 16+ {pm.auc(O,p,M,16):.3f} 12+ {pm.auc(O,p,M,12):.3f}  said 16+ {100*p[:,M.index(16)].mean():.0f}% did {100*(O.best>=16-1e-9).mean():.0f}%")
for n in ('draft slot','current'):
    for k in ('all',16): d=pm.compare(G['new'][k],G[n][k],O.yr.values); print(f"     new vs {n:10s} {k}: {100*d[0]/G[n][k].mean():+5.1f}% [{d[1]:+.4f},{d[2]:+.4f}] {d[3]}/{d[4]}")
O['new']=100*P_['new'][:,M.index(16)]; O['cur']=100*P_['current'][:,M.index(16)]; print(O.sort_values('best',ascending=False)[['name','yr','pick','best','rush_share','cmp_adj','new','cur']].head(12).round(2).to_string(index=False))
