"""J79. The Trade Chart's contender and rebuilder BUY / SELL tags: do the men they name go on to score more, or less, than the men priced beside them? PLAN7.md has the rules.
  python tags.py RAW TRADE_LAB --shuffle N     the trial: N times, results and later prices dealt among men of one position and nearly one price; how often each rule says yes by luck. Nothing is written, nothing real is read
  python tags.py RAW TRADE_LAB                 the real run, once: out/tags.txt and out/tags.json; stops if they are there
  python tags.py RAW TRADE_LAB --mine DIR      this file's copy of the page's rule, a file a league, for page_tags.mjs to hold against the page itself (no result read)
TRADE_LAB: prices.csv, leagues/, finds/ (what the page itself made of each man's value, seed 0), odds/ (mix.py: the 2.0 odds, from fits that never saw his class)."""
import json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import whole as H  # noqa: E402  J74's loader; H.J is J73's lab

J, YEARS, LONG = H.J, H.YEARS, H.LONG; RULE, KINDS = "ACD", "ABCD"      # the three 12-team types decide; 24 teams (B) is printed beside them, as in J74 to J78
# the page's own cuts (index.html strategyTagMap, NUMBERS N85; sellInfo, data/age-curves.json; N53's tiers), copied, not chosen here
TH = dict(QB=5, TE=5, RB=6, WR=6); YOUNG = dict(WR=25.5, TE=25.5, QB=26.5, RB=23.5); MED = dict(RB=14.9, WR=15.0, TE=14.4); HEAD = dict(QB=20, RB=14, WR=14, TE=12); PRE = dict(QB=50., TE=25., RB=40., WR=40.); LIVE = 50.
def cap(sf): return dict(QB=24 if sf else 16, RB=36, WR=48, TE=18)
NAME = dict(cbuy="Contender BUY", csell="Contender SELL", live="Rebuilder BUY, the young one", rsell_age="Rebuilder SELL, age", rsell_gap="Rebuilder SELL, WR / TE 28+ dearer this season", rsell_gate="Rebuilder SELL, price ahead of the production"); SIDE = dict(cbuy=1, csell=-1, live=1, rsell_age=-1, rsell_gap=-1, rsell_gate=-1); OWN = dict(cbuy="now", csell="now", live="long", rsell_age="long", rsell_gap="long", rsell_gate="long")
PAIRS = dict(cbuy=("cbuy",), csell=("csell",), rbuy=("live",), rsell=("rsell_age", "rsell_gap", "rsell_gate")); PNAME = dict(cbuy="Contender BUY", csell="Contender SELL", rbuy="Rebuilder BUY", rsell="Rebuilder SELL"); PSIDE = dict(cbuy=1, csell=-1, rbuy=1, rsell=-1)
T95, T_NEW = float(T_.ppf(.95, 8)), float(T_.ppf(1 - .05 / len(PAIRS), 8)); NEED = 7; APART = J.APART; PLANT = (20, 30, 50)      # N278: a tag holds at one-sided 95%; a new list has to beat the old at 95% shared over the four lists (98.75% each); better in 7 of 9 summers, J73's own bar; a rebuilder's two seasons overlap from one summer to the next, so his figure must also point the same way over the five summers that share none (J73's bar too); PLANT: sizes tried in the trial, to say what a real tag would need
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def ranks(pos, V, R):
    """a man's place at his position by dynasty value and by this season's, among those with both (the page's pool)"""
    ok = (V > 0) & (R > 0); dr, rr = np.full(len(V), 999), np.full(len(V), 999)
    for p in J.POS:
        i = np.flatnonzero(ok & (pos == p)); dr[i[np.argsort(-V[i], kind="stable")]] = np.arange(1, len(i) + 1); rr[i[np.argsort(-R[i], kind="stable")]] = np.arange(1, len(i) + 1)
    return ok, dr, rr


