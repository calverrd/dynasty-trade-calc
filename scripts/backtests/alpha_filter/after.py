"""After the run, not part of the rule: the two groups at other marks and on average, the hits the filter would throw out, and each of its three lines alone. python3 after.py (from this folder)."""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0,"."); import alpha as A, numpy as np
D=A.S.load("prospects-beta.json")["pos"]["WR"]; R=[dict(zip(D["fields"],r)) for r in D["rows"]]; by={(r["yr"],r["n"]):r for r in R}
L=[r for r in A.rows() if r['ht'] and r['wt']]; y,a,base,yr=A.arrays(L); b3=np.array([r['b3'] for r in L]); pk=np.array([r['pk'] for r in L])
print('mean b3: alpha',b3[a==1].mean().round(2),'rest',b3[a==0].mean().round(2),'| sd',b3[a==1].std().round(2),b3[a==0].std().round(2))
for m in (8,10,12,13,14,15,16,18): print(m,'alpha',int((b3[a==1]>=m).sum()),'of',int(a.sum()),f"{(b3[a==1]>=m).mean():.0%}",'rest',int((b3[a==0]>=m).sum()),'of',int((a==0).sum()),f"{(b3[a==0]>=m).mean():.0%}")
for q,n in ((pk<=32,'1-32'),((pk>32)&(pk<=105),'33-105'),(pk>105,'106+')): print(n,'mean b3',b3[(a==1)&q].mean().round(2),b3[(a==0)&q].mean().round(2),' >=12:',int((b3[(a==1)&q]>=12).sum()),int((b3[(a==0)&q]>=12).sum()))
print('hits, the rest:',[(r['n'],r['yr'],r['pk'],r['ht'],r['wt'],r['b3']) for r in L if r['hit'] and not A.alpha(r['ht'],r['wt'])])
# which line does it: 
for n,f in (("5'11+",lambda h,w:h>=71),('195+',lambda h,w:w>=195),('BMI 26+',lambda h,w:703*w/h**2>=26)): z=np.array([f(r['ht'],r['wt']) for r in L]); print(n,'fails',int((~z).sum()),'men,',int(y[~z].sum()),'hits, 2.0 said',base[~z].sum().round(1))
