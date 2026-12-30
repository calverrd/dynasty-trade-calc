"""What was tried on 2002-2017 before the two forms were frozen (PLAN.md, "What was looked at before this was written"): inputs one at a time, sets of them, ridge against trees, the page's own
building blocks. Development only: no season from 2018 on is scored here. Needs base.py and ratings.py's files. usage: RAW_DIR=... LAB_DIR=... python3 explore.py > out/explore_2002_2017.txt"""
import os
import numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
RAW=os.environ['RAW_DIR']; L=os.environ['LAB_DIR']+'/kd'
def pairs(d,p,y,grp=('season','week')):
    """per-week (concordant, comparable) counts"""
    out={}
    for k,g in d.groupby(list(grp)):
        a,b=g[p].values,g[y].values; i,j=np.triu_indices(len(a),1); da,db=a[i]-a[j],b[i]-b[j]; m=(db!=0)&(da!=0); out[k]=((da[m]*db[m]>0).sum(),m.sum())
    return pd.DataFrame(out,index=['c','n']).T
def cmp(d,a,b,y,k=1,seed=1,nb=3000):
    """a minus b: pairs right (points), squared error, abs error; week clusters"""
    rng=np.random.default_rng(seed); A,B=pairs(d,a,y),pairs(d,b,y); g=d.groupby(['season','week']); se=pd.DataFrame({'q':(d[a]-d[y])**2-(d[b]-d[y])**2,'n':1.0}).groupby([d.season,d.week]).sum()
    ix=rng.integers(0,len(A),(nb,len(A))); pa=A.c.values[ix].sum(1)/A.n.values[ix].sum(1); pb=B.c.values[ix].sum(1)/B.n.values[ix].sum(1); q=(5/k,100-5/k)
    dp=100*(pa-pb); ds=se.q.values[ix].sum(1)/se.n.values[ix].sum(1)
    s=lambda D:D.groupby(level=0).sum(); sa,sb=s(A),s(B); by=100*(sa.c/sa.n-sb.c/sb.n); sq=se.groupby(level=0).sum(); bq=sq.q/sq.n
    ma=lambda c:np.abs(d[c]-d[y]).mean(); mm=lambda c:np.abs(d[c]-(d[c]-d[y]).mean()-d[y]).mean()
    return dict(n=len(d),pa=100*A.c.sum()/A.n.sum(),pb=100*B.c.sum()/B.n.sum(),dp=100*(A.c.sum()/A.n.sum()-B.c.sum()/B.n.sum()),lo=np.percentile(dp,q[0]),hi=np.percentile(dp,q[1]),yrs=f"{(by>0).sum()}/{len(by)}",dq=se.q.sum()/se.n.sum(),qlo=np.percentile(ds,q[0]),qhi=np.percentile(ds,q[1]),qy=f"{(bq<0).sum()}/{len(bq)}",mae=(ma(a),ma(b)),mm=(mm(a),mm(b)))
def show(lab,r): print(f"{lab:34s} pairs {r['pa']:.2f} vs {r['pb']:.2f}  {r['dp']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}] {r['yrs']:>5s} | sq {r['dq']:+.3f} [{r['qlo']:+.3f},{r['qhi']:+.3f}] {r['qy']:>5s} | miss {r['mae'][0]:.3f} vs {r['mae'][1]:.3f}, matched {r['mm'][0]:.3f} vs {r['mm'][1]:.3f}",flush=True)
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import HistGradientBoostingRegressor as H
f=pd.read_pickle(L+'/feat0.pkl'); b=pd.read_pickle(L+'/base.pkl')
d=f.merge(b[['season','week','tm','live_k','src']],on=['season','week','tm']); d=d[(d.season>=2000)&(d.week>=3)&d.live_k.notna()].copy()
d['dome']=(d.roof=='dome').astype(float); d['ret']=d.roof.isin(['open','closed']).astype(float); d['late']=(d.week>=13).astype(float); d['mnf']=(d.weekday=='Monday').astype(float); d['tnf']=(d.weekday=='Thursday').astype(float); d['rd']=(d.rest-d.orest).clip(-7,7); d['asp']=d.spread.abs()
# windiness of the place before the season: earlier seasons' recorded wind there (outdoors), pulled to the league's
w=[]
for S in range(2000,2027):
    h=f[(f.season<S)&(f.season>=S-6)&f.wind.notna()&~f.roof.isin(['dome','closed'])]; m=h.wind.mean(); g=h.groupby('stadium').wind.agg(['sum','size']); w.append(pd.DataFrame({'season':S,'stadium':list(g.index),'cw':((g['sum']+20*m)/(g['size']+20)-m).values}))