def page(pos, age, V, R, sf, sell=None, q=None, years=None):
    """the page's tags for one league and summer: (contender's rule, rebuilder's rule) a man, '' for none. sell: his age flag; q: the quality check; years: his season in the league (1 = rookie), nan if unknown"""
    n = len(V); C = cap(sf); ok, dr, rr = ranks(pos, V, R); sell = np.zeros(n, bool) if sell is None else sell; q = np.zeros(n, bool) if q is None else q; years = np.full(n, np.nan) if years is None else years; c, r = np.full(n, "", object), np.full(n, "", object)
    for i in np.flatnonzero(ok):
        p, v, d, e = pos[i], V[i], dr[i], rr[i]; g, th, k = d - e, TH[p], C[p]
        if v < 1500 and e > k: continue
        if v >= 2000 and (g <= -th or (d <= k and e > k)): c[i] = "csell"
        elif e <= k and (g >= th or (e <= 8 and g >= 4) or (e <= 12 and d >= 16)): c[i] = "cbuy"
        if age[i] <= YOUNG[p] and g <= -4 and q[i]: r[i] = "live"
        elif sell[i]: r[i] = "rsell_age"
        elif g >= th and p in ("WR", "TE") and age[i] >= 28: r[i] = "rsell_gap"
        elif c[i] == "csell" and not q[i] and years[i] >= 3: r[i] = "rsell_gate"
    return c, r


def past(S, d):
    """what the page knows of a man in August (ppg.json, refresh_rookies.py write_ppg): his points a game in the latest season of 8 games or more, one or two seasons back, to one decimal; a tight end's at 1.5 a catch.
    And whether he already had a season at his mark in his first two years (the same scoring)"""
    x = S.seasons(dict(J.PLAIN[0], tep=.5)); x = x[x.g >= 8]; q = {(i, y): a for i, y, a in zip(x.player_id, x.season, x.ppg)}
    last = np.array([round(q.get((i, y - 1), q.get((i, y - 2), np.nan)), 1) for i, y in zip(d.id, d.yr)]); return last, np.array([x in (1, 2) and any(q.get((i, y - j), 0) >= HEAD[p] for j in range(1, int(x) + 1)) for i, y, p, x in zip(d.id, d.yr, d.pos, d.exp)])


def flag(pos, age, last):
    """the page's age flag (sellInfo): a man of 12 points a game or more in the season it reads"""
    med = np.array([MED.get(p, 0) for p in pos]); low = last < med; return (last >= 12) & (((pos == "RB") & (age >= 27)) | ((pos == "WR") & ((age >= 31) | ((age >= 29) & low))) | ((pos == "TE") & low & (age >= 31)))


def check(pos, exp, odds, hit):
    """the quality check, on the 2.0 odds: a rookie by his tier's cut, a second- or third-year man at 50% or one who already did it"""
    cut = np.array([PRE[p] for p in pos]); return ((exp == 0) & (odds >= cut)) | (np.isin(exp, (1, 2)) & (hit | (odds >= LIVE)))


def blocks(d, yr, pos):
    """the men of one position and summer in eights by their one-QB place, dearest first: each man's neighbours in price"""
    B = []
    for y in np.unique(yr):
        for p in J.POS: h = np.flatnonzero((yr == y) & (pos == p)); h = h[np.argsort(d.p1.values[h], kind="stable")]; B += [h[i:i + 8] for i in range(0, len(h), 8)]
    return B


def deal(d, yr, pos, seed):
    """who gets whose results in a trial: dealt inside each eight, the same way for every league type (as J73's own shuffle). What is dealt is how far a man ended from what his price usually brings (men; never under 0), so a price keeps its worth"""
    rng = np.random.default_rng(7900 + seed); who = np.arange(len(d))
    for h in blocks(d, yr, pos): who[h] = rng.permutation(h)
    return who


def beside(a, e, B):
    """what a man's price would have brought that summer: the fit's figure for his price, plus how far the other men of his eight ended from theirs, on average (nobody else in it: the fit's figure alone). A tag that sits in a
    part of the market where everyone beat the fit gets no credit for that"""
    b = e.copy(); x = a - e
    for h in B:
        if len(h) > 1: b[h] = e[h] + (x[h].sum() - x[h]) / (len(h) - 1)
    return b


