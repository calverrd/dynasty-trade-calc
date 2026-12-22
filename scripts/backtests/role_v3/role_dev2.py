import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys as _sys; _sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
from role_dev1 import *
PRI=['py0','py_t','nopy','nopy_t','young','young_t','lp_y','lp_yt','lp_n','lp_nt']; TH=['thin']+[c+'_t' for c in RAW]; TR=['snpp_d','tsh_d','rsh_d']
R={}
for k in (2.,4.,6.,10.):
    A2=feats(A,k); D=A2[A2.season.isin(DEV)]; out=[]
    for S in DEV:
        for p in ('RB','WR','TE'):
            tr,te=D[(D.season!=S)&(D.position==p)],D[(D.season==S)&(D.position==p)].copy()
            te['full']=rfit(tr,te,RAW+TH+PRI); te['full+trend']=rfit(tr,te,RAW+TH+PRI+TR)
            if k==4.:
                for a in (3.,100.,300.,1000.): te[f'full+trend a{a:.0f}']=rfit(tr,te,RAW+TH+PRI+TR,a)
                V=['v4','vs','v4_t','vs_t','thin']; 
                for x in (tr,te): x['v4_t']=x.v4*x.thin; x['vs_t']=x.vs*x.thin
                te['v form']=rfit(tr,te,V+PRI); te['v form+trend']=rfit(tr,te,V+PRI+TR); te['this season only']=rfit(tr,te,RAW+TH+TR); te['no PPG at all']=rfit(tr,te,[c for c in RAW+TH+TR if not c.startswith('ppr')])
                te['full no slot']=rfit(tr,te,RAW+TH+['py0','py_t','nopy','nopy_t']+TR)
            out.append(te)
    R[k]=pd.concat(out); print(f'\nthin constant {k:.0f}'); score(R[k],(['live'] if k==2 else [])+[c for c in R[k].columns if c.startswith(('full','v form','this season','no PPG'))])
q=R[4.]; o=q[q.old_pop]; print('\nthe windows earlier labs graded (8+ games, 4th game on, 4 left)',len(o)); score(o,['live','full','full+trend','v form+trend','this season only'])
print('\nby season, squared error, full+trend minus live'); print(q.assign(d=(q['full+trend']-q.nxt)**2-(q.live-q.nxt)**2).groupby(['season','position']).apply(lambda g:round(np.average(g.d,weights=g.nf),2)).unstack().to_string())
