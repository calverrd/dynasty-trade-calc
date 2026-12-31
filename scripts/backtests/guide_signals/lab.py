"""J90: new signals for the draft guide's targets and busts, and what a summer's rise or fall says (PLAN.md). Redraft, picks 1-200, seasons 2012-2026, results Weeks 1-15.

    P=~/draft_lab/venv/bin/python
    $P -W ignore lab.py --selftest     # made-up effects, dealt signals, a leak test, broken inputs
    $P -W ignore lab.py --count        # how many men have each sign; no results
    $P -W ignore lab.py --power [1]    # what each look (or only look 1) can see, from dealt signs and made-up results
    $P -W ignore lab.py --run          # the one run: out/lab.txt

Reads ~/guide_lab (J87's rows and the redraft site's own code), data/stats, nflverse's weekly player file and draft picks. Prints totals and weights, never a player's result.
Look 1, busts: the tab's own flop odds, moved by seven signs of risk. Look 2, targets: eight new signals beside the tab's eleven, all at once. Look 3, summer: the experts' move from June to kickoff.
"""
import json, os, sys
from collections import defaultdict
import numpy as np, pandas as pd
from scipy.stats import t as student
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "draft_guide"))
import bench; from bench import F, LAB, POS, STATS, odds
import preseason as P; from preseason import season_totals
WEEKLY, DRAFT = os.path.expanduser("~/more_raw/nfl_week_{}.csv"), os.path.expanduser("~/draft_lab/raw/draft_picks.csv")
SEASONS, GRADED, SUMMERS, TOP = range(2012, 2027), range(2016, 2027), range(2020, 2027), 120      # prices from 2012; graded from 2016, as the tab's record; the experts' June ranks from 2020; the lists are rounds 1-10
PULL = 200.0          # NUMBERS.md N298: ridge on the risk signs: the tab's 1,000 (preseason.RIDGE) times .2, what one man weighs in a logistic fit when one in four flops
MIN = dict(tgt=40, rec=25, car=80, att=200, g=4, long=8, fp=50)      # N298: least work last season for a rate to count
YOUNG, NEED, OFF, BAND = 3, 8, .08, 60      # N298: draft capital counts for years 1-3; seasons of 11 that must be better; said and did, points; men in a band before it's judged
RISK = ("split", "age", "missed2", "touches", "tds", "swing", "rookie"); NEW = ("crowd", "passer", "depth", "after", "burst", "epa", "capital", "growth"); OLD, old_signals = P.SIGNALS, P.signals


# ---- what was known before the draft
def experts_sd():
    """{season: {gsis: (rank, spread)}} at kickoff, and {season: {gsis: rank}} at the first snapshot of June, from FantasyPros' ranks as history.py reads them"""
    import pyreadr
    raw = f"{LAB}/raw"; ids = pd.read_csv(f"{raw}/db_playerids.csv", dtype=str); gsis = {a: b for a, b in zip(ids.fantasypros_id, ids.gsis_id) if isinstance(a, str) and isinstance(b, str) and "NA" not in (a, b)}
    h = next(iter(pyreadr.read_r(f"{raw}/fp_rankings_history.rda").values())); at, june = defaultdict(dict), defaultdict(dict)
    for r in h[h.page_pos.isin(POS) & (h.season < 2020)].itertuples(): at[int(r.season)].setdefault(gsis.get(str(r.fantasypros_id).split(".")[0], (P.norm(r.player_name), r.page_pos)), (float(r.ecr), float(r.sd)))
    e = pd.read_parquet(f"{raw}/db_fpecr.parquet", columns=["fp_page", "ecr_type", "scrape_date", "id", "ecr", "sd"]); e = e[(e.ecr_type == "ro") & e.fp_page.str.contains("ppr-cheatsheets")]; e = e.assign(d=pd.to_datetime(e.scrape_date))
    for y in SUMMERS:
        k = pd.Timestamp(F.history.KICKOFF[y]); w = e[(e.d < k) & (e.d >= k - pd.Timedelta(days=14))]; w = w[w.d == w.d.max()]; at[y] = {gsis[str(i)]: (float(x), float(s)) for i, x, s in zip(w.id, w.ecr, w.sd) if str(i) in gsis}
        w = e[(e.d >= f"{y}-06-01") & (e.d <= f"{y}-06-30")]; w = w[w.d == w.d.min()]; june[y] = {gsis[str(i)]: float(x) for i, x in zip(w.id, w.ecr) if str(i) in gsis}
    return at, june


CACHE = {}
def once(key, f):
    if key not in CACHE: CACHE[key] = f()
    return CACHE[key]


