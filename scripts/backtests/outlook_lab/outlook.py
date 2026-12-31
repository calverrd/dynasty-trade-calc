#!/usr/bin/env python3
"""Outlook lab: a player forecast 1, 2 and 3 seasons out. The plan and the pass rules are PLAN.md, filed with this script
before the first scored run.

usage: python3 -I outlook.py REPO RAW_DIR            # the scored run (prints everything; writes nothing)
       python3 -I outlook.py REPO RAW_DIR --look5     # PLAN.md revision 1: two-part odds
       python3 -I outlook.py REPO RAW_DIR --selftest # made-up careers only: no real season is read or scored
RAW_DIR: nflverse stats_1999.csv .. stats_2025.csv (weekly player stats) and players.csv.

Lab 53's rows, leagues, lineup and rank correlation are run from its own file (scripts/backtests/lab53/l53.py), not copied; the
odds use scripts/age/nextyear_lib.py and build_sell_table.py."""
import json, math, os, sys, tempfile, time, warnings

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore", category=FutureWarning)
ROOT, RAW = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); SELF = "--selftest" in sys.argv
sys.path.insert(0, os.path.join(ROOT, "scripts", "age"))
import nextyear_lib as NL        # noqa: E402
import build_sell_table as BST   # noqa: E402

POS4 = ("QB", "RB", "WR", "TE")
FITN = {"QB": 45, "RB": 90, "WR": 108, "TE": 36}   # fit rows: 1.5 x lab 53's league pools (no source: about a 12-team league's rosters)
UNDRAFTED = 263                                    # one past the last pick of today's draft (no source)
ALPHAS = (1.0, 10.0, 100.0, 1000.0)                # ridge strength, chosen by season folds inside each training set
LP0 = math.log(64)                                 # log pick measured from pick 64, so a stage's flag reads at the end of Round 2
MARK = {"QB": 16.0, "RB": 12.0, "WR": 12.0, "TE": 12.0}   # NUMBERS N145 (QB) and N146
WF0 = 2004                                         # lab 53's walk-forward start: five training seasons
K = 4                                              # looks (PLAN.md); the range is two-sided 90% / K
NB = 5000
LO, HI = 100 * 0.10 / K / 2, 100 * (1 - 0.10 / K / 2)
COLS = ["ppg", "gshare", "prevf", "vetnoprev", "ag1", "ag2", "ppgxage", "st0", "st1", "st23", "lpE", "lpM", "lpL"]
LONG = NL.COLS + ["gshare", "st0", "st1", "st23", "lpE", "lpM", "lpL"]


# ---------------- lab 53's own code ----------------
def lab53(raw):
    """Lab 53's constants, rows (`q`, `ss`) and league functions, executed from its file on `raw`."""
    src = open(os.path.join(ROOT, "scripts", "backtests", "lab53", "l53.py")).read()
    cut = lambda a, b: src[src.index(a):src.index(b)]
    G = {"__name__": "l53_part"}; keep = sys.argv; sys.argv = ["l53.py", ROOT, raw]
    try:
        exec(cut("import sys, json", "# ---------------- curves"), G)
        exec(cut("def rc(a, b)", 'print("\\nPLAYER LEVEL'), G)
        exec(cut("rng = np.random.default_rng(41)", 'TL = ["S"'), G)
    finally:
        sys.argv = keep
    return G


# ---------------- inputs ----------------
def add_inputs(ss, q, raw):
    """`q` with everything the forecast may read: nothing after the row's own season."""
    fr = []
    for y in range(1999, 2026):
        d = pd.read_csv(f"{raw}/stats_{y}.csv", low_memory=False, usecols=["player_id", "season", "season_type", "position",
                        "passing_first_downs", "rushing_first_downs", "receiving_first_downs"])
        fr.append(d[(d.season_type == "REG") & d.position.isin(POS4)])
    w = pd.concat(fr).fillna({"passing_first_downs": 0, "rushing_first_downs": 0, "receiving_first_downs": 0})
    fd = w.groupby(["player_id", "season"])[["passing_first_downs", "rushing_first_downs", "receiving_first_downs"]].sum()
    q = q.join(fd, on=["player_id", "season"])
    q["fdpg"] = (q.rushing_first_downs + q.receiving_first_downs + np.where(q.pos == "QB", q.passing_first_downs, 0)) / q.gp
    pl = pd.read_csv(f"{raw}/players.csv", low_memory=False).dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id")
    q = q.join(pl[["rookie_season", "draft_pick"]], on="player_id")
    q["exp"] = q.season - q.rookie_season
    pick = q.draft_pick.fillna(UNDRAFTED); pick = np.where(q.draft_pick.notna(), np.minimum(pick, UNDRAFTED - 1), UNDRAFTED)
    q["lp"] = np.log(np.maximum(pick, 1)) - LP0
    q["gshare"] = np.minimum(q.gp / np.where(q.season >= 2021, 17, 16), 1.0)
    ok = ss[ss.gp >= 8]; P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
    q["prev"] = [P.get((p, s - 1), np.nan) for p, s in zip(q.player_id, q.season)]
    q["n3"] = [P.get((p, s + 3), 0.0) for p, s in zip(q.player_id, q.season)]
    return stages(q)


def stages(q):
    q["prevf"] = q.prev.fillna(q.ppg); q["noprev"] = q.prev.isna().astype(float)
    q["vetnoprev"] = ((q.exp > 0) & q.prev.isna()).astype(float)
    q["st0"] = (q.exp == 0).astype(float); q["st1"] = (q.exp == 1).astype(float); q["st23"] = q.exp.isin([2, 3]).astype(float)
    q["lpE"] = q.lp * (q.exp <= 1); q["lpM"] = q.lp * q.exp.isin([2, 3]); q["lpL"] = q.lp * (q.exp >= 4)
    return q


