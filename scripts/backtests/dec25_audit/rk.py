"""Audit: Rookies 2.0 recency form. yr <= 2023 only. Draft-day odds refit without the held-out class (nested), as the repo's own held() does."""
import sys, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/tmp/fa/m/scripts/backtests/rookies_v2'); sys.path.insert(0,'/tmp/fa/w')
import numpy as np, pandas as pd, forms as F
from pro import fit, num, D, ci
sys.path.insert(0,'/tmp/fa/reviews/fable-dec25-findings/rookies_lab'); import importlib.util
sp=importlib.util.spec_from_file_location('RL','/tmp/fa/reviews/fable-dec25-findings/rookies_lab/rookies_lab.py'); RL=importlib.util.module_from_spec(sp); sp.loader.exec_module(RL)
V='/tmp/fa/m/scripts/backtests/rookies_v2/'
def setup(pos):
    R=pd.read_csv(V+f'{pos.lower()}_rookies.csv'); W=pd.read_csv(V+f'{pos.lower()}_weeks.csv'); R=R[R.yr.between(2011,2023)].sort_values(['yr','pick']).reset_index(drop=True); W=W[W.yr.between(2011,2023)]; S=F.SPEC[pos]; A=RL.enrich_rookie_features(F.after(R,W,F.FINAL,S),W,S)
    d=pd.read_csv(D+f'{pos.lower()}_inputs.csv'); d=d[d.yr.between(2005,2023)].copy(); d['lp_']=-np.log(d.pick)
    if pos=='QB':
        d['rsh']=num(d.rush_share); d['lst']=num(d.log_starts); c=num(d.cmp_final); z=pd.Series(np.nan,index=d.index)
        for y in d.yr.unique(): h=c[(d.yr>=y-3)&(d.yr<y)].dropna(); z[d.yr==y]=(c[d.yr==y]-h.mean())/h.std() if len(h)>=15 else np.nan
        d['z3']=z; cols={'live':['lp_','rsh'],'cmp':['lp_','rsh','z3','lst']}
    else: d['hv']=(num(d.wt)-258).clip(lower=0); cols={'live':['lp_','hv']}
    A=A.merge(d[['yr','pick','best_two']+sorted({x for v in cols.values() for x in v})],on=['yr','pick'],how='left',suffixes=('','_d')); return A,S,cols
def expw(lam,A,W=None): return None
def prior(A,cols,S,pool):   # odds for every row, each class fit without itself, only from the classes in pool
    y=(A.best_two.fillna(0).values>=S['head']-1e-9).astype(int); X=A[cols].values.astype(float); o=np.zeros(len(A)); yr=A.yr.values
    for c in np.unique(yr): t=np.isin(yr,[k for k in pool if k!=c]); o[yr==c]=F.lgt(fit(X[t],y[t],X[yr==c],.3))
    return o
def shr(col):   # the recency average, pulled toward the odds exactly as shown() pulls the plain one
    def g(T,Q,S):
        ga=lambda A:(A.gP if S['how']=='played' else A.gP+A.gS+A.gB).values.astype(float)
        T2,Q2=T.copy(),Q.copy()
        for Z in (T2,Q2): Z['pts']=Z[col].values*ga(Z)
        return F.shown(T2,Q2,S)
    return g
def form(S,kind,lamcol=None):
    def f(T,Q):
        T,Q=T.copy(),Q.copy()
        if kind=='live': return RL.paths_flex(S)(T,Q)
        if kind=='raw': return RL.paths_flex(S,shrunk_override=lamcol)(T,Q)
        a,b=shr(lamcol)(T,Q,S); T['zz'],Q['zz']=a,b; return RL.paths_flex(S,shrunk_override='zz')(T,Q)
    return f
def ev(A,S,cols,f,mode):
    j=S['rungs'].index(S['head']); yr=A.yr.values; p=np.full(len(A),np.nan); P=np.full((len(A),len(S['rungs'])),np.nan); allc=np.unique(yr); leak=prior(A,cols,S,allc)
    for c in allc:
        if mode in('wf','wfleak') and c<2016: continue
        tr=yr!=c if mode in('loco','leak') else yr<c; B=A.copy(); B['prior']=leak if mode in('leak','wfleak') else prior(A,cols,S,[k for k in allc if (k!=c if mode=='loco' else k<c)])
        P[yr==c]=f(B[tr],B[yr==c])['main']
    return P
