"""J113, after the run, no rule on it (an early reader's point, Dec 31): the pairs in the right order among men of the SAME season. lab.py's count compares men across seasons too, and there the page's
order is pulled down: each season is scored by a table that left it out, so a season where many repeated gets the lower odds. Nothing is refitted another way. Usage: python same_season.py RAW PRICES.csv DP_DIR REPO"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, lab
D=lab.base()
def pairs(a,y,s):
    w=n=0
    for t in np.unique(s):
        i=s==t; h=a[i&(y==1)]; m=a[i&(y==0)]
        d=h[:,None]-m[None,:]; w+=(d>0).sum()+.5*(d==0).sum(); n+=d.size
    return 100*w/n, n
for i,S in ((1,range(2019,2025)),(2,range(2014,2025))):
    pl,src=lab.places(i); D["place"]=[min(pl.get((a,s),lab.NOT_ON),lab.NOT_ON) for a,s in zip(D.player_id,D.season)]
    a,b=lab.odds(D,S,{"page"}); G=D[D.season.isin(S)].copy(); G["a"],G["b"]=a[G.index],b[G.index]
    for p in ("RB","TE","WR"):
        q=G[G.pos==p]; y=q.y.values; s=q.season.values; A,n=pairs(q.a.values,y,s); B,_=pairs(q.b.values,y,s); print(i,p,len(q),'same season: %.1f -> %.1f (%+.1f), %d pairs'%(A,B,B-A,n),'| all: %.1f -> %.1f'%(100*lab.auc(q.a.values,y),100*lab.auc(q.b.values,y)))
