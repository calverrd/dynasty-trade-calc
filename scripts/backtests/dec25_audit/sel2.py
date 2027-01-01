from pro import *
import itertools,time
N=200; lp=lambda d:-np.log(d.pick.astype(float))
def run(name,A,base,cands,t,C,shown,perm_cols,derive):
    y=(A.best_two.values>=t-1e-9).astype(int); yr=A.yr.values
    def alld(D):
        D=derive(D); p0=ll(y,loco(D[base].values.astype(float),y,yr,C)); return {k:(ll(y,loco(D[base+c].values.astype(float),y,yr,C))-p0).mean() for k,c in cands.items()}
    R=alld(A); best=min(R,key=R.get); mins=[]; own=[]
    for i in range(N):
        D=A.copy(); ix=np.arange(len(A))
        for c in np.unique(yr): m=np.flatnonzero(yr==c); ix[m]=rng.permutation(m)
        D[perm_cols]=A[perm_cols].values[ix]; r=alld(D); mins.append(min(r.values())); own.append(r[shown])
    mins,own=np.array(mins),np.array(own)
    print(f'{name} {t}+ n={len(A)} hits {y.sum()} forms searched here {len(cands)}: "{shown}" {R[shown]:+.4f}; alone, a shuffle does as well {(own<=R[shown]).sum()}/{N}; the best of the whole search on shuffled data does as well {(mins<=R[shown]).sum()}/{N} (its median best {np.median(mins):+.4f}); best here "{best}" {R[best]:+.4f}',flush=True)
def zc(s,yr,k):
    o=pd.Series(np.nan,index=s.index)
    for c in np.unique(yr):
        h=s[(yr>=c-k)&(yr<c)].dropna(); m=yr==c
        o[m]=(s[m]-h.mean())/h.std() if len(h)>=15 else np.nan
    return o
wz=lambda s,yr:(s-s.groupby(yr).transform('mean'))/s.groupby(yr).transform('std').replace(0,1)
import re
nc=lambda x: '' if pd.isna(x) else re.sub(r'[^a-z0-9]','',re.sub(r'\bst\.?\b','state',str(x).lower().strip()))
dp=pd.read_csv('/home/claude/tdub29/fantasy-football/historical/draft/draft_picks.csv'); dp=dp[dp.season.between(1995,2023)&dp.college.notna()].copy(); dp['ck']=dp.college.map(nc); dp['dc']=np.exp(-(dp.pick-1)/60)
def hist(d,pos):
    o=[]
    for yr,pk,c in zip(d.yr,d.pick,d.college.map(nc)):
        g=dp[(dp.ck==c)&(dp.position==pos)]; o.append((np.log(.1+g.dc[(g.season>=yr-10)&(g.season<yr)].sum()),np.log(.1+g.dc[(g.season>=yr-1)&(g.season<=yr)&~((g.season==yr)&(g.pick==pk))].sum())))
    d['prog10'],d['tm2']=zip(*o); return d
# TE
t=pd.read_csv(D+'te_inputs.csv'); t=t[t.yr.between(2011,2023)&t.best_two.notna()].reset_index(drop=True); t['lp']=lp(t); t['heavy']=(num(t.wt)-258).clip(lower=0)
no={'first_season','seasons_seen','name','yr','rd','pick','college','gsis','pfr','rank','wt','ht','forty','status','aid','hs','last_college','best_two','best_any','best_any_year','lp','heavy','shape','no_forty','capture'}
def cols(d): return [c for c in d.columns if c not in no and num(d[c]).notna().mean()>.6 and num(d[c]).nunique()>2]
t=hist(t,'TE'); tc=cols(t); t[tc]=t[tc].apply(num); print('TE columns',tc); I=lambda d:d
Ct={c:[c] for c in tc}; Ct['ryd_adj+prog10']=['ryd_adj','prog10']; [run('TE',t,['lp','heavy'],Ct,12,.3,k,tc,I) for k in('ryd_adj','prog10','ryd_adj+prog10')]
r=pd.read_csv(D+'rb_inputs.csv'); r=r[r.yr.between(2011,2023)&r.best_two.notna()].reset_index(drop=True); r['lp']=lp(r); r['rs']=num(r.site_rs); r['nf']=r.no_forty.fillna(.3)*(r.pick>105); no|={'rs','nf','site_rs','rs6'}
r=hist(r,'RB'); rc=cols(r); r[rc]=r[rc].apply(num); print('RB columns',rc); run('RB (pick, speed, share; logistic)',r,['lp','rs','nf'],{c:[c] for c in rc},14,.3,'wyd_car',rc,I)

w=pd.read_csv(D+'wr_inputs.csv'); w=w[w.yr.between(2011,2023)&w.best_two.notna()].reset_index(drop=True); w['lr']=-np.log(w['rank'].astype(float)+2); w['ed_']=w.site_early_declare.where(w.site_early_declare.notna(),w.flag_early_declare).astype(float); w['eb_']=w.site_breakout.where(w.site_breakout.notna(),w.flag_breakout).astype(float); w=hist(w,'WR')
no|={'lr','ed_','eb_','site_early_declare','flag_early_declare','site_breakout','flag_breakout'}; wc=cols(w); w[wc]=w[wc].apply(num); print('WR columns',wc); run('WR',w,['lr','ed_','eb_'],{c:[c] for c in wc},14,.2,'tm2',wc,I)
