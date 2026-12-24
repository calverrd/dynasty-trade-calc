"""J65, a second read (Fable, Dec 24 2026, evening; the owner: "Look at this from every angle and try to make it better"). Classes 2011-2023, already seen; it decides nothing by itself.
No 2024-2026 class is graded: Lab(raw, 2025), and worth() is never asked for one.   python3 -I second.py RAW > out/second.txt

  W. The weight, by kind of league. It was picked on four leagues together (PLAN item 4); the rule now judges superflex and one QB apart. Each weight three ways: the site's odds with the class
     left out (the lab's own gains()), untuned odds (draft slot by position, as --checks F1), and worths and curve from classes already finished (as --checks F5, 2019-2023).
  N. A rookie with no odds (N231) is valued at the market's curve alone. Take one man's odds away at a time: where does he land?
  R. The RB odds, which Fable couldn't check for a leak (the live code isn't in a review zip): does the file lean toward a fit with the class left out, or one with every class in?
  L. locked_2024_w75.csv: the 2024 lists at 0.75 on the market, order only, for PLAN's "reported, not a bar"."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, pandas as pd
import lab as Z, jan
from sklearn.linear_model import LogisticRegression, Ridge
from stamp import stamp

raw = sys.argv[1]; print(stamp(__file__)); A = Z.Lab(raw, 2025); C = list(range(2011, 2024)); D = A.D; keep = A.P
print(f"rows: drafted QB / RB / WR / TE with model odds, classes 2011-2023 ({int((D.yr <= 2023).sum())} men); results through 2025; graded on Years 1-3 worth; % over the market's haul; 1,500 drafts a seat")

# ---- W
t = A.tier(); P2 = keep.copy(); lp = (np.log(D.pick.values) - 4.5)[:, None]
for p in Z.POS:
    for c in C:
        tr, te = ((D.pos == p) & (D.yr != c) & (D.yr <= 2023)).values, ((D.pos == p) & (D.yr == c)).values; q = np.array([LogisticRegression(C=1).fit(lp[tr], (t[tr] <= i) * 1).predict_proba(lp[te])[:, 1] for i in (0, 1, 2)]); q = np.maximum.accumulate(q); P2[te] = np.column_stack([q[0], q[1] - q[0], q[2] - q[1], 1 - q[2]])
G0 = Z.gains(A, 3, C); BASE = {k: np.mean([v[1] for v in G0[k].values()]) for k in G0}
def past(w):
    r = {}
    for k, (l, fmt, R) in Z.LEAGUES.items():
        O = A.orders(fmt); r[k] = []
        for c in range(2019, 2024):
            y5 = A.worth(l, Z.YEARS, range(2011, c - Z.YEARS + 1)); y3 = A.worth(l, 3, [c]); T = {p: A.tier_worth(y5, p) for p in Z.POS}; b = A.curve(y5, {x: o for x, o in O.items() if x < c}); o = O[c]; e = np.array([A.P[i] @ T[D.pos[i]] for i in o]); pl = np.arange(1, len(o) + 1)
            m, x = Z.sim(-pl.astype(float), Z.value(b, pl, e, w), y3[o].values, l["teams"], R); r[k].append(100 * (x - m) / BASE[k])
    return {p: float(np.mean([np.mean(r[k]) for k in ks])) for p, ks in Z.PAIRS.items()}
def row(G, p):
    v = np.array(list(Z.pair(G, p, C).values())); return f"{v.mean():+5.1f}%, one class's sd {v.std(ddof=1):4.1f}, worst class {v.min():+5.1f}, up in {int((v > 0).sum()):2d} of 13, floor {Z.floor(v):+5.1f}, 2021-2023 {v[-3:].mean():+5.1f}"
print("\nW. The weight on the market, by kind of league (0.5 was the list when this was written)")
for w in (0.5, 0.625, 0.75, 0.875):
    A.P = keep; G = Z.gains(A, 3, C, w); G5 = Z.gains(A, 5, list(range(2011, 2022)), w); pa = past(w); A.P = P2; U = Z.gains(A, 3, C, w); A.P = keep
    for p in Z.PAIRS:
        y5 = np.mean(list(Z.pair(G5, p, list(range(2011, 2022))).values()))
        print(f"  {w:5.3f} {p:9s} the site's odds {row(G, p)}; graded on Years 1-5 (11 classes) {y5:+5.1f}%\n                  untuned odds    {row(U, p)}\n                  past classes only, 2019-2023 {pa[p]:+5.1f}%")

# ---- N
print("\nN. A rookie with no odds, valued at the curve alone (the page before this read). One man's odds taken away at a time, the market's first 48, classes 2011-2023")
for k in "ABCD":
    l, fmt, R = Z.LEAGUES[k]; O = A.orders(fmt); y5 = A.worth(l, Z.YEARS, C); e = A.expected(y5, C); LO = {c: o for c, o in O.items() if c in C}; J = []; ratio = []
    for c in C:
        o = O[c]; pl = np.arange(1, len(o) + 1); m = Z.F(A.curve(y5, LO, c), pl); ev = np.maximum(e[o].values, 1.0); v = np.sqrt(m * ev); ratio += list(zip(pl, ev / m))
        for j in range(min(48, len(o))): v2 = v.copy(); v2[j] = m[j]; J.append((pl[j], pl[j] - 1 - np.argsort(np.argsort(-v2, kind="stable"), kind="stable")[j]))
    J = pd.DataFrame(J, columns=["place", "up"]); J["band"] = pd.cut(J.place, [0, 12, 24, 36, 48]); q = pd.DataFrame(ratio, columns=["place", "r"]); q["band"] = pd.cut(q.place, [0, 12, 24, 36, 48])
    print(f"  League {k}: places above his own market place (+ = up), by market place: " + ", ".join(f"{b.left + 1}-{b.right} {g.up.mean():+.1f} (as far as {g.up.max():+d})" for b, g in J.groupby("band", observed=True)) + "; our value over the curve, median: " + ", ".join(f"{b.left + 1}-{b.right} x{g.r.median():.2f}" for b, g in q.groupby("band", observed=True)))

# ---- R
o = pd.read_csv(os.path.join(HERE, "..", "prospects_v3", "live_on_b2s.csv")); r = o[(o.pos == "RB") & o.yr.between(2011, 2023) & o.pick.notna()].reset_index(drop=True)
X = np.column_stack([np.log(r.pick), r.rs.fillna(r.rs.median()) / 100, r.nf.fillna(0) * (r.pick > 100)]); X = (X - X.mean(0)) / X.std(0); y = np.log1p(r.best_two.fillna(0).values); hit = (r.best_two.fillna(0) >= 14).values
def odds(tr, te, a): s = Ridge(alpha=a).fit(X[tr], y[tr]).predict(X); return 100 * LogisticRegression(C=100).fit(s[tr, None], hit[tr]).predict_proba(s[te, None])[:, 1]
print(f"\nR. The RB odds in live_on_b2s.csv ({len(r)} RBs, 2011-2023) against my own fit of the documented form (ridge on log(1 + B2S) from log pick, reception share, Day 3 no forty; one logistic turns it into 14+ odds). Not the live code: a lean, not a match")
for a in (1, 10, 30):
    one = np.ones(len(r), bool); allin = odds(one, one, a); loo = np.zeros(len(r))
    for c in sorted(r.yr.unique()): te = (r.yr == c).values; loo[te] = odds(~te, te, a)
    f = r.p_head.values; k = pd.DataFrame(dict(yr=r.yr, d=loo - allin, e=f - allin)).groupby("yr").mean()
    print(f"  ridge {a:>2}: file to an every-class fit {np.abs(f - allin).mean():.2f} points apart, to a class-left-out fit {np.abs(f - loo).mean():.2f}; by class, the way leaving it out moves my fit against the way the file sits off the every-class fit: correlation {np.corrcoef(k.d, k.e)[0, 1]:+.2f}, same sign in {int((np.sign(k.d) == np.sign(k.e)).sum())} of {len(k)}")

# ---- L
sha = jan.lock(Z, raw, os.path.join(HERE, "locked_2024_w75.csv"), 0.75); a, b = pd.read_csv(os.path.join(HERE, "locked_2024.csv")), pd.read_csv(os.path.join(HERE, "locked_2024_w75.csv")); m = a.merge(b, on=["league", "market_place"], suffixes=("", "_75"))
print(f"\nL. locked_2024_w75.csv sha256 {sha}: order only, no result column. Against the frozen list, men in the market's first 36 move " + ", ".join(f"{k} {g[g.market_place <= 36].eval('abs(list_place - list_place_75)').mean():.1f} places on average" for k, g in m.groupby("league")))