# ---------------- the forecast ----------------
def spline(x, k):
    a, b, c = k; p = lambda v: np.maximum(v, 0.0) ** 3
    return (p(x - a) - p(x - b) * (c - a) / (c - b) + p(x - c) * (b - a) / (c - b)) / (c - a) ** 2


class Outlook:
    """Ridge on the inputs above for one position and one distance; the strength picked by season folds in the training rows."""
    def __init__(self, tr, y, extra=()):
        self.k = np.percentile(tr.age, [10, 50, 90]); self.m = (tr.ppg.mean(), tr.age.mean()); self.cols = COLS + list(extra)
        X = self.raw(tr); self.mu, self.sd = X.mean(0), X.std(0) + 1e-9; Z = (X - self.mu) / self.sd; y = np.asarray(y, float)
        f = tr.season.values % 5; best = None
        for a in ALPHAS:
            e = 0.0
            for g in np.unique(f):
                m = f != g
                if m.sum() < 20 or not (~m).any(): continue
                b, c = self.solve(Z[m], y[m], a); e += ((Z[~m] @ b + c - y[~m]) ** 2).sum()
            if best is None or e < best[0]: best = (e, a)
        self.alpha = best[1]; self.b, self.c = self.solve(Z, y, self.alpha)

    @staticmethod
    def solve(Z, y, a):
        zm, ym = Z.mean(0), y.mean(); A = Z - zm
        b = np.linalg.solve(A.T @ A + a * np.eye(Z.shape[1]), A.T @ (y - ym)); return b, ym - zm @ b

    def raw(self, D):
        d = D.assign(ag1=D.age, ag2=spline(D.age.values, self.k), ppgxage=(D.ppg - self.m[0]) * (D.age - self.m[1]))
        return d[self.cols].values.astype(float)

    def predict(self, D):
        return np.maximum((self.raw(D) - self.mu) / self.sd @ self.b + self.c, 0.0)


def forecast(q, h, extra=(), walk=True, last=2025, only=None):
    """Held-out forecasts for every row of `q`: walk-forward (fits on outcomes known at the end of the base season) or one
    base season left out. NaN where there aren't enough earlier seasons."""
    out = np.full(len(q), np.nan); y = q[f"n{h}"].values; fit_ok = q.fit.values & (q.season.values <= last - h); fits = {}
    for s in sorted(q.season.unique()):
        if (walk and s < WF0) or (only is not None and s not in only): continue
        for pos in POS4:
            pm = (q.pos == pos).values; te = pm & (q.season == s).values
            tr = pm & fit_ok & ((q.season.values <= s - h) if walk else (q.season.values != s))
            if tr.sum() < 60 or not te.any(): continue
            M = Outlook(q[tr], y[tr], extra); out[te] = M.predict(q[te]); fits[(s, pos)] = M
    return out, fits


# ---------------- summaries ----------------
def season_range(m, seed=53):
    """Mean over seasons of a per-season difference, and its range from season resamples (two-sided 90% / K)."""
    v = m.dropna().values; r = np.random.default_rng(seed); bs = v[r.integers(0, len(v), (NB, len(v)))].mean(1)
    return float(v.mean()), float(np.percentile(bs, LO)), float(np.percentile(bs, HI)), int((v > 0).sum()), len(v)


def show(t):
    return f"{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}], better in {t[3]} of {t[4]}"


def rows_for(G, raw):
    q = add_inputs(G["ss"], G["q"].copy(), raw).reset_index(drop=True)
    q["fit"] = [r <= FITN[p] for r, p in zip(q.rk, q.pos)]
    q["pool"] = [r <= G["POOL"][p] for r, p in zip(q.rk, q.pos)]
    ci, C = G["ci"], G["CUR"]
    q["S1"] = q.ppg.values * np.array([ci(C, p, a) for p, a in zip(q.pos, q.a)])
    q["S2"] = q.ppg.values * np.array([ci(C, p, a) * ci(C, p, a + 1) for p, a in zip(q.pos, q.a)])
    return q


def all_forecasts(q):
    fits = {}
    for h in (1, 2, 3):
        q[f"O{h}"], fits[h] = forecast(q, h)
        if h < 3:
            q[f"OF{h}"], fits[f"F{h}"] = forecast(q, h, ("fdpg",))
            q[f"Ox{h}"], _ = forecast(q, h, walk=False); q[f"OFx{h}"], _ = forecast(q, h, ("fdpg",), walk=False)
    return fits


