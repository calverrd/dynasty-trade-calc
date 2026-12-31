"""J89: which late picks to throw darts at (PLAN.md). Redraft, picks 121-200, seasons 2012-2026, results Weeks 1-15.

    P=~/draft_lab/venv/bin/python
    $P -W ignore darts.py --selftest     # made-up results, dealt results, a leak test
    $P -W ignore darts.py --count        # how many late picks have each green light; no results
    $P -W ignore darts.py --power        # how big an edge the rule can see, from results dealt to other men
    $P -W ignore darts.py --run          # the one run: out/darts.txt

Reads ~/guide_lab (J87's rows: every drafted player with his price, last season and results; the redraft site's code), data/stats, and nflverse's draft picks and schedule. Prints totals and no player's result.
The look (A): green lights, counted (`lights`), no fitting, against the same number of picks straight off draft position. Printed beside it, no rule (B): the same lights and the price, weighted by a small fit on earlier seasons.
"""
import json, os, pickle, sys
from collections import defaultdict
import numpy as np, pandas as pd
from scipy.stats import t as student
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "draft_guide"))
import bench; from bench import F, LAB, POS, STATS, odds
from preseason import season_totals, team_code, ppr
RAW = os.path.expanduser("~/draft_lab/raw"); GAMES = os.path.expanduser("~/more_raw/games.csv")
WEEKS, FROM, B_FROM = 15, 2012, 2016; TOP = dict(QB=12, RB=24, WR=30, TE=12)      # a startable week: among the best 12 / 24 / 30 / 12 of the week at his position (fit_model.STARTERS)
CAP, SOLID, TOP60, RIDGE, EDGE, GAMES_LAST = 100, 32, 60, 20.0, .1, 4      # NUMBERS.md N296
LEFT, STATUS_FROM = ("CUT", "UFA", "RFA", "RET", "NWT", "TRC", "TRD", "TRT"), 2016      # roster-file codes of a man who isn't on that team any more; before 2016 the file's status is the season's end (history.py), so it isn't read
UNSIGNED = {("Kellen Winslow", 2012), ("Jonathan Dwyer", 2013)}      # signed by nobody when Week 1 kicked off (public news); before 2016 the file can't tell them from a suspended man
TRIES, DROP, EARLY = 4, 4, 5      # reports only: this is the fourth way of picking darts asked of these late picks; a man is dropped after 4 straight weeks without a startable one; Weeks 1-5
NAMES = dict(QB=("runs", "young", "helpers", "experts"), RB=("open", "capital", "catches", "offense", "experts"), WR=("capital", "earns", "room", "offense", "experts"), TE=("capital", "earns", "uncrowded", "offense", "experts"))


# ---- what a pick gave: weeks he was a weekly starter
def cuts(totals):
    """{(season, pos, week): the score of the last starter that week}, everybody who played"""
    s = defaultdict(list)
    for y, t in totals.items():
        for p in t.values():
            for w, v in p["wk"].items():
                if w <= WEEKS: s[(y, p["pos"], w)].append(v[0])
    return {k: sorted(v, reverse=True)[min(TOP[k[1]], len(v)) - 1] for k, v in s.items() if k[1] in TOP}


def good(r, cut): return {w for w, v in r["wk"].items() if w <= WEEKS and v[0] > 0 and v[0] >= cut.get((r["season"], r["pos"], w), 1e9)}
def startable(r, cut): return len(good(r, cut))


def held(g):
    """startable weeks until he's dropped: DROP straight weeks without one end it (a week he misses is one without)"""
    n = dry = 0
    for w in range(1, WEEKS + 1):
        n, dry = (n + 1, 0) if w in g else (n, dry + 1)
        if dry == DROP: break
    return n


