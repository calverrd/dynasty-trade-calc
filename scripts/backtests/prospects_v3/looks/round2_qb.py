"""QB round 2: log pick is the better draft form for QBs, so the candidates again on top of log pick + rushing share. 2011-2023 only; 2005-2010 still sealed."""
src=open('round1_qb.py').read(); exec(src.split("    print(' form');")[0].replace("if __name__=='__main__':","if True:"))
D['comp']=0; X=E.Data(A,N+['cmp_final','td_final','aya_final','ht','rush_pg'],M)
for c in [n for n in X.names if n!='rush_share']: show('+ '+c,X.loco(ALL,['rush_share',c],0,.5,1),fwd(['rush_share',c],0,.5,1),X.run(ALL,['rush_share',c],0,.5,1)[1][ih])
print(' settings, log pick + rushing share + pass_eff')
for cc in (.2,.3,.5,1.):
    for sp in (0,1,2): show(f'C {cc} span {sp}',X.loco(ALL,['rush_share','pass_eff'],0,cc,sp),fwd(['rush_share','pass_eff'],0,cc,sp))
print(' settings, log pick + rushing share')
for cc in (.2,.3,.5,1.):
    for sp in (0,1,2): show(f'C {cc} span {sp}',X.loco(ALL,['rush_share'],0,cc,sp),fwd(['rush_share'],0,cc,sp))
