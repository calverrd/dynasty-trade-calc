import json, re, sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
R=sys.argv[1]
d=json.load(open(f"{R}/data/predraft-te.json")); df=pd.DataFrame([dict(zip(d["fields"],r)) for r in d["rows"] if r[1]<=2023]); assert df.yr.max()<=2023
ll=lambda y,p:-(y*np.log(np.clip(p,1e-6,1-1e-6))+(1-y)*np.log(1-np.clip(p,1e-6,1-1e-6)))
def run(y,cap,fill,keep=None):
    yrs=df.yr.values; p=np.full(len(df),np.nan); k=np.ones(len(df),bool) if keep is None else keep
    for c in np.unique(yrs):
        tr=(yrs!=c)&k; te=(yrs==c)&k
        if te.sum()==0: continue
        wm=df.loc[tr,"wt"].median(); mm=df.loc[tr,"ms"].median() if fill=="median" else 0.0
        def mk(s):
            cols=[np.log(s.pk.values.astype(float)),np.maximum(0,s.wt.fillna(wm).values-258)]
            if cap=="cap": cols.append(s.ms.fillna(mm).clip(upper=.22).values)
            if cap=="capflag": cols+= [s.ms.fillna(mm).clip(upper=.22).values, s.ms.isna().values*1.]
            if cap=="flagonly": cols.append(s.ms.isna().values*1.)
            return np.column_stack(cols)
        A,B=mk(df[tr]),mk(df[te]); mu=A.mean(0); sd=np.where(A.std(0)==0,1,A.std(0))
        p[te]=LogisticRegression(C=.3,max_iter=2000).fit((A-mu)/sd,y[tr].astype(int)).predict_proba((B-mu)/sd)[:,1]
    return p
miss=df.ms.isna().values
print("TEs",len(df),"| share missing:",int(miss.sum()),"| missing-share TEs who hit 12+ ever:",int(df.safe[miss].sum()),"of",int(df.safe.sum()),"| 17+ ever:",int(df.up[miss].sum()),"of",int(df.up.sum()))
print("missing by class:",df[miss].groupby("yr").size().to_dict())
print("missing-share TEs: mean pick %.0f vs %.0f for the rest"%(df.pk[miss].mean(),df.pk[~miss].mean()))
for lbl,y in (("12+ ever",df.safe.values),("17+ ever",df.up.values)):
    b=run(y,None,"median")
    for name,cap,fill,keep in (("cap, missing->median (as live)","cap","median",None),("cap, missing->0","cap","zero",None),("cap + missing flag","capflag","median",None),("missing flag only, no share","flagonly","median",None),("cap, TEs with a share only","cap","median",~miss)):
        if keep is None: p1=run(y,cap,fill); dd=ll(y,p1)-ll(y,b); m=np.ones(len(y),bool)
        else: b2=run(y,None,"median",keep); p1=run(y,cap,fill,keep); m=keep; dd=(ll(y,p1)-ll(y,b2))[m]
        cl=pd.Series(dd).groupby(df.yr.values[m]).mean()
        print(f"  {lbl} | {name:34s}: {dd.mean():+.4f}  better in {(cl<0).sum()}/{len(cl)} classes")
# which players carry the 17+ gain
y=df.up.values; b=run(y,None,"median"); p1=run(y,"cap","median"); dd=ll(y,p1)-ll(y,b); o=np.argsort(dd)
print("17+ ever, live form: total gain %.4f; without its best three %.4f; best three:"%(dd.mean(),dd[o[3:]].mean()),[(df.n.iloc[i],int(df.yr.iloc[i]),round(dd[i],3),int(y[i])) for i in o[:3]])
