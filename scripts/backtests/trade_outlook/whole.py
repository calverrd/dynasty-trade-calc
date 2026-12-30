"""J74. The Trade Finder and the "Would you take it?" card on whole made-up leagues of 2015-2023, graded on what each team's lineup went on to score. PLAN2.md has the forms and the rules.
  python whole.py RAW TRADE_LAB [--shuffle] [--procs N]      -> out/whole.txt, out/whole.json. --shuffle deals results among men of one position and nearly one price, as lab.py does (nothing is written)
TRADE_LAB: leagues/ (leagues.py), finds/ (finder.mjs: today's page, run in them), prices.csv."""
import itertools, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import team as M  # noqa: E402  J73's lab (M.J), whole-team lineups
from pageval import edge  # noqa: E402  the page's own trade formula

J = M.J; YEARS = J.YEARS; SHOWN, EACH_PARTNER, EACH_MAN = 12, 2, 2      # the page's own: 12 trades shown, 2 a partner, a man in 2 at most
FIRST, ALSO = 1500, 500; BENCH, STAR, LEAVE = (0., .1, .2, .3), (1., 1.15, 1.3), (0., 1., 2., 3.)      # judgement (N272): how many trades the plain reading passes on to the knobs: the best for me among those that don't cost the partner, and the best for me of all; what a bench man counts for beside a starter; the power a man's worth is raised to (1 = no bonus for stars); what the partner has to gain by our reading, % of his lineup: the best trade for me is often one we misread for him, so 0 on paper can be a loss
LONG = ("F1", "F2", "F3", "F4")      # J73's answer for seasons two and three (out/run.json); this season's worth is today's page's own (J73: ours doesn't beat it)
KIND = dict(rebuild="long", contender="now"); KNOBS = list(itertools.product(BENCH, STAR, LEAVE)); PLAIN = (0., 1., 0.); PARTS = ["value", "now", "fut", "fit", "roster", "depth", "age", "agree", "picks"]; NAME = dict(now="CONTENDERS, this season", long="REBUILDERS, seasons two and three")
APART = J.APART; T90, T98 = 1.8595, 2.8965      # Student's t with 8 degrees of freedom: one-sided 95% and 99%
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def expected(k, raw, lab, shuffle):
    """what each man is worth to a lineup, men x 2: this season = the page's own market value for the season; seasons two and three = J73's form, league points over a replacement. {(summer, summer also left out or None): men x 2}; (summer, "price") = the same read from the price at his position alone
    No summer within two years of the one read is in the fit: it would share a season with it (Fable on J76, Dec 29)"""
    l, d, Y, rate, gm, yr, pos, _, _, m, _ = J.load(raw, lab, k, shuffle); E, fit = {}, {}; X = {None: J.design(d, LONG, rate, gm), "price": J.design(d, ("F1",), rate, gm)}
    for y in YEARS:
        for s in [None, "price"] + far(y):
            tr = tuple(z for z in YEARS if abs(z - y) > 2 and z != s); q = "price" if s == "price" else None; assert len(tr) >= 3
            if (y, tr, q) not in fit: fit[(y, tr, q)] = J.fitted(X[q], Y["long"], yr, pos, tr, [y])
            e = E[(y, s)] = np.zeros((len(d), 2)); h = yr == y; e[h, 0], e[h, 1] = m[h], fit[(y, tr, q)][h]
    return l, d, E, m


def far(y): return [z for z in YEARS if abs(z - y) > 2]      # the summers that share no season with y's


def dealt(d, m, shuffle):
    """who a man's results come from: himself; shuffled, a man of his position and summer at nearly his price: the dynasty price for seasons two and three, this season's own market value for this season
    (Dec 29: both used to go by the dynasty price, which also wiped out what this season's price says, so a contender's own reading looked wrong in every shuffled run)"""
    ids = d.id.values; deal = [{}, {}]
    if shuffle:
        rng = np.random.default_rng(74)
        for j, v in ((1, d.p1.values), (0, -np.nan_to_num(m))):
            for y in YEARS:
                for p in J.POS: h = np.flatnonzero((d.yr == y) & (d.pos == p)); h = h[np.argsort(v[h], kind="stable")]; q = np.concatenate([rng.permutation(h[i:i + 8]) for i in range(0, len(h), 8)]); deal[j].update(zip(h, ids[q]))
    return lambda i, j: deal[j].get(i, ids[i])