def teams(G, q, bases, nlg=None):
    """Lab 53's leagues in lab 53's order (its random stream), every forecast scored on the same rosters."""
    keys = ["ppg", "n1", "n2", "S1", "S2", "O1", "O2", "OF1", "OF2", "Ox1", "Ox2", "OFx1", "OFx2"]; rc = G["rc"]; rows, lab = [], []
    for s in bases:
        D = q[q.season == s]; D = D[D.pool].reset_index(drop=True); M = np.nan_to_num(D[keys].values.astype(float)); pos = D.pos.values
        have = {k: D[k].notna().all() for k in keys}; col = {k: i for i, k in enumerate(keys)}
        for mode in ("random", "tilted"):
            for _ in range(nlg or G["NLG"]):
                Rs = G["deal"](D, mode == "tilted"); T = np.array([G["lineup_all"](M[r], pos[r]) for r in Rs]); g = lambda k: T[:, col[k]]
                two = s <= 2023; o = dict(s=s, mode=mode, P_1=rc(g("ppg"), g("n1")), P_2=rc(g("ppg"), g("n2")) if two else np.nan)
                for c in ("S", "O", "OF", "Ox", "OFx"):
                    o[c + "_1"] = rc(g(c + "1"), g("n1")) if have[c + "1"] else np.nan
                    o[c + "_2"] = rc(g(c + "2"), g("n2")) if two and have[c + "2"] else np.nan
                    if two and have[c + "2"] and c in ("S", "O"):
                        r0, r2, rt = rankdata(-g("ppg")), rankdata(-g(c + "2")), rankdata(-g("n2"))
                        lab += [(s, mode, c, "down" if r0[i] - r2[i] <= -3 else "up" if r0[i] - r2[i] >= 3 else "none", rt[i] - r0[i], r0[i]) for i in range(12)]
                rows.append(o)
    return pd.DataFrame(rows), pd.DataFrame(lab, columns=["s", "mode", "curve", "lab", "mv", "r0"])


def diff(R, mode, a, b, yrs):
    x = R[(R["mode"] == mode) & R.s.isin(list(yrs))]; return season_range((x[a] - x[b]).groupby(x.s).mean())


def order(G, q, a, b, y, yrs):
    """Single players (lab 53's top N): the order within a position, `a` minus `b`, averaged over positions then seasons."""
    o = []
    for (s, p), g in q[q.top & q.season.isin(list(yrs))].groupby(["season", "pos"]):
        if len(g) >= 8: o.append((s, p, G["rc"](g[a], g[y]) - G["rc"](g[b], g[y])))
    o = pd.DataFrame(o, columns=["s", "pos", "d"]); return season_range(o.groupby("s").d.mean()), o.groupby("pos").d.mean()


def sq(q, a, b, y, yrs):
    g = q[q.top & q.season.isin(list(yrs))]; d = (g[a] - g[y]) ** 2 - (g[b] - g[y]) ** 2
    return season_range(-d.groupby(g.season).mean()), d.groupby(g.pos).mean()


# ---------------- odds (looks 3 and 4) ----------------
def odds_rows(raw, h, last=2025):
    weeks = pd.concat([pd.read_csv(f"{raw}/stats_{y}.csv", low_memory=False, usecols=lambda c: c in NL.WEEK_COLS) for y in range(1999, last + 1)])
    pl = pd.read_csv(f"{raw}/players.csv", low_memory=False); info = pl.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id")
    out = []
    for pos in POS4:
        ss = NL.season_table(weeks, pl, pos); B = NL.base_rows(ss, MARK[pos], 2000, last - h); ok = ss[ss.gp >= NL.MIN_GAMES]
        P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
        B["y"] = [int(P.get((p, s + h), 0.0) >= MARK[pos]) for p, s in zip(B.player_id, B.season)]; B["pos"] = pos
        B = B.join(info[["rookie_season", "draft_pick"]], on="player_id"); B["exp"] = B.season - B.rookie_season
        pk = np.where(B.draft_pick.notna(), np.minimum(B.draft_pick.fillna(1), UNDRAFTED - 1), UNDRAFTED); B["lp"] = np.log(np.maximum(pk, 1)) - LP0
        B["gshare"] = np.minimum(B.gp / np.where(B.season >= 2021, 17, 16), 1.0); B["prev0"] = B.prev; B = stages(B); out.append(B)
    return pd.concat(out).reset_index(drop=True)


def odds_fold(B, h, ship):
    """Walk-forward odds for every base season from 2004: the baseline (table, or the share for QB), short and long."""
    for c in ("p0", "ps", "pl"): B[c] = np.nan
    for s in range(WF0, int(B.season.max()) + 1):
        for pos in POS4:
            tr = B[(B.pos == pos) & (B.season <= s - h)]; m = (B.pos == pos) & (B.season == s); te = B[m]
            if not len(te) or tr.y.nunique() < 2: continue
            if pos == "QB": p0 = np.full(len(te), tr.y.mean())
            else:
                T, _, _ = BST.build(tr, ship[pos]); band = [sum(a >= x for x in T["ages"]) for a in te.age]
                cell = [T["top" if v >= T["med"] else "bot"][i] for v, i in zip(te.ppg, band)]; p0 = np.array([(k + 1) / (n + 2) for k, n in cell])
            B.loc[m, "p0"] = p0; B.loc[m, "ps"] = NL.predict(NL.fit(tr, NL.COLS, 1.0), te); B.loc[m, "pl"] = NL.predict(NL.fit(tr, LONG, 1.0), te)
    return B[B.p0.notna()].reset_index(drop=True)


def slope(p, y):
    z = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6))); m = LogisticRegression(C=1e6, max_iter=4000).fit(z.reshape(-1, 1), y)
    return float(m.coef_[0][0])