def last_season():
    """{(season, gsis): sums of nflverse's weekly file} for what data/stats doesn't have: yards after the catch, runs of 10+, passing EPA and sacks"""
    c = dict(air="receiving_air_yards", yac="receiving_yards_after_catch", run10="rushing_10", pepa="passing_epa", sk="sacks_suffered", att="attempts", car="carries", tgt="targets", rec="receptions"); out = {}
    for y in range(2011, 2026):
        d = pd.read_csv(WEEKLY.format(y), usecols=["player_id", "season", "season_type", *c.values()], low_memory=False); assert set(d.season) == {y}, y; d = d[d.season_type == "REG"].groupby("player_id")[list(c.values())].sum(); d.columns = list(c)
        out.update({(y, g): v for g, v in zip(d.index, d.to_dict("records"))})
    return out


def world(rows, W=None, T=None):
    """r['new'] and r['risk']: every sign of every row; None: unknown, no push either way. W, T: other weekly sums and season totals (self-test)"""
    at, june = once("experts", experts_sd); at = dict(at); W = W or once("weekly", last_season); T = T or once("totals", lambda: {y: season_totals(json.load(open(os.path.join(STATS, f"{y}.json")))) for y in range(2010, 2025)}); D = pd.read_csv(DRAFT, usecols=["season", "pick", "gsis_id"]).dropna(); assert D.season.max() >= max(SEASONS), "the draft file stops early"; nfl = dict(zip(D.gsis_id, D.pick.astype(int))); team = defaultdict(list)
    for r in rows: team[(r["season"], r["team"])].append(r)
    for y in SEASONS:
        s = [(k, v) for k, v in at[y].items() if v[0] > 0 and v[1] == v[1]]; b, a = np.polyfit(np.log([v[0] for _, v in s]), np.log([v[1] + .5 for _, v in s]), 1); at[y] = {k: float(np.log(v[1] + .5) - a - b * np.log(v[0])) for k, v in s}      # his spread against what is usual at his rank that year; .5: N298, so no spread is log 0
    for r in rows:
        y, g, pos = r["season"], r["gsis"], r["pos"]; p = r["prev"] or {}; w = W.get((y - 1, g), {}); pp = T.get(y - 2, {}).get(g) if y > 2011 else None; qb = pos == "QB"; mates = [m for m in team[(y, r["team"])] if m is not r and r["team"]]; games = p.get("g", 0); rate = lambda a, b, n: w[a] / w[b] if w.get(b, 0) >= n else None
        passers = [m["adp"] for m in mates if m["pos"] == "QB" and m["adp"] < 250]
        r["new"] = dict(
            crowd=None if qb or not r["team"] else sum(np.log(200 / m["adp"]) for m in mates if m["pos"] != "QB" and m["adp"] < 200),      # how much the draft expects of the backs, receivers and tight ends beside him; 200: N298, the draft's end
            passer=None if qb or not r["team"] else float(np.log(250 / min(passers))) if passers else 0.0,      # how early his quarterback goes; 250: N298, the price curves' end
            depth=rate("air", "tgt", MIN["tgt"]) if pos in ("WR", "TE") else None, after=None if qb else rate("yac", "rec", MIN["rec"]), burst=rate("run10", "car", MIN["car"]) if pos == "RB" else None,
            epa=w["pepa"] / (w["att"] + w["sk"]) if qb and w.get("att", 0) >= MIN["att"] else None,
            capital=float(np.log(260 / min(nfl.get(g, 260), 260))) if r["yexp"] is not None and r["yexp"] < YOUNG else None,      # 260: N298, after the last pick
            growth=p["tsh_avg"] - pp["tsh_avg"] if not qb and games >= MIN["g"] and pp and pp["g"] >= MIN["g"] else None)
        wk = [v[0] for k, v in p.get("wk", {}).items()]; years = r["yexp"] or 0; miss = lambda t, due: (t["games"] - t["g"]) / t["games"] if t and t.get("g") else 1.0 if due else None; two = [x for x in (miss(p, years >= 1), miss(pp, years >= 2)) if x is not None]      # a season he was in the league for and never played: all of it missed
        r["risk"] = dict(split=at[y].get(g, at[y].get((P.norm(r["name"]), pos))), age=r["age"], missed2=float(np.mean(two)) if two else None, touches=(p["car"] + p["rec"]) / games if pos == "RB" and games >= MIN["g"] else None,
                         tds=(6 * (p["rtd"] + p["ctd"]) + 4 * p["ptd"]) / p["fp"] if p.get("fp", 0) >= MIN["fp"] else None, swing=float(np.std(wk) / (np.mean(wk) + 5)) if len(wk) >= MIN["long"] else None,      # 5: N298, so small scorers don't swing without end
                         rookie=None if r["yexp"] is None else float(r["yexp"] == 0))
        r["june"], r["now"] = june.get(y, {}).get(g), r["ecr"] if y >= 2020 else None
    for y in SUMMERS:      # places among the men at his position ranked both times
        for pos in POS:
            both = [r for r in rows if r["season"] == y and r["pos"] == pos and r["june"] and r["now"] and r["adp"] <= 300]
            for k in ("june", "now"):
                for i, r in enumerate(sorted(both, key=lambda r: r[k])): r[k + "_place"] = i + 1
            for r in both: r["rise"] = float(np.log(r["june_place"] / r["now_place"]))      # above 0: he rose over the summer
    return rows