def pick(rows, s, ok):
    """the page's way to a list: best first, no man in more than two trades with one partner, two trades a partner, twelve in all. rows: [partner, sent, got, ...]"""
    used, per, top = {}, {}, []
    for i in np.argsort(-s, kind="stable"):
        if not ok[i]: continue
        o, a, b = rows[i][:3]
        if per.get(o, 0) >= EACH_PARTNER or any(used.get((o, m), 0) >= EACH_MAN for m in a + b): continue
        per[o] = per.get(o, 0) + 1; top.append(int(i))
        for m in a + b: used[(o, m)] = used.get((o, m), 0) + 1
        if len(top) >= SHOWN: break
    return top


def stars(e, g):
    """the bonus for stars: worth to the power g, scaled so that the first 100 men together stay worth what they were"""
    x = np.maximum(e, 0) ** g; return x * (np.sort(np.maximum(e, 0), axis=0)[-100:].sum(0) / np.sort(x, axis=0)[-100:].sum(0))


def rank_corr(a, b):
    from scipy.stats import spearmanr
    return float(spearmanr(a, b).statistic) if len(a) >= 20 and np.std(a) > 0 and np.std(b) > 0 else np.nan


def league(L, F):
    """the two files of a league, checked against each other"""
    n = len(L["row"]); row = [L["row"][str(9000000 + i)] for i in range(n)]; teams = F["rosters"]; on = [m for t in teams for m in t]
    if len(on) != len(set(on)) or len({len(t) for t in teams}) != 1 or not set(on) <= set(range(n)): raise ValueError("a man on two teams, or teams of different sizes")
    if sorted(sorted(t) for t in teams) != sorted(sorted(int(i) - 9000000 for i in r["players"]) for r in L["body"][next(q for q in L["body"] if q.endswith("/rosters"))]): raise ValueError("the Finder ran on other rosters")      # the page lists the teams by name (Team1, Team10, ...)
    if len(F["teams"]) != 4 or any(not t["raw"] or not t["shown"] or not t["cards"] for t in F["teams"]): raise ValueError("a team without trades")
    return np.array(row), teams, sorted(set(range(n)) - set(on)), np.array([F["val"][str(i)][0] for i in range(n)], float)


def one(a):
    """one league type: every made-up league's lists and cards, graded"""
    raw, lab, k, shuffle = a; l, d, E, m = expected(k, raw, lab, shuffle); W = M.Weekly(J.Seasons(raw), l); pn = np.array([J.POS.index(p) for p in d.pos], np.int32); V2 = {(i, z): v for i, z, v in zip(d.id, d.yr, d.v)}; TOP = d.groupby('yr').v.max(); who = dealt(d, m, shuffle); res = []
    for f in sorted(f for f in os.listdir(f"{lab}/finds") if f[0] == k and f.endswith(".json")):
        L, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds")); y = L["yr"]; row, teams, free, val = league(L, F); pos = pn[row]
        def points(t):
            """a team's points: this season, and seasons two and three together"""
            p = [W.points([(who(row[i], int(z > y)), int(pos[i])) for i in t], z) for z in (y, y + 1, y + 2)]; return p[0], p[1] + p[2]
        def later(a_, b_):
            """what I got against what I sent, graded by the page's formula at the prices of two summers later (a man off that list is worth nothing); after 2021 not known"""
            return edge([V2.get((who(row[i], 1), y + 2), 0.) for i in b_], [V2.get((who(row[i], 1), y + 2), 0.) for i in a_], TOP[y + 2]) if y + 2 <= YEARS[-1] else 0.
        res += [dict(r, k=k, y=y, seed=L["seed"]) for r in grade(F, teams, free, val, pos, {s: e[row] for (z, s), e in E.items() if z == y}, W.sl, points, later, y)]
    return res