def men(a):
    """one league type, every summer: the page's values and tags, what each man scored, and what the men priced beside him did. seeds: None for the real results, or the trials' numbers"""
    raw, lab, k, seeds = a; l, d, Y0, rate, gm, yr, pos, _, _, m, _ = J.load(raw, lab, k, False); n = len(d); V, R, O = np.zeros(n), np.zeros(n), np.full(n, np.nan); sf = J.FMT[k][0] == "2"; age, exp = np.round(d.age.values.astype(float), 1), d.exp.values      # the page's ages have one decimal
    for y in YEARS:
        f = f"{k}_{y}_0.json"; row = json.load(open(f"{lab}/leagues/{f}"))["row"]; val = json.load(open(f"{lab}/finds/{f}"))["val"]; od = json.load(open(f"{lab}/odds/{f}"))
        for i, (v, r) in val.items(): j = row[str(9000000 + int(i))]; assert yr[j] == y; V[j], R[j] = v or 0, r or 0; O[j] = od.get(i, np.nan)
    last, hit = past(J.Seasons(raw), d); q = check(pos, exp, O, hit); s = flag(pos, age, last); c, r = np.full(n, "", object), np.full(n, "", object); dr, rr, ok = np.zeros(n, int), np.zeros(n, int), np.zeros(n, bool)
    for y in YEARS: h = yr == y; c[h], r[h] = page(pos[h], age[h], V[h], R[h], sf, s[h], q[h], exp[h] + 1); ok[h], dr[h], rr[h] = ranks(pos[h], V[h], R[h])
    Xp, Xl, Xs = J.design(d, ("F1",), rate, gm), J.design(d, LONG, rate, gm), np.column_stack(J.price(R, np.where(rr < 999, rr, 999).astype(float))); any_ = np.full(n, "QB", object); far, near, two = H.far, lambda y: [z for z in YEARS if z != y], lambda y: [z for z in YEARS if z <= 2021 and z != y]
    v2 = {(i, z): v for i, z, v in zip(d.id, d.yr, d.v)}; later0 = np.array([v2.get((i, y + 2), 0.) if y <= 2021 else np.nan for i, y in zip(d.id, yr)]); T, B = [], blocks(d, yr, pos)
    def by_summer(X, y_, po, tr): return np.nansum([np.where(yr == y, np.nan_to_num(J.fitted(X, y_, yr, po, tr(y), [y])), 0) for y in YEARS], 0)
    def market(later): return np.nansum([np.where(yr == y, np.nan_to_num(J.fitted(Xp, np.nan_to_num(later), yr, pos, two(y), [y])), 0) if y <= 2021 else np.where(yr == y, np.nan, 0) for y in YEARS], 0) + np.where(yr > 2021, np.nan, 0)
    base = None if seeds is None else dict(now=by_summer(Xp, Y0["now"], pos, near), long=by_summer(Xp, Y0["long"], pos, far)); at = None if seeds is None else market(later0)
    for s_ in [None] if seeds is None else seeds:
        w = np.arange(n) if s_ is None else deal(d, yr, pos, s_); in_ = np.isin(yr, YEARS); Y = Y0 if s_ is None else {f: np.where(in_, np.maximum(0, base[f] + (v - base[f])[w]), v[w]) for f, v in Y0.items() if f in base}; later = later0 if s_ is None else np.maximum(0, at + (later0 - at)[w])
        # what his price at his position usually brings: fits without that summer (seasons two and three: without the summers that share one); the same at any position; the two new reads; and, over the first, how his neighbours in price did (beside)
        e = dict(now=by_summer(Xp, Y["now"], pos, near), long=by_summer(Xp, Y["long"], pos, far), red=by_summer(Xs, Y["now"], pos, near), read=by_summer(Xl, Y["long"], pos, far))
        if s_ is None: e.update({f"any_{f}": by_summer(Xp, Y[f], any_, tr) for f, tr in (("now", near), ("long", far))})
        e["val"] = market(later)
        for f, a_ in (("now", Y["now"]), ("long", Y["long"]), ("val", later)): e[f"p_{f}"] = e[f]; e[f] = beside(a_, e[f], B)
        T.append(dict(act=dict(now=Y["now"], long=Y["long"], val=later), exp=e))
    return dict(k=k, sf=sf, id=d.id.values, yr=yr, pos=pos, age=age, V=V, R=R, c=c, r=r, rr=rr, dr=dr, ok=ok, B=B, T=T)


def fresh(M, y):
    """the new lists, as many men as the page tags that summer: a contender buys the men whose price this season says most points beyond what their dynasty price brings, and sells the fewest; a rebuilder the same with J73's reading of seasons two and three"""
    h = (M["yr"] == y) & M["ok"]; C = cap(M["sf"]); start = M["rr"] <= np.array([C[p] for p in M["pos"]]); E = M["exp"]; cs, rs = E["red"] - E["p_now"], E["read"] - E["p_long"]; n = {a: int(sum((M["yr"] == y) & np.isin(M["r"] if a[0] == "r" else M["c"], PAIRS[a]))) for a in PAIRS}
    def top(ok, s, n): i = np.flatnonzero(ok); return i[np.argsort(-s[i], kind="stable")[:n]]
    return dict(cbuy=top(h & start, cs, n["cbuy"]), csell=top(h & (M["V"] >= 2000), -cs, n["csell"]), rbuy=top(h & (M["V"] >= 1500), rs, n["rbuy"]), rsell=top(h & (M["V"] >= 1500), -rs, n["rsell"]))


