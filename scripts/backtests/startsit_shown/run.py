#!/usr/bin/env python3
"""PLAN.md. usage (SL, REPO, RAW_DIR, LAB_DIR, PYTHONPATH as in proj_dec28):  run.py make SEASON   the shown number for one season -> ~/proj_lab/startsit/<season>.pkl; scores nothing
                                                                              run.py run           the test, from those files (seconds)
                                                                              run.py self          the made-up test only"""
import os, sys
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.expanduser("~/proj_lab/startsit"); GO = sys.argv[1:]
NOW = {"same": 9.6, "qbqb": 11.2, "mixed": 9.6, "qbx": 9.8}; CAP = {"same": 70, "qbqb": 70, "mixed": 70, "qbx": 83}   # index.html muCall today (NUMBERS N142)
NAME = {"same": "RB / WR / TE, same position", "qbqb": "QB with QB", "mixed": "RB / WR / TE, mixed", "qbx": "a QB with another position"}
FLOOR = {"QB": 12, "RB": 6, "WR": 6, "TE": 6}; TRAIN = [2022, 2023, 2024, 2025]; L = []
say = lambda t="": (print(t, flush=True), L.append(str(t)))


def make(S):
    sys.path.insert(0, os.path.join(HERE, "..", "proj_dec28")); sys.argv = [sys.argv[0], "check"]
    import export_cons as X
    G, F = X.rows(); assert G.onfield.all(), "a player who wasn't on the field"; ln = X.LINE; FN = ["sl", "oursf", "gap", "has_ours"] + ln + F + X.TC.NEW; FE0 = ["sl", "oursf", "gap", "has_ours"] + ln + F + X.CONS
    Z = X.season(G, S, FN, FE0, FN + X.CONS); X.as_built(Z); assert not ((Z.season == 2026) & (Z.week > 15)).any()
    os.makedirs(D, exist_ok=True); Z[["season", "week", "sid", "position", "sl", "live", "built", "ppr"]].reset_index(drop=True).to_pickle(f"{D}/{S}.pkl"); print("made", S, len(Z))


def pairs(Z, low=False):
    """One row a pair. low: the pairs with at least one player under the floor (both at 1+) in place of the main population."""
    out = []; ok = Z.built >= Z.position.map(FLOOR); Z = Z.assign(ok=ok)[ok | (low & (Z.built >= 1))]
    for (s, w), g in Z.groupby(["season", "week"]):
        v, y, p, k = g.built.values, g.ppr.values, g.position.values, g.ok.values; i, j = np.triu_indices(len(g), 1); m = (y[i] != y[j]) & (v[i] != v[j]) & (~(k[i] & k[j]) if low else True); i, j = i[m], j[m]
        q = (p[i] == "QB").astype(int) + (p[j] == "QB"); kind = np.where(q == 2, "qbqb", np.where(q == 1, "qbx", np.where(p[i] == p[j], "same", "mixed")))
        out.append(pd.DataFrame({"s": s, "w": w, "kind": kind, "pos": np.where(p[i] == p[j], p[i], "x"), "gap": np.abs(v[i] - v[j]), "win": ((v[i] - v[j]) * (y[i] - y[j]) > 0)}))
    return pd.concat(out, ignore_index=True)


ll = lambda gap, win, d: -np.log(np.clip(np.where(win, norm.cdf(gap / d), norm.sf(gap / d)), 1e-12, 1))
fit = lambda q: float(minimize_scalar(lambda d: ll(q.gap.values, q.win.values, d).mean(), bounds=(4, 30), method="bounded", options=dict(xatol=.005)).x)


def boot(q, d, level):
    W = pd.DataFrame(dict(s=q.s, w=q.w, d=d, n=1.0)).groupby(["s", "w"])[["d", "n"]].sum().values; v = W[np.random.default_rng(28).integers(0, len(W), (3000, len(W)))].sum(1); r = v[:, 0] / v[:, 1]
    return np.percentile(r, [50 - level / 2, 50 + level / 2])


