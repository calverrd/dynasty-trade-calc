import numpy as np, pm, engine as E
exec(open('round2_te.py').read().split("base={'draft slot'")[0].split('"""',2)[2])
base={'draft slot':pm.held_out(A,pm.slot(M)),'current':pm.held_out(A,pm.current_te(M)),'January':pm.held_out(A,pm.january(['lp','ms'],M))}; J=pm.grade(A,base['January'],M); CU=pm.grade(A,base['current'],M)
X=E.Data(A,['ms','heavy','ms_cap','seasons','ed3','age','breakout_age','mates','prog'],M)
fw={n:pm.held_out(A,f,2015) for n,f in (('slot',pm.slot(M)),('current',pm.current_te(M)),('January',pm.january(['lp','ms'],M)))}; ok=~np.isnan(fw['slot'][:,0]); AF=A[ok].reset_index(drop=True); GF={n:pm.grade(AF,p[ok],M) for n,p in fw.items()}
print('forward 2015+: '+' | '.join(f"{n} 12+ {g[h].mean():.4f} all {g['all'].mean():.4f}" for n,g in GF.items()))
def forward(cols,f,c,sp):
    P=np.full((len(A),len(M)),np.nan)
    for y in range(2015,2024): p,_=X.run(yr<y,cols,f,c,sp); P[yr==y]=p[yr==y]
    return pm.grade(AF,P[ok],M)
def show(cols,f,c,sp):
    P=X.loco(ALL,cols,f,c,sp); g=pm.grade(A,P,M); a,b=pm.compare(g[h],J[h],yr),pm.compare(g['all'],CU['all'],yr); q=forward(cols,f,c,sp); _,Wt=X.run(ALL,cols,f,c,sp)
    print(f"  {'+'.join(cols):26s} form {f} C {c} span {sp}: 12+ {g[h].mean():.4f} (vs Jan {100*a[0]/J[h].mean():+5.1f}% [{a[1]:+.4f},{a[2]:+.4f}] {a[3]}/13)  all {g['all'].mean():.4f} (vs current {100*b[0]/CU['all'].mean():+5.1f}% {b[3]}/13)  AUC {pm.auc(A,P,M,h):.3f} {pm.auc(A,P,M,10):.3f} order {pm.order(A,P[:,i10]):.3f} | forward 12+ {q[h].mean():.4f} all {q['all'].mean():.4f} | weights at 12+ {np.round(Wt[ih],2)}")
for cols in (['ms','heavy'],['ms_cap','heavy'],['ms','heavy','ed3'],['ms','heavy','age'],['ms','heavy','seasons'],['ms','heavy','breakout_age'],['ms','heavy','mates'],['ms','heavy','prog']): show(cols,0,1.,1)
print('settings for log pick + yard share + pounds over 258'); 
for f in (0,1,2):
    for c in (.5,1.,2.):
        for sp in (1,2): show(['ms','heavy'],f,c,sp)
