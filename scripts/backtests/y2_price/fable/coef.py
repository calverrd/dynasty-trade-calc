"""The two fits a rule on B alone would freeze: price odds and the value expected a year on, each fit ONCE on all six classes of 2018-2023 (lab.py's X_, its C = 1 and its Poisson line).
  python3 -I coef.py -> out/coef.txt.  Reads rows_disagreement_test.csv (lab.py's rows); no class after 2023 is in it."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
_sys.path.insert(0, _os.path.join(_P.HERE, ".."))
import numpy as np, pandas as pd, statsmodels.api as sm, lab as Q
from sklearn.linear_model import LogisticRegression
d = pd.read_csv(_P.HERE + "/rows_disagreement_test.csv").rename(columns=dict(value_feb="feb", value_1yr="feb1")); assert d.yr.max() <= 2023 and d.yr.min() == 2018
X = Q.X_(d, "feb"); m = LogisticRegression(C=1, max_iter=5000).fit(X, d.hit.values); names = ["log(price) - 7", "RB", "WR", "TE"]; L = []
def say(s): print(s); L.append(s)
say(f"rows: {len(d)} rookies of 2018-2023, {int(d.hit.sum())} hits; price = DynastyProcess superflex value at the decision date")
say("price odds, logit = " + f"{m.intercept_[0]:+.6f} " + " ".join(f"{b:+.6f} x {n}" for b, n in zip(m.coef_[0], names)) + "   (QB is the base; L2, C = 1)")
x = np.column_stack([np.ones(len(d)), X]); g = sm.GLM(d.feb1.fillna(0).values / 1000, x, family=sm.families.Poisson()).fit().params
say("value a year on, in thousands = exp(" + f"{g[0]:+.6f} " + " ".join(f"{b:+.6f} x {n}" for b, n in zip(g[1:], names)) + ")   (off the later list = 0)")
p = m.predict_proba(X)[:, 1]; e = np.exp(x @ g) * 1000; say(f"check: mean price odds {p.mean():.4f} against a hit rate of {d.hit.mean():.4f}; expected values sum to {e.sum():.0f} against {d.feb1.fillna(0).sum():.0f} on the lists")
open(_P.HERE + "/out/coef.txt", "w").write("\n".join(L) + "\n")