# ---------------- the scored run ----------------
def main():
    t0 = time.time(); G = lab53(RAW); q = rows_for(G, RAW); fits = all_forecasts(q); BASES = list(G["BASES"])
    print(f"OUTLOOK LAB. Population: 8+ game QB / RB / WR / TE player-seasons, base 1999-2024 (n {len(q)}); fit rows {int(q.fit.sum())}. Target: PPR PPG 1 / 2 / 3")
    print("seasons later, 0 under 8 games. Statistic: full-sample means over base seasons; ranges are 5,000 season resamples, two-sided 90% / 4 looks.")
    R, L = teams(G, q, BASES); wf1, wf2 = range(WF0, 2025), range(WF0, 2024); held1 = [s for s in wf1 if s <= 2013 or s == 2024]; held2 = [s for s in held1 if s <= 2023]
    a1, a2 = diff(R, "tilted", "S_1", "P_1", G["HELD"])[0], diff(R, "tilted", "S_2", "P_2", [s for s in G["HELD"] if s <= 2023])[0]
    print(f"\nSTEP 0. Lab 53's S - P on its held-out seasons, tilted: {a1:+.3f} (1 year, its printout +0.155), {a2:+.3f} (2 years, +0.306)")
    if abs(a1 - 0.155) > 0.0006 or abs(a2 - 0.306) > 0.0006: sys.exit("STEP 0 FAILED: these are not lab 53's leagues")

    print("\nLOOK 1. O against the shipped curve S, team order in lab 53's leagues (rank correlation with truth), walk-forward")
    for mode in ("tilted", "random"):
        x = R[(R["mode"] == mode) & R.s.isin(list(wf1))]
        print(f"  {mode}: today's order {x.P_1.mean():.3f} / {x.P_2.mean():.3f}, S {x.S_1.mean():.3f} / {x.S_2.mean():.3f}, O {x.O_1.mean():.3f} / {x.O_2.mean():.3f} (1 / 2 years; base {WF0}-2024 / -2023)")
    t1, t2 = diff(R, "tilted", "O_1", "S_1", wf1), diff(R, "tilted", "O_2", "S_2", wf2); r1, r2 = diff(R, "random", "O_1", "S_1", wf1), diff(R, "random", "O_2", "S_2", wf2)
    h1, h2 = diff(R, "tilted", "O_1", "S_1", held1), diff(R, "tilted", "O_2", "S_2", held2)
    (o1, op1), (o2, op2) = order(G, q, "O1", "S1", "n1", wf1), order(G, q, "O2", "S2", "n2", wf2)
    print(f"  O - S  tilted: 1 year {show(t1)} | 2 years {show(t2)}\n         random: 1 year {show(r1)} | 2 years {show(r2)}")
    print(f"         tilted, S's held-out seasons only: 1 year {show(h1)} | 2 years {show(h2)}")
    print(f"  single players, order within position, O - S: 1 year {show(o1)} | 2 years {show(o2)}")
    print("    by position, 1 / 2 years: " + ", ".join(f"{p} {op1[p]:+.3f} / {op2[p]:+.3f}" for p in POS4))
    rule = {"tilted 1 year, range above 0": t1[0] > 0 and t1[1] > 0, "random 1 year": r1[0] >= 0, "tilted 2 years": t2[0] >= 0, "held-out seasons": h1[0] > 0 and h2[0] > 0, "single players": o1[0] > 0 and o2[0] > 0}
    print("  RULE: " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in rule.items()) + f" -> {'PASS' if all(rule.values()) else 'no'}")
    x1, x2 = diff(R, "tilted", "Ox_1", "S_1", BASES), diff(R, "tilted", "Ox_2", "S_2", [s for s in BASES if s <= 2023])
    print(f"  (reported) one season left out, base 1999-2024: tilted 1 year {show(x1)} | 2 years {show(x2)}")

    print("\nLOOK 2. First downs per game added (OF) against O, walk-forward")
    f1, f2 = diff(R, "tilted", "OF_1", "O_1", wf1), diff(R, "tilted", "OF_2", "O_2", wf2); (e1, _), (e2, _) = sq(q, "OF1", "O1", "n1", wf1), sq(q, "OF2", "O2", "n2", wf2)
    print(f"  tilted: 1 year {show(f1)} | 2 years {show(f2)}\n  single players, squared error saved: 1 year {show(e1)} | 2 years {show(e2)}")
    print(f"  RULE -> {'PASS' if f1[0] > 0 and f1[1] > 0 and e1[0] > 0 and e2[0] > 0 else 'no'}")
    y1 = diff(R, "tilted", "OFx_1", "Ox_1", BASES); print(f"  (reported) one season left out: tilted 1 year {show(y1)}")

    print("\nREPORTED. Single players (lab 53's top 24 / 36 / 48 / 18), root mean squared error in PPG, walk-forward: S / O")
    g1, g2 = q[q.top & q.season.isin(list(wf1))], q[q.top & q.season.isin(list(wf2))]; rm = lambda g, a, y: math.sqrt(((g[a] - g[y]) ** 2).mean())
    for nm, m in [(p, lambda g, p=p: g.pos == p) for p in POS4] + [("all", lambda g: g.pos != "")] + [("24 and under", lambda g: g.a <= 24), ("25-28", lambda g: g.a.between(25, 28)), ("29 and over", lambda g: g.a >= 29)]:
        a, b = g1[m(g1)], g2[m(g2)]
        print(f"  {nm:13s} 1 year {rm(a, 'S1', 'n1'):.2f} / {rm(a, 'O1', 'n1'):.2f} (n {len(a)}), said {a.S1.mean():.1f} / {a.O1.mean():.1f}, was {a.n1.mean():.1f} | 2 years {rm(b, 'S2', 'n2'):.2f} / {rm(b, 'O2', 'n2'):.2f} (n {len(b)}), said {b.S2.mean():.1f} / {b.O2.mean():.1f}, was {b.n2.mean():.1f}")
    print("\nREPORTED. The timeline's badges (3+ places by year 2), tilted leagues, base 2004-2023: right / unlabelled teams at the same rank")
    for c in ("S", "O"):
        x = L[(L["mode"] == "tilted") & (L.curve == c) & L.s.isin(list(wf2))]; base = x[x.lab == "none"].groupby("r0").mv.agg([lambda v: (v > 0).mean(), lambda v: (v < 0).mean()]); base.columns = ["dn", "up"]
        out = []
        for lb, cb in (("down", "dn"), ("up", "up")):
            g = x[(x.lab == lb) & x.r0.isin(base.index)]; own = (g.mv > 0).mean() if lb == "down" else (g.mv < 0).mean(); out.append(f"{lb} {100 * len(g) / len(x):.0f}% of teams, {100 * own:.0f}% / {100 * base.loc[g.r0][cb].mean():.0f}%")
        print(f"  {c}: " + "; ".join(out))
    print("\nREPORTED. What the fits lean on (base 2024's fits, PPG per 1 standard deviation; strength)")
    for h in (1, 2, 3):
        s = 2024
        for p in POS4: M = fits[h][(s, p)]; print(f"  {h} yr {p} (ridge {M.alpha:g}): " + ", ".join(f"{c} {b:+.2f}" for c, b in zip(M.cols, M.b)))

    ship = json.load(open(f"{ROOT}/data/age-curves.json"))["sell"]["table"]; B = {h: odds_fold(odds_rows(RAW, h), h, ship) for h in (2, 3)}
    print("\nLOOKS 3 AND 4. Odds a current starter is one again: 12+ PPG RB / WR (PPR), 12+ TE (1.5 a catch), 16+ QB (6-point passing TDs), 8+ games; walk-forward from base 2004")
    D = {}
    for h in (2, 3):
        b = B[h]; D[h] = (NL.season_diff_range(b, b.ps.values, b.p0.values, K, NB), NL.season_diff_range(b, b.pl.values, b.ps.values, K, NB))
        print(f"  {h} years (n {len(b)}, {b.y.mean():.0%} did): log loss baseline {NL.logloss(b.p0, b.y):.4f}, short {NL.logloss(b.ps, b.y):.4f}, long {NL.logloss(b.pl, b.y):.4f}")
        for nm, d in (("short - baseline", D[h][0]), ("long - short", D[h][1])): print(f"    {nm}: {d[0]:+.4f} [{d[1]:+.4f}, {d[2]:+.4f}], better in {d[3]} of {d[4]}")
        print("    by position, short - baseline / long - short: " + ", ".join(f"{p} {NL.logloss(g.ps, g.y) - NL.logloss(g.p0, g.y):+.4f} / {NL.logloss(g.pl, g.y) - NL.logloss(g.ps, g.y):+.4f} (n {len(g)}, {g.y.mean():.0%})" for p, g in b.groupby("pos")))
        for c in ("ps", "pl"):
            f = pd.qcut(b[c], 5, labels=False, duplicates="drop"); print(f"    {'short' if c == 'ps' else 'long '} said / did by fifth: " + ", ".join(f"{100 * g[c].mean():.0f} / {100 * g.y.mean():.0f}" for _, g in b.groupby(f)) + f"; slope {slope(b[c].values, b.y.values):.2f}")
    b = B[2]; pos_ok = all(NL.logloss(g.ps, g.y) <= NL.logloss(g.p0, g.y) for _, g in b.groupby("pos")); f = pd.qcut(b.ps, 5, labels=False, duplicates="drop"); gs = [g for _, g in b.groupby(f)]
    cal = 0.8 <= slope(b.ps.values, b.y.values) <= 1.25 and all(abs(100 * (g.ps.mean() - g.y.mean())) <= 5 for g in (gs[0], gs[-1]))
    r3 = {"2 years, range below 0": D[2][0][2] < 0, "every position": pos_ok, "3 years": D[3][0][0] < 0, "calibration": cal}
    print("  LOOK 3 RULE (short against the baseline): " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in r3.items()) + f" -> {'PASS' if all(r3.values()) else 'no'}")
    r4 = {"2 years, range below 0": D[2][1][2] < 0, "3 years": D[3][1][0] < 0}
    print("  LOOK 4 RULE (long against short): " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in r4.items()) + f" -> {'PASS' if all(r4.values()) else 'no'}")
    print(f"\n{time.time() - t0:.0f} seconds")


