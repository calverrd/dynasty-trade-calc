"""Fable brief 41, part 2a, team level (A2): made-up 12-team leagues on real player seasons. See PREREGISTERED.txt.
Reads tl_rows.pkl written by tl41.py. Usage: python3 tl41_teams.py"""
import pickle, numpy as np, pandas as pd
from scipy.stats import spearmanr, rankdata
q = pickle.load(open("tl_rows.pkl", "rb")); NB = 2000; NLG = 200
POOL = {"QB": 30, "RB": 60, "WR": 72, "TE": 24}; NEED = {"QB": 2, "RB": 5, "WR": 6, "TE": 2}
rng = np.random.default_rng(41)
def lineup(vals, pos):
    """best QB, 2 RB, 2 WR, TE, 2 FLEX total for one roster (arrays of values and positions)"""
    tot = 0.0; rest = []
    for p, k in (("QB", 1), ("RB", 2), ("WR", 2), ("TE", 1)):
        v = np.sort(vals[pos == p])[::-1]; tot += v[:k].sum()
        if p != "QB": rest.extend(v[k:])
    return tot + np.sort(np.array(rest))[::-1][:2].sum()
def deal(D, tilted):
    order = rng.permutation(12); taste = rng.standard_normal(12) if tilted else np.zeros(12)
    avail = {p: list(D[D.pos == p].sort_values("ppg", ascending=False).index) for p in POOL}
    need = [dict(NEED) for _ in range(12)]; rosters = [[] for _ in range(12)]
    az = (D.age - D.age.mean()) / D.age.std()
    for rd in range(15):
        for t in (order if rd % 2 == 0 else order[::-1]):
            opts = [p for p in POOL if need[t][p] > 0 and avail[p]]
            if not opts: continue
            p = opts[rng.integers(len(opts))]
            if tilted:
                c = avail[p][:6]; i = c[int(np.argmax([taste[t] * az[j] for j in c]))]
            else: i = avail[p][0]
            avail[p].remove(i); need[t][p] -= 1; rosters[t].append(i)
    return rosters
rows = []; lab_rows = []
for s in range(2010, 2025):
    D = q[(q.season == s)].copy(); D = D[[r <= POOL[p] for r, p in zip(D.rk, D.pos)]].reset_index(drop=True)
    V = {k: D[k].values for k in ("ppg", "n1", "n2")}; V["t1"] = D.ppg.values * D.c1.values; V["t2"] = D.ppg.values * D.c2.values; pos = D.pos.values; age = D.age.values
    for mode in ("random", "tilted"):
        for _ in range(NLG):
            R = deal(D, mode == "tilted")
            T = {k: np.array([lineup(V[k][r], pos[r]) for r in R]) for k in V}
            mage = np.array([np.average(age[r], weights=V["ppg"][r]) for r in R])
            d1 = spearmanr(T["t1"], T["n1"])[0] - spearmanr(T["ppg"], T["n1"])[0]
            d2 = spearmanr(T["t2"], T["n2"])[0] - spearmanr(T["ppg"], T["n2"])[0] if s <= 2023 else np.nan
            rows.append((s, mode, spearmanr(T["t1"], T["n1"])[0], spearmanr(T["ppg"], T["n1"])[0], d1, d2, mage.std(), spearmanr(mage, T["n1"] / T["ppg"])[0]))
            if s <= 2023:
                r0, r2, rt = rankdata(-T["ppg"]), rankdata(-T["t2"]), rankdata(-T["n2"])
                for i in range(12):
                    d = r0[i] - r2[i]
                    lab_rows.append((s, mode, "down" if d <= -3 else "up" if d >= 3 else "none", rt[i] - r0[i], r0[i]))
R = pd.DataFrame(rows, columns=["season", "mode", "aged", "plain", "d1", "d2", "age_sd", "age_vs_change"]); L = pd.DataFrame(lab_rows, columns=["season", "mode", "lab", "truth_move", "r0"])
R.to_csv("tl_teams.csv", index=False)
def rg(x, col):
    m = x.groupby("season")[col].mean().dropna(); ys = list(m.index); bs = [m.loc[rng.choice(ys, len(ys))].mean() for _ in range(NB)]
    return f"{m.mean():+.3f} ({np.percentile(bs, 5):+.3f} to {np.percentile(bs, 95):+.3f}), positive in {int((m > 0).sum())} of {len(m)} seasons"
