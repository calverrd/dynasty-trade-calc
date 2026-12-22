"""Do the weekly 20-80 ranges hold when they're centred on the new number? Walk-forward: quantile fits on 2021 to S-1 (ours, out of sample, players
with a stat line, as the live build), then the projection input swapped for the shown number. Bar: 17-23% a tail (the range lab's)."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys; sys.path[:0]=[_HERE,_os.path.join(REPO_,'scripts','proj')]
import numpy as np, pandas as pd, ranges as RG
S=pd.read_pickle((LAB+'/stack.pkl')); Z=pd.read_pickle((LAB+'/nocons.pkl'))
F=pd.read_pickle((LAB+'/frame.pkl'))['train'][['player_id','season','week','td_dep']].drop_duplicates(['player_id','season','week'])
def dep(D):   # td_dep as of the game; a game with no stat line takes the next one's (nothing was added in between), else the last known
    D=D.merge(F,on=['player_id','season','week'],how='left').sort_values(['player_id','season','week']); g=D.groupby(['player_id','season']).td_dep; D['td_dep']=g.bfill().fillna(g.ffill()); return D
S,Z=dep(S),dep(Z)
H=S[S.has_stat.astype(bool)&S.ours.notna()&S.ppr.notna()].copy(); H['proj']=H.ours
C={'old mix':'inc','new, no ranks':'E+ model, ranks missing','new, with ranks':'E+'}; out=[]
for s in range(2022,2027):
    h=H[(H.season>=RG.RANGE_FIRST)&(H.season<s)]; M=RG.fit_quantiles(h); t=Z[(Z.season==s)&Z.has_ours.astype(bool)]
    for n,c in C.items():
        P=RG.player_ranges(h,t.assign(proj=t[c]),t[c].values,M); y=t.ppr.values; lo=y<P[:,0]; hi=y>P[:,2]; pin=sum(np.maximum(q*(y-P[:,k]),(q-1)*(y-P[:,k])) for k,q in enumerate(RG.QS))/3
        out.append(pd.DataFrame({'c':n,'s':s,'p':t.position.values,'stat':t.has_stat.values.astype(bool),'lo':lo,'hi':hi,'pin':pin,'w':P[:,2]-P[:,0]}))
O=pd.concat(out)
for lab,G in (('players with a stat line (the range lab\'s rows)',O[O.stat]),('everyone on the field',O)):
    for yr,g in (('2022-2025',G[G.s<2026]),('2026 W1-15',G[G.s==2026])):
        print(f"\n## {lab}, {yr}: share below P20 / above P80, pinball loss, width"); T=g.groupby(['p','c'])[['lo','hi','pin','w']].mean()
        for p in ['QB','RB','WR','TE']: print('  '+p+'  '+'   '.join(f"{n}: {100*T.loc[(p,n)].lo:.1f}/{100*T.loc[(p,n)].hi:.1f} {T.loc[(p,n)].pin:.4f} w{T.loc[(p,n)].w:.1f}" for n in C)+f"   n {int((g[(g.p==p)&(g.c=='old mix')]).shape[0])}")