def grade(F, teams, free, val, pos, E, sl, points, later, y):
    """one league: the lists of its four teams and the cards, graded. E: {None, "price", or a summer the knobs are chosen for: men x 2}; points(team) -> this season, seasons two and three; later(sent, got) -> my edge at the market two summers on"""
    size = len(teams[0]); memo = {}; res = []
    def real(t):
        q = tuple(sorted(t))
        if q not in memo: memo[q] = points(q)
        return memo[q]
    def did(me, o, a_, b_):
        """what the trade did to both teams' points, against not trading: me this season, me in seasons two and three, them, them; in points"""
        return [q - p for t, s_, g_ in ((me, a_, b_), (o, b_, a_)) for p, q in zip(real(teams[t]), real(M.settle(teams[t], s_, g_, size, val, free)))]
    base = [real(t) for t in teams]; kinds = F["kinds"]; hz = {"contender": (1., 0.), "rebuild": (0., 1.)}      # a team in between counts both, each against its own spread
    e0 = E[None]; eb = [[M.expect(t, e0[:, j], pos, sl) for j in (0, 1)] for t in teams]
    for t in F["teams"]:
        rows, me, h = t["raw"], t["me"], KIND[t["kind"]]; hj = J.HOR.index(h); T3 = [(r[0], r[1], r[2]) for r in rows]; gated, gap = np.array([r[5] for r in rows], bool), np.array([r[4] for r in rows]); D = {}; plain = M.many(T3, me, teams, pos, e0, val, free, sl, 0.); po = np.array([r[0] for r in rows]); eo = np.array(eb)[po] / 100
        hx = np.array([hz.get(kinds[r[0]], (.5, .5)) for r in rows]); by = np.argsort(-plain[:, hj], kind="stable"); fine = (plain[by, 2:] / eo[by] * hx[by]).sum(1) >= 0; best = np.union1d(by[fine][:FIRST], by[:ALSO])
        byp = M.many(T3, me, teams, pos, E["price"], val, free, sl, 0.); bp = np.argsort(-byp[:, hj], kind="stable"); fp = (byp[bp, 2:] / eo[bp] * hx[bp]).sum(1) >= 0; bestp = np.union1d(bp[fp][:FIRST], bp[:ALSO])
        for skip in list(E):
            at_ = bestp if skip == "price" else best; few = [T3[i] for i in at_]
            for b, g in itertools.product(BENCH, STAR):
                x = M.many(few, me, teams, pos, stars(E[skip], g), val, free, sl, b); his = (x[:, 2:] / eo[at_] * hx[at_]).sum(1)
                for v in LEAVE:
                    ok = (x[:, hj] > 0) & (his >= v); D[(skip, b, g, v)] = [int(at_[i]) for i in pick(few, x[:, hj], ok)]
                    if skip is None: D[("fair", b, g, v)] = [int(at_[i]) for i in pick(few, x[:, hj], ok & (gap[at_] <= 0))]
        at = {(r[0], tuple(r[1]), tuple(r[2])): i for i, r in enumerate(rows)}; now = [at[(q["them"], tuple(q["send"]), tuple(q["get"]))] for q in t["shown"]]; D["now"] = now; D["any"] = pick(rows, np.random.default_rng(y * 100 + me).random(len(rows)), np.ones(len(rows), bool))
        g_ = {i: did(me, *T3[i]) for i in {i for v in D.values() for i in v}}; tj = lambda o: [0, 1] if kinds[o] == "retool" else [0] if kinds[o] == "contender" else [1]
        def mean(v):      # in % of what the team scored without the trade: my gain in my horizon, the partner's in his, how often I was ahead, how many, my other horizon, the price gap, men got less men sent, and my gain from as many of today's list, its first ones, and the market's edge my way two summers later
            if not v: return [0., 0., .5, 0, 0., 0., 0., float(np.mean([100 * g_[i][hj] / base[me][hj] for i in now])), 0.]
            p = lambda i, o, q, j: 100 * g_[i][q + j] / base[o][j]
            return [float(np.mean(z)) for z in ([p(i, me, 0, hj) for i in v], [np.mean([p(i, T3[i][0], 2, j) for j in tj(T3[i][0])]) for i in v], [g_[i][hj] > 0 for i in v])] + [len(v)] + [float(np.mean(z)) for z in ([p(i, me, 0, 1 - hj) for i in v], gap[v], [len(T3[i][2]) - len(T3[i][1]) for i in v], [100 * g_[i][hj] / base[me][hj] for i in now[:len(v)]], [later(*T3[i][1:]) for i in v])]
        cards = []      # both sides of each card, in the side's own horizon: [horizon, side, the card's total, our reading in % of the lineup, the real gain in %, men got less sent, our reading and the real gain in points, our reading from the price alone in %, the card's parts]
        for i, A, B in t["cards"]:
            z = g_.get(i) or did(me, *T3[i]); o = T3[i][0]
            for s_, (tm, q, c) in enumerate(((me, 0, A), (o, 2, B))):
                if kinds[tm] in KIND or not s_:
                    j = hj if not s_ else J.HOR.index(KIND[kinds[tm]]); cards.append([j, s_, c["s0"], 100 * plain[i, q + j] / eb[tm][j], 100 * z[q + j] / base[tm][j], (len(T3[i][2]) - len(T3[i][1])) * (1 - 2 * s_), plain[i, q + j], z[q + j], 100 * byp[i, q + j] / eb[tm][j]] + [c["c"].get(p, 0.) for p in PARTS])
                if set(c["c"]) - set(PARTS): raise ValueError(f"a part of the card we don't know: {set(c['c']) - set(PARTS)}")
        res.append(dict(me=me, h=h, lists={q: mean(v) for q, v in D.items()}, same={q: D[(None, *q)] == D[(None, *PLAIN)] for q in KNOBS}, gate=float(np.mean(gated[D[(None, *PLAIN)]])) if D[(None, *PLAIN)] else 0., cards=cards))
    return res


