"""Shared pieces for the projection labs: the live recipe (build_proj.py fit / predict_ppr) and the Sleeper join."""
import os as _os  # paths: LAB_DIR = this lab's working files, RAW_DIR = the downloads (stack_lab/README.md)
_HERE=_os.path.dirname(_os.path.abspath(__file__)); LAB=_os.environ.get('LAB_DIR',_os.path.expanduser('~/dec22_lab')); RAW_=_os.environ.get('RAW_DIR',_os.path.expanduser('~/dec22_raw')); REPO_=_os.path.dirname(_os.path.dirname(_os.path.dirname(_HERE)))
import pickle, numpy as np, pandas as pd, warnings
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings('ignore')
POS=['QB','RB','WR','TE']; BLEND={"QB":0.6,"RB":0.25,"WR":0.3,"TE":0.45}
def frame(p=(LAB+'/frame.pkl')):
    d=pickle.load(open(p,'rb')); return d
def fit(tr,te,feats,y):
    r=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=50.0))
    h=HistGradientBoostingRegressor(max_depth=4,learning_rate=0.04,max_iter=300,min_samples_leaf=40,l2_regularization=5.0,random_state=42)
    r.fit(tr[feats],tr[y]); h.fit(tr[feats],tr[y]); return 0.5*r.predict(te[feats])+0.5*h.predict(te[feats])
def predict_ppr(trn,tst,d):
    F,FC,FT=d['F'],d['F_COMP'],d['F_TIER']; out=pd.Series(np.nan,index=tst.index)
    for p in POS:
        te=tst.position==p
        if not te.any(): continue
        if p=='TE':
            fe=F+FC+['isQB','isRB','isWR']
            out[te]=fit(trn,tst[te],fe,'c_rec')+fit(trn.assign(c_rushrest=trn.ppr-trn.c_rec),tst[te],fe,'c_rushrest')
        else:
            out[te]=fit(trn[trn.position==p],tst[te],F+(FT if p=='RB' else []),'ppr')
    return out.clip(lower=0)