d=d.merge(pd.concat(w),on=['season','stadium'],how='left'); d['cw']=np.where(d.roof.isin(['outdoors','open']),d.cw.fillna(0),0); d['cwl']=d.cw*d.late
# the kicker: makes over expected by distance, all earlier kicks, 60 kicks of pull; and his share of long tries
kk=pd.read_pickle(L+'/games.pkl')['kicks'].dropna(); kk['b']=pd.cut(kk.kick_distance,[0,29,34,39,44,49,54,80],labels=False); kk['key']=kk.season*100+kk.week
ex=kk.groupby(['season','b']).made.agg(['sum','size']); kk=kk.sort_values('key'); lag=[]
for S in range(1999,2027):
    h=kk[(kk.season<S)&(kk.season>=S-4)] if S>1999 else kk[kk.season==1999]; r=h.groupby('b').made.mean(); lag.append(kk[kk.season==S].assign(x=kk[kk.season==S].b.map(r)))
kk=pd.concat(lag); kk['oe']=(kk.made-kk.x)*np.where(kk.b>=5,5,np.where(kk.b>=3,4,3))
c=kk.groupby(['kicker_player_id','key']).agg(oe=('oe','sum'),n=('oe','size')).groupby(level=0).cumsum().reset_index().rename(columns={'oe':'co','n':'cn'})
d['key']=d.season*100+d.week; d=d.sort_values(['tm','season','week']); d['kid']=d.groupby(['tm','season']).kicker_player_id.ffill(); d['kid']=d.kid.fillna(d.groupby('tm').kicker_player_id.ffill()).fillna('none');   # no kick tried that game: the team's kicker from its last one, as anyone would have known him before kickoff
d=d.sort_values(['season','week','tm']).reset_index(drop=True); s=d[['key','kid']].reset_index().sort_values('key'); m=pd.merge_asof(s,c.rename(columns={'kicker_player_id':'kid'}).sort_values('key'),on='key',by='kid',allow_exact_matches=False).set_index('index')
d['acc']=(m.co/(m.cn+60)).fillna(0); d['newk']=(m.cn.fillna(0)<20).astype(float)
Y=d.kpts-d.lg_kpts
def wf(F,mk,yrs=range(2006,2018),wt=None):
    p=pd.Series(np.nan,index=d.index)
    for S in yrs:
        tr=d.season<S; te=d.season==S; m=mk(); w=None if wt is None else 0.5**((S-1-d.season[tr])/wt)
        if hasattr(m,'steps'): m.fit(d.loc[tr,F],Y[tr],**({} if w is None else {m.steps[-1][0]+'__sample_weight':w}))
        else: m.fit(d.loc[tr,F],Y[tr],sample_weight=w)
        p[te]=m.predict(d.loc[te,F])
    return p
R=lambda a=400.: (lambda: make_pipeline(StandardScaler(),Ridge(a)))
G=lambda: H(max_depth=3,learning_rate=0.03,max_iter=120,min_samples_leaf=200,l2_regularization=20.,random_state=0)
line=['imp','dome']; line2=line+['spread','home','total']; pace=['O_kpts','D_kpts']; parts=['O_xppts','D_xppts','O_fga','D_fga','O_fga50','D_fga50','O_r38','D_r38','O_dfg','D_dfg']; stall=['O_rz','D_rz','O_rztd','D_rztd','O_go4','D_go4','O_dr','D_dr']; off=['O_epa','D_epa','O_pts','D_pts','O_pepa','D_pepa']; kick=['acc','newk']; cal=['late','mnf','tnf','rd','div','cw','cwl','asp']
sets={'implied total only':['imp'],'line + dome':line,'+ spread, home, total':line2,'line + pace':line+pace,'line2 + pace':line2+pace,'line2 + parts':line2+parts,'line2 + parts + stall':line2+parts+stall,'line2 + pace + kicker':line2+pace+kick,'line2 + pace + calendar':line2+pace+cal,'everything':line2+pace+parts+stall+off+kick+cal}

