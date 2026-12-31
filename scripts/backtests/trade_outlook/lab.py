"""J73. Which side of an even trade scores more later? PLAN.md has the forms and the rules.
  python lab.py RAW TRADE_LAB [--shuffle]      -> out/run.txt, out/run.json. --shuffle deals results among men of one position and nearly one price (nothing is written): no step after F1 should add anything
RAW: ~/dec22_raw's files (stats, ep, players). TRADE_LAB: prices.csv (prices.py), even_KIND.json (even.mjs). Seasons read: 2010-2024 as inputs, 2015-2025 as results; no 2024-2026 draft class is in the table (its men first appear in the summer of 2024)."""
import itertools, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "draft_list"), os.path.dirname(HERE)]
import lab as J65  # noqa: E402  the leagues, the scoring, the replacement level
from stamp import stamp  # noqa: E402

POS = J65.POS; YEARS = list(range(2015, 2024)); EARLY = list(range(2011, 2015)); LG = {k: v[0] for k, v in J65.LEAGUES.items()}; KIND = dict(superflex="AB", oneqb="CD")
FMT = dict(A="2t", B="2tx", C="1", D="1", E="2", F="1T", G="2t", H="1t")      # the prices a league trades at: even.mjs's KIND. B, 24 teams with one QB, trades at superflex prices, as the page has it (useSfValues)
MORE = dict(E=J65.L(12, 2, 3, 2, 1, rec=.5), F=J65.L(12, 2, 3, 2, 0, tep=1.), G=J65.L(10, 2, 2, 2, 1, rec=.5, tep=.5), H=J65.L(14, 2, 2, 2, 0, tep=.5)); ALL8 = {**LG, **MORE}      # other settings a visitor may bring: no part in the rule
PLAIN = {q: J65.L(12, 2, 2, 2, q) for q in (0, 1)}      # the plain league with as many QB spots: 12 teams, a point a catch, no premium. What reading the league's own settings adds is measured against it
FORMS = ["F1", "F2", "F3", "F4", "F5"]; SUBS = [("F1", *q) for r in range(5) for q in itertools.combinations(FORMS[1:], r)]; APART = (2015, 2017, 2019, 2021, 2023); NAMES = dict(T="today's page", F1="price by position", F2="+ age", F3="+ his last season", F4="+ this season's price", F5="+ the 2.0 odds"); HOR = ["now", "long"]; PEN = (3., 30., 300.); PRICE = .3; SPOT = (20, 25); TENTH = .10; out_ = []
# PEN: the pull on every input but the price, chosen inside the training summers; PRICE: the light pull on the price itself. Both judgement, set on shuffled results
# SPOT: an open roster spot is worth what the men just past the rosters turned out to score (20 to 25 men a team; 12 teams: places 241-300): the side that gets fewer men fills it with one. 24 teams leave nobody the price list reaches: 0
MARKS = dict(QB=(16, 18, 20, 22, 24, 26), RB=(10, 12, 14, 16, 18, 20), WR=(10, 12, 14, 16, 18, 20), TE=(8, 10, 12, 14, 16, 18))
def say(s=""): print(s, flush=True); out_.append(s)
def lgt(p): p = np.clip(np.asarray(p, float), .5, 99.5) / 100; return np.log(p / (1 - p))


class Seasons(J65.Lab):
    """J65's scoring and replacement level, on the weekly files this lab has (stats_YYYY.csv)"""
    def __init__(self, raw, last=2025):
        c = ["player_id", "position", "season", "week", "season_type", "passing_yards", "passing_tds", "passing_interceptions", "sack_fumbles_lost", "passing_2pt_conversions", "rushing_yards", "rushing_tds",
             "rushing_fumbles_lost", "rushing_2pt_conversions", "receptions", "receiving_yards", "receiving_tds", "receiving_fumbles_lost", "receiving_2pt_conversions", "special_teams_tds"]
        w = pd.concat([pd.read_csv(f"{raw}/stats_{y}.csv", usecols=c, low_memory=False) for y in range(2010, last + 1)], ignore_index=True); w["position"] = w.position.replace({"FB": "RB", "HB": "RB"})
        self.w = w[(w.season_type == "REG") & w.position.isin(POS)].fillna(0).reset_index(drop=True); self._s = {}; self._f = {}