# ---- look 2: the tab's own fit with more signals in it
def with_new(on):
    """switches the redraft site's model between its eleven signals and all nineteen"""
    P.SIGNALS = (*OLD, *NEW) if on else OLD; P.signals = (lambda r: {**old_signals(r), **r["new"]}) if on else old_signals


def calls(ok, key, train, seasons, new):
    with_new(new)
    try: F.set_calls(ok, seasons, train, key)
    finally: with_new(False)


# ---- look 1: the tab's flop odds, moved by the risk signs
lgt = lambda p: np.log(p / (1 - p)); sig = lambda x: 1 / (1 + np.exp(-np.clip(x, -30, 30))); flop = lambda r: r["vs_price_ppr"] <= -F.FLOP


def base(rows, key, coef): return lgt(np.array([odds(r["pos"], r["adp"], r[key], coef)["flop"] for r in rows]))


def table_(rows): return np.array([[np.nan if r["risk"][s] is None else r["risk"][s] for s in RISK] for r in rows], float), np.array([POS.index(r["pos"]) for r in rows]), np.log([r["adp"] for r in rows])


def z_risk(train):
    """each sign against what is normal at his position and price, learned on the training men (as preseason.fit does); unknown: 0"""
    X, p, L = table_(train); M = {}
    for i in range(4):
        for j, s in enumerate(RISK):
            m = (p == i) & ~np.isnan(X[:, j])
            if m.sum() < 30: continue      # N298: the tab's own number
            b, a = np.polyfit(L[m], X[m, j], 1); sd = float(np.std(X[m, j] - a - b * L[m])); M[(i, j)] = (a, b, sd) if sd > 1e-6 else None
    def f(rows):
        X, p, L = table_(rows); Z = np.zeros_like(X)
        for (i, j), v in M.items():
            m = (p == i) & ~np.isnan(X[:, j])
            if v and m.any(): Z[m, j] = np.clip((X[m, j] - v[0] - v[1] * L[m]) / v[2], -P.Z_CAP, P.Z_CAP)
        return np.hstack([Z] + [Z * (p == i)[:, None] * P.POS_DEPART for i in range(4)])
    return f


def push(X, y, off, pull=PULL):
    """logistic weights with the tab's odds as the starting point and a ridge on everything added; the level (last) is free"""
    X = np.column_stack([X, np.ones(len(X))]); w = np.zeros(X.shape[1]); R = np.diag([pull] * (X.shape[1] - 1) + [1e-6])
    for _ in range(50):
        p = sig(off + X @ w); d = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + R, X.T @ (y - p) - R @ w); w = w + d
        if np.abs(d).max() < 1e-9: break
    return w


def busts(ok, s, y_=flop):
    """season s, from the seasons before it only: (his rows, the tab's flop odds, ours, the weights, the tab's with only their level learned again)"""
    past = [dict(r) for r in ok if r["season"] < s]; F.set_calls(past, sorted({r["season"] for r in past}), lambda y: [r for r in past if r["season"] != y], "inner"); c = F.fit_odds(past, "inner"); now = [r for r in ok if r["season"] == s]
    z = z_risk(past); o, q = base(past, "inner", c), base(now, "earlier", c); y = np.array([y_(r) for r in past], float); w = push(z(past), y, o); X = z(now); return now, sig(q), sig(q + np.column_stack([X, np.ones(len(X))]) @ w), w, sig(q + push(np.zeros((len(past), 0)), y, o)[0])


def fifth(now, score, n=None):
    """the top fifth of each pool of rounds 1-5 and 6-10 by score, as the tab's lists; n: other sizes"""
    out = []
    for k, (_, lo, hi) in enumerate(F.POOLS): pool = sorted((i for i, r in enumerate(now) if lo < r["adp"] <= hi), key=lambda i: -score[i]); out += pool[:n[k] if n else round(len(pool) * F.LIST_SHARE)]
    return out


# ---- the grades
def rng(x, a=.05): x = np.asarray(x, float); h = student.ppf(1 - a / 2, len(x) - 1) * x.std(ddof=1) / len(x) ** .5; return x.mean() - h, x.mean() + h


ll = lambda y, p: -(y * np.log(p) + (1 - y) * np.log(1 - p))


BANDS = ((0, .15), (.15, .25), (.25, .35), (.35, 1))      # N298: the bands of rule 4
def apart(p, y): return [a for a, b in BANDS if ((m := (p >= a) & (p < b)).sum() >= BAND) and abs(p[m].mean() - y[m].mean()) > OFF]


