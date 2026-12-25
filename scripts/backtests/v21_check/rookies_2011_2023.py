import sys; BASE = sys.argv[1]      # a folder with the copies README.md describes
import pandas as pd, numpy as np, sys
S={'WR':14,'RB':14,'TE':12,'QB':20}; ll=lambda y,p:-(y*np.log(np.clip(p,1e-3,1-1e-3))+(1-y)*np.log(1-np.clip(p,1e-3,1-1e-3)))
def boot(d,yr): c=np.unique(yr); s=np.array([[d[yr==k].sum(),(yr==k).sum()] for k in c]); i=np.random.default_rng(11).integers(0,len(c),(20000,len(c))); z=s[i,0].sum(1)/s[i,1].sum(1); return np.quantile(z,.05),np.quantile(z,.95)
for pos,h in S.items():
    D={v:pd.read_csv(BASE + f'/{v}/scripts/backtests/rookies_v2/{pos.lower()}_odds.csv') for v in ('r1a','r1c','r1b')}; a=D['r1a']; assert a.yr.max()<=2023; m=(a.games>=2)&a[f'live{h}'].notna(); y=(a.hit>=h-1e-9)*1.; u=m&(a.y1<20) if pos=='QB' else m
    for lab,mm in ((pos,m),)+(((pos+' answer still open',u),) if pos=='QB' else ()):
        yr=a.yr[mm].values; e={k:ll(y,d[f'new{h}']/100)[mm].values for k,d in D.items()}; L=ll(y,a[f'live{h}']/100)[mm].values; k=int(y[mm].sum()); t=lambda p:int(y[mm].values[np.argsort(-p[mm].values,kind='stable')[:k]].sum())
        print(f"{lab}: n {mm.sum()} hits {k} | live {L.mean():.4f}  shipped 2.0 {e['r1a'].mean():.4f}  availability {e['r1c'].mean():.4f}  patch {e['r1b'].mean():.4f} | right among top {k}: live {t(a[f'live{h}'])} shipped {t(D['r1a'][f'new{h}'])} avail {t(D['r1c'][f'new{h}'])} patch {t(D['r1b'][f'new{h}'])}")
        for n,x,z in (('availability - shipped',e['r1c'],e['r1a']),('patch - shipped',e['r1b'],e['r1a']),('patch - availability',e['r1b'],e['r1c']),('availability - live',e['r1c'],L)):
            d=x-z; lo,hi=boot(d,yr); c=pd.Series(d).groupby(yr).sum(); print(f"     {n}: {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] {int((c<0).sum())}/{len(c)}; without its best class ({c.idxmin()}) {d[yr!=c.idxmin()].mean():+.4f}")