# ---------------- look 5 (PLAN.md, revision 1): plays x starter if he plays ----------------
K5 = 5
CORE2 = ["ppg", "ag1", "ag2", "prevf", "vetnoprev"]
MORE2 = ["gshare", "st0", "st1", "st23", "lpE", "lpM", "lpL"]
WTS = (0.0, 0.1, 0.3, 1.0)


def odds_all(raw, h, last=2025):
    """Every rostered player's rows (not only current starters), with whether he played 8+ games and was a starter h seasons on."""
    weeks = pd.concat([pd.read_csv(f"{raw}/stats_{y}.csv", low_memory=False, usecols=lambda c: c in NL.WEEK_COLS) for y in range(1999, last + 1)])
    pl = pd.read_csv(f"{raw}/players.csv", low_memory=False); info = pl.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id")
    out = []
    for pos in POS4:
        ss = NL.season_table(weeks, pl, pos); ok = ss[ss.gp >= NL.MIN_GAMES]; P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
        B = ok[ok.season.between(2000, last - h) & ok.age.notna()].copy(); B["pos"] = pos
        B = B[B.groupby("season").ppg.rank(ascending=False, method="first") <= FITN[pos]].reset_index(drop=True)
        then = [P.get((p, s + h)) for p, s in zip(B.player_id, B.season)]
        B["play"] = [int(v is not None) for v in then]; B["y"] = [int(v is not None and v >= MARK[pos]) for v in then]
        B["prev"] = [P.get((p, s - 1), np.nan) for p, s in zip(B.player_id, B.season)]
        B = B.join(info[["rookie_season", "draft_pick"]], on="player_id"); B["exp"] = B.season - B.rookie_season
        pk = np.where(B.draft_pick.notna(), np.minimum(B.draft_pick.fillna(1), UNDRAFTED - 1), UNDRAFTED); B["lp"] = np.log(np.maximum(pk, 1)) - LP0
        B["gshare"] = np.minimum(B.gp / np.where(B.season >= 2021, 17, 16), 1.0); out.append(stages(B))
    return pd.concat(out).reset_index(drop=True)