def stat(v, t=T90): v = np.asarray(v, float); s = t * v.std(ddof=1) / len(v) ** .5; return v.mean(), v.mean() - s, v.mean() + s
def up(v): return int((np.asarray(v) > 0).sum())
def fmt(v): m, lo, hi = stat(v); return f"{m:+.2f} [{lo:+.2f}, {hi:+.2f}], {up(v)} of {len(v)}"


def judge(R, h):
    """PLAN2's rule for the lists of one horizon. The 12-team leagues decide; the 24-team type may not go the other way and gets its own line"""
    Q = [r for r in R if r["h"] == h]; ks = sorted({r["k"] for r in Q}); main = [k for k in ks if J.LG[k]["teams"] < 20]; G = {}
    for r in Q:
        for q, v in r["lists"].items(): G.setdefault((q, r["y"], r["k"]), []).append(v)
    G = {q: np.mean(v, axis=0) for q, v in G.items()}; g = lambda q, y, i=0, K=None: float(np.mean([G[(q, y, k)][i] for k in (K or main)]))      # each league type counts the same
    def choose(z):
        """the knobs for a summer: chosen on the summers that share no season with it, with fits that never saw it. Best for me among those that left the partner no worse off than rule 6 asks; if none did, the kindest to him"""
        o = far(z); m = {b: (np.mean([g((z, *b), y) for y in o]), np.mean([g((z, *b), y, 1) for y in o])) for b in KNOBS}; need = min(0., np.mean([g("now", y, 1) for y in o])); ok = [b for b in KNOBS if m[b][1] >= need]
        return max(ok, key=lambda b: (round(m[b][0], 9), b == PLAIN)) if ok else max(KNOBS, key=lambda b: m[b][1])
    walk = {z: choose(z) for z in YEARS}
    N = lambda z, i=0, K=None, s=None: g((s, *walk[z]), z, i, K); T_ = lambda z, i=0, K=None: g("now", z, i, K); D_ = lambda z, K=None, s=None: N(z, 0, K, s) - N(z, 7, K, s); lead = [D_(z) for z in YEARS]; kd = {k: float(np.mean([D_(z, [k]) for z in YEARS])) for k in ks}; own = [N(z) for z in YEARS]; fair = [D_(z, None, "fair") for z in YEARS]; low = lambda v: stat(v)[1]
    ap = [D_(z) for z in APART]; a5 = np.mean(ap) - 2.1318 * np.std(ap, ddof=1) / 5 ** .5      # t, 4 degrees of freedom
    rule = {"1 low end above 0": low(lead) > 0, "2 better in 7 of 9": up(lead) >= 7, "3 2021-2023": np.mean(lead[-3:]) >= 0, "4 every league type": min(kd.values()) >= 0, "5 better than no trade": low(own) > 0, "6 the partner": np.mean([N(z, 1) for z in YEARS]) >= min(0., np.mean([T_(z, 1) for z in YEARS])), "7 without a price edge": np.mean(fair) > 0 and up(fair) >= 6}
    old = YEARS[:-2]; keep = [N(z, 8) for z in old]
    PR = lambda z, i=0, K=None: g(("price", *walk[z]), z, i, K); over = [N(z) - PR(z) for z in YEARS]
    if h == "long": rule["8 summers that share no season"] = bool(a5 > 0); rule["9 still worth it"] = np.mean(keep) >= 0; rule["10 not under price alone"] = np.mean(over) >= 0
    line = lambda n, q: say(f"  {n}: my team {fmt([q(z) for z in YEARS])} summers up; the partner {np.mean([q(z, 1) for z in YEARS]):+.2f}; my team ahead in {100 * np.mean([q(z, 2) for z in YEARS]):.0f}% of the trades; {np.mean([q(z, 3) for z in YEARS]):.1f} trades a list; my other horizon {np.mean([q(z, 4) for z in YEARS]):+.2f}; the market's gap {np.mean([q(z, 5) for z in YEARS]):+.1f}% my way; men got less sent {np.mean([q(z, 6) for z in YEARS]):+.2f}; the market two summers later (2015-2021) {np.mean([q(z, 8) for z in YEARS[:-2]]):+.1f}% my way, up in {up([q(z, 8) for z in YEARS[:-2]])} of 7")
    say(f"\n{NAME[h]}: what the trades on a list did to a team's points, % of what it scored without them ({len(Q)} teams)"); line("any trades in the value window", lambda z, i=0: g("any", z, i)); line("today's Finder", T_); line("the new list", N)
    if h == "long": line("a list by the price at a position alone", PR); say(f"  the new list over the one by price alone: {fmt(over)} summers better")
    say(f"  today's list cut to as many trades as the new one: my team {fmt([N(z, 7) for z in YEARS])}"); line("the new list, no trade where the market has me ahead", lambda z, i=0: N(z, i, None, "fair"))
    say("  the new list over as many from the top of today's: " + fmt(lead) + " summers better (" + ", ".join(f"{z} {x:+.2f}" for z, x in zip(YEARS, lead)) + f"); 2021-2023 {np.mean(lead[-3:]):+.2f}; " + "; ".join(f"league {q} {x:+.2f}" for q, x in kd.items()) + f"; no price edge {np.mean(fair):+.2f}, {up(fair)} of 9; summers that share no season {np.mean(ap):+.2f}, low end {a5:+.2f}")
    say("  by league: " + "; ".join(f"{k} today {np.mean([T_(z, 0, [k]) for z in YEARS]):+.2f}, new {np.mean([N(z, 0, [k]) for z in YEARS]):+.2f} ({up([D_(z, [k]) for z in YEARS])} of 9)" for k in ks))
    say("  knobs (bench / stars / the partner's least gain) chosen without each summer: " + ", ".join(f"{z} " + "/".join(f"{x:g}" for x in walk[z]) for z in YEARS)); mean9 = lambda q, i=0: np.mean([g((None, *q), z, i) for z in YEARS])
    say("  on all nine, no test (me, the partner): bench and stars at a least gain of 0: " + ", ".join(f"{b:g}/{s:g} {mean9((b, s, 0.)):+.2f}, {mean9((b, s, 0.), 1):+.2f}" for b, s in itertools.product(BENCH, STAR)) + "; the least gain with no bench and no bonus: " + ", ".join(f"{v:g}% {mean9((0., 1., v)):+.2f}, {mean9((0., 1., v), 1):+.2f}, {mean9((0., 1., v), 3):.1f} trades" for v in LEAVE))
    pl = [N(z) - g((None, *PLAIN), z) for z in YEARS]; say(f"  what the knobs add over none at all: {fmt(pl)}; of the new lists' trades {100 * np.mean([r['gate'] for r in Q]):.0f}% are ones today's need gate drops")
    big = [k for k in ks if k not in main]
    if big: b_ = [D_(z, big) for z in YEARS]; say(f"  24 teams alone (made-up teams of 13, no rule): {fmt(b_)} summers better; the partner {np.mean([N(z, 1, big) for z in YEARS]):+.2f}, today's list {np.mean([T_(z, 1, big) for z in YEARS]):+.2f}")
    ok = all(rule.values()); say("  => " + ("PASSES" if ok else "FAILS on " + ", ".join(q for q, v in rule.items() if not v))); return dict(passes=bool(ok), rule={q: bool(v) for q, v in rule.items()}, lead=lead, by_type={k: [D_(z, [k]) for z in YEARS] for k in ks}, over_price=over, new=own, today=[T_(z) for z in YEARS], walk={str(z): walk[z] for z in YEARS}, knobs={"/".join(f"{x:g}" for x in q): [float(mean9(q)), float(mean9(q, 1))] for q in KNOBS})