def table(raw, lab):
    """one row a man and summer: price, age, last season's touches, the 2.0 odds"""
    d = pd.read_csv(f"{lab}/prices.csv"); e = []
    for y in range(2010, 2023):
        q = pd.read_csv(f"{raw}/ep_{y}.csv", usecols=["season", "week", "player_id", "total_fantasy_points_exp"], low_memory=False); q = q[q.week <= (17 if y < 2021 else 18)]; e.append(q.groupby("player_id").total_fantasy_points_exp.agg(["mean", "size"]).reset_index().assign(yr=y + 1))
    e = pd.concat(e).rename(columns={"player_id": "id", "mean": "xp", "size": "xg"}); d = d.merge(e, on=["id", "yr"], how="left")
    pk = pd.read_csv(f"{raw}/players.csv", usecols=["gsis_id", "draft_year", "draft_pick"], low_memory=False).dropna().drop_duplicates("gsis_id"); d = d.merge(pk.rename(columns={"gsis_id": "id"}), on="id", how="left")
    o = pd.read_csv(os.path.join(HERE, "..", "prospects_v3", "live_on_b2s.csv")); o = o[(o.yr <= 2023) & o.pick.notna()]; O = {(p, int(y), int(k)): float(np.mean(lgt([a, b, c]))) for p, y, k, a, b, c in zip(o.pos, o.yr, o.pick, o.p_head, o.p_second, o.p_top)}; R = {}
    for p in POS:
        q = pd.read_csv(os.path.join(HERE, "..", "rookies_v2", f"{p.lower()}_ahead.csv")); assert q.yr.max() <= 2023
        for r in q.itertuples(index=False): z = r._asdict(); R[(p, int(r.yr), int(r.pick))] = float(np.mean(lgt([q.loc[(q.yr == r.yr) & (q.pick == r.pick), f"e_{m}"].iloc[0] for m in MARKS[p]])))
    od = []
    for y, p, x, dy, dp in zip(d.yr, d.pos, d.exp, d.draft_year, d.draft_pick):
        k = (p, int(dy), int(dp)) if dy == dy and dp == dp else None; od.append(O.get(k, np.nan) if x == 0 else R.get(k, np.nan) if x in (1, 2) else np.nan)      # a rookie: his Prospects 2.0 odds; a second- or third-year man: his Rookies 2.0 odds from the end of his rookie season; each from fits that never saw his class
    d["odds"] = od; return d


def outcomes(S, d, l):
    """league points over a replacement: this season (Y) and seasons two and three (Y+1, Y+2); last season's rate for the inputs"""
    s, R = S.seasons(l), S.replacement(l); s = s.assign(w=[max(0., (a - R[(p, y)]) * g) for a, p, y, g in zip(s.ppg, s.position, s.season, s.g)]); W = {(i, y): w for i, y, w in zip(s.player_id, s.season, s.w)}; Q = {(i, y): (a, g) for i, y, a, g in zip(s.player_id, s.season, s.ppg, s.g)}
    now = np.array([W.get((i, y), 0.) for i, y in zip(d.id, d.yr)]); long = np.array([W.get((i, y + 1), 0.) + W.get((i, y + 2), 0.) for i, y in zip(d.id, d.yr)])
    last = [Q.get((i, y - 1)) for i, y in zip(d.id, d.yr)]; rate = np.array([np.nan if q is None else q[0] - R[(p, y - 1)] for q, p, y in zip(last, d.pos, d.yr)]); gm = np.array([0. if q is None else q[1] / 17 for q in last]); return dict(now=now, long=long), rate, gm


NP = 4      # the price inputs, first in every design: each may only push up (pois), so together they bend but never turn over
def price(v, p): return [v / 1e4, -np.log(p + 2.), -np.log(p + 15.), -p / 100.]      # his value, and his place in three shapes: steep at the very top (2), bending after the first dozen or so (15), and straight. The points pick the mix; 2 and 15 are judgement