class Part:
    """One logistic: the core inputs, and the extra ones at the weight that did best in season folds of the training rows."""
    def __init__(self, tr, y, more=True):
        self.k = np.percentile(tr.age, [10, 50, 90]); X = self.raw(tr); self.mu, self.sd = X.mean(0), X.std(0) + 1e-9; Z = (X - self.mu) / self.sd
        y = np.asarray(y); f = tr.season.values % 5; best = None
        for w in (WTS if more else (0.0,)):
            e = 0.0
            for g in np.unique(f):
                m = f != g
                if len(np.unique(y[m])) < 2: continue
                p = self.fit(Z[m], y[m], w).predict_proba(self.wt(Z[~m], w))[:, 1]; e += NL.logloss(p, y[~m]) * (~m).sum()
            if best is None or e < best[0] - 1e-9: best = (e, w)
        self.w = best[1]; self.m = self.fit(Z, y, self.w)

    def raw(self, D): return D.assign(ag1=D.age, ag2=spline(D.age.values, self.k))[CORE2 + MORE2].values.astype(float)
    @staticmethod
    def wt(Z, w): return np.hstack([Z[:, :len(CORE2)], Z[:, len(CORE2):] * w])
    def fit(self, Z, y, w): return LogisticRegression(C=1.0, max_iter=4000).fit(self.wt(Z, w), y)
    def predict(self, D): return self.m.predict_proba(self.wt((self.raw(D) - self.mu) / self.sd, self.w))[:, 1]


def two_part(B, h, only=None):
    for c in ("p0", "pa", "pb", "p5"): B[c] = np.nan
    W = []
    for s in range(WF0, int(B.season.max()) + 1):
        if only is not None and s not in only: continue
        for pos in POS4:
            tr = B[(B.pos == pos) & (B.season <= s - h)]; m = (B.pos == pos) & (B.season == s); te = B[m]
            if not len(te) or len(tr) < 60 or tr.y.nunique() < 2: continue
            f0 = NL.fit(tr.assign(x_ppg=tr.ppg), ["x_ppg", "age"], 1.0); B.loc[m, "p0"] = NL.predict(f0, te.assign(x_ppg=te.ppg))
            a = Part(tr, tr.play.values); t2 = tr[tr.play == 1]; b = Part(t2, t2.y.values); W.append((s, pos, a.w, b.w))
            B.loc[m, "pa"] = a.predict(te); B.loc[m, "pb"] = b.predict(te); B.loc[m, "p5"] = B.loc[m, "pa"] * B.loc[m, "pb"]
    return B[B.p5.notna()].reset_index(drop=True), pd.DataFrame(W, columns=["s", "pos", "wa", "wb"])