def look1(ok, say, seasons=GRADED, y_=flop):
    d, L, W, Q, v5 = [], defaultdict(list), [], [], []
    for s in seasons:
        now, a, b, w, a0 = busts(ok, s, y_); y = np.array([y_(r) for r in now], float); e = np.array([r["adp"] <= TOP for r in now]); d.append(float((ll(y, b) - ll(y, a))[e].mean())); v5.append(float((ll(y, b) - ll(y, a0))[e].mean())); W.append(w); Q.append(np.column_stack([a, b, y])[e])
        av = {id(r) for r in bench.ours(now, COEF[s])["avoid"]}; n = [sum(id(r) in av for r in now if lo < r["adp"] <= hi) for _, lo, hi in F.POOLS]; lists = dict(ours=fifth(now, b, n), tab=fifth(now, a, n), avoid=[i for i, r in enumerate(now) if id(r) in av], everyone=[i for i in range(len(now)) if e[i]])
        for k, v in lists.items(): L[k].append([(y[i], now[i]) for i in v])
    lo, hi = rng(d); Q = np.vstack(Q); R = {f"1 a lower error than the tab's flop odds, picks 1-{TOP}: {np.mean(d):+.4f} [95% {lo:+.4f}, {hi:+.4f}]": hi < 0, f"2 in {NEED} or more of {len(d)} seasons ({sum(x < 0 for x in d)})": sum(x < 0 for x in d) >= NEED}
    say(f"\nLOOK 1, BUSTS. A flop: {F.FLOP:.0f}+ points a week below his price, a missed week counted as a waiver player's. Log loss a man, by season: " + " ".join(f"{s} {x:+.4f}" for s, x in zip(seasons, d))); share = {k: np.mean([y for v in x for y, _ in v]) for k, x in L.items()}
    C = {s: bench.curves(ok, s) for s in seasons}
    for k, name in (("ours", "our bust list"), ("tab", "the tab's own flop odds, same number"), ("avoid", "the tab's Avoids"), ("everyone", "everyone in rounds 1-10")):
        m = [r for v in L[k] for _, r in v]; g = [x for x in (bench.gap(r, C) for r in m) if x is not None]; say(f"  {name:<38} n {len(m):>4} | flopped {share[k]:.1%} | {' '.join(f'{q} {sum(r[chr(112) + chr(111) + chr(115)] == q for r in m)}' for q in POS)} | against the price {np.mean([r['vs_price_ppr'] for r in m]):+.2f} a week | 4+ a week below {np.mean([r['vs_price_ppr'] <= -4 for r in m]):.1%} | points a game, 8+ games: 2+ below {np.mean([x <= -2 for x in g]):.0%}, 4+ below {np.mean([x <= -4 for x in g]):.0%} of {len(g)}")
    per = [np.mean([y for y, _ in a]) - np.mean([y for y, _ in b]) for a, b in zip(L["ours"], L["avoid"])]; lo, hi = rng(per, .1); R[f"3 our list flops more often than the Avoids: {100 * (share['ours'] - share['avoid']):+.1f} points (by season {100 * np.mean(per):+.1f} [90% {100 * lo:+.1f}, {100 * hi:+.1f}])"] = share["ours"] > share["avoid"]
    say("  said and did, our odds: ", end="")
    for a, b in BANDS: m = (Q[:, 1] >= a) & (Q[:, 1] < b); say(f"{a:.0%}-{b:.0%}: {Q[m, 1].mean():.1%} and {Q[m, 2].mean():.1%} ({m.sum()})   " if m.any() else "", end="")
    say(""); R[f"4 said and did within {100 * OFF:.0f} points in every band of {BAND} men or more"] = not apart(Q[:, 1], Q[:, 2]); lo, hi = rng(v5); R[f"5 the signs do it, not the level: a lower error than the tab's odds with only their level learned again: {np.mean(v5):+.4f} [95% {lo:+.4f}, {hi:+.4f}]"] = hi < 0; k = len(RISK); w = W[-1]
    say(f"  weights on 2012-{max(seasons) - 1} (log-odds for one standard deviation; + means more flops): " + " | ".join(f"{p}: " + ", ".join(f"{s} {w[j] + P.POS_DEPART * w[k * (1 + i) + j]:+.2f}" for j, s in enumerate(RISK)) for i, p in enumerate(POS))); return R, d


