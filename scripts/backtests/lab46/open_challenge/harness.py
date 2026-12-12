"""Grading harness for the open B2S challenge. The same file grades your models and, at the end, the lockbox.

    python3 harness.py my_model.py WR          # development grade (classes 2011-2020), your model vs the shipped one
    python3 harness.py my_model.py ALL         # all four positions
    (builder only) python3 harness.py my_model.py ALL --lockbox lockbox_b2s.csv

Your model file must define:

    def predict(train, test, college, teams, pos):
        '''train: players.csv rows for the training classes (b2s filled in); test: rows to predict (b2s blank or
        hidden); college: college_seasons.csv (all players, pre-draft seasons only); teams: college_teams.csv;
        pos: "WR" / "RB" / "TE" / "QB". Return one predicted B2S per test row (a numpy array, same order).'''

Everything the model learns (tuning, feature selection, scaling) must happen inside predict() from `train` alone.
Allowed packages: numpy, pandas, scipy, scikit-learn (no network, nothing else installed). Two CPU cores.
"""
import importlib.util, os, sys, time
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = (2011, 2020)
WALK_FROM = 2015
B = 5000
SHIPPED_COLS = {"WR": ["lr", "breakout_score_pct", "early_breakout_flag"], "RB": ["lp", "rb_rec_share_final"],
                "TE": ["lp", "te_rec_yd_share_final"], "QB": ["lp", "qb_rush_share"]}


def shipped_predict(train, test, college, teams, pos):
    """The site's projection today (scripts/predraft/b2s_proj.py): ridge alpha 1 on standardised inputs, training
    medians fill blanks, floored at 0. WR: log(slot among WRs + 2), Breakout Score percentile, early breakout;
    RB: log(pick), final-season reception share; TE: log(pick), final-season receiving-yard share; QB: log(pick),
    rushing share."""
    def X(d):
        d = d.copy()
        d["lr"] = np.log(d.slot_in_pos.astype(float) + 2)
        d["lp"] = np.log(d.pick.astype(float))
        return d[SHIPPED_COLS[pos]].astype(float).values
    a, b = X(train), X(test)
    med = np.nanmedian(a, 0)
    a, b = np.where(np.isnan(a), med, a), np.where(np.isnan(b), med, b)
    mu, sd = a.mean(0), a.std(0) + 1e-9
    m = Ridge(alpha=1.0).fit((a - mu) / sd, train.b2s.values)
    return np.maximum(m.predict((b - mu) / sd), 0)


def held_out(P, fn, college, teams, pos, classes, walk=False):
    out = pd.Series(np.nan, index=P.index)
    for c in classes:
        te = P.draft_class == c
        tr = (P.draft_class < c) if walk else (P.draft_class != c)
        tr &= P.b2s.notna()
        test = P[te].copy(); test["b2s"] = np.nan
        out[te] = np.maximum(np.asarray(fn(P[tr].copy(), test, college, teams, pos), float), 0)
    return out


def within_rank(P, p):
    v = [spearmanr(g.b2s, p[g.index])[0] for _, g in P.groupby("draft_class") if len(g) >= 5 and p[g.index].std() > 0]
    return float(np.mean(v))


def change(P, base, new, rng):
    """change in mean squared error (new - base), with ranges from resampling whole draft classes"""
    se = pd.DataFrame({"c": P.draft_class, "b": (base - P.b2s) ** 2, "n": (new - P.b2s) ** 2}).dropna()
    per, cnt = se.groupby("c")[["b", "n"]].sum(), se.groupby("c").size()
    cl = per.index.values
    draws = []
    for _ in range(B):
        s = rng.choice(cl, len(cl), replace=True)
        draws.append((per.loc[s, "n"].sum() - per.loc[s, "b"].sum()) / cnt.loc[s].sum())
    q = np.percentile(draws, [5, 95, 99.375])
    return (per.n.sum() - per.b.sum()) / cnt.sum(), q, int((per.n < per.b).sum()), len(cl)