def cards(R, h):
    """PLAN2's second question: does the card's total order trades by what they really did, and does each of its parts?"""
    hj = J.HOR.index(h); C = {}; B = {}
    for r in R:
        a = np.array(r["cards"], float); a = a[a[:, 0] == hj]
        for s_ in (0, 1):
            q = a[a[:, 1] == s_]
            if len(q) < 20: continue
            C.setdefault((r["y"], r["k"]), []).append((rank_corr(q[:, 2], q[:, 4]), rank_corr(q[:, 3], q[:, 4]), rank_corr(q[:, 8], q[:, 4]))); B.setdefault((r["y"], r["k"]), []).append(q - np.concatenate([np.zeros(2), q[:, 2:5].mean(0), np.zeros(4), q[:, 9:].mean(0)]))      # each team's own cards against each other
    ks = sorted({k for _, k in C}); main = [k for k in ks if J.LG[k]["teams"] < 20]; m = {q: np.nanmean(v, axis=0) for q, v in C.items()}; g = lambda y, i, K=None: float(np.mean([m[(y, k)][i] for k in (K or main)])); lead = [g(y, 1) - g(y, 0) for y in YEARS]; kd = {k: float(np.mean([g(y, 1, [k]) - g(y, 0, [k]) for y in YEARS])) for k in ks}; over = [g(y, 1) - g(y, 2) for y in YEARS]
    rule = {"low end above 0": stat(lead)[1] > 0, "7 of 9": up(lead) >= 7, "2021-2023": np.mean(lead[-3:]) >= 0, "every league type": min(kd.values()) >= 0, **({"not under price alone": np.mean(over) >= 0} if h == "long" else {})}; ok = all(rule.values())
    say(f"\nTHE CARD, {NAME[h]}: how well it orders a team's trades by what they really did (rank correlation, 1 = perfectly): the card's total {fmt([g(y, 0) for y in YEARS])} summers above 0; our reading of the lineup {fmt([g(y, 1) for y in YEARS])}; ours over the card {fmt(lead)} better (" + ", ".join(f"{k} {x:+.2f}" for k, x in kd.items()) + ")" + (f"; the reading from price alone {fmt([g(y, 2) for y in YEARS])}, ours over it {fmt(over)} better" if h == "long" else "") + " => " + ("PASSES" if ok else "FAILS on " + ", ".join(q for q, v in rule.items() if not v)))
    sl = {p: [] for p in PARTS}; on = {k: [p for i, p in enumerate(PARTS) if min(np.std(np.concatenate(B[(y, k)])[:, 9 + i]) for y in YEARS) > 1e-6] for k in ks}; live = [p for p in PARTS if any(p in on[k] for k in ks)]      # a part some league types never score (depth) is read on the types that do
    for y in YEARS:
        co = {p: [] for p in live}
        for k in ks:
            q = np.concatenate(B[(y, k)]); X = q[:, [9 + PARTS.index(p) for p in on[k]]]
            for p, c in zip(on[k], np.linalg.solve(X.T @ X + 1e-6 * np.eye(len(on[k])), X.T @ q[:, 4])): co[p].append(c)
        for p in live: sl[p].append(float(np.mean(co[p])))
    tag = {}
    for p in live: mm, lo, hi = stat(sl[p], T98); tag[p] = "right way" if lo > 0 and up(sl[p]) >= 8 else "wrong way" if hi < 0 and up(sl[p]) <= 1 else "no sign either way"
    say("  its parts, all at once: real points (%) that go with one card point: " + "; ".join(f"{p} {np.mean(sl[p]):+.3f} ({up(sl[p])} of 9 above 0; {tag[p]})" for p in live) + ("; never scored here: " + ", ".join(p for p in PARTS if p not in live) if len(live) < len(PARTS) else ""))
    a = np.concatenate([np.array(r["cards"], float) for r in R]); a = a[a[:, 0] == hj]
    say("  by men got less men sent: real gain" + (" (what our reading expected), league points a trade: " if h == "long" else ", league points a trade: ") + "; ".join(f"{int(n):+d}: {a[a[:, 5] == n, 7].mean():+.1f}" + (f" ({a[a[:, 5] == n, 6].mean():+.1f})" if h == "long" else "") + f", {int((a[:, 5] == n).sum())} sides" for n in np.unique(a[:, 5])))
    return dict(passes=bool(ok), rule={q: bool(v) for q, v in rule.items()}, card=[g(y, 0) for y in YEARS], ours=[g(y, 1) for y in YEARS], parts={p: [float(x) for x in sl[p]] for p in live}, tags=tag)


