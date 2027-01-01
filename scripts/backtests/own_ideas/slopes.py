"""Reading for J135: the in-sample slope of the shipped prospect odds at each mark. No form is picked from it."""
import sys,os,numpy as np,warnings; warnings.filterwarnings('ignore')
import os; B=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),""); sys.path[:0]=[B+"own_ideas"]; sys.argv=sys.argv[:1]
import lab as X
from sklearn.linear_model import LogisticRegression as LR
D=X.prospects()
for p,A in D.items():
    ks=X.L.SIX[p] if p!='QB' else [1,8,16,20,24]; P=X.form(p,A,A,ks); o=[]
    for j,k in enumerate(ks):
        y=(A.best_two.values>=k-1e-9)*1; m=LR(C=1e6).fit(X.lgt(P[:,j])[:,None],y); o.append(f"{k}:{m.coef_[0,0]:.2f}")
    print(p,'in-sample slope of the shipped form',' '.join(o), 'input sd', np.nanstd(np.stack(A.X.values),0).round(2), 'corr', np.round(np.corrcoef(np.nan_to_num(np.stack(A.X.values)).T)[0],2))