def self_test():
    r = np.random.default_rng(1); gap = r.exponential(4, 200000); win = r.random(200000) < norm.cdf(gap / 12.5); q = pd.DataFrame(dict(gap=gap, win=win)); d = fit(q)
    assert abs(d - 12.5) < .3, d; assert ll(gap, win, 9.6).mean() > ll(gap, win, d).mean() < ll(gap, win, 16).mean(); print(f"self-test: made with divisor 12.5, fit gives {d:.2f}; 9.6 and 16 both lose")
    Z = pd.DataFrame([("QB", 20, 25.), ("QB", 14, 10.), ("RB", 12, 5.), ("RB", 9, 8.), ("WR", 9, 3.), ("TE", 5, 9.), ("QB", 11, 1.), ("WR", 7, 3.)], columns=["position", "built", "ppr"], index=[0, 0, 1, 1, 2, 2, 3, 3]).assign(season=2022, week=1); a = pairs(Z)
    # 6 over the floor = 15 pairs, less RB 9 / WR 9 (same projection) and the two WRs (same points)
    assert len(a) == 13 and a.kind.value_counts().to_dict() == {"qbx": 8, "mixed": 3, "qbqb": 1, "same": 1}, a.kind.value_counts().to_dict(); assert not a.win[a.kind == "same"].any() and a.win[a.kind == "qbqb"].all() and a.gap[a.kind == "qbqb"].item() == 6
    b = pairs(Z, low=True); assert len(b) == 13, len(b); assert len(pairs(pd.concat([Z, Z.assign(week=2)]))) == 26; print("self-test: pairs, kinds, floors, ties and weeks as counted by hand")