def roster(y):
    """{player: team} when the season kicked off, and the teams that have a roster in the file's first week. Each team's first week in the file (Tampa Bay and Miami start in Week 2 of 2017); 2016's Week 1 is the summer roster (80 active men a team), so Week 2 there, without the men who are on no team after it and with the men of the summer list who are back on the same team by Week 6 (suspended ones aren't in Week 2's file)"""
    w = pd.read_csv(f"{LAB}/raw/rosters/rw_{y}.csv", usecols=["gsis_id", "team", "week", "game_type", "status"], low_memory=False); w = w[(w.game_type == "REG") & w.gsis_id.notna()]; back = {}
    if y == 2016:      # Week 2's file still lists men gone since the spring (Cotchery, Daniels, Colston): a man with no row for that team from Week 3 on and none for another team either is out. Spiller and Seferian-Jenkins, cut later that month, stay
        s, l = w[w.week == 1], w[w.week > 2]; b = l[(l.week <= 6) & ~l.status.isin(LEFT)].sort_values("week", ascending=False); sm = dict(zip(s.gsis_id, s.team)); back = {a: team_code(t) for a, t in zip(b.gsis_id, b.team) if sm.get(a) == t} | {"00-0030496": "PIT"}; w = w[(w.week >= 2) & w.gsis_id.isin(l.gsis_id)]      # and Le'Veon Bell, suspended and in neither file
    w = w[w.week == w.groupby("team").week.transform("min")]
    if y >= STATUS_FROM: w = w[~w.status.isin(LEFT)]
    return {**back, **{a: team_code(b) for a, b in zip(w.gsis_id, w.team)}}


# ---- what was known before the draft
def world(rows):
    """per season: every team's drafted players by price, points a game last season (rank), the share of last season's targets that left; and NFL draft picks by player"""
    D = pd.read_csv(f"{RAW}/draft_picks.csv", usecols=["season", "pick", "gsis_id"]).dropna(); pick = dict(zip(D.gsis_id, D.pick.astype(int))); g = pd.read_csv(GAMES, low_memory=False); g = g[(g.game_type == "REG") & g.home_score.notna()]; pts = defaultdict(list)
    for r in g.itertuples(): pts[(int(r.season), team_code(r.home_team))].append(r.home_score); pts[(int(r.season), team_code(r.away_team))].append(r.away_score)
    seasons = sorted({r["season"] for r in rows}); mates, half, left, loose = defaultdict(list), {}, {}, set()
    for r in rows: mates[(r["season"], r["team"])].append(r)
    for y in seasons:
        s = sorted(((np.mean(v), t) for (a, t), v in pts.items() if a == y - 1), reverse=True); half.update({(y, t): i < len(s) / 2 for i, (_, t) in enumerate(s)})
        now = roster(y); loose |= {(r["gsis"], y) for r in rows if r["season"] == y and ((y >= STATUS_FROM and r["gsis"] not in now) or (r["name"], y) in UNSIGNED)}
        d = json.load(open(os.path.join(STATS, f"{y - 1}.json"))); c = {k: i for i, k in enumerate(d["cols"])}; all_, gone = defaultdict(float), defaultdict(float)
        for i, p in d["players"].items():
            for x in p["rows"]:
                t = team_code(x[c["tm"]]); all_[t] += x[c["tgt"]] or 0; gone[t] += (x[c["tgt"]] or 0) * (now.get(i) != t)
        left.update({(y, t): gone[t] / v for t, v in all_.items() if v})
    return dict(pick=pick, mates=mates, half=half, left=left, loose=loose)


