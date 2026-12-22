"""Sleeper's and the experts' numbers beside ours, 2018-2021 only (development; PLAN.md "Then: Sleeper's number in the mix"). usage: RAW_DIR=... LAB_DIR=... python3 mixdev.py > out/mixdev_2018_2021.txt"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forms import *
T=pd.read_pickle(f'{LAB}/kd/mix.pkl'); ys=(2018,2021); 
def cen(t,c,b): return t[c]-t.groupby(['season','week'])[c].transform('mean')+t.groupby(['season','week'])[b].transform('mean')
for p,base,nm in (('k','k2','Kickers'),('d','live_d','D/ST')):
    t=T[T.season.between(*ys)&T[p].notna()&T[base].notna()&T[f'sl_{p}'].notna()].copy(); t['s']=cen(t,f'sl_{p}',base); print(nm,'2018-2021 with Sleeper: base =',base)
    print(line('  Sleeper alone',compare(t,'s',base,p,level=90)))
    for w in (.15,.25,.35,.5,.65,.8): t['m']=t[base]+w*(t.s-t[base]); r=compare(t,'m',base,p,level=90); print(f"   {w:.2f} Sleeper: pairs {r['dp']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}] {r['up']}/{r['yrs']} | sq {r['dq']:+.3f} [{r['qlo']:+.3f},{r['qhi']:+.3f}]")
    u=t[t[f'ec_{p}'].notna()].copy(); u['e']=-u[f'ec_{p}']; 
    # ranks to points: a straight line in rank fit on these weeks (dev only)
    b=np.polyfit(u[f'ec_{p}'],u[p],1); u['e']=np.polyval(b,u[f'ec_{p}']); u['e']=cen(u,'e',base); print(line('  experts alone (Oct 2020-2021)',compare(u,'e',base,p,level=90))); print('   rank line',b.round(3))
    for w,v in ((0,.3),(0,.5),(0,.7),(.25,.35),(.15,.5)): u['m']=u[base]+w*(u.s-u[base])+v*(u.e-u[base]); r=compare(u,'m',base,p,level=90); print(f"   {w:.2f} Sleeper {v:.2f} experts: pairs {r['dp']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}] {r['up']}/{r['yrs']} | sq {r['dq']:+.3f} [{r['qlo']:+.3f},{r['qhi']:+.3f}]")
