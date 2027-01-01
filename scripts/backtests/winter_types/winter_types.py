#!/usr/bin/env python3
"""Team types in winter. Plan and pass rule: PLAN.md, filed with this script before any scored run.
usage: python3 -I winter_types.py REPO SLEEPER_RAW DP_CLONE PLAYERIDS_CSV STATS_DIR            # the scored run: counts and averages only
       python3 -I winter_types.py REPO SLEEPER_RAW DP_CLONE PLAYERIDS_CSV STATS_DIR --coverage # how many pairs, no records or points
       python3 -I winter_types.py REPO SLEEPER_RAW DP_CLONE PLAYERIDS_CSV STATS_DIR --jan FC_JSON   # PLAN.md revision 1: January's one check, base 2025 only
       python3 -I winter_types.py --selftest
SLEEPER_RAW: one JSON file per answer, league_<id>.json and league_<id>_rosters.json (private, never committed); DP_CLONE: dynastyprocess/data;
STATS_DIR: nflverse stats_<year>.csv (weekly player stats); FC_JSON: FantasyCalc's superflex dynasty answer of Feb 1 2026 from a public archive ("players": sleeperId, position, redraftValue).
Nothing printed names a league, a team or a manager."""
import csv, datetime as dt, io, json, os, subprocess, sys
import numpy as np, pandas as pd
from scipy.stats import rankdata

POS4 = ("QB", "RB", "WR", "TE"); BASE = range(2020, 2025); MING, MINP, NB = 4, 15, 5000
SLOT = {"QB": "QB", "RB": "RB", "WR": "WR", "TE": "TE", "WRRB_FLEX": "RB WR", "REC_FLEX": "WR TE", "FLEX": "RB WR TE", "SUPER_FLEX": "QB RB WR TE"}   # narrow slots are filled first
IDP = {"DL", "DE", "DT", "LB", "DB", "CB", "S", "IDP_FLEX"}
SLEEPER0 = 1454362509302   # ms: where Sleeper's ids count from. An id's top bits are the time it was made; two drafts' own `created` times agree with this to the millisecond (Dec 24 2026)
GUIDES = ("R", "L", "M", "S", "V")


def made(i): return dt.datetime.fromtimestamp(((int(i) >> 22) + SLEEPER0) / 1000, dt.timezone.utc).date()


def spear(a, b):
    a, b = rankdata(a), rankdata(b); a, b = a - a.mean(), b - b.mean(); d = np.sqrt((a * a).sum() * (b * b).sum()); return float((a * b).sum() / d) if d > 0 else 0.0


def lineup(players, slots):
    """Best total of a roster [(position, value)] in the starting slots; the narrow slots first, then the flexes."""
    left = sorted(players, key=lambda x: -x[1]); tot = 0.0
    for s in sorted((x for x in slots if x in SLOT), key=lambda x: list(SLOT).index(x)):
        i = next((k for k, (p, v) in enumerate(left) if p in SLOT[s].split() and v > 0), None)
        if i is not None: tot += left.pop(i)[1]
    return tot


def share(st): g = st.get("wins", 0) + st.get("losses", 0) + st.get("ties", 0); return (st.get("wins", 0) + .5 * st.get("ties", 0)) / g if g else None
def num(st, k): return (st.get(k) or 0) + (st.get(k + "_decimal") or 0) / 100


def record_rule(wp, pr): return "Contender" if wp >= .58 or (wp >= .5 and pr <= .25) else "Rebuild" if wp <= .36 or (wp <= .42 and pr >= .65) else "Retool"   # teamArchetype, 4+ games
def lineup_rule(pr): return "Contender" if pr <= .33 else "Rebuild" if pr >= .67 else "Retool"                                                             # teamArchetype, under 4


# ---------------- players ----------------
SC = {"passing_yards": "pass_yd", "passing_tds": "pass_td", "passing_interceptions": "pass_int", "rushing_yards": "rush_yd", "rushing_tds": "rush_td", "receptions": "rec", "receiving_yards": "rec_yd", "receiving_tds": "rec_td"}
FUM = ("rushing_fumbles_lost", "receiving_fumbles_lost", "sack_fumbles_lost")