def look5():
    ship = json.load(open(f"{ROOT}/data/age-curves.json"))["sell"]["table"]; D, cal = {}, {}
    print("LOOK 5 (PLAN.md, revision 1). Two-part starter odds. Population: 8+ games, top 45 QB / 90 RB / 108 WR / 36 TE by PPG; walk-forward, base 2004 on.")
    print("Outcome: 12+ RB / WR (PPR), 12+ TE (1.5 a catch), 16+ QB (6-point passing TDs), 8+ games, that many seasons later. Log loss, full sample; ranges: 5,000 season resamples, two-sided 90% / 5.")
    for h in (2, 3):
        b, W = two_part(odds_all(RAW, h), h); d = NL.season_diff_range(b, b.p5.values, b.p0.values, K5, NB); posd = {p: NL.logloss(g.p5, g.y) - NL.logloss(g.p0, g.y) for p, g in b.groupby("pos")}
        f = pd.qcut(b.p5, 5, labels=False, duplicates="drop"); fifths = [(100 * g.p5.mean(), 100 * g.y.mean(), len(g)) for _, g in b.groupby(f)]; top = b[b.p5 >= b.p5.quantile(.9)]; sl = slope(b.p5.values, b.y.values)
        D[h], cal[h] = (d, posd), (sl, fifths, (100 * top.p5.mean(), 100 * top.y.mean()))
        print(f"\n  {h} years (n {len(b)}, {b.y.mean():.0%} did, {b.play.mean():.0%} played): log loss PPG + age {NL.logloss(b.p0, b.y):.4f}, two-part {NL.logloss(b.p5, b.y):.4f}")
        print(f"    two-part - baseline {d[0]:+.4f} [{d[1]:+.4f}, {d[2]:+.4f}], better in {d[3]} of {d[4]} | " + ", ".join(f"{p} {v:+.4f}" for p, v in posd.items()))
        print("    said / did by fifth: " + ", ".join(f"{a:.0f} / {c:.0f}" for a, c, _ in fifths) + f"; top tenth {cal[h][2][0]:.0f} / {cal[h][2][1]:.0f}; slope {sl:.2f}")
        print(f"    parts, said / did: plays {b.pa.mean():.0%} / {b.play.mean():.0%}; starter if he plays {b[b.play == 1].pb.mean():.0%} / {b[b.play == 1].y.mean():.0%}")
        for nm, m in (("24 and under", b.age < 25), ("25-28", (b.age >= 25) & (b.age < 29)), ("29 and over", b.age >= 29), ("not a starter now", b.ppg < b.pos.map(MARK)), ("starter now", b.ppg >= b.pos.map(MARK))):
            g = b[m]; print(f"      {nm:18s} said {g.p5.mean():.0%}, did {g.y.mean():.0%} (n {len(g)}); log loss {NL.logloss(g.p5, g.y):.4f} against {NL.logloss(g.p0, g.y):.4f}")
        print("    weight of the extra inputs, share of fits at 0 / 0.1 / 0.3 / 1: plays " + " / ".join(f"{(W.wa == w).mean():.0%}" for w in WTS) + "; starter " + " / ".join(f"{(W.wb == w).mean():.0%}" for w in WTS))
        c = odds_fold(odds_rows(RAW, h), h, ship).merge(b[["player_id", "season", "p5"]], on=["player_id", "season"], how="left"); miss = int(c.p5.isna().sum()); c = c[c.p5.notna()]
        ff = pd.qcut(c.p5, 5, labels=False); t5 = c[ff == 4]; e = NL.season_diff_range(c.reset_index(drop=True), c.p5.values, c.ps.values, K5, NB)
        D[(h, "now")] = (NL.logloss(c.p5, c.y), NL.logloss(c.ps, c.y), 100 * t5.p5.mean(), 100 * t5.y.mean())
        print(f"    current starters (look 3's rows, n {len(c)}, {miss} outside the pool): two-part {D[(h, 'now')][0]:.4f}, look 3's form {D[(h, 'now')][1]:.4f}; {e[0]:+.4f} [{e[1]:+.4f}, {e[2]:+.4f}]; top fifth said {D[(h, 'now')][2]:.0f}, did {D[(h, 'now')][3]:.0f}")
    r = {"2 years, range below 0": D[2][0][2] < 0, "3 years": D[3][0][0] < 0, "every position at 2": all(v <= 0 for v in D[2][1].values()),
         "calibration": all(0.8 <= cal[h][0] <= 1.25 and all(abs(a - c) <= 5 for a, c, _ in cal[h][1]) for h in (2, 3)) and abs(cal[2][2][0] - cal[2][2][1]) <= 5,
         "current starters": D[(2, "now")][0] <= D[(2, "now")][1] and abs(D[(2, "now")][2] - D[(2, "now")][3]) <= 5}
    print("\n  LOOK 5 RULE: " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in r.items()) + f" -> {'PASS' if all(r.values()) else 'no'}")


# ---------------- self-test on made-up careers ----------------
def fake(raw, kind, seed=7, n_new=(9, 24, 30, 10)):
    """27 seasons of made-up careers. 'curve': next PPG is this PPG x the shipped curve and nothing else matters.
    'talent': a lasting talent level, noisy seasons, and draft slot tells about it."""
    r = np.random.default_rng(seed); cur = json.load(open(f"{ROOT}/data/age-curves.json"))["ageCurves"]["table"]; pid = 0; P, W = [], []
    base = {"QB": 14, "RB": 8, "WR": 8, "TE": 6}
    for start in range(1988, 2026):
        for pos, k in zip(POS4, n_new):
            for _ in range(k):
                pid += 1; i = f"00-{pid:07d}"; age0 = 21.5 + 2 * r.random(); tal = r.normal(); pick = int(np.clip(np.exp(4.2 - 0.9 * tal + r.normal(0, .6)), 1, 300))
                P.append((i, f"{start - int(age0)}-{r.integers(1, 9):02d}-{r.integers(1, 28):02d}", start, np.nan if pick > 262 else pick)); lv = base[pos] * np.exp(0.45 * tal); ppg = lv
                for s in range(start, 2026):
                    a = int(age0 + s - start); c = cur[pos][int(np.clip(a - cur["start"], 0, len(cur[pos]) - 1))]
                    if kind == "curve": ppg = ppg if s == start else ppg * (c + r.normal(0, .12) + .12)
                    else: ppg = lv * (1 - 0.06 * max(0, a - 27)) * np.exp(r.normal(0, .25))
                    if ppg < 1.5 or r.random() < 0.04: break
                    if s < 1999: continue
                    g = int(r.integers(6, 17)); pts = np.maximum(r.normal(ppg, 2, g), 0)
                    W += [(i, f"P{pid}", pos, s, w + 1, "REG", x, x / 3, x * 4, x * 3, 1.0 if pos == "QB" else 0.0, 5.0 if pos == "QB" else 0, x / 6, x / 5) for w, x in enumerate(pts)]
    cols = ["player_id", "player_display_name", "position", "season", "week", "season_type", "fantasy_points_ppr", "receptions", "receiving_yards", "rushing_yards", "passing_tds", "passing_first_downs", "rushing_first_downs", "receiving_first_downs"]
    W = pd.DataFrame(W, columns=cols)
    for y, g in W.groupby("season"): g.to_csv(f"{raw}/stats_{y}.csv", index=False)
    pd.DataFrame(P, columns=["gsis_id", "birth_date", "rookie_season", "draft_pick"]).to_csv(f"{raw}/players.csv", index=False)