def lights(r, W):
    """his green lights, 0 or 1 each, in the order of NAMES. An unknown is a 0; a man nobody had signed when the season kicked off has no team"""
    team = None if (r["gsis"], r["season"]) in W["loose"] else r["team"]; p = r.get("prev") or {}; g = p.get("g", 0); k = (r["season"], team); year = r["yexp"] + 1 if r.get("yexp") is not None else 99; nfl = W["pick"].get(r["gsis"], 260) if year <= 3 else 260; others = [m for m in W["mates"][k] if m is not r and team]; early = [m for m in others if m["adp"] <= TOP60]
    out = dict(experts=bool(r.get("expert_place")) and np.log(r["adp_place"] / r["expert_place"]) >= EDGE, offense=bool(W["half"].get(k, False)))
    if r["pos"] == "QB": out.update(runs=g >= GAMES_LAST and (p["ry"] * .1 + p["rtd"] * 6) / g >= 3, young=year <= 2 and nfl <= SOLID, helpers=sum(m["pos"] != "QB" for m in early) >= 2)
    if r["pos"] == "RB": out.update(open=bool(team) and not any(m["pos"] == "RB" for m in early), capital=year <= 2 and nfl <= CAP, catches=g >= GAMES_LAST and (p["rec"] + .1 * p["cy"] + 6 * p["ctd"]) / g >= 4)
    if r["pos"] == "WR": out.update(capital=year <= 3 and nfl <= CAP, earns=g >= GAMES_LAST and p["tsh_avg"] >= .15, room=W["left"].get(k, 0) >= .25)
    if r["pos"] == "TE": out.update(capital=year <= 3 and nfl <= CAP, earns=g >= GAMES_LAST and p["tsh_avg"] >= .12, uncrowded=bool(team) and sum(m["pos"] in ("RB", "WR") for m in early) < 2)
    return np.array([float(out[n]) for n in NAMES[r["pos"]]])


# ---- the lists of one season
def take(late, key): return [r for p in POS for r in sorted((r for r in late if r["pos"] == p), key=lambda r: (-key(r), r["adp"]))[:F.DARTS[p]]]
def fitted(train, p):
    """look B at one position: startable weeks on the lights and the price, a ridge fit"""
    t = [r for r in train if r["pos"] == p]; X = np.array([np.r_[r["L"], np.log(r["adp"])] for r in t]); y = np.array([r["weeks"] for r in t], float); mu, sd = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sd; b = np.linalg.solve(Z.T @ Z + RIDGE * np.eye(Z.shape[1]), Z.T @ (y - y.mean())); return lambda r: float(((np.r_[r["L"], np.log(r["adp"])] - mu) / sd) @ b)


def lists(late, coef):
    """{season: {adp, A, B, tab}}. B and the tab's own darts from B_FROM on, from earlier seasons only"""
    out = {}
    for y in sorted({r["season"] for r in late}):
        t = [r for r in late if r["season"] == y]; o = dict(adp=take(t, lambda r: 0), A=take(t, lambda r: r["L"].sum()))
        if y >= B_FROM: f = {p: fitted([r for r in late if r["season"] < y], p) for p in POS}; o["B"] = take(t, lambda r: f[r["pos"]](r)); o["tab"] = take(t, lambda r: odds(r["pos"], r["adp"], r["earlier"], coef[y])["start"])
        out[y] = o
    return out


def compare(S, a, b, f, lvl=.05):
    """a's average less b's, by season; the low end of its 95% range and the 90% range, a t over the seasons (redrawing 11 or 15 seasons let too many empty lists through: PLAN.md)"""
    ys = [y for y in S if a in S[y] and b in S[y]]; d = np.array([np.mean([f(r) for r in S[y][a]]) - np.mean([f(r) for r in S[y][b]]) for y in ys]); e = d.std(ddof=1) / len(d) ** .5; q = lambda a: float(student.ppf(a, len(d) - 1) * e); return d.mean(), float(d.mean() - q(1 - lvl / 2)), (d.mean() - q(.95), d.mean() + q(.95)), int((d > 1e-9).sum()), len(d)