def seasons(d, years):
    """{year: frame by gsis id: games, position and season totals of everything scored}"""
    out = {}
    for y in years:
        w = pd.read_csv(f"{d}/stats_{y}.csv", low_memory=False); w = w[(w.season_type == "REG") & w.position.isin(POS4)]
        c = [x for x in SC if x in w] + [x for x in FUM if x in w]; g = w.groupby("player_id"); f = g[c].sum(); f["g"] = g.week.nunique(); f["pos"] = g.position.last(); f["fum"] = f[[x for x in FUM if x in f]].sum(axis=1); out[y] = f
    return out


def ppg(F, sc):
    p = sum(F[a] * float(sc.get(b) or 0) for a, b in SC.items() if a in F) + F.fum * float(sc.get("fum_lost") or 0) + np.where(F.pos == "TE", F.receptions * float(sc.get("bonus_rec_te") or 0), 0)
    return (p / F.g).where(F.g >= MING)


def scale(root):
    d = json.load(open(os.path.join(root, "ktc-history.json")))["days"]; return np.sort([v[0] for k, v in d[max(d)].items() if k.split("|")[-1] in POS4 and v[0]])[::-1].astype(float)


def january(clone, C, base=BASE):
    git = lambda *a: subprocess.run(["git", "-C", clone, *a], capture_output=True, text=True, check=True).stdout
    H = [(dt.date.fromisoformat(d), h) for h, d in (l.split() for l in git("log", "--format=%H %ad", "--date=short", "--", "files/values-players.csv").splitlines())]; out, used = {}, {}
    for y in base:
        t = dt.date(y + 1, 1, 10); d, h = min(H, key=lambda x: abs((x[0] - t).days)); used[y] = d; R = list(csv.DictReader(io.StringIO(git("show", f"{h}:files/values-players.csv"))))
        for k in ("ecr_2qb", "ecr_1qb"):
            L = []
            for r in R:
                try: e = float(r[k])
                except (TypeError, ValueError): continue
                if r["pos"] in POS4 and np.isfinite(e): L.append((e, r["fp_id"].split(".")[0], r["pos"]))
            out[(y, k == "ecr_2qb")] = {i: (p, C[min(n, len(C) - 1)]) for n, (e, i, p) in enumerate(sorted(L))}
    return out, used


# ---------------- leagues ----------------
def pairs(raw, base=BASE):
    """(old league, its rosters, new league, its rosters, chain) for every pair the plan keeps, and why the others went"""
    J = lambda f: json.load(open(os.path.join(raw, f))); L = {}
    for f in os.listdir(raw):
        if f.startswith("league_") and "rosters" not in f:
            l = J(f); L[l["league_id"]] = l
    root = lambda i: i if str(L[i].get("previous_league_id") or "0") not in L else root(str(L[i]["previous_league_id"])); out, why = [], {}
    def no(k): why[k] = why.get(k, 0) + 1
    for n in L.values():
        o = L.get(str(n.get("previous_league_id") or "0"))
        if not o or int(o["season"]) not in base: continue
        if int(n["season"]) != int(o["season"]) + 1: no("not the next season"); continue
        if n.get("status") != "complete" or o.get("status") != "complete": no("not complete"); continue
        if (n["settings"].get("type"), o["settings"].get("type")) != (2, 2): no("not dynasty both years"); continue
        if IDP & set(n["roster_positions"]) or IDP & set(o["roster_positions"]): no("starts defensive players"); continue
        y = int(o["season"]); m = made(n["league_id"])
        if not dt.date(y, 12, 1) <= m <= dt.date(y + 1, 3, 1): no("renewed after March 1"); continue
        a, b = (os.path.join(raw, f"league_{x['league_id']}_rosters.json") for x in (o, n))
        if not os.path.exists(a) or not os.path.exists(b): no("no rosters"); continue
        A, B = json.load(open(a)), json.load(open(b)); ids = lambda R: sorted(r["roster_id"] for r in R)
        if len(A) < 8 or ids(A) != ids(B): no("another number of teams, or under 8"); continue
        if min(len(r.get("players") or []) for r in A) < MINP: no("a team with under 15 players"); continue
        if any(share(r["settings"]) is None or num(r["settings"], "ppts") <= 0 for r in A + B): no("a team without games or Max PF"); continue
        out.append((o, A, n, B, root(o["league_id"])))
    return out, why


