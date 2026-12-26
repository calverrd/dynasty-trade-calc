from pro import *
q=pd.read_csv(D+'qb_inputs.csv'); q=q[q.yr.between(2005,2023)&q.best_two.notna()].sort_values(['yr','pick']).reset_index(drop=True)
print('columns',[c for c in q.columns]); q['lp']=-np.log(q.pick); q['rsh']=num(q.rush_share); q['lst']=num(q.log_starts); q['cmp']=num(q.cmp_final)
def z3(s,yr,bug=False,k=3):
    o=pd.Series(np.nan,index=s.index)
    for c in np.unique(yr):
        h=s[(yr>=c-k)&(yr<c)].dropna(); m=yr==c
        if len(h)>=15: o[m]=(s[m]-h.mean())/h.std()
        elif bug: o[m]=s[m]
    return o
q['z3']=z3(q.cmp,q.yr); q['z3bug']=z3(q.cmp,q.yr,True); print('classes where the 3-year z falls back to the raw percentage:',sorted(q.yr[q.z3bug.notna()&q.z3.isna()].unique()))
A=q[q.yr>=2011].reset_index(drop=True); O=q[q.yr<2011]; yr=A.yr.values; X=lambda d,c:d[c].values.astype(float)
b=['lp','rsh']; full=b+['z3','lst']
print('\nQB 2011-2023, n=%d; class held out; full-sample point differences vs pick + rush share'%len(A))
for t in (14,16,17,18,19,20,21,22,24):
    y=(A.best_two.values>=t-1e-9).astype(int); p0,p1=loco(X(A,b),y,yr,.3),loco(X(A,full),y,yr,.3); d=ll(y,p1)-ll(y,p0); c,_=ci(d,yr); w=yr>=2016; dw=(ll(y,wf(X(A,full),y,yr,.3))-ll(y,wf(X(A,b),y,yr,.3)))[w]
    r=A.rd.values<=3 if 'rd' in A else A.pick.values<=105; print(f'  {t}+ hits {y.sum():2d} base {ll(y,p0).mean():.4f} change {d.mean():+.4f} 90% {c} | walk-forward {dw.mean():+.4f} | AUC {auc(y,p0):.3f}->{auc(y,p1):.3f} | Rounds 1-3 (n={r.sum()}) {d[r].mean():+.4f}')
for t in (16,20):
    y=(A.best_two.values>=t-1e-9).astype(int); yo=(O.best_two.values>=t-1e-9).astype(int); f=lambda c,m=None: ll(yo,fit(X(A,c),y,X(O,c),.3))-ll(yo,fit(X(A,b),y,X(O,b),.3))
    print(f'2005-2010 {t}+ (hits {yo.sum()}): as they ran it {f(b+["z3bug","lst"]).mean():+.4f}; classes with a real 3-year z only {f(full)[O.z3.notna().values|O.cmp.isna().values].mean():+.4f}; missing set to the median {f(full).mean():+.4f}')