def main(raw, lab, shuffle, procs):
    import hashlib
    git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip(); sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:12]; t0 = time.time()
    if not shuffle and git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in ("PLAN2.md", "whole.py", "team.py", "lineup.c", "leagues.py", "finder.mjs", "lab.py", "pageval.py")]): sys.exit("the plan and the code must be committed before a real run")
    n = {k: len([f for f in os.listdir(f"{lab}/finds") if f[0] == k]) for k in J.LG}; assert set(n.values()) == {27} or shuffle, f"leagues missing: {n}"
    say(f"stamp: PLAN2.md {sha('PLAN2.md') if os.path.exists(os.path.join(HERE, 'PLAN2.md')) else 'not written'}, whole.py {sha('whole.py')}, commit {git('log', '-1', '--format=%h at %cI')}; " + ("SHUFFLED RESULTS" if shuffle else "real results") + f"; leagues {n}, summers {YEARS[0]}-{YEARS[-1]} (9), results through 2025; no summer within two years of the one read is in its fit or chooses its knobs")
    with ProcessPoolExecutor(procs) as ex: R = [r for q in ex.map(one, [(raw, lab, k, shuffle) for k in J.LG]) for r in q]
    still = [q for q in KNOBS if q != PLAIN and all(r["same"][q] for r in R)]; assert not still, f"knobs that never change a list: {still}"
    o = dict(lists={h: judge(R, h) for h in J.HOR}, cards={h: cards(R, h) for h in J.HOR}); say(f"\n{time.time() - t0:.0f} seconds")
    if not shuffle: open(os.path.join(HERE, "out", "whole.txt"), "w").write("\n".join(out_) + "\n"); json.dump(o, open(os.path.join(HERE, "out", "whole.json"), "w"))


if __name__ == "__main__":
    a = sys.argv[1:]; p = 4
    if "--procs" in a: i = a.index("--procs"); p = int(a[i + 1]); del a[i:i + 2]
    s = "--shuffle" in a; a = [x for x in a if x != "--shuffle"]
    if len(a) != 2 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    main(a[0], a[1], s, p)