def guides(o, A, B, y, S, J, ids):
    """one row a team: the guides in January and what came next"""
    sc, slots = o["scoring_settings"], [s for s in o["roster_positions"] if s in SLOT]; sf = "SUPER_FLEX" in slots or slots.count("QB") > 1
    P, Q = ppg(S[y], sc), ppg(S[y - 1], sc); pos = {**S[y - 1].pos.to_dict(), **S[y].pos.to_dict()}; val = J[(y, sf)]; now, dyn, new = [], [], {r["roster_id"]: r["settings"] for r in B}; rows = []
    pts = lambda g: next((float(X[g]) for X in (P, Q) if g in X.index and np.isfinite(X[g])), 0.0)
    for r in A:
        g = [ids["gsis"].get(str(p)) for p in r["players"]]; f = [ids["fp"].get(str(p)) for p in r["players"]]
        a = [(pos[x], pts(x)) for x in g if x in pos]; b = [val[x] for x in f if x in val]
        rows.append(dict(R=share(r["settings"]), M=num(r["settings"], "ppts"), L=lineup(a, slots), S=lineup(b, slots), V=sum(v for _, v in b), w=share(new[r["roster_id"]]), m=num(new[r["roster_id"]], "ppts"), sf=sf))
    return pd.DataFrame(rows)


def cors(T): return {f"{g}{k}": spear(T[g], T[k]) for g in T.columns if g in GUIDES + ("RL", "W") for k in ("w", "m")}


def boot(D, chain, seed=7):
    """90% range of the mean of D over whole chains"""
    r = np.random.default_rng(seed); u, i = np.unique(chain, return_inverse=True); s, n = np.bincount(i, D), np.bincount(i); k = r.integers(0, len(u), (NB, len(u))); return np.percentile(s[k].sum(1) / n[k].sum(1), [5, 95])


def one_season(C, chain, g="W"):
    """revision 1's rule: on one season, the guide's lead over the record has its whole 90% range above 0, for both outcomes"""
    ok, out = True, []
    for k, nm in (("w", "share of wins"), ("m", "Max PF")):
        D = (C[g + k] - C["R" + k]).values; lo, hi = boot(D, chain); good = D.mean() > 0 and lo > 0; ok &= good
        out.append(f"  2026's {nm}: Win Now lineup {C[g + k].mean():.3f}, record {C['R' + k].mean():.3f}; difference {D.mean():+.3f} [{lo:+.3f}, {hi:+.3f}] -> {'ok' if good else 'no'}")
    return ok, out


def verdict(C, y, chain):
    ok, out = True, []
    for k, nm in (("w", "share of wins"), ("m", "Max PF")):
        D = (C["L" + k] - C["R" + k]).values; lo, hi = boot(D, chain); by = {int(s): D[y == s].mean() for s in sorted(set(y))}; good = D.mean() > 0 and lo > 0 and sum(v > 0 for v in by.values()) >= 4; ok &= good
        out.append(f"  next season's {nm}: lineup {C['L' + k].mean():.3f}, record {C['R' + k].mean():.3f}; lineup minus record {D.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]; " + ", ".join(f"{s} {v:+.3f}" for s, v in by.items()) + f" -> {'ok' if good else 'no'}")
    return ok, out