def verdict(S, say=lambda *_: None):
    out = {}; wk, st = (lambda r: r["weeks"]), (lambda r: float(r["starter"])); mean = lambda n, f, ys: np.mean([f(r) for y in ys for r in S[y][n]])
    for look in "AB":
        ys = [y for y in S if look in S[y]]; d, lo, r9, won, n = compare(S, look, "adp", wk); s = compare(S, look, "adp", st); t = compare(S, look, "tab", wk); need = int(np.ceil(2 * n / 3)); same = np.mean([len({id(r) for r in S[y][look]} & {id(r) for r in S[y]["adp"]}) for y in ys])
        R = {f"1 more startable weeks a dart than straight off draft position ({d:+.2f}, low end {lo:+.2f})": lo > 0, f"2 in {need} or more of {n} seasons ({won})": won >= need, f"3 not shown to give fewer full-season starters ({100 * s[0]:+.1f} points [{100 * s[2][0]:+.1f}, {100 * s[2][1]:+.1f}])": s[2][1] >= 0, f"4 not shown worse than the tab's darts today ({t[0]:+.2f} [{t[2][0]:+.2f}, {t[2][1]:+.2f}], {t[4]} seasons)": t[2][1] >= 0}; out[look] = all(R.values())
        say(f"\n{'A, the look' if look == 'A' else 'B, the fitted one (report)'}, {ys[0]}-{ys[-1]}: {mean(look, wk, ys):.2f} startable weeks a dart against {mean('adp', wk, ys):.2f} straight off draft position, {d:+.2f} [90% {r9[0]:+.2f}, {r9[1]:+.2f}]; full-season starters {100 * mean(look, st, ys):.0f}% and {100 * mean('adp', st, ys):.0f}%; {same:.1f} of {sum(F.DARTS.values())} picks a season are the same")
        for p in POS: q = {y: {k: [r for r in v if r["pos"] == p] for k, v in S[y].items()} for y in ys}; e = compare(q, look, "adp", wk); say(f"    {p}: {np.mean([wk(r) for y in ys for r in q[y][look]]):.2f} against {np.mean([wk(r) for y in ys for r in q[y]['adp']]):.2f}, {e[0]:+.2f} [{e[2][0]:+.2f}, {e[2][1]:+.2f}]")
        [say(f"  {k}: {'holds' if v else 'FAILS'}") for k, v in R.items()]; say(f"  VERDICT (J89): {'PASSES' if out[look] else 'does not pass'}" if look == "A" else "  (B is a report: no verdict)")
    return out


def reports(S, say):
    """no rule: the look against draft position over other seasons, and counted other ways"""
    wk = lambda r: r["weeks"]; line = lambda n, T, f: (lambda e: say(f"  {n}: {e[0]:+.2f} [90% {e[2][0]:+.2f}, {e[2][1]:+.2f}], ahead in {e[3]} of {e[4]}"))(compare(T, "A", "adp", f)); some = lambda ok: {y: o for y, o in S.items() if ok(y)}
    say("\nLook A against straight off draft position, other ways (reports, no rule)"); line("without 2023, whose lights the builder read by name", some(lambda y: y != 2023), wk); line("2012-2022, before the guides the ideas came from", some(lambda y: y <= 2022), wk); line("2023-2026, the guides' own seasons", some(lambda y: y > 2022), wk)
    line(f"startable weeks until he's dropped ({DROP} straight without one)", S, lambda r: r["held"]); line(f"startable weeks in Weeks 1-{EARLY}", S, lambda r: r["early"]); say(f"  rule 1's low end if the {TRIES} ways asked of these late picks shared the 5%: {compare(S, 'A', 'adp', wk, .05 / TRIES)[1]:+.2f}")


def dealt(late, g):
    """every man's results given to another late pick of his season and position"""
    ix = defaultdict(list); [ix[(r["season"], r["pos"])].append(j) for j, r in enumerate(late)]; out = [dict(r) for r in late]
    for v in ix.values(): [out[a].update({k: late[b][k] for k in ("weeks", "held", "early", "starter")}) for a, b in zip(v, g.permutation(v))]
    return out


def load():
    rows, ok, coef = bench.load(); totals = {y: season_totals(json.load(open(os.path.join(STATS, f"{y}.json")))) for y in range(FROM, 2026)}; totals[2026] = season_totals(json.load(open(f"{LAB}/repo/data/stats/2026.json"))); assert max(w for p in totals[2026].values() for w in p["wk"]) >= WEEKS
    cut = cuts(totals); W = world(rows); late = [r for r in ok if r["adp"] > 120]
    for r in late: g = good(r, cut); r["L"], r["weeks"], r["held"], r["early"] = lights(r, W), len(g), held(g), sum(w <= EARLY for w in g)
    return rows, late, coef, W, cut