def grade(P, fn, college, teams, pos, classes, label):
    rng = np.random.default_rng(46)
    t0 = time.time()
    s0, new = held_out(P, shipped_predict, college, teams, pos, classes), held_out(P, fn, college, teams, pos, classes)
    wf = [c for c in classes if c >= WALK_FROM]
    s0w, neww = held_out(P, shipped_predict, college, teams, pos, wf, True), held_out(P, fn, college, teams, pos, wf, True)
    k = P.draft_class.isin(classes) & P.b2s.notna()
    Q = P[k]
    d, q, better, n = change(Q, s0[k], new[k], rng)
    kw = P.draft_class.isin(wf) & P.b2s.notna()
    dw, qw, bw, nw = change(P[kw], s0w[kw], neww[kw], rng)
    mse = lambda p: float(np.mean((p[k] - Q.b2s) ** 2))
    print(f"{pos} {label}: {k.sum()} players, classes {min(classes)}-{max(classes)} each held out")
    print(f"   shipped: MSE {mse(s0):.3f}, MAE {np.mean(np.abs(s0[k] - Q.b2s)):.2f}, within-class rank {within_rank(Q, s0[k]):.3f}")
    print(f"   yours:   MSE {mse(new):.3f}, MAE {np.mean(np.abs(new[k] - Q.b2s)):.2f}, within-class rank {within_rank(Q, new[k]):.3f}")
    print(f"   change in MSE {d:+.3f} (90% {q[0]:+.3f} to {q[1]:+.3f}; 99.375th pct {q[2]:+.3f}), better in {better} of {n} classes")
    print(f"   walk-forward {min(wf)}-{max(wf)} (earlier classes only): change {dw:+.3f} (90% {qw[0]:+.3f} to {qw[1]:+.3f}), better in {bw} of {nw}"
          f"   [{time.time() - t0:.0f}s]")
    return new


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    which = ["WR", "RB", "TE", "QB"] if sys.argv[2].upper() == "ALL" else [sys.argv[2].upper()]
    P = pd.read_csv(os.path.join(HERE, "players.csv"))
    college = pd.read_csv(os.path.join(HERE, "college_seasons.csv"))
    teams = pd.read_csv(os.path.join(HERE, "college_teams.csv"))
    lock = None
    if "--lockbox" in sys.argv:
        L = pd.read_csv(sys.argv[sys.argv.index("--lockbox") + 1])
        lock = P.player_id.isin(L.player_id)
        P = P.set_index("player_id"); P.loc[L.player_id.values, "b2s"] = L.b2s.values; P = P.reset_index()
    for pos in which:
        Pp = P[(P.pos == pos)].reset_index(drop=True)
        if lock is None:
            grade(Pp[Pp.draft_class.between(*DEV)].reset_index(drop=True), m.predict, college, teams, pos, list(range(DEV[0], DEV[1] + 1)), "development")
        else:
            # one look: fit on 2011-2020, predict 2021-2023 unseen; then every class 2011-2023 held out
            tr = Pp[Pp.draft_class.between(*DEV) & Pp.b2s.notna()]
            lb = Pp[Pp.draft_class.between(2021, 2023) & Pp.b2s.notna()]
            hid = lb.copy(); hid["b2s"] = np.nan
            a = shipped_predict(tr, hid, college, teams, pos); b = np.maximum(np.asarray(m.predict(tr.copy(), hid, college, teams, pos), float), 0)
            y = lb.b2s.values
            print(f"{pos} LOCKBOX (fit 2011-2020, {len(lb)} players 2021-2023 unseen): shipped MSE {np.mean((a - y) ** 2):.3f}, "
                  f"yours {np.mean((b - y) ** 2):.3f}, change {np.mean((b - y) ** 2) - np.mean((a - y) ** 2):+.3f}")
            grade(Pp[Pp.draft_class.between(2011, 2023) & Pp.b2s.notna()].reset_index(drop=True), m.predict, college, teams, pos, list(range(2011, 2024)), "all settled")