def run(root, raw, clone, idf, stats, cover):
    X, why = pairs(raw); by = pd.Series([int(o["season"]) for o, *_ in X]).value_counts().sort_index()
    print(f"WINTER TEAM TYPES. {len(X)} league pairs kept, {len({c for *_, c in X})} league chains, {sum(len(A) for _, A, *_ in X)} teams; by base season: " + ", ".join(f"{k} {v}" for k, v in by.items()) + "\n  left out: " + ", ".join(f"{k} {v}" for k, v in sorted(why.items(), key=lambda t: -t[1])))
    if cover: return
    ids = {"gsis": {}, "fp": {}}
    for r in csv.DictReader(open(idf, encoding="utf-8")):
        s = r["sleeper_id"].split(".")[0]
        for k, c in (("gsis", "gsis_id"), ("fp", "fantasypros_id")):
            if s not in ("", "NA") and r[c] not in ("", "NA"): ids[k][s] = r[c].split(".")[0] if k == "fp" else r[c]
    S = seasons(stats, range(min(BASE) - 1, max(BASE) + 1)); J, used = january(clone, scale(root)); print("  expert files used: " + ", ".join(f"{d} for January {y + 1}" for y, d in used.items()))
    T = [guides(o, A, B, int(o["season"]), S, J, ids) for o, A, n, B, c in X]; y = np.array([int(o["season"]) for o, *_ in X]); chain = np.array([c for *_, c in X]); sf = np.array([bool(t.sf.iloc[0]) for t in T])
    for t in T: t["RL"] = rankdata(t.R) + rankdata(t.L)
    C = pd.DataFrame([cors(t) for t in T]); ok, L = verdict(C, y, chain); print("\nTHE LOOK. Rank correlation inside each league, averaged over pairs; 90% range over whole chains"); print("\n".join(L)); print(f"  RULE -> {'PASS' if ok else 'no'}")
    print("\nREPORTED. Every guide against next season (share of wins / Max PF)")
    for g, nm in (("R", "record"), ("L", "lineup, points a game"), ("RL", "record and lineup, ranks averaged"), ("M", "Max PF"), ("S", "lineup, dynasty value"), ("V", "whole roster, dynasty value")):
        print(f"  {nm:36s} {C[g + 'w'].mean():.3f} / {C[g + 'm'].mean():.3f}   superflex {C[g + 'w'][sf].mean():.3f} / {C[g + 'm'][sf].mean():.3f} ({sf.sum()})   1QB {C[g + 'w'][~sf].mean():.3f} / {C[g + 'm'][~sf].mean():.3f} ({(~sf).sum()})")
    for g in ("R", "L", "S", "V"): print(f"    {g} by base season: " + ", ".join(f"{s} {C[g + 'w'][y == s].mean():.2f} / {C[g + 'm'][y == s].mean():.2f}" for s in sorted(set(y))))
    print("\nREPORTED. The page's two rules, and what each type did next season (average share of wins; share of them in the top third by Max PF)")
    for nm, k in (("record rule", 0), ("lineup rule, points a game", 1), ("lineup rule, dynasty value", 2)):
        A = {}
        for t in T:
            n = len(t); pr = {c: (rankdata(-t[c], method="ordinal") - 1) / (n - 1) for c in ("L", "S")}; top = rankdata(-t.m, method="ordinal") <= n / 3
            for i in range(n):
                q = record_rule(t.R.iloc[i], pr["L"][i]) if k == 0 else lineup_rule(pr["L" if k == 1 else "S"][i]); a = A.setdefault(q, [0, 0.0, 0]); a[0] += 1; a[1] += t.w.iloc[i]; a[2] += top[i]
        print(f"  {nm:28s} " + "; ".join(f"{q} {A[q][0]} teams: {A[q][1] / A[q][0]:.3f}, {100 * A[q][2] / A[q][0]:.0f}%" for q in ("Contender", "Retool", "Rebuild")))


def jan(root, raw, clone, idf, stats, fc):
    """PLAN.md revision 1: base 2025 against the 2026 season, once, with the page's own Win Now values"""
    if dt.date.today() < dt.date(2027, 1, 5): sys.exit("the 2026 season isn't over: leagues are complete from Jan 5 2027")
    X, why = pairs(raw, (2025,)); print(f"WINTER TEAM TYPES, JANUARY. Base 2025: {len(X)} league pairs, {len({c for *_, c in X})} chains; left out: " + ", ".join(f"{k} {v}" for k, v in why.items()))
    if len(X) < 80: sys.exit("under 80 pairs: fetch more leagues before the run")
    ids = {"gsis": {}, "fp": {}}
    for r in csv.DictReader(open(idf, encoding="utf-8")):
        s = r["sleeper_id"].split(".")[0]
        for k, c in (("gsis", "gsis_id"), ("fp", "fantasypros_id")):
            if s not in ("", "NA") and r[c] not in ("", "NA"): ids[k][s] = r[c].split(".")[0] if k == "fp" else r[c]
    S = seasons(stats, (2024, 2025)); J, used = january(clone, scale(root), (2025,)); F = {str(p["sleeperId"]): (p["position"], float(p.get("redraftValue") or 0)) for p in json.load(open(fc))["players"]}
    T = [guides(o, A, B, 2025, S, J, ids) for o, A, n, B, c in X]
    for t, (o, A, *_) in zip(T, X): sl = [s for s in o["roster_positions"] if s in SLOT]; t["W"] = [lineup([F[str(p)] for p in r["players"] if str(p) in F], sl) for r in A]
    C = pd.DataFrame([cors(t) for t in T]); ok, L = one_season(C, np.array([c for *_, c in X])); print("\n".join(L)); print(f"  RULE -> {'PASS' if ok else 'no'}")
    print("REPORTED (share of wins / Max PF): " + "; ".join(f"{nm} {C[g + 'w'].mean():.3f} / {C[g + 'm'].mean():.3f}" for g, nm in (("L", "lineup by points a game"), ("S", "lineup by dynasty value"), ("V", "roster by dynasty value"), ("M", "Max PF"))))