if __name__=='__main__':
    for pos in ('QB','TE'):
        A,S,cols=setup(pos); j=S['rungs'].index(S['head']); m=(A.gP>=2).values; y=(A.hit.values>=S['head']-1e-9).astype(int); yr=A.yr.values; W=pd.read_csv(V+f'{pos.lower()}_weeks.csv'); W=W[W.yr.between(2011,2023)].copy()
        w=W[(W.box=='P') if S['how']=='played' else W.box.isin(list('PSB'))].copy(); w['pts']=num(w.pts).fillna(0); w['lag']=w.groupby(['yr','pick']).k.transform('max')-w.k; key=pd.MultiIndex.from_frame(A[['yr','pick']])
        for lam in (0,.1,.15,.2,.3,.4,.6,1.0): e=np.exp(-lam*w.lag); v=((w.pts*e).groupby([w.yr,w.pick]).sum()/e.groupby([w.yr,w.pick]).sum()).reindex(key).values; A[f'e{lam}']=np.where(np.isnan(v),A.ppg,v)
        done=(A.y1.values>=S['head']-1e-9) if S['kind']=='one' else np.zeros(len(A),bool); print(f"\n{pos} n={m.sum()} hits {y[m].sum()}"+(f"; first year already a hit: {(m&done).sum()}" if S['kind']=='one' else ''))
        base={k:ev(A,S,cols['live'],form(S,'live'),k) for k in('leak','loco','wf','wfleak')}; L=lambda P,jj=j,yy=y:F.ll(yy,P[:,jj])
        print('  base',{k:round(float(np.nanmean(L(v)[m&~np.isnan(v[:,j])])),4) for k,v in base.items()})
        T=[('raw e0 (plain average, no pull)','live','raw','e0'),('raw e0.1','live','raw','e0.1'),('raw e0.2','live','raw','e0.2'),('pulled e0.1','live','sh','e0.1'),('pulled e0.15','live','sh','e0.15'),('pulled e0.2','live','sh','e0.2'),('pulled e0.4','live','sh','e0.4'),('pulled e1.0','live','sh','e1.0')]
        if pos=='QB': T+=[('cmp odds only','cmp','live',None),('cmp odds + raw e0.2','cmp','raw','e0.2'),('cmp odds + pulled e0.2','cmp','sh','e0.2')]
        for nm,c,k,col in T:
            o=[]
            for mode in('leak','loco','wfleak','wf'):
                P=ev(A,S,cols[c],form(S,k,col),mode); q=m&~np.isnan(P[:,j]); d=(L(P)-L(base[mode]))
                if mode=='loco': r,_=ci(d[q],yr[q]); s=np.sort(d[q]); extra=f"90% {r} open {d[q&~done].mean():+.4f} without its best 3 {s[3:].mean():+.4f} other marks "+' '.join(f"{g}:{(F.ll((A.hit.values>=g-1e-9).astype(int),P[:,i])-F.ll((A.hit.values>=g-1e-9).astype(int),base[mode][:,i]))[q].mean():+.4f}" for i,g in enumerate(S['rungs']))
                o.append(f'{mode} {d[q].mean():+.4f}')
            print(f'  {nm:32s}',' | '.join(o),'|',extra,flush=True)
        if pos=='QB':   # the live page's model, converted: draft-day odds, points a game, availability; C .03. It is what the tab shows when the answer is open
            for c in('live','cmp'):
                P=np.zeros((len(A),len(S['rungs'])))
                for k in np.unique(yr):
                    B=A.assign(prior=prior(A,cols[c],S,[z for z in np.unique(yr) if z!=k])); a=yr!=k
                    for i,g in enumerate(S['rungs']): yy=(B.hit.values>=g-1e-9).astype(int); P[yr==k,i]=fit(B[['prior','ppg','A']].values[a].astype(float),yy[a],B[['prior','ppg','A']].values[yr==k].astype(float),.03)
                q=m&~done; print(f"  live page's model at season end ({c} odds), answer open, n={q.sum()} hits {y[q].sum()}: {L(P)[q].mean():.4f}; the lab's base there {L(base['loco'])[q].mean():.4f}; its best stack {L(ev(A,S,cols['cmp'],form(S,'raw','e0.2'),'loco'))[q].mean():.4f}; recency alone {L(ev(A,S,cols['live'],form(S,'raw','e0.2'),'loco'))[q].mean():.4f}")
