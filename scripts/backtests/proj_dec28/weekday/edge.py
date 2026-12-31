import sys,os,json,tempfile; T=sys.argv[1]; sys.path.insert(0,T+'/pristine/tests/proj'); import test_mix_cons as Q, numpy as np; MX=Q.MX
b=Q.Build('test_ranks_in'); b.setUp(); 
(D,i),s=b.go(consensus_ranks=lambda *a:({'999':(3.0,1.0)},'2026-12-31')); print('A. ranks only for a player Sleeper has no number for:',i['form'][:30],'| ranked',i['ranked'],'| scraped',i['scraped'])
b.setUp(); (E,j),_=b.go(consensus_ranks=lambda *a:({},None)); print('   differs from the no-rank number by up to',round(float(np.abs(D.delta-E.delta).max()),3))
b.setUp(); (D,i),s=b.go(consensus_ranks=lambda *a:({'0':(5.0,2.0)},'x')); print('B. one rank in six: form',i['form'][:30],'ranked',i['ranked'],'| the five unranked move by up to',round(float(np.abs(D.delta-E.delta)[1:].max()),3))
keep=MX.MODEL_TEAM_CONS; m=json.load(open(keep)); del m['trees_base']; d=tempfile.mkdtemp(); f=d+'/m.json'; json.dump(m,open(f,'w')); MX.MODEL_TEAM_CONS=f; b.setUp(); (D,i),s=b.go(); print('C. new file valid json, trees_base missing:',D,i,'|',s.strip().splitlines()[-1][:160]); MX.MODEL_TEAM_CONS=keep
m=MX.load_model(keep)
for p,r in (('QB',95),('RB',150),('WR',243),('TE',145)): v=[MX.consensus_points(m,p,x) for x in range(1,r+1)]; print('D. curve',p,'at 1',round(v[0],1),'last',round(v[-1],2),'min',round(min(v),2),'at rank',int(np.argmin(v))+1,'rises after min by',round(v[-1]-min(v),2))