def design(d, f, rate, gm):
    """the inputs of a form, per man; the fits are one a position"""
    k = FORMS.index; v = d["v"].values; assert (v > 0).all(); a = (d.age.values - 26) / 4; p = d["p"].values; c = price(v, p); rk = (d.exp == 0).values.astype(float); fd = f if isinstance(f, (list, tuple)) else FORMS[:k(f) + 1]
    if "F2" in fd: c += [a, a ** 2, rk]
    if "F3" in fd: no = np.isnan(rate); c += [np.where(no, 0, rate), gm, np.where(d.xp.isna(), 0, d.xp.values), (no & (rk == 0)).astype(float)] + ([] if "F2" in fd else [rk])
    if "F4" in fd: c += [np.log(d.n.fillna(d.groupby("yr").n.transform("max") + 20).values)]
    if "F5" in fd:
        for x in (0, 1, 2): h = (d.exp == x).values; o = np.where(h, d.odds.values, np.nan); n = np.isnan(o); c += [np.where(n, 0, o - np.nanmean(o)), (h & n).astype(float)]
    return np.column_stack(c)


def pois(X, y, lam, it=25):
    """Poisson fit with a log link (points can't be under 0, and a dear man's miss is bigger than a cheap one's), standardized inputs, a ridge pull of lam on each but the first NP (the price), which get PRICE and may only push up: a dearer man is never read as worth less"""
    m, s = X.mean(0), X.std(0); s[s < 1e-9] = 1; Z = np.column_stack([np.ones(len(X)), (X - m) / s]); mu0 = max(y.mean(), 1e-3); t = y / mu0; b = np.zeros(Z.shape[1]); P = np.eye(len(b)) * lam; P[0, 0] = 1e-9; P[range(1, NP + 1), range(1, NP + 1)] = PRICE
    while True:
        for _ in range(it):
            e = np.clip(Z @ b, -12, 6); u = np.exp(e); H = (Z * u[:, None]).T @ Z + P; g = Z.T @ (t - u) - P @ b; st = np.linalg.solve(H, g); st *= min(1, 2 / max(np.abs(st).max(), 1e-9)); b += st
            if np.abs(st).max() < 1e-5: break
        j = min(range(1, NP + 1), key=lambda i: b[i])
        if b[j] >= -1e-9: return b, m, s, mu0
        Z[:, j] = 0; b[j] = 0.      # the price input that pushes down is taken out and the rest fitted again
def pred(c, X): b, m, s, mu0 = c; return mu0 * np.exp(np.clip(np.column_stack([np.ones(len(X)), (X - m) / s]) @ b, -12, 6))
def dev(y, u): u = np.maximum(u, 1e-6); return 2 * np.sum(np.where(y > 0, y * np.log(np.maximum(y, 1e-9) / u), 0) - (y - u))


def fitted(X, y, yr, pos, train, test):
    """predictions for the rows of `test` years from the rows of `train` years: one fit a position, its pull chosen inside the training years (3 folds)"""
    r = np.full(len(y), np.nan); T = sorted(train)
    for p in POS:
        h = pos == p; tr = h & np.isin(yr, T); best = min(PEN, key=lambda lam: sum(dev(y[v], pred(pois(X[tr & ~v], y[tr & ~v], lam), X[v])) for v in (tr & np.isin(yr, T[j::3]) for j in range(3)))); te = h & np.isin(yr, test); r[te] = pred(pois(X[tr], y[tr], best), X[te])
    return r


EQ = np.concatenate([np.arange(1000 * j, 1000 * (j + 1)) for j in (0, 2, 5)])      # even.mjs writes 1,000 of each shape in order: 1-for-1, 1-for-2, 2-for-2, 1-for-3, 2-for-3, 3-for-3
PARTS = ["lead", "tenth", "ahead", "eq", "real", "same"]
def score(v, act, tr, line=None):
    """v: what a form says each man is worth later (line: today's Hold line instead, one number a trade); act: what he was. tr: side A's men, side B's, today's line, the parts. The gain is the favoured side's points less the other's, in per cent of a side's average:
    in all trades, in the tenth it is surest of, how often the favoured side was ahead, in trades of equal numbers, in trades where every man has a real price, in 1-for-1 trades of one position"""
    A, B, _, M = tr; g = lambda x: x[B].sum(1) - x[A].sum(1); d, z = g(v) if line is None else line, g(act); base = act[A].sum(1).mean() / 2 + act[B].sum(1).mean() / 2; s = np.sign(d) * z; q = np.argsort(-np.abs(d), kind="stable")[:int(TENTH * len(d))]; c = 100 / base; part = lambda h: c * s[h].mean() if len(s[h]) else np.nan
    return c * s.mean(), c * s[q].mean(), 100 * np.mean(s[z != 0] > 0), part(M["eq"]), part(M["real"]), part(M["same"])