def selftest():
    ok = []
    def t(name, cond, note=""): ok.append(bool(cond)); print(("ok   " if cond else "FAIL ") + name + (f"  ({note})" if note else ""))
    with tempfile.TemporaryDirectory() as top:
        res = {}
        for kind in ("curve", "talent"):
            raw = os.path.join(top, kind); os.mkdir(raw); fake(raw, kind); G = lab53(raw); q = rows_for(G, raw); all_forecasts(q); R, _ = teams(G, q, range(2006, 2024), 30)
            res[kind] = (diff(R, "tilted", "O_1", "S_1", range(2006, 2024)), diff(R, "random", "O_1", "S_1", range(2006, 2024)), order(G, q, "O1", "S1", "n1", range(2006, 2024))[0]); res[kind + "q"] = q; res[kind + "raw"] = raw
        t("a world made by the curve: O doesn't beat it", res["curve"][0][0] < 0.02 and res["curve"][2][0] < 0.02, f"tilted {res['curve'][0][0]:+.3f}, players {res['curve'][2][0]:+.3f}")
        t("a world with lasting talent: O does", res["talent"][1][1] > 0 and res["talent"][2][1] > 0, f"random {show(res['talent'][1])}; players {show(res['talent'][2])}")
        # nothing after the base season may reach its forecast: spoil every later season and compare
        raw = res["talentraw"]; q0 = res["talentq"]; S = 2012; bad = os.path.join(top, "spoiled"); os.mkdir(bad); r = np.random.default_rng(1)
        for y in range(1999, 2026):
            d = pd.read_csv(f"{raw}/stats_{y}.csv")
            if y > S:
                for c in ("fantasy_points_ppr", "rushing_first_downs", "receiving_first_downs", "passing_first_downs"): d[c] = d[c] * r.random(len(d)) * 3
                d = d[r.random(len(d)) < 0.8]
            d.to_csv(f"{bad}/stats_{y}.csv", index=False)
        os.link(f"{raw}/players.csv", f"{bad}/players.csv"); q1 = rows_for(lab53(bad), bad); same = True
        for h in (1, 2, 3):
            for ex in ((), ("fdpg",)):
                a, b = forecast(q0, h, ex, only=[S])[0], forecast(q1, h, ex, only=[S])[0]; ka = q0.season == S; kb = q1.season == S
                same &= np.allclose(pd.Series(a[ka], q0.player_id[ka]).sort_index(), pd.Series(b[kb], q1.player_id[kb]).sort_index()) and ka.sum() > 100
        t("spoiling every season after 2012 leaves 2012's forecasts exactly alone", same)
        a, b = forecast(q0, 1, only=[2016])[0], forecast(q1, 1, only=[2016])[0]; t("and it does change 2016's (the check can fail)", not np.allclose(np.nanmean(a), np.nanmean(b)))
        o0 = odds_fold(odds_rows(raw, 2), 2, json.load(open(f"{ROOT}/data/age-curves.json"))["sell"]["table"]); o1 = odds_fold(odds_rows(bad, 2), 2, json.load(open(f"{ROOT}/data/age-curves.json"))["sell"]["table"]); eq = True
        for c in ("p0", "ps", "pl"):
            x, y = o0[o0.season == S].set_index("player_id")[c].sort_index(), o1[o1.season == S].set_index("player_id")[c].sort_index(); eq &= len(x) > 20 and np.allclose(x, y)
        t("the same for the 2-year odds, all three forms", eq)
        m = o0.merge(q0[["player_id", "season", "n2"]], on=["player_id", "season"]); w = m[m.pos.isin(["RB", "WR"])]; t("the 2-year outcome is the season two years on", ((w.n2 >= 12).astype(int) == w.y).all() and len(w) > 200, f"n {len(w)}")
        t("a coin-flip outcome gives no edge", abs(shuffled(q0)) < 0.06, f"{shuffled(q0):+.3f}")
        z0, z1 = odds_all(raw, 2), odds_all(bad, 2); u0, u1 = two_part(z0, 2, [S])[0], two_part(z1, 2, [S])[0]
        x, y = u0.set_index("player_id").p5.sort_index(), u1.set_index("player_id").p5.sort_index(); t("look 5: later seasons never reach 2012's odds", len(x) > 100 and np.allclose(x, y), f"n {len(x)}")
        u, W = two_part(odds_all(raw, 2), 2, range(2010, 2022)); f = pd.qcut(u.p5, 5, labels=False); gap = max(abs(100 * (g.p5.mean() - g.y.mean())) for _, g in u.groupby(f))
        t("look 5: honest odds in a world with a flat chance of dropping out", gap < 5 and u.pa.max() < 0.99, f"worst fifth off by {gap:.1f} points")
        t("look 5: both parts multiply to the odds, and nobody's a starter who didn't play", np.allclose(u.pa * u.pb, u.p5) and not (u.y > u.play).any())
        v = u.copy(); v["y"] = np.random.default_rng(4).permutation(v.y.values); t("look 5: a shuffled outcome gives a flat calibration slope", abs(slope(v.p5.values, v.y.values)) < 0.15)
        q2 = q0.copy(); q2["draft_pick"] = np.nan; t("every fit's inputs are finite", np.isfinite(q0[[c for c in COLS if c in q0]].values).all() and np.isfinite(q0.fdpg.values).all())
    print(f"{sum(ok)} of {len(ok)} passed"); sys.exit(0 if all(ok) else 1)


def shuffled(q):
    """Order against a shuffled outcome: the forecast's rank correlation should be about 0."""
    z = q.copy(); r = np.random.default_rng(3); z["n1"] = z.groupby(["season", "pos"]).n1.transform(lambda v: r.permutation(v.values)); p, _ = forecast(z, 1)
    z["p"] = p; g = z[z.p.notna() & z.top]; return float(np.mean([np.corrcoef(rankdata(a.p), rankdata(a.n1))[0, 1] for _, a in g.groupby(["season", "pos"]) if len(a) >= 8]))


if __name__ == "__main__":
    selftest() if SELF else look5() if "--look5" in sys.argv else main()