def count(late):
    print(f"{len(late)} late picks (121-{F.MAXADP}), {min(r['season'] for r in late)}-{max(r['season'] for r in late)}, {len({r['season'] for r in late})} seasons; {sum(F.DARTS.values())} darts a season")
    for p in POS: q = [r for r in late if r["pos"] == p]; X = np.array([r["L"] for r in q]); print(f"  {p}: {len(q)}; " + ", ".join(f"{n} {100 * m:.0f}%" for n, m in zip(NAMES[p], X.mean(0))) + f"; lights a man {X.sum(1).mean():.1f}, most {X.sum(1).max():.0f}")


def power(late, coef, n=200):
    g = np.random.default_rng(6); D = {k: [] for k in "AB"}; won = {k: 0 for k in "AB"}
    for _ in range(n): S = lists(dealt(late, g), coef); v = verdict(S); [D[k].append(compare(S, k, "adp", lambda r: r["weeks"])[0]) for k in "AB"]; won = {k: won[k] + v[k] for k in "AB"}
    for k in "AB": s = np.std(D[k]); print(f"look {k}, results dealt to other late picks {n} times: average {np.mean(D[k]):+.3f}, spread {s:.3f}, passed {won[k]}; an edge of {(1.96 + .84) * s:.2f} startable weeks a dart would be seen 4 times in 5")


def selftest(rows, late, coef, W, cut):
    n = 0
    def ok(x, m):
        nonlocal n; assert x, m; n += 1; print("ok  ", m)
    T = {2020: {i: dict(pos="TE", wk={1: (20 - i, 0), 2: (5, 0)}) for i in range(15)}}; c = cuts(T); r = dict(season=2020, pos="TE", wk={1: (9, 0), 2: (5, 0), 16: (40, 0)}); ok(c[(2020, "TE", 1)] == 9 and startable(r, c) == 2 and startable(dict(r, wk={1: (8.9, 0), 3: (0, 0)}), c) == 0, "the 12th best of the week counts, the 13th doesn't, and Week 16 isn't read")
    ok(held({1, 2, 6}) == 3 and held({1, 6}) == 1 and held({5}) == 0 and held({4, 8, 12}) == 3 and held(set()) == 0, "dropped after four straight weeks without a startable one, and what he does afterwards isn't counted")
    n17, n16, n20 = roster(2017), roster(2016), roster(2020); ok(sum(v == "TB" for v in n17.values()) > 50 and len({v for v in n17.values()}) == 32 and max(pd.Series(list(n16.values())).value_counts()) < 90 and n16.get("00-0019596") == "NE" and n16.get("00-0030496") == "PIT", "Tampa Bay and Miami have a roster in 2017; 2016's isn't the summer's and has its suspended men")
    r16 = pd.read_csv(f"{LAB}/raw/rosters/rw_2016.csv", usecols=["gsis_id", "full_name", "week", "team", "status"], low_memory=False); g_ = lambda n: r16[r16.full_name == n].gsis_id.iloc[0]; act = r16[(r16.week == 2) & (r16.status == "ACT") & r16.gsis_id.isin(n16)].groupby("team").size()
    ok(all(g_(x) not in n16 for x in ("Jerricho Cotchery", "Owen Daniels", "Marques Colston")) and n16[g_("C.J. Spiller")] == "NO" and n16[g_("Austin Seferian-Jenkins")] == "TB" and act.max() <= 56, f"2016: men gone since the spring are on no team, men cut later that month still are; {act.min()} to {act.max()} active a team")
    by = {(r["name"], r["season"]): r for r in rows}; ok(all((by[k]["gsis"], k[1]) in W["loose"] for k in [("Dez Bryant", 2018), ("Antonio Brown", 2020), ("Kareem Hunt", 2023), *UNSIGNED]) and not any((r["gsis"], 2017) in W["loose"] for r in rows if r["season"] == 2017 and r["team"] in ("TB", "MIA") and r in late), "the five men nobody had signed at kickoff have no team; Tampa Bay's and Miami's of 2017 do")
    share = {y: sum(v >= .25 for (a, _), v in W["left"].items() if a == y) for y in range(FROM, 2027)}; ok(min(share.values()) >= 9 and max(share.values()) <= 26, f"teams with room, by season: {share}")
    a = {id(r): r["L"].copy() for r in late}; keep = [(r, r["wk"], r["weeks"]) for r in rows if "weeks" in r]; g = np.random.default_rng(1)
    for r in rows: r["_wk"], r["wk"] = r["wk"], {w: (g.random() * 40, 0) for w in range(1, 16)}
    ok(all((lights(r, W) == a[id(r)]).all() for r in late), "results replaced by noise: no light changes")
    for r in rows: r["wk"] = r.pop("_wk")
    s = {r["name"]: r for r in late if r["season"] == 2023}; q = lambda name, light: s[name]["L"][NAMES[s[name]["pos"]].index(light)]; facts = json.load(open(os.path.join(HERE, "facts.json"))); bad = [x for x in facts if x[0] in s and q(x[0], x[1]) != x[2]]; ok(not bad and sum(x[0] in s for x in facts) >= 6, f"lights of 2023 checked by hand against public facts: {sum(x[0] in s for x in facts)} right{bad or ''}")
    v = [verdict(lists(dealt(late, np.random.default_rng(k)), coef)) for k in range(12)]; ok(sum(x["A"] for x in v) <= 1, "results dealt to other men: next to nothing passes")
    P = [dict(r, weeks=w, held=w, early=min(w, EARLY), starter=w >= 7) for r, d in zip(late, dealt(late, np.random.default_rng(9))) for w in [min(15, d["weeks"] + 3 * (r["L"].sum() >= 3))]]; x = verdict(lists(P, coef)); ok(x["A"] and x["B"], "three more startable weeks planted on men with three lights: both looks pass"); x = verdict(lists([dict(r, weeks=15 - r["weeks"], starter=not r["starter"]) for r in P], coef)); ok(not x["A"], "the same turned upside down: the lights fail (the fitted report turns with it)")
    S = lists(late, coef); ok(all(len(v) == sum(F.DARTS.values()) for o in S.values() for v in o.values()), "16 darts a list, every season"); ok(all({id(r) for r in o["A"]} != {id(r) for r in o["adp"]} for o in S.values()) and all({id(r) for r in S[y]["B"]} != {id(r) for r in S[y]["A"]} for y in S if y >= B_FROM), "no list is a copy of another"); print(f"self-test: {n} passed")


