"""RB round 2: the inputs of the current model and January's plan in the receiver form, and one input at a time on top. 2011-2023 only; every look printed; 2005-2010 stays sealed."""
import numpy as np, pm, engine as E, sys
D=pm.load('RB'); A,_=pm.split(D); M=pm.MARKS['RB']; h=14; yr=A.yr.values; ih=M.index(h); i10=M.index(10); ALL=np.ones(len(A),bool)
F={'slot':pm.slot(M),'current':pm.current_rb(M),'January':pm.january(['lp','rs'],M)}; base={n:pm.held_out(A,f) for n,f in F.items()}; G={n:pm.grade(A,p,M) for n,p in base.items()}; J,CU=G['January'],G['current']
fw={n:pm.held_out(A,f,2015) for n,f in F.items()}; ok=~np.isnan(fw['slot'][:,0]); AF=A[ok].reset_index(drop=True); GF={n:pm.grade(AF,p[ok],M) for n,p in fw.items()}
NAMES=['rs','nf_d3','rec_adj','pts_adj','yds_adj','wyd_adj','wyd_car','tds_best','td_pg','seasons','age','ed3','wt','ss','no_forty','mates','log_hs','prog','rs_best']; X=E.Data(A,NAMES,M)
def forward(cols,f,c,sp):
    P=np.full((len(A),len(M)),np.nan)
    for y in range(2015,2024): p,_=X.run(yr<y,cols,f,c,sp); P[yr==y]=p[yr==y]
    return pm.grade(AF,P[ok],M)
def show(cols,f,c,sp,fwd=True):
    P=X.loco(ALL,cols,f,c,sp); g=pm.grade(A,P,M); a,b=pm.compare(g[h],J[h],yr),pm.compare(g['all'],CU['all'],yr); q=forward(cols,f,c,sp) if fwd else None; _,Wt=X.run(ALL,cols,f,c,sp)
    print(f"  {'+'.join(cols):28s} form {f} C {c} span {sp}: 14+ {g[h].mean():.4f} (vs Jan {100*a[0]/J[h].mean():+5.1f}% [{a[1]:+.4f},{a[2]:+.4f}] {a[3]}/13)  all {g['all'].mean():.4f} (vs current {100*b[0]/CU['all'].mean():+5.1f}% {b[3]}/13)  AUC {pm.auc(A,P,M,h):.3f} {pm.auc(A,P,M,10):.3f} order {pm.order(A,P[:,i10]):.3f} top8/22/62 {pm.top(A,P[:,ih],8,h)}/{pm.top(A,P[:,ih],22,h)}/{pm.top(A,P[:,ih],62,h)}"+(f" | fwd {q[h].mean():.4f} {q['all'].mean():.4f}" if fwd else '')+f" | w {np.round(Wt[ih],2)}",flush=True)
if __name__=='__main__':
    for n,p in base.items(): g=G[n]; print(f"  {n:9s} 14+ {g[h].mean():.4f} all {g['all'].mean():.4f} AUC {pm.auc(A,p,M,h):.3f} {pm.auc(A,p,M,10):.3f} order {pm.order(A,p[:,i10]):.3f} | fwd {GF[n][h].mean():.4f} {GF[n]['all'].mean():.4f}")
    print('January and current inputs in the receiver form')
    for cols in (['rs'],['rs','nf_d3']):
        for f in (0,1,2):
            for c in (.5,1.,2.):
                for sp in (1,2): show(cols,f,c,sp)
    print('one input added to log pick + reception share + no forty on Day 3 (span 1, C 1)')
    for c in NAMES[2:]: show(['rs','nf_d3',c],0,1.,1)
