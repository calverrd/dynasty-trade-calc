"""1) the new "rf" block against the lab's own last-season / year / pick values; 2) how much the finish-range lookup (v2, matched on 2016-2025 files that leave
out most games without a touch) moves when this season's no-touch games are left out too."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, json; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
import pandas as pd, numpy as np
b=json.load(open('/tmp/site/data/stats/2026.json')); c=b['cols']; ix={k:i for i,k in enumerate(c)}
L=pd.read_pickle((LAB+'/role_new.pkl')); L=L[L.season==2026].drop_duplicates('player_id').set_index('player_id')
bad=[]
for i,p in b['players'].items():
    if 'rf' not in p or i not in L.index: continue
    l=L.loc[i]; py=l.py_ppg if (l.py_g if pd.notna(l.py_g) else 0)>=4 else None; a=p['rf']
    if (py is None)!=(a[0] is None) or (py is not None and abs(py-a[0])>.006) or (pd.notna(l.yr) and l.yr!=a[1]) or l.pick!=a[2]: bad.append((p['n'],a,py,l.yr,l.pick))
print('players compared',sum(1 for i,p in b['players'].items() if 'rf' in p and i in L.index),'different',len(bad),bad[:5])
UW={"RB":(1.6999,[0.03253,6.84395,12.65552,0.15887,0.33757]),"WR":(0.6621,[0.03233,13.87153,21.65826,-1.26954,0.33745]),"TE":(0.4853,[0.0296,27.69977,22.58976,7.82827,0.17684])}
W2={"RB":(0.4047,0.6311,-0.1918),"WR":(0.2547,0.7902,-0.3386),"TE":(0.3579,0.7084,-0.341)}
A=pd.read_pickle((LAB+'/role_new.pkl'))
IN=['snpp','rsh','tsh','aysh','ppr']
def v2(g,p):
    f=lambda x: UW[p][0]+sum(w*x[k].mean() for k,w in zip(IN,UW[p][1])); a,bb,cc=W2[p]; return max(0,cc+a*f(g.tail(4))+bb*f(g))
R=[]
for (i,p),g in A[A.season==2026].sort_values('week').groupby(['player_id','position']):
    if len(g)<3: continue
    t=g[(g.carries+g.targets>0)|(g.ppr!=0)]
    if len(t): R.append((p,len(g),len(t),v2(g,p),v2(t,p)))
R=pd.DataFrame(R,columns=['p','n','nt','all','touch']); R['d']=R.touch-R['all']
for lo,hi in ((0,3),(3,6),(6,10),(10,40)): q=R[R['all'].between(lo,hi)]; print(f"forecast {lo}-{hi}: players {len(q)}, moved 0.5+ {int((q.d.abs()>=.5).sum())}, mean move {q.d.mean():+.2f}, largest {q.d.abs().max():.2f}")