def gain(M, i, f, over=None):
    """how much more than the men priced beside them a list of men scored, in % of what their price usually brings, and in points a man. over: against another price (any_: the same price at any position), without neighbours"""
    if not len(i): return np.nan, np.nan
    a, e, p = M["act"][f][i], M["exp"][over or f][i], M["exp"][over or f"p_{f}"][i]; return 100 * (a - e).sum() / p.sum(), float((a - e).mean())


def line(v): v = np.asarray(v, float); v = v[~np.isnan(v)]; se = v.std(ddof=1) / np.sqrt(len(v)); return float(v.mean()), float(se), len(v)
def pct(x): return f"{x:+.0f}%"


def apart(v): return float(np.nanmean([x for y, x in zip(YEARS, v) if y in APART]))


def holds(v, side, long=False):
    """one of today's tags at its own horizon, a figure a summer: on its right side for sure, on the wrong one, or neither. long: a rebuilder's, which must point the same way over the five summers that share no season"""
    m, se, n = line(v); t = float(T_.ppf(.95, n - 1)); right = int(sum(side * np.asarray(v)[~np.isnan(v)] > 0)); a = side * apart(v) if long else None
    return ("HOLDS" if side * m - t * se > 0 and right >= np.ceil(NEED / 9 * n) and (a is None or a > 0) else "WRONG WAY" if side * m + t * se < 0 and (a is None or a < 0) else "NOT SHOWN"), m, m - t * se, m + t * se, right, n


def beats(old, new, side, kinds, long=False):
    """a new list over the page's: side x (new - old), a figure a summer; kinds: the same a league type, averaged"""
    x = side * (np.asarray(new) - np.asarray(old)); m, se, n = line(x); lo = m - float(T_.ppf(1 - .05 / len(PAIRS), n - 1)) * se; up = int(sum(x[~np.isnan(x)] > 0)); late = float(np.nanmean(x[-3:]))
    why = [w for w, ok in (("low end above 0", lo > 0), (f"better in {NEED} of 9", up >= NEED), ("2021-2023", late > 0), ("every 12-team type", all(kinds[k] > 0 for k in RULE)), ("the five summers apart", not long or apart(x) > 0)) if not ok]; return m, lo, up, n, late, why


