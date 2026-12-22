#!/usr/bin/env python3
"""Role Forecast v3 and the usage score for the page: the frozen forms (role_v3/PLAN.md) fit on 2013-2025, the exact fits 2026 was checked with, as plain
weights (intercept + one weight per input, standardization folded in). Prints the JS constant and checks it against the fitted objects on 2026.
usage: python3 role_export.py OUT.json"""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, json; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from role_confirm import *
A2=full(A); OUTF=sys.argv[1] if len(sys.argv)>1 else (LAB+'/role_w3.json')
def weights(tr,cs,a=30.0):
    X0=tr[cs].values.astype(float); w=tr.nf.values; mu=np.average(X0,axis=0,weights=w); sd=np.sqrt(np.average((X0-mu)**2,axis=0,weights=w))+1e-9
    m=Ridge(alpha=a).fit((X0-mu)/sd,tr.nxt,sample_weight=w); b=m.coef_/sd; return float(m.intercept_-(b*mu).sum()),b
O={'order':{'RF3':RF3,'US3':US3},'pos':{}}
for p in ('RB','WR','TE'):
    tr,te=A2[(A2.season<=2025)&(A2.position==p)],A2[(A2.season==2026)&(A2.position==p)]; o={}
    for n,cs in (('RF3',RF3),('US3',US3)):
        b0,b=weights(tr,cs); r=lambda v: float(f'{v:.5g}'); o[n]=[r(b0)]+[r(v) for v in b]
        ref=rfit(tr,te,cs); mine=np.clip(o[n][0]+te[cs].values.astype(float)@np.array(o[n][1:]),0,None); print(p,n,'largest gap from rounding, 2026:',round(float(np.abs(ref-mine).max()),5),'n',len(te))
    q=np.clip(o['US3'][0]+tr[US3].values.astype(float)@np.array(o['US3'][1:]),0,None); q2=np.clip(o['RF3'][0]+tr[RF3].values.astype(float)@np.array(o['RF3'][1:]),0,None); old=tr.old_pop|((tr.N>=8)&(tr.n>=4)); recent=tr.season>=2016
    print('  US3 99th percentile: every forecast',np.percentile(q,99).round(2),'| the earlier windows (8+ games, 4th on)',np.percentile(q[old],99).round(2),'| 2016-2025 same windows',np.percentile(q[old&recent],99).round(2),'| live v2 on those',np.percentile(tr.live[old&recent],99).round(2),'| RF3',np.percentile(q2[old&recent],99).round(2),'| share of forecasts at 100 with the old tops',round(float((q>={'RB':20.75,'WR':18.24,'TE':15.05}[p]).mean()),4))
    O['pos'][p]=o
json.dump(O,open(OUTF,'w')); print(json.dumps(O)[:300])
