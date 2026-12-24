"""J65, a look back (owner, Dec 24: "Was wondering about Marvin Harrison's above nabers"): two men at one position whom our odds and the price order differently, both in the market's first 36. Who gave more in Years 1-3?
Classes 2011-2023, already seen; it decides nothing.   python3 -I pairs.py RAW > out/pairs.txt"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H)]
import lab as Z, numpy as np, pandas as pd
A=Z.Lab(sys.argv[1],2025); D=A.D
for k in ('A','C'):
    l,f,_=Z.LEAGUES[k]; O=A.orders(f); y5=A.worth(l,5,range(2011,2024)); y3=A.worth(l,3,range(2011,2024)); C=range(2011,2024); e=A.expected(y5,C); LO={c:o for c,o in O.items() if c<=2023}; r=[]
    for c in C:
        o=O[c][:36]; b=A.curve(y5,LO,c); v=Z.value(b,np.arange(1,len(o)+1),e[o].values)
        for i in range(len(o)):
            for j in range(i+1,len(o)):
                p,q=o[i],o[j]     # the price has p first
                if D.pos[p]!=D.pos[q] or e[q]<=e[p]: continue
                d=y3[q]-y3[p]     # >0: our man was better
                r.append((c,D.pos[p],v[j]>v[i],d,c>=2019,j-i,D.name[p],D.name[q]))
    r=pd.DataFrame(r,columns=['c','pos','ours_on_list','d','real','gap','price','ours'])
    def s(q): 
        w=(q.d>0).sum(); L=(q.d<0).sum(); return f'n {len(q)}: our man better {w}, theirs {L}, even {len(q)-w-L} ({100*w/max(1,w+L):.0f}% of the decided); mean {q.d.mean():+.0f}, classes ours ahead {int((q.groupby("c").d.mean()>0).sum())}/{q.c.nunique()}'
    print('League',k,'same position, our odds and the price disagree, both in the market\'s first 36'); print('  all   ',s(r)); print('  WR    ',s(r[r.pos=='WR'])); print('  real prices 2019-23',s(r[r.real])); print('  the list sided with us   ',s(r[r.ours_on_list])); print('  the list sided with price',s(r[~r.ours_on_list])); print('  ... and real prices       ',s(r[~r.ours_on_list&r.real]), '| WR', s(r[~r.ours_on_list&r.real&(r.pos=='WR')]))
