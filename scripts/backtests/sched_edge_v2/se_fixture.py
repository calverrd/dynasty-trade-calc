#!/usr/bin/env python3
"""tests/site/fixtures/sched_edge_v2.json: the 2026 season as it stood before Week 11 (team points by position, last season's, lines and roofs) and the edge the
lab's own fitted model gave every offense for Weeks 11-14, so the page's arithmetic is checked against the model that was scored. usage: se_fixture.py REPO"""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import sys, json, os, pandas as pd, numpy as np
REPO=sys.argv[1]; T=11; G=pd.read_pickle((LAB+'/se_games.pkl')); A=pd.read_pickle((LAB+'/se_2026_new.pkl')); FIX={'OAK':'LV','SD':'LAC','STL':'LA','LAR':'LA','JAC':'JAX'}
pts=lambda y,hi:[[int(r.w),r.tm,r.opp,r.pos,round(float(r.fp),2)] for r in G[(G.yr==y)&(G.w<hi)].itertuples()]
g=pd.read_csv((RAW_+'/games.csv'),low_memory=False); g=g[(g.game_type=='REG')&(g.season==2026)]; num=lambda v:None if pd.isna(v) else float(v); L=[]
for r in g.sort_values(['week']).itertuples():
    if r.week>14: continue
    roof='closed' if r.week>=T and r.roof in('open','closed') else (r.roof if isinstance(r.roof,str) else None); post=r.week<=T   # lines known for Week 11, not yet for 12-14
    L.append([int(r.week),FIX.get(r.home_team,r.home_team),FIX.get(r.away_team,r.away_team),num(r.spread_line) if post else None,num(r.total_line) if post else None,roof,None,None])
E=A[(A.yr==2026)&(A.t==T)&A.new.notna()]; want=[[int(r.w),r.tm,r.pos,round(float(r.new),4)] for r in E.itertuples()]
f=os.path.join(REPO,'tests/site/fixtures/sched_edge_v2.json'); json.dump(dict(what=__doc__.split('\n')[0],t=T,now=pts(2026,T),last=pts(2025,99),lines=L,want=want),open(f,'w'),separators=(',',':')); print(f,os.path.getsize(f)//1024,'KB; edges to match',len(want),E.groupby('w').size().to_dict(),'range',round(E.new.min(),2),round(E.new.max(),2))