def money(d, l, k):
    """today's redraft market values as the page has them: his place in that summer's redraft drafts on today's FantasyCalc curve, a superflex QB lifted as FantasyCalc's superflex file lifts him, a tight end by the page's flat premium (rMult)"""
    f = lambda q: json.load(open(os.path.join(HERE, "..", "..", "..", "data", "fc", f"fc-{q}-ppr{'1' if l['rec'] == 1 else '05'}-none.json"))); one_, sf = f("1qb"), f("sf"); F_ = one_["fields"]; r, i, q = F_.index("rval"), F_.index("sleeperId"), F_.index("pos"); c = np.sort([float(x[r] or 0) for x in one_["players"]])[::-1]; assert c[0] > 5000 > c[200]
    v = np.array([c[int(n) - 1] if n == n and n <= len(c) else 0. for n in d.n])
    if FMT[k][0] == "2":
        S2 = {x[i]: float(x[r] or 0) for x in sf["players"]}
        for g in ("QB", "other"): z = np.array([(float(x[r] or 0), S2[x[i]]) for x in one_["players"] if x[i] in S2 and (x[q] == "QB") == (g == "QB") and (x[r] or 0) > 0]); h = ((d.pos == "QB") == (g == "QB")).values & (v > 0); v[h] = np.interp(v[h], np.sort(z[:, 0]), np.sort(z[:, 1]))
    return np.where(d.pos == "TE", v * (1.29 if l["tep"] >= 1 else 1.149 if l["tep"] >= .5 else 1.), v)


def load(raw, lab, k, shuffle, l=None):
    """the men at the league's prices, what they turned out to score there, and the summer's even trades"""
    l = l or ALL8[k]; kind = FMT[k]; S = Seasons(raw); d = table(raw, lab); d["p"], d["v"] = d[f"p{kind.replace('x', '')}"], d[f"v{kind.replace('x', '')}"]; assert (d.v > 0).all(); Y, rate, gm = outcomes(S, d, l); yr, pos = d.yr.values, d.pos.values; rng = np.random.default_rng(73)
    if shuffle:      # always by the one-QB place, so that every league deals the same men the same way
        for y in np.unique(yr):
            for p in POS: h = np.flatnonzero((yr == y) & (pos == p)); h = h[np.argsort(d.p1.values[h])]; q = np.concatenate([rng.permutation(h[i:i + 8]) for i in range(0, len(h), 8)]); Y = {f: (lambda w: (w.__setitem__(h, v[q]), w)[1])(v.copy()) for f, v in Y.items()}
    n1 = len(d); real = d.f.notna().values; E = json.load(open(f"{lab}/even_{kind}.json")); TR = {}
    for y in YEARS + EARLY:
        t = E[str(y)]; pad = lambda j: np.array([(r[j] + [n1] * 3)[:3] for r in t]); assert all(len(t[i][0]) == len(t[i][1]) for i in EQ) and len(t) == 6000 and all(yr[i] == y for r in t[::50] for i in r[0] + r[1]); TR[y] = (pad(0), pad(1), np.array([r[3] - r[2] for r in t]), dict(eq=EQ, real=np.array([all(real[i] for i in r[0] + r[1]) for r in t]), same=np.array([len(r[0]) == len(r[1]) == 1 and pos[r[0][0]] == pos[r[1][0]] for r in t])))      # men a side, today's Hold line (the edge after the age table less the edge now), and the trades each part of the rule is about
    at = ((d.p > SPOT[0] * l["teams"]) & (d.p <= SPOT[1] * l["teams"])).values; spot = {f: {y: float(Y[f][at & (yr == y)].mean()) if l["teams"] < 20 else 0. for y in YEARS + EARLY} for f in HOR}      # row n1, the padding, is the man who fills an open spot
    m = money(d, l, k); cash = {y: float(m[at & (yr == y)].mean()) if l["teams"] < 20 else 0. for y in YEARS + EARLY}; return l, d, Y, rate, gm, yr, pos, TR, spot, m, cash      # cash: the same filler in today's redraft money, for today's page