def selftest():
    ok = []
    def t(n, c, note=""): ok.append(bool(c)); print(("ok   " if c else "FAIL ") + n + (f"  ({note})" if note else ""))
    at = lambda *a: str((int(dt.datetime(*a, tzinfo=dt.timezone.utc).timestamp() * 1000) - SLEEPER0) << 22); t("an id's date, there and back", made(at(2025, 12, 31, 23)) == dt.date(2025, 12, 31) and made(at(2026, 1, 1, 1)) == dt.date(2026, 1, 1))
    R = [("QB", 20), ("QB", 18), ("RB", 15), ("RB", 12), ("RB", 11), ("WR", 14), ("WR", 9), ("TE", 8), ("WR", 0)]
    t("the best lineup: narrow slots first, a flex and a superflex take the best left", lineup(R, ["SUPER_FLEX", "FLEX", "QB", "RB", "RB", "WR", "TE", "K", "BN"]) == 20 + 15 + 12 + 14 + 8 + 11 + 18, str(lineup(R, ["SUPER_FLEX", "FLEX", "QB", "RB", "RB", "WR", "TE"])))
    t("an empty slot is worth 0", lineup([("QB", 10)], ["QB", "TE"]) == 10); t("ranks: same order 1, reversed -1, all equal 0", (spear([1, 2, 3], [5, 6, 9]), spear([1, 2, 3], [3, 2, 1]), spear([1, 1, 1], [1, 2, 3])) == (1.0, -1.0, 0.0))
    t("the page's record rule at its edges", [record_rule(*x) for x in ((.58, 1), (.5, .25), (.5, .26), (.42, .65), (.43, .65), (.36, 0))] == ["Contender", "Contender", "Retool", "Rebuild", "Retool", "Rebuild"])
    t("and its lineup rule", [lineup_rule(x) for x in (.33, .34, .66, .67)] == ["Contender", "Retool", "Retool", "Rebuild"]); t("a tie is half a win; no games is no record", share({"wins": 6, "losses": 7, "ties": 1}) == 6.5 / 14 and share({}) is None)
    F = pd.DataFrame({"passing_yards": [300., 0, 0], "receptions": [0., 40, 10], "receiving_yards": [0., 500, 100], "fum": [1., 0, 0], "g": [1, 5, 4], "pos": ["QB", "TE", "WR"]}); x = ppg(F, {"pass_yd": .04, "rec": 1, "rec_yd": .1, "bonus_rec_te": .5, "fum_lost": -2})
    t("points a game: tight end premium, four games or none", np.isnan(x[0]) and x[1] == (40 + 50 + 20) / 5 and x[2] == 20 / 4, str(list(x)))
    r = np.random.default_rng(1); n = 120; y = np.repeat(list(BASE), n // 5); ch = np.arange(n) // 2
    def world(a, b):
        o = []
        for _ in range(n): s = r.normal(size=12); R_, L_ = a * s + r.normal(size=12), b * s + r.normal(size=12); o.append(cors(pd.DataFrame(dict(R=R_, L=L_, w=s + r.normal(size=12), m=s + r.normal(size=12) * .6))))
        return verdict(pd.DataFrame(o), y, ch)[0]
    t("a better lineup guide passes", world(.5, 1.5)); t("a better record guide doesn't", not world(1.5, .5)); t("two equal guides don't, most of the time", sum(world(1, 1) for _ in range(20)) <= 3)
    def year(a, b, n=130):
        o = []
        for _ in range(n): s = r.normal(size=12); o.append(cors(pd.DataFrame(dict(R=a * s + r.normal(size=12), W=b * s + r.normal(size=12), w=s + r.normal(size=12), m=s + r.normal(size=12) * .6))))
        return one_season(pd.DataFrame(o), np.arange(n))[0]
    p = sum(year(.55, .75) for _ in range(20)); q = sum(year(.6, .6) for _ in range(20)); t("January's one season: a lead of about the size seen so far is found most of the time, and an even race seldom passes", p >= 14 and q <= 3, f"{p} and {q} of 20")
    print(f"{sum(ok)} of {len(ok)} passed"); sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    if "--jan" in sys.argv: jan(*sys.argv[1:6], sys.argv[7]); sys.exit()
    run(*sys.argv[1:6], "--coverage" in sys.argv)