if __name__ == "__main__":
    D = load(); rows, late, coef, W, cut = D
    if "--selftest" in sys.argv: selftest(*D)
    elif "--count" in sys.argv: count(late)
    elif "--power" in sys.argv: power(late, coef)
    elif "--run" in sys.argv:
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True); p = os.path.join(HERE, "out", "darts.txt"); assert not os.path.exists(p), "this runs once"; L = []
        def say(s=""): print(s); L.append(s)
        say(f"PLAN.md, J89. Late picks (121-{F.MAXADP}) of redraft leagues, {FROM}-2026, results Weeks 1-{WEEKS}, PPR; {len(late)} men, {sum(F.DARTS.values())} darts a season (QB 3, RB 5, WR 5, TE 3). one look, 95%"); S = lists(late, coef); verdict(S, say); reports(S, say); say("\nEach light on its own, all late picks (report, no rule): startable weeks with it and without")
        for p_ in POS:
            q = [r for r in late if r["pos"] == p_]; X = np.array([r["L"] for r in q]); y = np.array([r["weeks"] for r in q]); say(f"  {p_}: " + "; ".join(f"{n} {y[X[:, j] == 1].mean():.2f} / {y[X[:, j] == 0].mean():.2f}" for j, n in enumerate(NAMES[p_])) + "; by number of lights: " + ", ".join(f"{k}: {y[X.sum(1) == k].mean():.2f} ({(X.sum(1) == k).sum()})" for k in sorted(set(X.sum(1).astype(int)))))
        open(p, "w").write("\n".join(L) + "\n")