def look2(ok, say, seasons=GRADED):
    calls(ok, "all19", lambda y: [r for r in ok if r["season"] < y], seasons, True); c = lambda key, y, rows=ok: F.season_corr([r for r in rows if r["season"] == y], key, "vs_price_ppr"); d = [c("all19", y) - c("earlier", y) for y in seasons]; lo, hi = rng(d)
    R = {f"1 the call lines up better with the results: {np.mean([c('earlier', y) for y in seasons]):.3f} to {np.mean([c('all19', y) for y in seasons]):.3f}, {np.mean(d):+.4f} [95% {lo:+.4f}, {hi:+.4f}]": lo > 0, f"2 in {NEED} or more of {len(d)} seasons ({sum(x > 0 for x in d)})": sum(x > 0 for x in d) >= NEED}
    say("\nLOOK 2, TARGETS. Correlation of the call with the result against the price, nineteen signals less eleven, by season: " + " ".join(f"{s} {x:+.3f}" for s, x in zip(seasons, d))); per = []
    for k, sign in (("target", 1), ("avoid", -1)):
        a, b = [], []
        for y in seasons:
            t = [r for r in ok if r["season"] == y]; one = bench.ours(t, COEF[y])[k]; two = bench.ours([dict(r, earlier=r["all19"]) for r in t], COEF[y])[k]; a.append(one); b.append(two)
        say(f"  {k}s: eleven {np.mean([r['vs_price_ppr'] for v in a for r in v]):+.2f} a week, {np.mean([sign * r['vs_price_ppr'] > 0 for v in a for r in v]):.1%} right of {sum(map(len, a))}; nineteen {np.mean([r['vs_price_ppr'] for v in b for r in v]):+.2f}, {np.mean([sign * r['vs_price_ppr'] > 0 for v in b for r in v]):.1%} of {sum(map(len, b))}")
        if k == "target": per = [np.mean([r["vs_price_ppr"] for r in y]) - np.mean([r["vs_price_ppr"] for r in x]) for x, y in zip(a, b)]
    lo, hi = rng(per, .1); R[f"3 the target list isn't shown worse: {np.mean(per):+.2f} a week [90% {lo:+.2f}, {hi:+.2f}]"] = hi >= 0
    old = [y for y in SEASONS if y < 2026]; fit = [r for r in ok if r["season"] < 2026]
    for key, new in (("out11", False), ("out19", True)): calls(fit, key, lambda y: [r for r in fit if r["season"] != y], old, new)
    e = [c("out19", y, fit) - c("out11", y, fit) for y in old]; R[f"4 each season of 2012-2025 called from the other 13: better in 9 or more of 14 ({sum(x > 0 for x in e)}; {np.mean(e):+.4f})"] = sum(x > 0 for x in e) >= 9      # 9 of 14: N298
    with_new(True)
    try: m = P.fit(fit)
    finally: with_new(False)
    say("  weights of the new ones on 2012-2025 (points a week for one standard deviation; rounds 1-5 / 6-10 / 11 on): " + " | ".join(f"{p}: " + ", ".join(f"{s} {'/'.join(f'{x:+.2f}' for x in m['w'][p][s])}" for s in NEW if s in m["w"][p]) for p in POS)); return R, d


def look3(ok, say, seasons=SUMMERS):
    d = []
    for y in seasons: t = [dict(r, left=r["vs_price_ppr"] - r["earlier"]) for r in ok if r["season"] == y and r.get("rise") is not None]; d.append(F.season_corr(t, "rise", "left"))
    lo, hi = rng(d); same = max(sum(x > 0 for x in d), sum(x < 0 for x in d)); R = {f"1 the rise says something beyond the price and the call: {np.mean(d):+.3f} [95% {lo:+.3f}, {hi:+.3f}]": lo > 0 or hi < 0, f"2 the same way in 6 or more of {len(d)} summers ({same})": same >= 6}      # 6 of 7: N298
    say("\nLOOK 3, SUMMER. Correlation of the experts' move from June to kickoff with what the price and the call missed (+: risers still did better than their price), by season: " + " ".join(f"{s} {x:+.3f}" for s, x in zip(seasons, d)))
    t = [r for r in ok if r.get("rise") is not None]; [say(f"  {n}: {len(q)} men, {np.mean([r['vs_price_ppr'] for r in q]):+.2f} a week against the price, beat it {np.mean([r['vs_price_ppr'] > 0 for r in q]):.1%}, flopped {np.mean([flop(r) for r in q]):.1%}") for n, f in (("rose a third or more", lambda x: x >= np.log(4 / 3)), ("in between", lambda x: abs(x) < np.log(4 / 3)), ("fell a quarter or more", lambda x: x <= -np.log(4 / 3))) for q in [[r for r in t if f(r["rise"])]]]; return R, d


def run(ok, say):
    say(f"PLAN.md, J90. python3 lab.py --run. {len(ok)} player seasons, picks 1-200, 2012-2026, results Weeks 1-15, PPR; each season from the seasons before it, 2016-2026 graded (look 3: the summers of 2020-2026)"); V = {}
    for name, f in (("1, BUSTS", look1), ("2, TARGETS", look2), ("3, SUMMER", look3)): V[name] = f(ok, say)[0]
    say("\nTHE RULES")
    for k, R in V.items(): say(f"look {k}: {'PASSES' if all(R.values()) else 'DOES NOT PASS'}"); [say(f"  {a}: {'holds' if b else 'FAILS'}") for a, b in R.items()]
    return V