z1 = lambda v, x=0.: np.append(np.nan_to_num(v), x)
def fill(spot, f, *out): return float(np.mean([v for z, v in spot[f].items() if z in YEARS and z not in out]))


def today(f, tr, act, m, cash): return score(z1(m, cash), act, tr) if f == "now" else score(None, act, tr, tr[2])      # today's page: this season's market values for now, the Hold line for later


def other(a):
    """the ladder's form in one league: its own points, the plain league's points at the same prices, today's page; every summer held out. In the four leagues of the rule also the checks"""
    raw, lab, k, shuffle, forms = a; l, d, Y, rate, gm, yr, pos, TR, spot, m, cash = load(raw, lab, k, shuffle); q = l["sf"]; PY, pr, pg = outcomes(Seasons(raw), d, PLAIN[q]) if not shuffle else (lambda r: (r[2], r[3], r[4]))(load(raw, lab, k, shuffle, PLAIN[q])); r = {}
    for f in HOR:
        X, XP = design(d, forms[f], rate, gm), design(d, forms[f], pr, pg); act = {y: z1(Y[f], spot[f][y]) for y in YEARS + EARLY}; sc = lambda X_, Y_, train, y: score(z1(fitted(X_, Y_, yr, pos, train, [y]), fill(spot, f, y)), act[y], TR[y])[0]; t = {y: today(f, TR[y], act[y], m, cash[y])[0] for y in YEARS + EARLY}
        for y in YEARS: tr_ = [z for z in YEARS if z != y]; r[(f, y)] = (t[y], sc(X, Y[f], tr_, y), sc(XP, PY[f], tr_, y))
        if k in LG: r[(f, "checks")] = dict(early=[sc(X, Y[f], YEARS, y) - t[y] for y in EARLY], purged=[sc(X, Y[f], [z for z in YEARS if abs(z - y) > 2], y) - t[y] for y in YEARS], walk=[sc(X, Y[f], [z for z in YEARS if z <= y - 3], y) - t[y] for y in WALK])
    show = {f: {(p, n): float(v) for p in POS for n, v in zip(SHOW, curve_at(design(d, ["F1"], rate, gm), Y[f], d, pos, yr, p))} for f in HOR}; return k, r, show


WALK = (2020, 2021, 2022, 2023)      # the first with three earlier summers whose seasons are over
SHOW = (1, 12, 24, 48, 96, 150)
def curve_at(X, y, d, pos, yr, p):
    """what a price at a position led to, all nine summers (price alone)"""
    h = (pos == p) & np.isin(yr, YEARS); c = pois(X[h], y[h], PEN[0]); q = d[(d.yr == YEARS[-1]) & (d.pos != "TE")].sort_values("p"); v = np.interp(SHOW, q.p, q.v); return pred(c, np.column_stack(price(v, np.array(SHOW, float))))