import statsmodels.api as sm
yrs=(2002,2017)
# more inputs named in public write-ups on kickers and defenses: turnovers, pace, division, win-loss, quarterback variance, playoff stakes, aggressiveness
g=f.sort_values(['tm','season','week']).copy(); g['win']=np.where(g.pts.notna(),0,np.nan)
m=pd.read_csv(RAW+'/games.csv',low_memory=False); m=m[m.game_type=='REG']; r=pd.concat([pd.DataFrame({'season':m.season,'week':m.week,'tm':m.home_team,'mov':m.home_score-m.away_score}),pd.DataFrame({'season':m.season,'week':m.week,'tm':m.away_team,'mov':m.away_score-m.home_score})])
T={"OAK":"LV","SD":"LAC","STL":"LA"}; r['tm']=r.tm.replace(T); r=r.sort_values(['tm','season','week']); q=r.groupby(['tm','season']); r['wp']=q.mov.transform(lambda x:((x>0).astype(float).shift().expanding().sum()+2)/(x.shift().expanding().count()+4)); r['movsd']=q.mov.transform(lambda x:x.shift().expanding().std()); r['lastmov']=q.mov.shift()
def screen(d,tg,base,cands,lab):
    x=d[d.season.between(*yrs)].copy(); y=x[tg]-x['lg_'+tg]; res=[]
    for c in cands:
        z=x[base+[c]].astype(float); ok=z.notna().all(axis=1); z=z[ok]; z=(z-z.mean())/z.std(); mod=sm.OLS(y[ok],sm.add_constant(z)).fit(cov_type='cluster',cov_kwds={'groups':(x.season*100+x.week)[ok]}); res.append((c,mod.params[c],mod.tvalues[c]))
    res=sorted(res,key=lambda t:-abs(t[2])); print(lab,'| added one at a time to',base,'\n  ','  '.join(f"{c} {b:+.2f} (t {t:+.1f})" for c,b,t in res),flush=True)
d=d.merge(r[['season','week','tm','wp','movsd','lastmov']],on=['season','week','tm'],how='left').merge(r[['season','week','tm','wp','movsd','lastmov']].rename(columns={'tm':'opp','wp':'owp','movsd':'omovsd','lastmov':'olastmov'}),on=['season','week','opp'],how='left')
for c in ('wp','owp'): d[c]=d[c].fillna(.5)
for c in ('movsd','omovsd'): d[c]=d[c].fillna(d[c].mean())
for c in ('lastmov','olastmov'): d[c]=d[c].fillna(0)
d['imp2']=(d.imp-22)**2; d['sp2']=d.spread**2; d['turf']=(~d.surface.fillna('').str.strip().isin(['grass',''])).astype(float); d['cold']=((d.week>=13)&d.roof.isin(['outdoors','open'])).astype(float); d['fav']=(d.spread>0).astype(float); d['goXimp']=d.O_go4*(d.imp-22)
rat=[c for c in d.columns if c[:2] in('O_','D_')]


b=pd.read_pickle(L+'/base.pkl'); d=d.merge(b[['season','week','tm','live_d']].rename(columns={'tm':'opp'}),on=['season','week','opp'],how='left')
d['dsp']=-d.spread; d['dh']=1-d.home; d['drives']=d.O_dr+d.D_dr; d['evtr']=d.O_evt+d.D_evt; d['sackr']=d.O_d_sack+d.D_d_sack; d['intr']=d.O_d_int+d.D_d_int; d['hitr']=d.O_hit+d.D_hit; d['kr']=d.O_kpts+d.D_kpts; d['dr_']=d.O_dpts+d.D_dpts; d['oimp']=(d.total-d.spread)/2
def wf2(tg,F,yrs,a=400.,wt=None):
    lg='lg_'+tg; y=d[tg]-d[lg]; p=pd.Series(np.nan,index=d.index)
    for S in yrs:
        tr=(d.season<S)&d[tg].notna(); te=d.season==S; m=make_pipeline(StandardScaler(),Ridge(a)); m.fit(d.loc[tr,F],y[tr],**({} if wt is None else {'ridge__sample_weight':0.5**((S-1-d.season[tr])/wt)})); p[te]=m.predict(d.loc[te,F])+d.loc[te,lg]
    return p