def run():
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True); self_test(); Z = pd.concat([pd.read_pickle(f"{D}/{S}.pkl") for S in TRAIN + [2026]]); assert not ((Z.season == 2026) & (Z.week > 15)).any() and sorted(Z.season.unique()) == TRAIN + [2026]
    P = pairs(Z); A, V = P[P.s <= 2025], P[P.s == 2026]
    say(f"# Start / sit odds on the shown number as built; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; both projected 6+ (QB 12+), both on the field, ties out; full PPR, no weather step")
    say(f"2022-2025: {int((Z.season <= 2025).sum())} player-games, {len(A)} pairs, {A.groupby(['s', 'w']).ngroups} season-weeks | 2026 Weeks 1-15 (a used veto): {int((Z.season == 2026).sum())} player-games, {len(V)} pairs")
    new, cap = {}, {}
    say("\n## B. The divisors: today's against one fit on the other three seasons, log loss, no cap")
    for k in NOW:
        a, v = A[A.kind == k].reset_index(drop=True), V[V.kind == k]; f = {S: fit(a[a.s != S]) for S in TRAIN}; full = round(fit(a), 1); own = {S: fit(a[a.s == S]) for S in TRAIN}
        d = ll(a.gap.values, a.win.values, a.s.map(f).values) - ll(a.gap.values, a.win.values, NOW[k]); lo, hi = boot(a, d, 98.75); by = pd.Series(d).groupby(a.s).mean(); dv = (ll(v.gap.values, v.win.values, full) - ll(v.gap.values, v.win.values, NOW[k])).mean()
        near = a.gap.values < NOW[k] * norm.ppf(.63); dn = d[near].mean(); real = abs(full - NOW[k]) >= .05; ok = real and hi < 0 and (by < 0).sum() >= 3 and dv <= 0 and dn <= 0; new[k] = full if ok else NOW[k]
        say(f"{NAME[k]}: {len(a)} pairs; today {NOW[k]}, fit {full} (season left out: " + ", ".join(f"{f[S]:.1f}" for S in TRAIN) + "; each season alone: " + ", ".join(f"{own[S]:.1f}" for S in TRAIN) + f"; 2026 alone {fit(v):.1f})")
        say(f"   log loss {ll(a.gap.values, a.win.values, NOW[k]).mean():.5f} today, difference {d.mean():+.5f} [98.75% {lo:+.5f}, {hi:+.5f}] (point difference; range by bootstrap over season-weeks), lower in {int((by < 0).sum())} of 4; 2026 Weeks 1-15 {dv:+.5f} ({len(v)} pairs); on the {int(near.sum())} pairs under today's 63% line {dn:+.5f} -> "
            + (f"CHANGES to {full}" if ok else "today's stays" + ("" if real else ": nothing to test, the fit is today's")))
    say("\n## A. The cap, on those divisors: the chance shown against the share won, 5 points at a time")
    for k in NOW:
        a, v = A[A.kind == k], V[V.kind == k]; g99 = float(a.gap.quantile(.99)); c = int(5 * np.floor(20 * norm.cdf(g99 / new[k]))); bad, few = [], 0
        x, xv = 100 * norm.cdf(a.gap / new[k]), 100 * norm.cdf(v.gap / new[k]); c0 = c; c = min([c] + [b for b in range(70, c, 5) if ((x >= b) & (x < b + 5)).sum() < 500])
        say(f"{NAME[k]}: 1% of pairs are {g99:.1f}+ points apart; the rule's cap {c}" + (f" ({c0}, but the bucket from {c}% has under 500 pairs)" if c < c0 else "") + f", today's {CAP[k]}")
        for b in range(50, 100, 5):
            m = (x >= b) & (x < b + 5)
            if not m.any(): continue
            s_, w_ = x[m].mean(), 100 * a.win[m].mean(); judged = 70 <= b < c; off = judged and abs(s_ - w_) > 3; bad.append(b) if off else None
            say(f"   {b}-{b + 5}%: shown {s_:.1f}, won {w_:.1f} ({int(m.sum())} pairs)" + ("  OFF BY MORE THAN 3" if off else "" if judged else "  (not judged)"))
        m = (xv >= 70) & (xv < c); dv = abs(xv[m].mean() - 100 * v.win[m].mean()) if m.any() else np.nan; changes = int((x > CAP[k]).sum()); past = x >= c; wp = 100 * a.win[past].mean() if past.any() else np.nan; ok = c > CAP[k] and not bad and dv <= 5 and changes > 0 and wp >= c - 3; cap[k] = c if ok else CAP[k]
        say(f"   2026 Weeks 1-15, 70% to {c}%: shown {xv[m].mean():.1f}, won {100 * v.win[m].mean():.1f} ({int(m.sum())} pairs)" if m.any() else "   2026 Weeks 1-15: no pair past 70%")
        say(f"   past {c}%, 2022-2025: won {wp:.1f} ({int(past.sum())} pairs)" + ("  UNDER THE CAP BY MORE THAN 3" if wp < c - 3 else ""))
        say(f"   -> " + (f"cap {CAP[k]} becomes {c}; {changes} of {len(a)} pairs read a higher %" if ok else f"today's cap {CAP[k]} stays"))
    say(f"\n## What ships if the owner pushes it: divisors {new}, caps {cap}")
    say("\n## Also printed, deciding nothing")
    B = [(0, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 99)]
    for lab, q in [("same position, all four", A[A.kind.isin(["same", "qbqb"])])] + [(p, A[A.pos == p]) for p in FLOOR] + [("mixed RB / WR / TE", A[A.kind == "mixed"]), ("a QB with another position", A[A.kind == "qbx"])]:
        say(f"{lab} ({len(q)} pairs), share won by gap: " + ", ".join(f"{lo}{f'-{hi}' if hi < 99 else '+'}: {100 * q.win[(q.gap >= lo) & (q.gap < hi)].mean():.1f}% ({int(((q.gap >= lo) & (q.gap < hi)).sum())})" for lo, hi in B))
    W = pairs(Z[Z.season <= 2025], low=True); say(f"pairs with someone under the floor ({len(W)}): " + "; ".join(f"{NAME[k]} shown {100 * norm.cdf(q.gap / new[k]).mean():.1f}, won {100 * q.win.mean():.1f} ({len(q)})" for k, q in W.groupby("kind")))
    word = lambda x: np.digitize(np.round(x), [54, 58, 63]); say("calls that change word: " + ", ".join(f"{NAME[k]} {100 * (word(100 * norm.cdf(q.gap / new[k])) != word(100 * norm.cdf(q.gap / NOW[k]))).mean():.1f}%" for k, q in A.groupby("kind")))
    open(os.path.join(HERE, "out", "run.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": make(int(GO[1])) if GO[:1] == ["make"] else run() if GO == ["run"] else self_test() if GO == ["self"] else sys.exit(__doc__)
