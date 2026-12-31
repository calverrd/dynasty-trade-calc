#!/usr/bin/env python3
"""Part S, after the score: where does the gain sit? By class left out, by player, by position left out, and rebuilt with separate code (own logistic by Newton steps). usage: RAW_DIR LAB_DIR REPO python3 stage2_redteam.py"""
import os, sys
sys.argv = ["x", "none"]; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stage2_old.py")).read(); exec(compile(src[:src.index('if WHAT == "check":')], "stage2_old.py", "exec"))
def nlr(X, y, w, C):   # the same penalized fit as scikit-learn's, solved here: min C * sum(w * logloss) + |b|^2 / 2, no penalty on the level
    if len(np.unique(y)) < 2: r = float(np.average(y, weights=w)); return lambda Z: np.full(len(Z), np.clip(r, .001, .999))
    mu, sd = X.mean(0), X.std(0) + 1e-9; A = np.c_[np.ones(len(X)), (X - mu) / sd]; b = np.zeros(A.shape[1]); D = np.diag([0.] + [1.] * X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-A @ b)); st = np.linalg.solve(C * (A * (w * p * (1 - p))[:, None]).T @ A + D + 1e-10 * np.eye(len(b)), C * A.T @ (w * (p - y)) + D @ b); b -= st
        if np.abs(st).max() < 1e-9: break
    return lambda Z: 1 / (1 + np.exp(-np.c_[np.ones(len(Z)), (Z - mu) / sd] @ b))
for tag, fit in (("scikit-learn", lr), ("separate code", nlr)):
    lr = fit
    for c in range(2011, 2024): te = (RN.yr == c).values; tr = N[N.yr != c]; RN.loc[te, "own"], RN.loc[te, "new"] = odds(tr, RN[te]), odds(tr, RN[te], "avg1.0", "pool0.3")
    e = (LL(RN.y, RN.new) - LL(RN.y, RN.own)).values; w = RN.w.values; print(f"{tag}: {np.average(e, weights=w):+.5f}")
    if tag == "scikit-learn": E = e.copy()
e, W = E, w.sum(); g = lambda m: np.average(e[m], weights=w[m])
print("each class left out:", "  ".join(f"{c} {g(RN.yr.values != c):+.4f}" for c in range(2011, 2024))); print("each position left out:", "  ".join(f"{p} {g(RN.pos.values != p):+.4f}" for p in PO)); print("rows whose answer was still open and said 5-95% by either:", f"{g(((RN.own.between(.05, .95)) | (RN.new.between(.05, .95))).values):+.4f}")
P = pd.DataFrame({"gid": RN.gid, "n": RN.n, "pos": RN.pos, "yr": RN.yr, "d": e * w / W}).groupby(["gid", "n", "pos", "yr"]).d.sum().sort_values(); print(f"players helped {int((P < 0).sum())}, hurt {int((P > 0).sum())}; the ten that help most carry {P.head(10).sum():+.4f}, the ten that hurt most {P.tail(10).sum():+.4f}; without the ten best {P.iloc[10:].sum():+.4f}")
print("  help most:", ", ".join(f"{i[1]} {i[2]} {i[3]} {v:+.4f}" for i, v in P.head(6).items())); print("  hurt most:", ", ".join(f"{i[1]} {i[2]} {i[3]} {v:+.4f}" for i, v in P.tail(6)[::-1].items()))
