#!/usr/bin/env python3
"""tests/site/fixtures/role_v3.json: 60 player-weeks of 2026 (no names) from the site's own stats file, with the forecast and the score the lab's fitted
objects give (scikit-learn, trained on 2013-2025), so the page's weights and its input arithmetic are both checked against the model that was scored.
usage: python3 role_fixture.py REPO STATS_2026.json"""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, json, os; sys.path[:0]=[_HERE,_os.path.join(_os.path.dirname(_HERE),'stack_lab')]
REPO,SF=sys.argv[1],sys.argv[2]; sys.argv=sys.argv[:1]
from role_confirm import *
A2=full(A); F=json.load(open(SF)); c=F['cols']; ix={k:i for i,k in enumerate(c)}; tc={}
for p in F['players'].values():
    for r in p['rows']: k=(r[ix['w']],r[ix['tm']]); tc[k]=tc.get(k,0)+(r[ix['car']] or 0)
def pts(r): g=lambda k:r[ix[k]] or 0; return .04*g('py')+4*g('ptd')-2*g('int')+2*g('p2')+.1*g('ry')+6*g('rtd')+2*g('r2')+g('rec')+.1*g('cy')+6*g('ctd')+2*g('c2')-2*g('fl')+6*g('sttd')
rng=np.random.default_rng(8); out=[]; rows=[]
for pos in ('RB','WR','TE'):
    ids=[i for i,p in F['players'].items() if p['pos']==pos and p.get('rf') and len(p['rows'])>=3]; ids=[ids[i] for i in rng.permutation(len(ids))[:20]]
    for k,i in enumerate(ids):
        p=F['players'][i]; n=[1,2,3,5,8,len(p['rows'])][k%6]; h=sorted(p['rows'],key=lambda r:r[0])[:n]; H=[]
        for r in h: t=tc.get((r[ix['w']],r[ix['tm']])); H.append(dict(w=r[ix['w']],snpp=r[ix['snpp']] or 0,rsh=(r[ix['car']] or 0)/t if t else 0,tsh=r[ix['tsh']] or 0,aysh=r[ix['aysh']] or 0,pts=round(pts(r),2),touch=int((r[ix['tgt']] or 0)+(r[ix['car']] or 0)+(r[ix['att']] or 0)>0)))
        d=pd.DataFrame(H); e=dict(player_id=i,season=2026,position=pos,n=len(h),py_ppg=p['rf'][0] if p['rf'][0] is not None else np.nan,py_g=17 if p['rf'][0] is not None else 0,py_xfp=np.nan,yr=p['rf'][1],pick=p['rf'][2],nf=1)
        d['ppr']=d.pts
        for q in ('snpp','rsh','tsh','aysh','ppr'): e[q+'_4']=d[q].tail(4).mean(); e[q+'_s']=d[q].mean(); e[q]=d[q].iloc[-1]
        for q in ('snpp','tsh','rsh'): e[q+'_2']=d[q].tail(2).mean()
        rows.append(e); out.append(dict(pos=pos,rf=p['rf'],h=H))
T=full(pd.DataFrame(rows).assign(n=lambda x:x.n.astype(float)))
for pos in ('RB','WR','TE'):
    tr=A2[(A2.season<=2025)&(A2.position==pos)]; m=T.position==pos
    for col,cs in (('proj',RF3),('role',US3)): T.loc[m,col]=rfit(tr,T[m],cs)
for o,a,b in zip(out,T.proj,T.role): o['proj']=round(float(a),4); o['role']=round(float(b),4)
f=os.path.join(REPO,'tests/site/fixtures/role_v3.json'); json.dump(dict(what=__doc__.split('\n')[0],rows=out),open(f,'w'),separators=(',',':')); print(f,os.path.getsize(f)//1024,'KB',len(out),'rows; forecasts',T.proj.min().round(2),'to',T.proj.max().round(2))