def one(a):
    """one league: all 16 sets of steps, each summer held out alone and together with each other summer, so that the ladder can be walked again without the summer it is scored on"""
    raw, lab, k, shuffle = a; l, d, Y, rate, gm, yr, pos, TR, spot, m, cash = load(raw, lab, k, shuffle); res = {}
    for f in HOR:
        acts = {y: z1(Y[f], spot[f][y]) for y in YEARS}; G = {y: today(f, TR[y], acts[y], m, cash[y]) for y in YEARS}; gain = {}
        for fd in SUBS:
            X = design(d, fd, rate, gm)
            for y in YEARS: gain[(fd, y, None)] = score(z1(fitted(X, Y[f], yr, pos, [z for z in YEARS if z != y], [y]), fill(spot, f, y)), acts[y], TR[y])
            for a_, b_ in itertools.combinations(YEARS, 2):      # one fit without both: b_ scored in the walk that leaves a_ out, and the other way round
                r = fitted(X, Y[f], yr, pos, [z for z in YEARS if z not in (a_, b_)], [a_, b_])
                for y, skip in ((a_, b_), (b_, a_)): gain[(fd, y, skip)] = score(z1(np.where(yr == y, r, np.nan), fill(spot, f, y, skip)), acts[y], TR[y])
        res[f] = dict(G=G, gain=gain)
    # value kept: what the men cost in real dynasty drafts two summers later (2015-2021 starts)
    V = {(i, y): x for i, y, x in zip(d.id, d.yr, d.v)}; res["kept"] = {}
    for y in range(2015, 2022):
        a2 = z1([V.get((i, y + 2), 0.) if q == y else 0. for i, q in zip(d.id, yr)]); res["kept"][y] = {"T": score(None, a2, TR[y], TR[y][2])[0], **{fd: score(z1(fitted(design(d, fd, rate, gm), Y["long"], yr, pos, [z for z in YEARS if z != y], [y])), a2, TR[y])[0] for fd in [tuple(FORMS[:j]) for j in range(1, 6)]}}
    res["rows"] = {int(y): int((yr == y).sum()) for y in np.unique(yr)}; res["odds"] = int(d.odds.notna().sum()); res["spot"] = {f: float(np.mean([spot[f][y] for y in YEARS])) for f in HOR}; res["share"] = {q: float(np.mean([TR[y][3][q].mean() for y in YEARS])) for q in ("real", "same")}; return k, res


def ladder(g, years):
    """PLAN's ladder: start at F1; each step stays if it is better on average and in two thirds of the summers (6 of 9; 6 of the 8 left when one is held out), else it is left out and the next is tried on what's left. g(form, summer) -> its lead"""
    fd = ("F1",)
    for s in FORMS[1:]:
        new = fd + (s,); q = [g(new, y) - g(fd, y) for y in years]
        if np.mean(q) > 0 and sum(x > 0 for x in q) >= 2 * len(years) / 3 - 1e-9: fd = new
    return fd


def tr(v): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5; return v.mean(), v.mean() - h, v.mean() + h