def judge(A, full=True):
    """every rule on one set of results: A = the league types' men with act and exp. Says it when full; the verdicts either way"""
    p_ = say if full else (lambda *_: None); res = dict(tags={}, new={}); tag = lambda k, y, w, z: np.flatnonzero((A[k]["yr"] == y) & np.isin(A[k][w], z)); each = [(k, y) for k in RULE for y in YEARS]
    p_("\nTODAY'S TAGS: points the tagged men scored against the men priced beside them at their position, in % of what the price usually brings (a contender's this season, a rebuilder's seasons two and three)")
    for z, nm in NAME.items():
        w, f = "c" if z[0] == "c" else "r", OWN[z]; ix = {(k, y): tag(k, y, w, (z,)) for k in KINDS for y in YEARS}; by = np.nanmean([[gain(A[k], ix[(k, y)], f)[0] for y in YEARS] for k in RULE], 0); v, m, lo, hi, right, n = holds(by, SIDE[z], f == "long"); av = lambda q, over=None, K=RULE: float(np.nanmean([gain(A[k], ix[(k, y)], q, over)[0] for k in K for y in YEARS])); better = lambda i, k: SIDE[z] * (A[k]["act"][f][i] - A[k]["exp"][f][i]) > 0
        r = res["tags"][z] = dict(verdict=v, mean=m, lo=lo, hi=hi, right=right, n=n, by=by.tolist())
        if not full: continue
        r.update(points=float(np.nanmean([gain(A[k], ix[(k, y)], f)[1] for k, y in each])), beat=100 * float(np.mean(np.concatenate([better(ix[(k, y)], k) for k, y in each]))), rest=100 * float(np.mean(np.concatenate([better(np.flatnonzero((A[k]["yr"] == y) & A[k]["ok"] & (A[k][w] != z) & (A[k]["V"] >= 1500)), k) for k, y in each]))), apart=apart(by), a_summer=float(np.mean([len(ix[q]) for q in each])), men=len({A[k]["id"][i] for k, y in each for i in ix[(k, y)]}), other=av("long" if f == "now" else "now"), any=av(f, f"any_{f}"), val=av("val"), b24=av(f, None, "B"))
        p_(f"  {nm}: {pct(m)} [{pct(lo)}, {pct(hi)}] (90% range), {right} of {n} summers its way{'' if f == 'now' else f", the five that share no season {pct(r['apart'])}"}; {r['points']:+.0f} points a man; the right way for {r['beat']:.0f}% of them ({r['rest']:.0f}% of the men without it); {r['a_summer']:.0f} men a league and summer, {r['men']} men in all; against the price at any position {pct(r['any'])}; the other horizon {pct(r['other'])}; the market two summers later (2015-2021) {pct(r['val'])}; 24 teams {pct(r['b24'])}  => {v}")
        p_("      by summer: " + ", ".join(f"{y} {pct(x) if x == x else 'none'}" for y, x in zip(YEARS, by)))
    p_("\nAS MANY MEN, PICKED BY POINTS INSTEAD OF RANK GAPS (this season's price for a contender; J73's reading of price, age, last season and this season's price for a rebuilder), against today's list")
    N = {(k, y): fresh(A[k], y) for k in KINDS for y in YEARS}
    for z in PAIRS:
        w = "c" if z[0] == "c" else "r"; f = "now" if w == "c" else "long"; O = {(k, y): tag(k, y, w, PAIRS[z]) for k in KINDS for y in YEARS}; old, new = ({k: np.array([gain(A[k], s(k, y), f)[0] for y in YEARS]) for k in KINDS} for s in (lambda k, y: O[(k, y)], lambda k, y: N[(k, y)][z])); o, e = np.nanmean([old[k] for k in RULE], 0), np.nanmean([new[k] for k in RULE], 0); kd = {k: float(PSIDE[z] * np.nanmean(new[k] - old[k])) for k in KINDS}; m, lo, up, n, late, why = beats(o, e, PSIDE[z], kd, f == "long")
        r = res["new"][z] = dict(old=o.tolist(), new=e.tolist(), mean=m, lo=lo, up=up, late=late, apart=apart(PSIDE[z] * (e - o)), kinds=kd, fails=why, passes=not why)
        if not full: continue
        r.update(same=100 * float(np.mean([len(set(N[q][z]) & set(O[q])) / max(1, len(O[q])) for q in each])), val=float(np.nanmean([gain(A[k], N[(k, y)][z], "val")[0] for k, y in each])), old_val=float(np.nanmean([gain(A[k], O[(k, y)], "val")[0] for k, y in each])), ages=[float(np.mean(np.concatenate([A[k]["age"][s[(k, y)] if s is O else s[(k, y)][z]] for k, y in each]))) for s in (O, N)])
        p_(f"  {PNAME[z]}: today's {pct(np.nanmean(o))}, the new list {pct(np.nanmean(e))} (the market two summers later {pct(r['old_val'])}, {pct(r['val'])}); better by {m:+.1f} [low end {lo:+.1f}] points of %, {up} of {n} summers; 2021-2023 {late:+.1f}; {'' if f == 'now' else f"the five apart {r['apart']:+.1f}; "}{', '.join(f'{k} {v:+.1f}' for k, v in kd.items())}; {r['same']:.0f}% the same men; mean age {r['ages'][0]:.1f}, new {r['ages'][1]:.1f}  => {'PASSES' if not why else 'FAILS on ' + ', '.join(why)}")
        p_("      by summer: " + ", ".join(f"{y} {x:+.0f}" for y, x in zip(YEARS, PSIDE[z] * (e - o))))
    return res


def plant(M, j, size):
    """a trial with a real effect in it: every man with a tag of today's scores size% of what his price brings more (a BUY) or less (a SELL) at the tag's horizon, never under 0; his neighbours' figure moves with him, as it would"""
    x = M["T"][j]; act, exp = dict(x["act"]), dict(x["exp"])
    for w, f in (("c", "now"), ("r", "long")): s = np.array([SIDE.get(z, 0) for z in M[w]]); act[f] = np.maximum(0, act[f] + s * size / 100 * exp[f"p_{f}"]); exp[f] = beside(act[f], exp[f"p_{f}"], M["B"])
    return dict(M, act=act, exp=exp)