# ---- checks
def dealt(rows, key, seed):
    """every man's signs given to another of his season, position and draft range"""
    g = np.random.default_rng(seed); out = [dict(r) for r in rows]
    for q in F.swap_groups(out): v = [r[key] for r in q]; o = g.permutation(len(q)); [r.__setitem__(key, v[i]) for r, i in zip(q, o)]
    return out


quiet = lambda *a, **k: None
def load():
    global COEF
    rows, ok, COEF = bench.load(); world(rows); F.set_calls(ok, GRADED, lambda y: [r for r in ok if r["season"] < y], "earlier"); return rows, ok


def one1(job):
    """a made-up set of flops: from the tab's odds and e times one dealt sign (a third number: every odds moved that much, a level and no sign)"""
    e, seed, *up = job; g = np.random.default_rng(seed); q = dealt(OK, "risk", seed); j = RISK[seed % len(RISK)]; z = z_risk(q)(q)[:, RISK.index(j)]; b = base([dict(r, c=r.get("earlier", 0.0)) for r in q], "c", COEF[2026]); y = g.random(len(q)) < sig(b + e * z + sum(up)); [r.__setitem__("made", bool(v)) for r, v in zip(q, y)]; R, d = look1(q, quiet, y_=lambda r: r["made"]); held = {k[0]: v for k, v in R.items()}; return all(held[k] for k in "125"), float(np.mean(d)), held


def one2(job):
    """dealt signals; e points a week for each standard deviation of one of them are put into the results"""
    e, seed = job; q = dealt(OK, "new", seed); j = NEW[seed % len(NEW)]; v = np.array([np.nan if r["new"][j] is None else r["new"][j] for r in q]); p = np.array([r["pos"] for r in q]); z = np.zeros(len(q))
    for k in POS: m = (p == k) & ~np.isnan(v); z[m] = (v[m] - v[m].mean()) / (v[m].std() + 1e-9) if m.sum() > 30 else 0
    for r, x in zip(q, z): r["vs_price_ppr"] += e * float(np.clip(x, -3, 3)); r["vs_price_half"] += e * float(np.clip(x, -3, 3))
    F.set_calls(q, GRADED, lambda y: [r for r in q if r["season"] < y], "earlier"); R, d = look2(q, quiet); held = {k[0]: v for k, v in R.items()}; return all(held[k] for k in "12"), float(np.mean(d)), held


def one3(job):
    e, seed = job; g = np.random.default_rng(seed); q = [dict(r) for r in OK if r.get("rise") is not None]
    for grp in F.swap_groups(q):
        v = np.array([r["rise"] for r in grp]); o = g.permutation(len(grp)); v = v[o]
        for r, x in zip(grp, v): r["rise"] = float(x)
    s = np.std([r["rise"] for r in q]); [r.__setitem__("vs_price_ppr", r["vs_price_ppr"] + e * r["rise"] / s) for r in q]; R, d = look3(q, quiet); return all(R.values()), float(np.mean(d)), {k[0]: v for k, v in R.items()}


def take(ok, coef): global OK, COEF; OK, COEF = ok, coef


def power(ok, n=60, only="123"):
    from concurrent.futures import ProcessPoolExecutor
    print("What each look can see: dealt signs with an effect of a known size put in. Share that pass the rules on the error or the correlation (looks 1 and 2: rules 1 and 2, look 1 also 5), share that pass every rule, and the average gain")
    with ProcessPoolExecutor(6, initializer=take, initargs=(ok, COEF)) as ex:
        for name, f, grid, unit in (("1 busts", one1, (0, .2, .3, .4), "log-odds a standard deviation of one sign"), ("2 targets", one2, (0, .4, .7, 1.0), "points a week a standard deviation of one signal"), ("3 summer", one3, (0, .2, .3, .5), "points a week a standard deviation of the rise")):
            for e in grid if name[0] in only else (): r = list(ex.map(f, [(e, i) for i in range(n * (3 if name[0] == "3" else 1))])); print(f"  look {name}, {e} {unit}: {np.mean([x[0] for x in r]):.0%} pass those, {np.mean([all(x[2].values()) for x in r]):.0%} every rule, average {np.mean([x[1] for x in r]):+.4f} ({len(r)} tries)", flush=True)


def count(ok):
    for key, names in (("risk", RISK), ("new", NEW)):
        for s in names: v = {p: [r[key][s] for r in ok if r["pos"] == p] for p in POS}; print(f"{key:<5}{s:<9}" + "  ".join(f"{p} {sum(x is not None for x in q):>4} of {len(q)}" + (f" ({np.percentile([x for x in q if x is not None], 10):.2f}, {np.median([x for x in q if x is not None]):.2f}, {np.percentile([x for x in q if x is not None], 90):.2f})" if any(x is not None for x in q) else "") for p, q in v.items()))
    print("rise    " + "  ".join(f"{y} {sum(r.get('rise') is not None for r in ok if r['season'] == y)} of {sum(r['season'] == y for r in ok)}" for y in SUMMERS)); print("flops, picks 1-120 (known from the tab's record):", f"{np.mean([flop(r) for r in ok if r['adp'] <= TOP]):.1%}", "| men", len(ok), "| seasons", min(r["season"] for r in ok), "to", max(r["season"] for r in ok))