def main(raw, lab, shuffle):
    t0 = time.time(); say(stamp(__file__)); say(f"{'SHUFFLED RESULTS: means nothing. ' if shuffle else ''}Summers {YEARS[0]}-{YEARS[-1]} at real dynasty prices ({len(YEARS)}), 2011-2014 at estimated ones (a side check); results: league points over a replacement in this season and in seasons two and three, through 2025; leagues A, B (superflex prices, tight end premium 0.5; B has 24 teams), C, D (one QB)")
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(one, [(raw, lab, k, shuffle) for k in LG]))
    say(f"men a summer: " + ", ".join(f"{y} {n}" for y, n in R["A"]["rows"].items()) + f"; with 2.0 odds {R['A']['odds']}; even trades a summer and kind of price: 6,000, of which every man has a real price in " + ", ".join(f"{k} {100 * R[k]['share']['real']:.0f}%" for k in LG) + "; 1-for-1 of one position " + ", ".join(f"{100 * R[k]['share']['same']:.1f}%" for k in LG)); say("an open roster spot counts for (points, now / long run): " + ", ".join(f"{k} {R[k]['spot']['now']:.0f} / {R[k]['spot']['long']:.0f}" for k in LG)); J = {}
    for f in HOR:
        g = lambda fd, y, skip=None, i=0: np.mean([R[k][f]["gain"][(tuple(fd), y, skip)][i] for k in LG]); t = lambda y, i=0: np.mean([R[k][f]["G"][y][i] for k in LG])
        say(f"\n{'THIS SEASON (what a contender buys)' if f == 'now' else 'SEASONS TWO AND THREE (what a rebuilder buys)'}: the favoured side's lead in even trades, % of a side's average points; in the tenth of trades it is surest of; how often it was ahead; in trades of equal numbers of men")
        say(f"  T  {NAMES['T']}: {np.mean([t(y) for y in YEARS]):+.1f}; {np.mean([t(y, 1) for y in YEARS]):+.1f}; {np.mean([t(y, 2) for y in YEARS]):.1f}%; {np.mean([t(y, 3) for y in YEARS]):+.1f}")
        for j, n in enumerate(FORMS): fd = FORMS[:j + 1]; v = [g(fd, y) for y in YEARS]; p = v if j == 0 else [g(fd, y) - g(FORMS[:j], y) for y in YEARS]; say(f"  {n} {NAMES[n]}: {np.mean(v):+.1f}; {np.mean([g(fd, y, None, 1) for y in YEARS]):+.1f}; {np.mean([g(fd, y, None, 2) for y in YEARS]):.1f}%; {np.mean([g(fd, y, None, 3) for y in YEARS]):+.1f}" + ("" if j == 0 else f"   over the form before {np.mean(p):+.2f}, better in {sum(x > 0 for x in p)} of 9"))

        walk = lambda years, skip=None: ladder(lambda fd, y: g(fd, y, skip), years)
        nest = {y: walk([z for z in YEARS if z != y], y) for y in YEARS}; full = walk(YEARS); lead = [g(nest[y], y) - t(y) for y in YEARS]; m, lo, hi = tr(lead); kd = {kk: np.mean([np.mean([R[k][f]["gain"][(nest[y], y, None)][0] - R[k][f]["G"][y][0] for k in ls]) for y in YEARS]) for kk, ls in KIND.items()}; l3 = np.mean(lead[-3:]); part = {q: [g(nest[y], y, None, PARTS.index(q)) - t(y, PARTS.index(q)) for y in YEARS] for q in ("eq", "real", "same")}; ap = tr([x for y, x in zip(YEARS, lead) if y in APART]); up = lambda v: sum(x > 0 for x in v)
        rule = {"low end above 0": lo > 0, "7 of 9 summers": up(lead) >= 7, "2021-2023": l3 >= 0, "both kinds of league": min(kd.values()) >= 0, "equal numbers": np.mean(part["eq"]) > 0 and up(part["eq"]) >= 6, "real prices only": np.mean(part["real"]) > 0 and up(part["real"]) >= 6, "one position, 1-for-1": np.mean(part["same"]) >= 0}
        if f == "long": rule["summers that share no season"] = ap[1] > 0
        ok = all(rule.values()); say(f"  The ladder on all nine keeps: {', '.join(full)}. Walked without each summer: " + "; ".join(f"{y} {'+'.join(x[1:] for x in fd)}" for y, fd in nest.items()))
        say(f"  RULE, the ladder's form (chosen without the summer it is scored on) over today's page: {m:+.1f} [{lo:+.1f}, {hi:+.1f}], better in {up(lead)} of 9 (" + ", ".join(f"{y} {x:+.1f}" for y, x in zip(YEARS, lead)) + f"), 2021-2023 {l3:+.1f}, " + ", ".join(f"{a} {b:+.1f}" for a, b in kd.items()) + "; " + "; ".join(f"{n} {np.mean(part[q]):+.1f}, better in {up(part[q])}" for q, n in (("eq", "equal numbers of men"), ("real", "every man at a real price"), ("same", "one position, 1-for-1"))) + f"; the five summers that share no season {ap[0]:+.1f} [{ap[1]:+.1f}, {ap[2]:+.1f}]")
        say(f"  => {'PASSES' if ok else 'FAILS on ' + ', '.join(a for a, b in rule.items() if not b)}")
        p = lambda fd, i: f"{np.mean([g(fd, y, None, i) for y in YEARS]):+.1f}"; say("  each form in trades of equal numbers / every man at a real price / one position, 1-for-1: T " + " / ".join(f"{np.mean([t(y, i) for y in YEARS]):+.1f}" for i in (3, 4, 5)) + "; " + "; ".join(f"to {fd[-1]} " + " / ".join(p(fd, i) for i in (3, 4, 5)) for fd in (tuple(FORMS[:j]) for j in range(1, 6))))
        J[f] = dict(keeps=list(full), passes=bool(ok), rule={a: bool(b) for a, b in rule.items()}, lead=m, low=lo, by_year=dict(zip(map(str, YEARS), map(float, lead))), today=[float(t(y)) for y in YEARS], form=[float(g(full, y)) for y in YEARS], parts={q: list(map(float, v)) for q, v in part.items()}, tenth=float(np.mean([g(full, y, None, 1) for y in YEARS])), ahead=float(np.mean([g(full, y, None, 2) for y in YEARS])), today_ahead=float(np.mean([t(y, 2) for y in YEARS])))
    K = {a: np.array([np.mean([R[k]["kept"][y][a] for k in LG]) for y in range(2015, 2022)]) for a in ["T"] + [tuple(FORMS[:j]) for j in range(1, 6)]}; say("\nWhat the men still cost two summers later (real dynasty prices, summers 2015-2021): the favoured side's lead, % of a side's value: today's Hold " + f"{K['T'].mean():+.1f}; " + ", ".join(f"to {a[-1]} {v.mean():+.1f}" for a, v in K.items() if a != "T"))
    forms = {f: J[f]["keeps"] for f in HOR}
    with ProcessPoolExecutor(4) as ex: Z = {k: (r, sh) for k, r, sh in ex.map(other, [(raw, lab, k, shuffle, forms) for k in ALL8])}
    say("\nLEAGUE SETTINGS. The ladder's form in eight leagues: its lead over today's page; and what reading the league's own points adds over the plain league's at the same prices (12 teams, a point a catch, no premium, as many QB spots), % of a side's average points, nine summers")
    for f in HOR:
        v = {c: np.mean([Z[k][0][(f, "checks")][c] for k in LG], axis=0) for c in ("early", "purged", "walk")}; say(f"  Checks of {'+'.join(x[1:] for x in forms[f])} over today's page, no rule, {'this season' if f == 'now' else 'seasons 2-3'}: " + "; ".join(f"{n} {v[c].mean():+.1f} ({', '.join(f'{x:+.1f}' for x in v[c])})" for c, n in (("early", "2011-2014 at estimated prices"), ("purged", "no summer within two years of the one scored"), ("walk", "earlier summers only, 2020-2023"))))
    names = {k: f"{l['teams']} teams, {'superflex' if l['sf'] else 'one QB'}, TE +{l['tep']:g}, {l['rec']:g} a catch, {l['RB']} RB {l['WR']} WR {l['fx']} flex" for k, l in ALL8.items()}
    for f in HOR:
        q = {k: np.array([[Z[k][0][(f, y)][1] - Z[k][0][(f, y)][0], Z[k][0][(f, y)][1] - Z[k][0][(f, y)][2]] for y in YEARS]) for k in ALL8}
        for k in ALL8: say(f"  {'this season' if f == 'now' else 'seasons 2-3'}, {k} ({names[k]}): over today's page {q[k][:, 0].mean():+.1f}, better in {(q[k][:, 0] > 0).sum()} of 9; own settings over plain {q[k][:, 1].mean():+.1f}, better in {(q[k][:, 1] > 0).sum()} of 9")
        o = np.mean([q[k][:, 1] for k in ALL8], axis=0); J[f]["settings"] = dict(add=float(o.mean()), up=int((o > 0).sum()), stays=bool(o.mean() > 0 and (o > 0).sum() >= 6)); say(f"  RULE, settings ({'this season' if f == 'now' else 'seasons 2-3'}): all eight {o.mean():+.1f}, better in {(o > 0).sum()} of 9: {'the league own points are read' if J[f]['settings']['stays'] else 'the plain league is read'}")
    say("\nWhat a price led to, points over a replacement (this season / seasons two and three), at places " + ", ".join(map(str, SHOW)) + ", by position; no test, to see what the form says")
    for k in ALL8: say(f"  {k} ({names[k]}): " + "; ".join(f"{p} " + ", ".join(f"{Z[k][1]['now'][(p, n)]:.0f}/{Z[k][1]['long'][(p, n)]:.0f}" for n in SHOW) for p in POS))
    print(f"{time.time() - t0:.0f} seconds")
    if not shuffle: open(os.path.join(HERE, "out", "run.txt"), "w").write("\n".join(out_) + "\n"); json.dump(J, open(os.path.join(HERE, "out", "run.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] != "--shuffle"): sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], len(sys.argv) == 4)