print("TEAM LEVEL, made-up 12-team leagues (200 a season and mode). Rank correlation of team order with next-season truth:")
print("timeline order minus today's order (positive = aging the roster helps)")
for mode in ("random", "tilted"):
    x = R[R["mode"] == mode]
    print(f"\n  {mode}: teams' value-weighted age differs by {x.age_sd.mean():.2f} years (sd) within a league; today's order alone {x.plain.mean():.3f}, timeline {x.aged.mean():.3f}")
    for nm, m in (("held out (base 2010-13, 2024)", (x.season <= 2013) | (x.season == 2024)), ("in-sample (base 2015-23)", x.season.between(2015, 2023)), ("all 2010-2024", x.season >= 2010)):
        print(f"    {nm:30s} 1 year: {rg(x[m], 'd1')} | 2 years: {rg(x[m & (x.season <= 2023)], 'd2')}")
    print(f"    does an older team lose more ground? rank correlation of team age with (next-season points / this season's): {x.age_vs_change.mean():+.3f}")
print("\nTHE PAGE'S LABELS (rank moves 3+ places from now to year 2 on the timeline), base 2010-2023, truth = year-2 rank minus today's rank")
for mode in ("random", "tilted"):
    x = L[L["mode"] == mode]
    for lab, word in (("down", "Aging / Window closing"), ("up", "Getting better / Rising"), ("none", "no label")):
        g = x[x.lab == lab]; ok = (g.truth_move > 0).mean() if lab == "down" else (g.truth_move < 0).mean()
        print(f"  {mode:7s} {word:24s} {len(g):6d} team-seasons ({100 * len(g) / len(x):.0f}%) | truth moved {'down' if lab != 'up' else 'up'} for {100 * ok:.0f}% | mean truth move {g.truth_move.mean():+.2f} places")
    for nm, m in (("held out 2010-13", x.season <= 2013), ("in-sample 2015-23", x.season >= 2015)):
        g = x[m]; print(f"      {nm}: labelled down, truth down {100 * (g[g.lab == 'down'].truth_move > 0).mean():.0f}% (unlabelled teams {100 * (g[g.lab == 'none'].truth_move > 0).mean():.0f}%) | labelled up, truth up {100 * (g[g.lab == 'up'].truth_move < 0).mean():.0f}% (unlabelled {100 * (g[g.lab == 'none'].truth_move < 0).mean():.0f}%)")

# ADDED AFTER THE FIRST RUN (said so in the write-up): a top team falls and a bottom team rises whatever its age, so
# compare each labelled team with unlabelled teams that hold the SAME rank today.
print("\nLABELS AGAINST UNLABELLED TEAMS AT THE SAME RANK TODAY (added after the first run)")
for mode in ("random", "tilted"):
    for nm, m in (("held out 2010-13", L.season <= 2013), ("in-sample 2015-23", L.season >= 2015)):
        x = L[(L["mode"] == mode) & m]; base = x[x.lab == "none"].groupby("r0").truth_move.agg(["mean", lambda v: (v > 0).mean(), lambda v: (v < 0).mean()]); base.columns = ["mv", "dn", "up"]
        out = []
        for lab, col, sign in (("down", "dn", 1), ("up", "up", -1)):
            g = x[(x.lab == lab) & x.r0.isin(base.index)]; b = base.loc[g.r0]
            own = (g.truth_move > 0).mean() if lab == "down" else (g.truth_move < 0).mean()
            out.append(f"labelled {lab}: truth {lab} {100 * own:.0f}% against {100 * b[col].mean():.0f}% for unlabelled teams at the same rank; mean move {g.truth_move.mean():+.2f} against {b.mv.mean():+.2f} places")
        print(f"  {mode:7s} {nm}: " + " | ".join(out))
