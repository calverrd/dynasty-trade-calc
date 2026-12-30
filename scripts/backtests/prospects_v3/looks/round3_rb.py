from round2_rb import *
print('log pick + reception share + no forty on Day 3 + career yards (receiving counted twice)')
for f in (0,1,2):
    for c in (.5,1.,2.):
        for sp in (1,2): show(['rs','nf_d3','wyd_car'],f,c,sp)
print('one more on top (form 2, C 1, span 1)')
for c in ('td_pg','seasons','age','ed3','wt','ss','mates','log_hs','prog','tds_best','pts_adj','rec_adj'): show(['rs','nf_d3','wyd_car',c],2,1.,1)
