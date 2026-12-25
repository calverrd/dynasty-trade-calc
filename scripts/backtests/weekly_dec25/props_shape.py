"""Is the Normal yards line in props_implied.py too low? Each back's or receiver's own games: a line at his 35th, 50th and 65th percentile, turned back into a mean both ways. Shape of the numbers only, no projection scored.
usage: python3 props_shape.py REPO STATS_DIR (nflverse weekly stats as stats_<year>.csv)"""
import pandas as pd, numpy as np, sys, math
sys.path.insert(0,sys.argv[1] + '/scripts/proj'); import props_implied as PI
from scipy.stats import norm
D=pd.concat([pd.read_csv(f'{sys.argv[2]}/stats_{y}.csv',low_memory=False).assign(season=y) for y in range(2013,2026)]); D=D[D.season_type=='REG']; print(len(D), 'player-games')
PRB={'rush_yds':('rushing_yards',{'RB'}),'rec_yds':('receiving_yards',{'WR','TE','RB'}),'pass_yds':('passing_yards',{'QB'})}
OPP={'rush_yds':'carries','rec_yds':'targets','pass_yds':'attempts'}
def sq(L,p,s): m=math.sqrt(max(L,0))+norm.ppf(p)*s; u=m/s; return (m*m+s*s)*norm.cdf(u)+m*s*norm.pdf(u)
def ps(stat,pos,years):
    c,_=PRB[stat]; d=D[(D.position==pos)&D.season.isin(years)&(D[OPP[stat]]>0)]
    for (y,p),g in d.groupby(['season','player_id']):
        x=g[c].values.astype(float)
        if len(x)>=8 and x.mean()>=(10 if stat!='pass_yds' else 100): yield y,x
# scale fit on seasons before the test one
out=[]
for stat,poss in (('rush_yds',['RB']),('rec_yds',['WR','TE','RB'])):
    fit=[np.std(np.sqrt(np.maximum(x,0)),ddof=1) for q in poss for _,x in ps(stat,q,range(2021,2025))]; s=float(np.median(fit)); print(stat,'scale 2021-24',round(s,3),'n',len(fit),'| 2013-20',round(float(np.median([np.std(np.sqrt(np.maximum(x,0)),ddof=1) for q in poss for _,x in ps(stat,q,range(2013,2021))])),3))
    for q in poss:
        for lab,yrs in (('2025',[2025]),('2013-20',range(2013,2021))):
            A=[]
            for y,x in ps(stat,q,yrs):
                n=[];r=[]
                for z in (.35,.5,.65):
                    L=float(np.quantile(x,z)); L=math.floor(L)+.5; po=float((x>L).mean()); po=min(max(po,.05),.95); n.append(PI.normal_mean(L,po,stat)); r.append(sq(L,po,s))
                A.append((x.mean(),np.mean(n),np.mean(r),np.median(x)))
            A=np.array(A); e=A[:,1:3]-A[:,:1]; print(f"  {q} {stat} {lab} n {len(A)}  Normal bias {e[:,0].mean():+.2f} rmse {np.sqrt((e[:,0]**2).mean()):.2f} | sqrt bias {e[:,1].mean():+.2f} rmse {np.sqrt((e[:,1]**2).mean()):.2f} | mean-median {np.mean(A[:,0]-A[:,3]):+.2f}")