print('## 1. Kicker input sets against the live formula, 2006-2017 (walk-forward; 90% ranges)')
print('K, dev 2006-2017 (walk-forward ridge), against the live formula; rows',int(d.season.between(2006,2017).sum()))
for k,F in sets.items():
    for wt in (None,6):
        D=d[d.season.between(2006,2017)].assign(p=wf(F,R(),wt=wt)+d.lg_kpts); show(k+(' hl6' if wt else ''),cmp(D,'p','live_k','kpts'))
for k in ('line2 + pace','everything'):
    g=wf(sets[k],G)+d.lg_kpts; r=wf(sets[k],R())+d.lg_kpts; D=d[d.season.between(2006,2017)]; show('trees: '+k,cmp(D.assign(p=g),'p','live_k','kpts')); show('avg: '+k,cmp(D.assign(p=(g+r)/2),'p','live_k','kpts'))
print('\n## 2. One input at a time, 2002-2017')
base=['imp','spread','dome','O_kpts','D_kpts']; screen(d,'kpts',['imp'],['spread','total','home','dome','ret'],'KICKER'); screen(d,'kpts',base,['home','total','ret','wp','owp','movsd','omovsd','lastmov','olastmov','imp2','sp2','asp','fav','turf','cold','div','mnf','tnf','rd','late','cw','cwl','acc','newk','goXimp','neutral']+[c for c in rat if c not in base],'KICKER')
e=d.copy(); e['dsp']=-e.spread; e['dh']=1-e.home; base=['imp','dsp','O_dpts','D_dpts']; e=e[e.dpts.notna()]
screen(e,'dpts',['imp'],['dsp','total','dh','dome','ret'],'D/ST'); screen(e,'dpts',base,['dh','total','dome','ret','wp','owp','movsd','omovsd','lastmov','olastmov','imp2','sp2','asp','turf','cold','div','mnf','tnf','rd','late','cw','cwl','neutral']+[c for c in rat if c not in base],'D/ST')
print('\n## 3. Smaller sets, ridge strength, half-lives, 2004-2017')
yr=range(2004,2018); X=d[d.season.between(2004,2017)]
print('KICKERS 2004-2017')
A=['imp','spread','dome','O_kpts','D_kpts']
for lab,F in (('imp + spread',['imp','spread']),('imp + spread + dome',A[:3]),('A: + pace both sides',A),('A + cold',A+['cold']),('A + cold + new kicker',A+['cold','newk']),('A + cold + new + curve',A+['cold','newk','imp2']),('A + cold + new + windy',A+['cold','newk','cwl']),('A + cold - dome',['imp','spread','cold','O_kpts','D_kpts']),('A + cold + new, own pace only',['imp','spread','dome','O_kpts','cold','newk'])):
    show(lab,cmp(X.assign(p=wf2('kpts',F,yr)),'p','live_k','kpts'))
for a,wt in ((50,None),(2000,None),(400,4),(400,10)): show(f'A + cold + new; ridge {a}, half-life {wt}',cmp(X.assign(p=wf2('kpts',A+['cold','newk'],yr,a,wt)),'p','live_k','kpts'))
print('D/ST 2004-2017'); Z=X[X.dpts.notna()&X.live_d.notna()]; B=['imp','dsp']
for lab,F in (('opp implied + spread',B),('B: + points both sides',B+['O_dpts','D_dpts']),('B + drives',B+['O_dpts','D_dpts','drives']),('B + QB hits allowed',B+['O_dpts','D_dpts','O_hit']),('B + hits + drives',B+['O_dpts','D_dpts','O_hit','drives']),('events + drives',B+['evtr','drives']),('sacks + ints + drives',B+['O_d_sack','D_d_sack','O_d_int','D_d_int','drives']),('hits + sacks + ints + drives',B+['O_hit','D_hit','O_d_sack','D_d_sack','O_d_int','D_d_int','drives'])):
    show(lab,cmp(Z.assign(p=wf2('dpts',F,yr)[Z.index]),'p','live_d','dpts'))