def selftest(rows, ok):
    n = 0
    def check(c, w):
        nonlocal n; n += 1; print("ok  " if c else "BAD ", w); assert c, w
    # the signs come from before the season: change every result of a season and nothing in them moves
    import copy
    q = [dict(r, wk={w: (99.0, 99.0) for w in range(1, 16)}, vs_price_ppr=9.0, vs_price_half=9.0, spot_ppr=99.0, spot_half=99.0, starter=True) if r["season"] == 2021 else dict(r) for r in rows]; a = {(r["season"], r["id"], r["pos"]): (r["risk"], r["new"], r.get("rise")) for r in rows}; [r.pop("rise", None) for r in q]; world(q); check(all((r["risk"], r["new"], r.get("rise")) == a[(r["season"], r["id"], r["pos"])] for r in q), "2021's results changed: no sign of any man moves")
    sign = lambda q: {(r["season"], r["id"], r["pos"]): (r["risk"], r["new"]) for r in q}; b = {k: v[:2] for k, v in a.items()}; moved = lambda q: sorted({k[0] for k, v in sign(q).items() if v != b[k]}); W, T = CACHE["weekly"], CACHE["totals"]
    check(moved(world([dict(r) for r in rows], W={k: ({n: 1.7 * x + 1 for n, x in v.items()} if k[0] == 2021 else v) for k, v in W.items()})) == [2022], "2021's weekly sums changed: only 2022's men move"); check(moved(world([dict(r) for r in rows], T={y: ({g: dict(v, g=max(1, v["g"] - 1), tsh_avg=9.0) for g, v in t.items()} if y == 2021 else t) for y, t in T.items()})) == [2023], "and 2021's season totals: only 2023's")
    m = [r for r in rows if r["yexp"] and not r["prev"]]; check(len(m) > 30 and all(r["risk"]["missed2"] >= .5 for r in m) and all(r["risk"]["missed2"] == 1.0 for r in m if r["yexp"] >= 2 and not T.get(r["season"] - 2, {}).get(r["gsis"])) and all(r["risk"]["missed2"] is None for r in rows if r["yexp"] == 0 and not r["prev"]), f"the {len(m)} men who missed all of last season are counted as having missed it, rookies aren't"); u = [r for r in rows if r.get("rise")]; check(all((r["rise"] > 0) == (r["june_place"] > r["now_place"]) for r in u), "a rise is a better place than in June")
    s = 2021; g = np.random.default_rng(1); noise = [dict(r, vs_price_ppr=float(g.normal()), vs_price_half=float(g.normal()), starter=bool(g.random() < .5)) if r["season"] >= s else dict(r) for r in ok]
    for o in (ok, noise): F.set_calls(o, [s], lambda y: [r for r in o if r["season"] < y], "earlier"); calls(o, "all19", lambda y: [r for r in o if r["season"] < y], [s], True)
    pick = lambda o, k: [r[k] for r in o if r["season"] == s]; check(pick(ok, "all19") == pick(noise, "all19") and np.array_equal(busts(ok, s)[2], busts(noise, s)[2]), "results from 2021 on replaced by noise: 2021's calls and flop odds don't move"); check(P.SIGNALS == OLD and P.signals is old_signals, "the site's eleven signals are back in place after a fit with nineteen")
    check(np.abs(np.array(pick(ok, "all19")) - np.array(pick(ok, "earlier"))).max() > .1, "nineteen signals give other calls than eleven")
    for j in NEW: k = [dict(r, new={**r["new"], j: None}) for r in ok if r["season"] <= s]; calls(k, "all19", lambda y: [r for r in k if r["season"] < y], [s], True); check(np.abs(np.array(pick(k, "all19")) - np.array(pick(ok, "all19"))).max() > .005, f"without {j} some calls move")
    q = [r for r in ok if r["season"] <= s]; Z = z_risk(q)(q)      # made-up flops, so that no real weight is seen here
    for i, j in enumerate(RISK): y = g.random(len(q)) < sig(-1 + .5 * Z[:, i]); m = [dict(r, made=bool(v)) for r, v in zip(q, y)]; k = [dict(r, risk={**r["risk"], j: None}) for r in m]; check(np.abs(busts(k, s, lambda r: r["made"])[2] - busts(m, s, lambda r: r["made"])[2]).max() > .02, f"without {j} some flop odds move")
    take(ok, COEF); won = lambda x: sum(v[0] for v in x); p1 = [one1((.8, i)) for i in range(3)]; check(won(p1) >= 2 and sum(all(v[2].values()) for v in p1) >= 2, "look 1 finds a big planted sign, by every rule"); p0 = [one1((0, i)) for i in range(4)]; check(won(p0) <= 1, "and doesn't pass dealt ones"); up = [one1((0, i, .6)) for i in range(3)]; check(all(v[1] < -.01 for v in up) and won(up) == 0, "nor flop odds that are only at the wrong level: the error falls, the look doesn't pass"); p2 = [one2((1.5, i)) for i in range(3)]; check(won(p2) >= 2 and sum(all(v[2].values()) for v in p2) >= 2, "look 2 finds a big planted signal, by every rule"); p0 = [one2((0, i)) for i in range(3)]; check(won(p0) <= 1, "and doesn't pass dealt ones"); p3 = [one3((2.5, i)) for i in range(4)]; check(won(p3) >= 3, "look 3 finds a big planted rise")
    u = np.repeat([.1, .2, .3, .5], 200); hit = np.concatenate([np.arange(200) < 200 * q for q in (.1, .2, .3, .5)]).astype(float); check(apart(u, hit) == [] and apart(u + .1 * (u == .5), hit) == [.35] and apart(u[:50], 1 - hit[:50]) == [], "a band 10 points off is caught, a right one isn't, a thin one isn't judged")
    made = [dict(r, vs_price_ppr=(v := r["earlier"] + float(g.normal()) * 4), vs_price_half=v, starter=bool(g.random() < .4)) if "earlier" in r else dict(r, vs_price_ppr=(v := float(g.normal()) * 4), vs_price_half=v) for r in dealt(dealt(ok, "risk", 5), "new", 6)]; F.set_calls(made, GRADED, lambda y: [r for r in made if r["season"] < y], "earlier"); L = []; V = run(made, lambda s="", end="\n": L.append(s))
    check([len(R) for R in V.values()] == [5, 4, 2] and any("THE RULES" in s for s in L), "the whole run goes through on dealt signs and made-up results"); check(all((float(k.split("Avoids: ")[1].split(" points")[0]) > 0) == bool(v) for k, v in V["1, BUSTS"].items() if k[0] == "3" and "+0.0" not in k and "-0.0" not in k), "rule 3 holds when the printed difference is above 0")
    late = [dict(r, vs_price_ppr=-9.0) if r["season"] == 2026 and r["adp"] > TOP else r for r in made]; check(look1(late, quiet)[1] == look1(made, quiet)[1] and [k for k in look1(late, quiet)[0] if k[0] != "3"] == [k for k in V["1, BUSTS"] if k[0] != "3"], "look 1 is graded on picks 1-120 only, rules 1, 2, 4 and 5")
    L2 = []; look1(late, lambda x="", end="\n": L2.append(x)); said = lambda L: [x for x in L if "%-" in x and " and " in x and "(" in x]; check(said(L2) == [x for x in said(L) if x in said(L2)] and len(said(L2)) >= 3, "and so are the bands it prints")
    X = g.normal(size=(4000, 2)); off = g.normal(size=4000); y = g.random(4000) < sig(off + X @ [.5, 0] + .3); w = push(X, y.astype(float), off, 1.0); check(abs(w[0] - .5) < .12 and abs(w[1]) < .12 and abs(w[2] - .3) < .12, "the ridge logistic finds planted weights"); check(np.abs(push(X, y.astype(float), off, 1e7)[:2]).max() < .01, "and a hard pull leaves the tab's odds alone")
    r = next(r for r in rows if r["name"] == "Justin Jefferson" and r["season"] == 2023); check(abs(r["prev"]["ay"] / r["prev"]["tgt"] - r["new"]["depth"]) < .35, "air yards a target: two sources agree on one man"); check(all(r["risk"]["rookie"] in (0.0, 1.0, None) for r in rows) and all(r["new"]["capital"] is None for r in rows if r["yexp"] is not None and r["yexp"] >= YOUNG), "rookies and draft capital only where they belong")
    global WEEKLY; keep, WEEKLY = WEEKLY, WEEKLY.format(2015)      # every year reads 2015's file
    try: last_season(); bad = False
    except AssertionError: bad = True
    finally: WEEKLY = keep
    check(bad, "a weekly file of another year stops the run"); print(f"self-test: {n} passed")


def main():
    rows, ok = load(); print(f"{len(ok)} player seasons, 2012-2026, picks 1-200; results Weeks 1-15")
    if "--count" in sys.argv: return count(ok)
    if "--selftest" in sys.argv: return selftest(rows, ok)
    if "--power" in sys.argv: return power(ok, only=sys.argv[-1] if sys.argv[-1].isdigit() else "123")
    if "--run" in sys.argv:
        out = os.path.join(HERE, "out", "lab.txt"); f = open(out, "x")      # this runs once: a file that is there stops it; every line is written as it's printed
        def say(s="", end="\n"): print(s, end=end, flush=True); f.write(s + end); f.flush()
        run(ok, say); f.close()


if __name__ == "__main__": main()
