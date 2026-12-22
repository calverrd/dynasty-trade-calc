"""Report only: the projection step without the consensus (Tuesday runs before the new ranks are out, or if the owner says no to the feed), and the retractable-roof gap in the live number."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from confirm import *   # runs the 2022-2025 confirmation once more (same frozen forms) and leaves G, fr, fh, FE in place
FN=['sl','oursf','gap','has_ours']+LINE+F; out=[]
for S in (2022,2023,2024,2025,2026):
    tr,te=G[G.season<S].copy(),G[G.season==S].copy(); tc=tr[tr.season>=2020]
    for x in (tr,te): x['ep']=curve(tc,x); x['E']=(x.inc+WE*(x.ep-x.inc)).fillna(x.inc); x['epgap']=x.ep-x.sl
    tr['base']=tr.E; te['base']=te.E; te['E+']=te.E+(fr(tr,te,FE,3000.)+fh(tr,te,FE))/2
    t2=te.copy(); t2['ep']=np.nan; t2['epgap']=np.nan; t2['ecr_sd']=np.nan; t2['base']=t2.inc; te['E+ model, ranks missing']=t2.inc+(fr(tr,t2,FE,3000.)+fh(tr,t2,FE))/2
    tr['base']=tr.inc; te['base']=te.inc; te['own model without ranks']=te.inc+(fr(tr,te,FN,3000.)+fh(tr,te,FN))/2; out.append(te)
Z=pd.concat(out)
for lab,q in (('2022-2025',Z[Z.season<=2025]),('2026 W1-15',Z[Z.season==2026])):
    print('\n###',lab); rep(q,['inc','sl','E+','E+ model, ranks missing','own model without ranks'])
    for c in ('E+ model, ranks missing','own model without ranks'):
        dv=(q[c]-q.ppr)**2-(q.inc-q.ppr)**2; R=q; lo,hi,nm=rng_(dv,q,.05); print(c,'vs today %+.3f [%+.3f, %+.3f]'%(dv.mean(),lo,hi))
Z.to_pickle((LAB+'/nocons.pkl'))