for a,wt in ((50,None),(2000,None),(400,4),(400,10)): show(f'B + hits + drives; ridge {a}, half-life {wt}',cmp(Z.assign(p=wf2('dpts',B+['O_dpts','D_dpts','O_hit','drives'],yr,a,wt)[Z.index]),'p','live_d','dpts'))

def blocks(col,who,vs,n_own,n_opp,prior=0.0):
    """own[t] = (sum pts + n*(lg+prior*last season's dev))/(g+n); opp[o] = sum(pts - scorer's other-game avg)/(g+n_opp); season to date, before each week. lg = season-to-date league average"""
    out=[]
    x=f[['season','week',who,vs,col]].dropna().rename(columns={who:'t',vs:'o',col:'y'}); last={}
    for S,s in x.groupby('season'):
        for w in sorted(set(s.week)|{int(s.week.max())+1}):
            h=s[s.week<w]
            if not len(h): continue
            lg=h.y.mean(); a=h.groupby('t').y.agg(['sum','size']); pr=pd.Series(last).reindex(a.index).fillna(0)*prior; own=(a['sum']+n_own*(lg+pr))/(a['size']+n_own)-lg
            ex=(h.t.map(a['sum'])-h.y)/(h.t.map(a['size'])-1).replace(0,np.nan); e=(h.y-ex.fillna(lg)).groupby(h.o).agg(['sum','size']); opp=e['sum']/(e['size']+n_opp)
            out.append(pd.DataFrame({'season':S,'week':w,'t':a.index,'own':own.values,'lg':lg})); out[-1]['oppe']=pd.Series(a.index).map(opp).fillna(0).values
        g=s.groupby('t').y.mean(); last=(g-g.mean()).to_dict()
    return pd.concat(out)
def add(col,who,vs,n1,n2,tag,prior=0.0):
    global d
    B=blocks(col,who,vs,n1,n2,prior); d=d.merge(B[['season','week','t','own','lg']].rename(columns={'t':who,'own':'own_'+tag,'lg':'lgs_'+tag}),on=['season','week',who],how='left').merge(B[['season','week','t','oppe']].rename(columns={'t':vs,'oppe':'opp_'+tag}),on=['season','week',vs],how='left')
    for c in ('own_'+tag,'opp_'+tag): d[c]=d[c].fillna(0)
add('kpts','tm','opp',8,8,'k'); add('dpts','opp','tm',16,8,'d'); add('kpts','tm','opp',8,8,'k5',.5); add('dpts','opp','tm',16,8,'d5',.5); d['lg_K']=d.lgs_k; d['lg_D']=d.lgs_d; d['K']=d.kpts; d['D']=d.dpts


print('\n## 4. The page\'s own building blocks, 2004-2017')
yr=range(2004,2018); X=d[d.season.between(2004,2017)]; print('KICKERS with the page\'s own blocks')
for lab,F in (('live inputs refit (implied, dome, own)',['imp','dome','own_k']),('+ spread',['imp','dome','own_k','spread']),('+ spread + cold',['imp','dome','own_k','spread','cold']),('+ spread + cold + opponent',['imp','dome','own_k','spread','cold','opp_k']),('same, last season in the pace',['imp','dome','own_k5','spread','cold','opp_k5']),('same + home',['imp','dome','own_k','spread','cold','opp_k','home'])): show(lab,cmp(X.assign(p=wf2('K',F,yr)),'p','live_k','K'))
Z=X[X.dpts.notna()&X.live_d.notna()]; print('D/ST with the page\'s own blocks')
for lab,F in (('live inputs refit (opp implied, own, opp)',['imp','own_d','opp_d']),('+ spread',['imp','own_d','opp_d','dsp']),('+ spread, last season in the pace',['imp','own_d5','opp_d5','dsp']),('+ spread + QB hits allowed',['imp','own_d','opp_d','dsp','O_hit'])): show(lab,cmp(Z.assign(p=wf2('D',F,yr)[Z.index]),'p','live_d','D'))
