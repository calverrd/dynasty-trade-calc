"""Start/sit 7: each matchup's projected scores and win chance. The chance is played out at random: 400,000 weeks a game, each side's score drawn around its projected total with the league's own weekly spread, wins counted.
A second run draws every starter on his own (past results of players at his position with a projection like his, from weekly.py's rows) and adds them up; it is printed, not judged: the page's rule is the first one.
usage: python3 ss7_win.py"""
import re
from common import *
import ss1_proj as S1, ss3_lineups as S3, ss4_kdst as S4
KFEED = {str(x["player_id"]): x for x in sleeper("projections", NOW, WEEK) if x["player"]["position"] == "K"}                          # a kicker's team and status
RNG = np.random.default_rng(20261222); N = 400000


def spread(L):
    """each team's weekly scores around its own mean this season, regular-season weeks, one value for the league (n - 1 a team)"""
    pts = collections.defaultdict(list); last = min(WEEK - 1, L["league"]["settings"]["playoff_week_start"] - 1)
    for w in range(1, last + 1):
        for m in L.get(f"matchups/{w}", []):
            v = m["custom_points"] if m.get("custom_points") is not None else m["points"]
            if v: pts[m["roster_id"]].append(v)
    d = [(x - sum(v) / len(v)) ** 2 for v in pts.values() for x in v]; return math.sqrt(sum(d) / (len(d) - len(pts)))

if __name__ == "__main__":
    import weekly as W
    F, O = W.build(); pool = collections.defaultdict(list)
    for i, m in enumerate(F["M"]):
        if m[5] == 1 and m[1] >= 2021 and i in O: pool[m[4]].append((O[i][0], m[6]))
    pool = {p: (np.array(sorted(v))) for p, v in pool.items()}
    pr, wc, w2, sds = [], [], [], {}
    for tag in "ABCDEF":
        try: C = priv(f"cap/match_{tag}.json")
        except FileNotFoundError: continue
        L = S3.league(tag); R = S1.rules(tag); t = next(iter(C.values())); sl = L["league"]["roster_positions"]; K = S4.kicker(R) if "K" in sl else {}; full = [s for s in sl if s != "BN"]; S4.FILE = "DEF" in sl; D = S4.defense(R) if "DEF" in sl else {}; S4.FILE = False; sd = spread(L); sds[tag] = sd
        us = {u["user_id"]: u for u in L["users"]}; nm = {r["roster_id"]: ((us.get(r["owner_id"]) or {}).get("metadata") or {}).get("team_name") or (us.get(r["owner_id"]) or {}).get("display_name") for r in L["rosters"]}
        def proj(p, slot):
            if p == "0": return 0.
            if slot == "DEF": return fix(D.get(tm(p), 0.))
            if slot == "K": x = KFEED.get(p); return 0. if not x or x["player"].get("injury_status") in OUTS else fix(K.get(tm(x["team"]), 0.))
            return 0. if S3.two_way(p) else fix(S1.shown(p, R)[0] or 0.)                                      # one decimal a player, as on the page
        tot, line = {}, {}
        for m in L[f"matchups/{WEEK}"]: line[m["roster_id"]] = [(p, s, proj(p, s)) for s, p in zip(full, m["starters"] or [])]; tot[m["roster_id"]] = sum(x[2] for x in line[m["roster_id"]])
        # every game's card on the page: two names, two projections, two chances
        cards = re.findall(r"^(.+?)(?: YOU)?\nproj ([\d.]+)\n([<>]?\d+)%\n(.+?)(?: YOU)?\nproj ([\d.]+)\n([<>]?\d+)%", t, re.M); one = lambda n: " ".join((n or "").split()); inv = collections.defaultdict(list); [inv[one(n)].append(r) for r, n in nm.items()]
        pc = lambda c: .5 if c == "<1" else 99.5 if c == ">99" else float(c)                                  # "<1%" and ">99%" are counted as 0.5 and 99.5
        for a, pa, ca, b, pb, cb in cards:
            x, y = inv.get(one(a)), inv.get(one(b))
            if not x or not y: print("   team not found on a card in League", tag); continue
            x, y = x[0], y[0]; lab = f"League {tag} {x} v {y}"; near = lambda v, w, r: w if abs(v - w) < .11 and any(abs(abs((S1.shown(p, R)[0] or 0) * 10 % 1) - .5) < 1e-6 for p, slot, _ in line[r] if p in S1.FEED) else v          # a starter exactly on a rounding edge
            pr += [(lab + " (first)", near(tot[x], float(pa), x), float(pa)), (lab + " (second)", near(tot[y], float(pb), y), float(pb))]
            dr = RNG.normal(tot[x], sd, N) - RNG.normal(tot[y], sd, N); wc.append((lab, 100 * float((dr > 0).mean()), pc(ca)))
            s = np.zeros((2, 40000))
            for k, r in enumerate((x, y)):
                for p, slot, v in line[r]:
                    if v <= 0: continue
                    if slot in ("K", "DEF"): s[k] += RNG.normal(v, 4.5, 40000); continue
                    if S3.two_way(p): continue
                    q = pool[S3.pos(p)]; j = np.searchsorted(q[:, 0], v); lo = max(0, min(j - 200, len(q) - 400)); z = q[lo:lo + 400]; s[k] += v + RNG.choice(z[:, 1] - z[:, 0].mean(), 40000)
            w2.append((lab, 100 * float((s[0] > s[1]).mean()), pc(ca)))
    print("   weekly spread by league:", {k: round(v, 1) for k, v in sds.items()})
    compare("7 win chances", "each side's projected total", pr, 0, exact=True, show=6); compare("7 win chances", "win chance, played out at random", wc, 2, big=2, unit=" points", show=6, pct=True); print("   for the record, every starter drawn on his own:"); compare("7b (not judged) starter by starter", "win chance, starters drawn one by one", w2, 2, big=5, unit=" points", show=4, pct=True); save("ss7")
