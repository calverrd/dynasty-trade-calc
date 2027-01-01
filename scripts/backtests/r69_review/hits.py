"""R69 review (Dec 26 2026): what play-by-play's qb_hit holds by season, and how steady each form of it is. Inputs only: no D/ST points are read; 2026 stops at Week 15.
usage: RAW_DIR=... python3 hits.py  (RAW_DIR/pbp/pbp_<season>.csv.gz, as kdst_v2/fetch.py saves them)"""
import numpy as np, pandas as pd, glob, os
D=os.environ['RAW_DIR']+'/pbp/'; ys=sorted(int(f[-11:-7]) for f in glob.glob(D+'pbp_*.csv.gz')); print('seasons on disk',ys[0],ys[-1],len(ys))
U=['season','week','season_type','game_id','posteam','defteam','play_type','qb_dropback','sack','qb_hit','two_point_attempt','qb_scramble']
T={"OAK":"LV","SD":"LAC","STL":"LA","JAC":"JAX","WSH":"WAS"}
out=[];rows=[]
for y in ys:
    p=pd.read_csv(f'{D}pbp_{y}.csv.gz',usecols=lambda c:c in U,low_memory=False); p=p[(p.season_type=='REG')&p.posteam.notna()&p.defteam.notna()]; p=p[~((p.season==2026)&(p.week>15))]
    o=lambda c:(p[c]==1); s=p.play_type.isin(['pass','run'])&~o('two_point_attempt'); st=p.play_type.isin(['punt','kickoff','field_goal','extra_point']); n=p.groupby(['week','posteam']).ngroups
    h=o('qb_hit'); sk=o('sack'); rows.append(dict(y=y,tg=n,hits=(h&s).sum()/n,sacks=(sk&s).sum()/n,share_sacks_flagged=(h&sk&s).sum()/max((sk&s).sum(),1),nonsack=(h&~sk&s).sum()/n,brief_guard=int((h&~st).sum()-(h&s).sum()),noplay=int((h&p.play_type.eq('no_play')).sum()),twopt=int((h&~st&o('two_point_attempt')).sum()),qbhit_missing=round(p.qb_hit.isna().mean(),3)))
    for c in('posteam','defteam'): p[c]=p[c].map(lambda t:T.get(t,t))
    g=pd.DataFrame(dict(season=y,week=p.week,tm=p.posteam,opp=p.defteam,hit=(h&s)*1.,sk=(sk&s)*1.,db=(o('qb_dropback')&s)*1.)).groupby(['season','week','tm','opp']).sum().reset_index(); out.append(g)
R=pd.DataFrame(rows).round(3); pd.set_option('display.width',200); print(R.to_string(index=False))
g=pd.concat(out).sort_values(['season','week','tm']).reset_index(drop=True); 
def split(d,num,den=None):
    a=[]
    for odd in(0,1):
        q=d[d.week%2==odd].groupby(['season','tm'])[[num]+([den] if den else [])].sum(); n=d[d.week%2==odd].groupby(['season','tm']).size(); a.append(q[num]/(q[den] if den else n))
    z=pd.concat(a,axis=1).dropna(); z=z-z.groupby('season').transform('mean'); return z.iloc[:,0].corr(z.iloc[:,1]),len(z)
g['ns']=g.hit-g.sk
print('offense, odd weeks against even weeks, within season (inputs only)')
for nm,m in (('2006-2017',g.season.between(2006,2017)),('2018-2025',g.season.between(2018,2025))):
    d=g[m]; print(' ',nm,' | '.join(f"{k} {split(d,*v)[0]:+.3f}" for k,v in {'hits a game':('hit',),'hits a dropback':('hit','db'),'non-sack hits a game':('ns',),'non-sack a dropback':('ns','db'),'sacks a game':('sk',),'sacks a dropback':('sk','db'),'dropbacks':('db',)}.items()),'team-seasons',split(d,'hit')[1])
    s=d.groupby(['season','tm'])[['hit','ns','sk','db']].mean(); s=s-s.groupby('season').transform('mean'); print('   season averages, correlation of hits with sacks %.2f, non-sack hits %.2f, dropbacks %.2f'%tuple(s.corr().loc['hit',['sk','ns','db']]))
d=g.copy(); y=d.groupby(['season','tm']).hit.mean().unstack(0); y=y-y.mean(); print('year to year, hits a game:',' '.join(f"{a}-{a+1} {y[a].corr(y[a+1]):+.2f}" for a in range(2006,2025)))
from math import sqrt,erfc
print('chance the best of 77 clears |t| 3.5 by luck: %.1f%%; of 167: %.1f%%'%tuple(100*(1-(1-erfc(3.5/sqrt(2)))**k) for k in(77,167)))
for n,l in((384,'2026 Weeks 3-15'),(480,'2026 Weeks 3-18 (480 at most)'),(960,'2026 and 2027, Weeks 3-18 (960 at most)')): print(l,'expected t at the full 2018-2025 size %.1f, at the 2002-2017 size %.1f'%(3.5*sqrt(n/3739),3.5*(.22/.45)*sqrt(n/3739)))
