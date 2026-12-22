#!/usr/bin/env python3
"""Role Forecast v3 confirmation (role_v3/PLAN.md). Frozen forms; 2020-2025 walk-forward, or 2026 with --veto."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from role_dev1 import *
from scipy.stats import spearmanr
VETO='--veto' in sys.argv; SEAS=[2026] if VETO else list(range(2020,2026)); NB=3000; rng=np.random.default_rng(33); K=2; al=.10/K
PRI=['py0','py_t','nopy','nopy_t','young','young_t','lp_y','lp_yt','lp_n','lp_nt']; TH=['thin']+[c+'_t' for c in RAW]; TR=['snpp_d','tsh_d','rsh_d']; L1=['snpp_1d','tsh_1d','rsh_1d']
RF3=RAW+TH+PRI+TR+L1; US3=RAW+TH+TR+L1
def full(A):
    A=feats(A,4.)
    for c in ('snpp','tsh','rsh'): A[c+'_1d']=A[c]-A[c+'_s']
    return A
if __name__=='__main__':
    A2=full(A); out=[]
    for S in SEAS:
        for p in ('RB','WR','TE'):
            tr,te=A2[(A2.season<S)&(A2.position==p)],A2[(A2.season==S)&(A2.position==p)].copy()
            te['RF3']=rfit(tr,te,RF3); te['US3']=rfit(tr,te,US3); te['refit']=rfit(tr,te,['v4','vs']); out.append(te)
    R=pd.concat(out); R.to_pickle((LAB+'/role_confirm%s.pkl')%('_2026' if VETO else ''))
    print(f"# Role Forecast v3, {'2026 veto (Weeks 1-15)' if VETO else 'confirmation 2020-2025, walk-forward'}: {len(R)} forecasts, every one the page would show; {R.player_id.nunique()} players"); score(R,['live','refit','US3','RF3'])
    def ci(d,g,w):
        s=pd.DataFrame({'g':g.values,'n':(d*w).values,'w':w.values}).groupby('g')[['n','w']].sum().values; ix=rng.integers(0,len(s),(NB,len(s))); b=s[ix,0].sum(1)/s[ix,1].sum(1); return np.percentile(b,[100*al/2,100*(1-al/2)])
    def line(c,g,lab):
        w=g.nf; a=np.abs(g[c]-g.nxt)-np.abs(g.live-g.nxt); q=(g[c]-g.nxt)**2-(g.live-g.nxt)**2; la=ci(a,g.player_id,w); lq=ci(q,g.player_id,w); se=[np.average(q[g.season==s],weights=w[g.season==s])<0 for s in SEAS]; am=[np.average(a[g.season==s],weights=w[g.season==s])<0 for s in SEAS]
        r=spearmanr(g[c],g.nxt)[0]-spearmanr(g.live,g.nxt)[0]; b1,b0=np.average(g[c]-g.nxt,weights=w),np.average(g.live-g.nxt,weights=w)
        ok=[la[1]<0,lq[1]<0 and sum(se)>=(5 if len(SEAS)==6 else 1),r>=0,abs(b1)<=abs(b0)+1e-9]
        print(f"{c} {lab:4s} n {len(g):6d} miss {np.average(np.abs(g.live-g.nxt),weights=w):.3f} -> {np.average(np.abs(g[c]-g.nxt),weights=w):.3f} ({np.average(a,weights=w):+.3f} [{la[0]:+.3f}, {la[1]:+.3f}], {sum(am)}/{len(SEAS)}) | squared {np.average(q,weights=w):+.3f} [{lq[0]:+.3f}, {lq[1]:+.3f}] {sum(se)}/{len(SEAS)} | rank {r:+.4f} | bias {b0:+.2f} -> {b1:+.2f} | {'pass' if all(ok) else 'NO '+str([i+1 for i,o in enumerate(ok) if not o])}")
        return all(ok)
    print(); [line('RF3',R[R.position==p],p) for p in ('RB','WR','TE')]; print(); [line('US3',R[R.position==p],p) for p in ('RB','WR','TE')]; line('US3',R,'all')
    o=R[R.old_pop]; print('\non the windows earlier labs graded (condition 5)'); [line('RF3',o[o.position==p],p) for p in ('RB','WR','TE')]
    print('\nby how far into his season (RF3)'); 
    for lab,m in (('1-3 games',R.n<=3),('4-8 games',R.n.between(4,8)),('9+ games',R.n>=9),('rookies',R.yr==1),('Years 2-3',R.yr.between(2,3)),('Years 4+',R.yr>=4)): print(' ',lab,' '.join(f"{p} {np.average(np.abs(g.live-g.nxt),weights=g.nf):.3f}->{np.average(np.abs(g.RF3-g.nxt),weights=g.nf):.3f}" for p,g in R[m].groupby('position')))
    q=R.assign(b=pd.cut(R.RF3,[-1,2,4,6,8,10,12,15,40])); print('\nsaid vs did, RF3'); print(q.groupby(['position','b']).apply(lambda g:pd.Series({'n':len(g),'said':round(np.average(g.RF3,weights=g.nf),2),'did':round(np.average(g.nxt,weights=g.nf),2)})).unstack(0).to_string())
