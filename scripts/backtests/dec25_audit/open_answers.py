"""Review of staging/jan-preview. Classes 2011-2023 only. The branch's own grade.py pieces, with the draft-day odds and the recency switched on one at a time."""
import sys, os, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/tmp/sj/scripts/backtests/rookies_v2'); sys.argv=sys.argv[:1]
import numpy as np, pandas as pd, forms as F, grade as G
from career import states
LB=G.LB; fr=LB.frame
def odds_on(k):
    def g(pos):
        D,d=fr(pos)
        if pos=='QB' and k=='live': D['X']=[x[:2] for x in D.X]
        return D,d
    LB.frame=g
KS=G.KS
for pos in ('QB','TE'):
    R,W=G.load(pos); R,W=R[R.yr<=2023].reset_index(drop=True),W[W.yr<=2023]; S=F.SPEC[pos]; h=S['head']; j=S['rungs'].index(h); yr=R.yr.values; y=(R.hit.values>=h-1e-9).astype(int); done=(R.y1.values>=h-1e-9) if S['kind']=='one' else np.zeros(len(R),bool); X={}
    for o in (['live','cmp'] if pos=='QB' else ['live']):
        odds_on(o); prior=G.draft_day(pos,R); R['prior']=[prior[c][i] for i,c in enumerate(yr)]
        for lam in (0,.15):
            s={**S,'lam':lam}; A=states(R,W,s,KS); E=A[F.FINAL]; X[o,lam]={k:F.held(A[k],F.paths(s,('main',)),prior)['main'] for k in KS}
            if lam==0: X[o,'R']=F.pooled(A,s,'hit',prior); gp={k:(A[k].gP>=2).values for k in KS}
    L=lambda P:F.ll(y,P[:,j]); m=gp[F.FINAL]&~np.isnan(X['live','R'][F.FINAL][:,j])
    def show(a,b,nm):
        out=[]
        for t,q in (('all',m),('open',m&~done)):
            d=(L(X[a][F.FINAL])-L(X[b][F.FINAL]))[q]; lo,hi=F.boot(d,yr[q]); c=pd.Series(d).groupby(yr[q]).sum(); out.append(f'{t} n={q.sum()} {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] {int((c<0).sum())}/{len(c)} flips {F.flips(c.values):.2f} no3 {np.sort(d)[3:].mean():+.4f}')
        i=[];d=[]
        for k in KS[:-1]:
            w=gp[k]&~np.isnan(X['live','R'][k][:,j]); i.append(np.where(w)[0]); d.append((L(X[a][k])-L(X[b][k]))[w])
        z=pd.Series(np.concatenate(d)).groupby(np.concatenate(i)).mean(); lo,hi=F.boot(z.values,yr[z.index]); out.append(f'Games 4-15 {z.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]')
        rp=(F.rps(R.hit.values,X[a][F.FINAL],S['rungs'])-F.rps(R.hit.values,X[b][F.FINAL],S['rungs']))[m&~done].mean(); out.append(f'open, all marks (ladder) {rp:+.4f}'); print(f'  {nm}: '+' | '.join(out),flush=True)
    print(f'\n{pos} {h}+: '+'; '.join(f"{k} all {L(v[F.FINAL])[m].mean():.4f} open {L(v[F.FINAL])[m&~done].mean():.4f}" for k,v in X.items()))
    r=('live','R'); show(('live',0),r,'today (no recency) minus R'); show(('live',.15),r,'recency alone minus R'); show(('live',.15),('live',0),'recency alone minus no recency')
    if pos=='QB': show(('cmp',0),r,'completion odds alone minus R on live odds'); show(('cmp',.15),r,'both minus R on live odds'); show(('cmp',.15),('cmp','R'),"both minus R on completion odds (scorecard's)"); show(('cmp',.15),('live',.15),'completion on top of recency'); show(('cmp','R'),r,'R itself: completion odds minus live odds')
