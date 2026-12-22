"""TE round 5: one receiving score = the average of three standard measures of the same thing (final-season yard share, best adjusted yards per team attempt, best catch share), so no single one is picked. With and without pounds over 258."""
from round4_te import *
z=lambda s: (s-s.mean())/s.std(); D['recv']=pm.pd.concat([z(D.ms),z(D.ryd_adj),z(D.rs_best)],axis=1).mean(axis=1); D['recv2']=pm.pd.concat([z(D.ys_best),z(D.ryd_adj),z(D.rs_best)],axis=1).mean(axis=1); D['recv3']=pm.pd.concat([z(D.ryd_adj),z(D.pts_adj),z(D.rs_best)],axis=1).mean(axis=1)
D['big']=(D.wt-258).clip(lower=0,upper=12); X=E.Data(D,['recv','recv2','recv3','heavy','big','ed3','prog','pts_adj','ryd_adj','mates'],M)
for f in (0,1,2):
    for c in (['recv'],['recv','heavy'],['recv2','heavy'],['recv3','heavy'],['recv','big']): show(f"form {f} + {' + '.join(c)}",X.loco(ALL,c,f,1.,1))
print('settings for form 2 + recv + heavy')
for c in (.2,.5,1.,2.):
    for sp in (0,1,2): show(f'C {c} span {sp}',X.loco(ALL,['recv','heavy'],2,c,sp))
