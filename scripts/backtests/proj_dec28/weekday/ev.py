import pandas as pd,numpy as np,json,sys; T=sys.argv[1]; rg=np.random.default_rng(5)
D=pd.concat([pd.read_pickle(f'{T}/thu_{s}.pkl') for s in range(2022,2027)]).reset_index(drop=True); M=pd.read_pickle(__import__('os').path.expanduser('~/opus_check_dec28/mine.pkl'))
z=D.merge(M[['season','week','player_id','S4','live']],on=['season','week','player_id'],suffixes=('','_m')); print('S4 here vs earlier independent rebuild: max',(z.S4-z.S4_m).abs().max().round(3),'mean',(z.S4-z.S4_m).abs().mean().round(4))
info={s:json.load(open(f'{T}/info_{s}.json')) for s in range(2022,2027)}
for lab in('wed','thu','fri','sun'): print(lab,'share of weeks whose list is this week\'s:',{s:f"{sum(i[4]>=.5 for i in info[s] if i[1]==lab)}/{sum(i[1]==lab for i in info[s])}" for s in info})
print('thu examples',[i for i in info[2026] if i[1]=='thu'][:16]); print('thu stale',[(s,i[0],i[2],i[4]) for s in info for i in info[s] if i[1]=='thu' and i[4]<.5])
def bt(d,k,n=4000):
    c,_=pd.factorize(k); s=np.bincount(c,d); m=np.bincount(c); w=rg.multinomial(len(s),np.ones(len(s))/len(s),n); return np.percentile((w@s)/(w@m),[2.5,97.5])
def rep(q,a,b,l):
    d=((q[a]-q.ppr)**2-(q[b]-q.ppr)**2).values; x,y=bt(d,q.player_id),bt(d,q.season*100+q.week); r=x if x[1]-x[0]>y[1]-y[0] else y
    print(f"{l}: n {len(q)} {d.mean():+.4f} [{r[0]:+.4f}, {r[1]:+.4f}] | "+' '.join(f"{s} {d[(q.season==s).values].mean():+.3f}" for s in sorted(q.season.unique()))+' | '+' '.join(f"{p} {d[(q.position==p).values].mean():+.3f}" for p in('QB','RB','WR','TE')))
D['built']=np.where(D.groupby(['season','week']).ecr.transform(lambda x:x.notna().any()),D.S4,D.live)
for w,q in (('2022-2025',D[D.season<2026]),('2026 W1-15',D[D.season==2026])):
    q=q.reset_index(drop=True); print('\n##',w); rep(q,'built','live','archive Friday, as built - live')
    for lab in('wed','thu','fri','sun'):
        k=q['e_'+lab].notna(); print(lab,'ranked',round(k.mean(),3)); rep(q,'b_'+lab,'live',f'  {lab} all rows - live'); rep(q[k].reset_index(drop=True),'b_'+lab,'live',f'  {lab} ranked rows - live')
    k=(q.e_thu.notna()&q.e_fri.notna()); c=q[k].reset_index(drop=True); rep(c,'b_thu','b_fri','  SAME rows ranked both days: thu - fri'); rep(c,'b_thu','live','  same rows: thu - live'); rep(c,'b_fri','live','  same rows: fri - live')
    print('  number apart thu vs fri: mean',(c.b_thu-c.b_fri).abs().mean().round(3),'1+',((c.b_thu-c.b_fri).abs()>=1).mean().round(4),'rank corr',c.e_thu.corr(c.e_fri,method='spearman').round(3))
    t=q[(q.dow=='Thursday')&q.e_thu.notna()].reset_index(drop=True); rep(t,'b_thu','live','  THURSDAY-game players on Thursday-morning ranks - live')
q=D[(D.season<2026)&D.week.isin([1,18])&D.e_fri.notna()].reset_index(drop=True); rep(q,'b_fri','live','\nWeeks 1 and 18, 2022-2025, git Friday ranks (never in the archive)')
q=D[D.e_thu.notna()].reset_index(drop=True); rep(q,'b_thu','live','thu ranked, 2022-2026 pooled')
q=D[(D.dow=='Thursday')&D.e_thu.notna()].reset_index(drop=True); rep(q,'b_thu','live','Thursday games pooled 2022-2026')
