"""A bug check, not a test with a pass rule (Dec 24, after the first review): classes already seen, numbers already frozen. What the page did with a player the averages file leaves out
('page': his market spot, as if the drafts said nothing) against the lab's rule and the page's fix ('fix': passed over by every finished draft). usage: lab_gap.py"""
import os, sys; HERE=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x','none']; sys.path.insert(0,HERE)
import warnings; warnings.filterwarnings('ignore')
src=open(HERE+'/lab_adp.py').read(); exec(src[:src.index("if mode=='dev'")])
f,al,sl,a,s,k=2,5.63,.141,9.01,.077,1.08
def make(it,rule):
    z=[]
    for i in it:
        n=i['n']; cnt=np.array([sum(q['pick'].get(p,0)>0 for q in i['p']) for p in i['o']]) if n else np.zeros(len(i['o'])); out=cnt<max(2,.05*n)
        w=np.full(len(i['o']),n/(n+k)); 
        if n<3: w[:]=0
        lg=i['lg'].copy()
        if rule=='page': w[out]=0
        if rule=='fix': lg[out]=np.log(1.25*np.median([q['T'] for q in i['p']])) if n else 0
        x=np.exp(w*lg+(1-w)*np.log(i['rk']+al)) if n else i['rk']+al
        z.append((i['id'],i['T'],np.maximum(x+w*a,.2),i['rk'],i['pick'],np.sqrt(w*s*s+(1-w)*sl*sl)))
    return Bunch(z)
tot=[]
for y in range(2021,2026):
    it=build(y); R={r:make(it,r).run(f,0,1,True)[2] for r in('lab','page','fix')}; Y=R['lab'][1]==1; n=np.array([i['n'] for i in it])[R['lab'][2]]; Q={r:loss(R[r][0],Y) for r in R}
    g=Q['page']-Q['fix']; lo,hi=boot(g,R['lab'][2],len(it)); tot.append(g.mean())
    print(y,len(it),*[f"{r} {Q[r].mean():.4f}" for r in Q],f"| page minus fix {g.mean():+.4f} [{lo:+.4f},{hi:+.4f}] | drafts in hand 3-20: {g[(n>=3)&(n<=20)].mean():+.4f}  21+: {g[n>20].mean():+.4f}")
print('mean',np.mean(tot))