def with_(M, j): return dict(M, **M["T"][j])


FILES = ("PLAN7.md", "tags.py", "page_tags.mjs", "whole.py", "team.py", "lineup.c", "lab.py", "pageval.py", "leagues.py", "finder.mjs", "mix.py", "../../../index.html")
def main():
    a = sys.argv[1:]; N = 0
    if "--shuffle" in a: i = a.index("--shuffle"); N = int(a[i + 1]); del a[i:i + 2]
    mine = "--mine" in a; a = [x for x in a if x != "--mine"]
    if len(a) != 2 + mine or (N and mine) or any(x.startswith("-") for x in a): sys.exit(__doc__)
    raw, lab = a[:2]; t0 = time.time(); to = [os.path.join(HERE, "out", f"tags.{x}") for x in ("txt", "json")]; git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True).stdout.strip()
    if mine:
        os.makedirs(a[2], exist_ok=True)
        for k in KINDS:
            for y in YEARS:
                f = f"{k}_{y}_0.json"; L = json.load(open(f"{lab}/leagues/{f}")); val = json.load(open(f"{lab}/finds/{f}"))["val"]; P = L["ktc"]["players"]; i = list(val); po, ag = np.array([P[int(j)]["position"] for j in i]), np.array([P[int(j)]["age"] for j in i], float); v = np.array([val[j] for j in i], float); c, r = page(po, ag, np.nan_to_num(v[:, 0]), np.nan_to_num(v[:, 1]), J.FMT[k][0] == "2"); json.dump({j: [x, z] for j, x, z in zip(i, c, r)}, open(os.path.join(a[2], f), "w"))
        print(f"{len(KINDS) * len(YEARS)} leagues"); return
    if not N:
        if git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in FILES]): sys.exit("the plan and the code must be committed before a real run")
        if any(os.path.exists(p) for p in to): sys.exit("out/tags.* is there: the real run is made once")
    with ProcessPoolExecutor(3) as ex: A = dict(zip(KINDS, ex.map(men, [(raw, lab, k, list(range(N)) if N else None) for k in KINDS])))
    say(f"stamp: tags.py, commit {git('log', '-1', '--format=%h at %cI')}; {f'SHUFFLED RESULTS, {N} deals' if N else 'real results'}; summers {YEARS[0]}-{YEARS[-1]} ({len(YEARS)}); 12 teams: types {', '.join(RULE)}; 24 teams: B, printed only; results through 2025, no class after 2023")
    if N:
        Q = [judge({k: with_(A[k], j) for k in KINDS}, False) for j in range(N)]
        for z, nm in NAME.items(): x = [q["tags"][z] for q in Q]; say(f"  {nm}: on average {np.mean([v['mean'] for v in x]):+.1f}% (from {min(v['mean'] for v in x):+.0f}% to {max(v['mean'] for v in x):+.0f}%); HOLDS {sum(v['verdict'] == 'HOLDS' for v in x)}, WRONG WAY {sum(v['verdict'] == 'WRONG WAY' for v in x)} of {N}")
        for z, nm in PNAME.items(): x = [q["new"][z] for q in Q]; say(f"  the new {nm} list over today's: on average {np.mean([v['mean'] for v in x]):+.1f} points of % (from {min(v['mean'] for v in x):+.0f} to {max(v['mean'] for v in x):+.0f}); passes {sum(v['passes'] for v in x)} of {N}; to clear its low end it has to lead by about {np.mean([v['mean'] - v['lo'] for v in x]):.0f}")
        say("  With a real effect put in (every tag right by so much of what the price brings): how often each tag HOLDS")
        P = {b: [judge({k: plant(A[k], j, b) for k in KINDS}, False) for j in range(N)] for b in PLANT}
        for z, nm in NAME.items(): say(f"    {nm}: half its range is {np.mean([(q['tags'][z]['hi'] - q['tags'][z]['lo']) / 2 for q in Q]):.0f}%; " + "; ".join(f"{b}%: {sum(q['tags'][z]['verdict'] == 'HOLDS' for q in P[b])} of {N}" for b in PLANT))
        print(f"\n{time.time() - t0:.0f} seconds"); return
    res = judge({k: with_(A[k], 0) for k in KINDS}); print(f"\n{time.time() - t0:.0f} seconds"); open(to[0], "w").write("\n".join(out_) + "\n"); json.dump(res, open(to[1], "w"), indent=1)


if __name__ == "__main__": main()
