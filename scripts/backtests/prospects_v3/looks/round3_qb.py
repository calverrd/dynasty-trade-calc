"""QB round 3: completion rate against that season's FBS average (rates rise over time), and starts beside it (a known public pairing: college starts and completion rate)."""
src=open('round1_qb.py').read(); exec(src.split("    print(' form');")[0].replace("if __name__=='__main__':","if True:"))
P=pd.read_parquet('../pool.parquet'); Q=P[P.fbs&(P.patt>=100)].copy(); Q['r']=Q.cmp/Q.patt; avg=Q.groupby('season').apply(lambda g: g.cmp.sum()/g.patt.sum()); sd=Q.groupby('season').r.std(); print('FBS completion rate by season',avg.round(3).to_dict())
S=Q[Q.gp>=np.minimum(5,.5*Q.tg)].copy(); S['rel']=S.r-S.season.map(avg); S['w']=S.patt; by=dict(list(S.groupby('athlete_id')))
def feats(a,y):
    if pd.isna(a) or int(a) not in by: return np.nan,np.nan,np.nan
    g=by[int(a)]; g=g[g.season<y].sort_values('season')
    if not len(g): return np.nan,np.nan,np.nan
    return g.rel.iloc[-1],np.average(g.rel,weights=g.patt),g.rel.max()
A[['cmp_adj','cmp_car','cmp_best']]=[feats(a,y) for a,y in zip(A.aid,A.yr)]; A['cmp_sos']=A.cmp_adj; X=E.Data(A,['rush_share','cmp_adj','cmp_car','cmp_best','cmp_final','log_starts','log_hs','seasons','aya_best','td_final','int_final','age'],M)
if __name__=='__main__':
    for c in (['rush_share','cmp_final'],['rush_share','cmp_adj'],['rush_share','cmp_car'],['rush_share','cmp_best'],['rush_share','cmp_adj','log_starts'],['rush_share','cmp_car','log_starts'],['rush_share','cmp_adj','log_hs'],['rush_share','cmp_adj','int_final'],['rush_share','cmp_adj','aya_best'],['rush_share','cmp_adj','age'],['cmp_adj'],['cmp_adj','log_starts']): show('+ '+' + '.join(c),X.loco(ALL,c,0,.5,1),fwd(c,0,.5,1),X.run(ALL,c,0,.5,1)[1][ih])
    for cc in (.3,1.):
        for sp in (0,1,2): show(f'rush+cmp_adj+starts C {cc} span {sp}',X.loco(ALL,['rush_share','cmp_adj','log_starts'],0,cc,sp),fwd(['rush_share','cmp_adj','log_starts'],0,cc,sp))
