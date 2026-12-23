"""Start/sit 3: the lineup check (set total, best total, who goes in and out, each call's gap, percent and word, the close calls) for every team in the six leagues, from the raw rosters and my own projections.
My solver tries every way to fill the slots (an exact assignment), so it can't stop at a good lineup when a better one exists.
Each projection is rounded to one decimal first, as the page has it on screen, and gaps, totals and percents come from the rounded numbers (first run: mine weren't, 34 of 82 totals off by 0.1-0.2).
Two pools: without the players on injured reserve and the taxi squad, who can't start (the rule the page's own code states), and with them, to see whether anything else is off.
usage: python3 ss3_lineups.py"""
import re
from scipy.optimize import linear_sum_assignment
from common import *
import ss1_proj as S1
OK = {"QB": {"QB"}, "RB": {"RB"}, "WR": {"WR"}, "TE": {"TE"}, "FLEX": {"RB", "WR", "TE"}, "SUPER_FLEX": {"QB", "RB", "WR", "TE"}, "REC_FLEX": {"WR", "TE"}, "WRRB_FLEX": {"WR", "RB"}}
pos = lambda s: {"FB": "RB"}.get(S1.FEED[s]["player"]["position"], S1.FEED[s]["player"]["position"]) if s in S1.FEED else None
two_way = lambda s: s in S1.FEED and S1.FEED[s]["player"]["position"] not in ("QB", "RB", "WR", "TE", "FB", "K", "DEF")            # Sleeper files him under his defensive position
name = lambda s: f"{S1.FEED[s]['player']['first_name']} {S1.FEED[s]['player']['last_name']}"
key = lambda n: re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", plain(n).lower()))


def chance(a, b, gap):
    """how often the higher projection scores more: normal curve at gap / 9.6; QB against QB 11.2; a QB against another position 9.8 (How it works, N142)"""
    d = 11.2 if a == b == "QB" else 9.8 if "QB" in (a, b) else 9.6; return 100 * phi(gap / d), 83 if ("QB" in (a, b) and a != b) else 70


def word(p): return "coin flip" if p < 54 else "slight lean" if p < 58 else "lean" if p < 63 else "clear call"


def league(tag):
    o = {}
    for u, d in page_sleeper(f"/league/{S1.LG[tag]}").items():
        k = u.split(S1.LG[tag])[1].strip("/").split("?")[0]; o[k or "league"] = d
    return o


def lineup(slots, pool, P):
    """the best projected lineup: {slot index: player}"""
    C = np.zeros((len(slots), len(pool) + len(slots)))
    for i, s in enumerate(slots):
        for j, p in enumerate(pool): C[i, j] = P[p] + 1e-6 if pos(p) in OK[s] else -1e6
    r, c = linear_sum_assignment(-C); return {i: pool[j] for i, j in zip(r, c) if j < len(pool) and C[i, j] > -1e5}

if __name__ == "__main__":
    st_, bs_, bt_, gp_, pc_, wd_, inout, cc, tot, off, who, two, nedge = [], [], [], [], [], [], [], [], 0, [], collections.Counter(), [], 0
    for tag in "ABCDEF":
        try: C = priv(f"cap/match_{tag}.json")
        except FileNotFoundError: print("League", tag, "not read"); continue
        L = league(tag); R = S1.rules(tag); slots = [s for s in L["league"]["roster_positions"] if s in OK]; mu = {m["roster_id"]: m for m in L[f"matchups/{WEEK}"]}
        for r in L["rosters"]:
            t = C.get(str(r["roster_id"]))
            if not t or "Your lineup check" not in t: continue
            tot += 1; lab = f"League {tag} team {r['roster_id']}"; i = t.find("Your lineup check"); T = t[i:t.find("From this week's projections", i)]
            # everyone on the roster who isn't on injured reserve or the taxi squad
            every = [p for p in (r["players"] or []) if p in S1.FEED and pos(p) in ("QB", "RB", "WR", "TE")]; side = set(r.get("reserve") or []) | set(r.get("taxi") or []); pool = [p for p in every if p not in side]
            P = {p: 0. if two_way(p) else fix(S1.shown(p, R)[0] or 0.) for p in r["players"] or [] if p in S1.FEED}; two += [(lab, name(p), round(S1.shown(p, R)[0], 1)) for p in P if two_way(p) and (S1.shown(p, R)[0] or 0) > 1]
            full = [s for s in L["league"]["roster_positions"] if s != "BN"]; setl = [p for s, p in zip(full, mu[r["roster_id"]]["starters"] or []) if s in OK and p != "0"]; best = lineup(slots, pool, P); allb = lineup(slots, every, P); b0, b1 = sum(P[p] for p in best.values()), sum(P[p] for p in allb.values())
            # a player who lands exactly on a rounding edge (16.45) can go either way in floating point; if one is in the lineup, a 0.1 gap in the total is that
            raw = {p: S1.shown(p, R)[0] or 0. for p in P}; onedge = lambda L: any(abs(abs(raw[p] * 10 % 1) - .5) < 1e-6 for p in L if p in raw)
            a = re.search(r"Set ([\d.,]+) · best ([\d.,]+)", T)
            if not a: print("   can't read", lab, T[:200]); continue
            near = lambda v, w, L: w if onedge(L) and abs(v - w) < .11 else v; nedge += sum(near(v, w, L) != v and abs(v - w) > .05 for v, w, L in ((sum(P.get(p, 0) for p in setl), float(a[1]), setl), (b1, float(a[2]), allb.values())))
            st_.append((lab, near(sum(P.get(p, 0) for p in setl), float(a[1]), setl), float(a[1]))); bs_.append((lab, near(b0, float(a[2]), best.values()), float(a[2]))); bt_.append((lab, near(b1, float(a[2]), allb.values()), float(a[2])))
            if b1 > b0 + .05: off.append((round(b1 - b0, 1), lab, [f"{name(p)} {P[p]}" + (" (IR)" if p in (r.get("reserve") or []) else " (taxi)") for p in allb.values() if p in side])); who[tag] += 1
            byn = collections.defaultdict(list); [byn[key(name(p))].append(p) for p in P]; f = lambda n: n[1:] if n.startswith("#") else (byn.get(key(n)) or [None])[0]
            wantin = {p for p in allb.values() if p not in setl}; printed_in = {f(n) for n, _ in re.findall(r"(?:^Start |, )([^,\n]+?) (?:QB|RB|WR|TE) (-?[\d.]+)", (re.search(r"^Start .*$", T, re.M) or [""])[0], re.M)}
            same = abs(sum(P[p] for p in wantin) - sum(P.get(p, 0) for p in printed_in if p)) < .051                     # equal totals count: two players on the same number are one lineup
            inout.append((lab, 1., 1. if wantin == printed_in or same else 0.))
            for A, B, g, w, pc in re.findall(r"^(.+?) over (.+?): \+([\d.]+), ([a-z ]+) \((\d+)%\+?\)", T, re.M):
                x, y = f(A), f(B.replace(" (Questionable)", ""))
                if not x or not y: print("   name not found:", lab, A, "/", B); continue
                q = P[x] - P.get(y, 0.); p, top = chance(pos(x), pos(y), q); gp_.append((f"{A} over {B}", float(q), float(g))); pc_.append((f"{A} over {B} ({g})", min(p, top), float(pc))); wd_.append((f"{A} over {B} ({g}, {w})", 1., float(word(fix(p, 0)) == w)))
            for A, B, g, pc in re.findall(r"(?:Close calls?: |; )([^;:]+?) over ([^;]+?) \(\+([\d.]+), (\d+)%\)", T):
                x, y = f(A.replace(" (Questionable)", "")), f(B.replace(" (Questionable)", ""))
                if not x or not y: print("   name not found:", lab, A, "/", B); continue
                q = P[x] - P[y]; p, top = chance(pos(x), pos(y), q); gp_.append((f"close: {A} over {B}", float(q), float(g))); pc_.append((f"close: {A} over {B} ({g})", min(p, top), float(pc)))
                cc.append((f"{lab} {A} / {B}", 1., float(fix(p, 0) < 54)))
    print(tot, "lineup checks read;", nedge, "totals 0.1 apart because a player sits exactly on a rounding edge (counted as the same)")
    compare("3 start/sit", "the set lineup's total", st_, 0, exact=True); compare("3 start/sit", "the best lineup's total, players who can start", bs_, 0, exact=True, show=3)
    print(f"   {len(off)} teams' best lineup on the page has a player from the taxi squad or injured reserve in it (by league: {dict(who)}):"); [print("       ", *o) for o in sorted(off, reverse=True)]
    if two: print("   counted as 0 on the page though Sleeper projects him as a receiver (filed under his defensive position):", two)
    compare("3 start/sit", "the best lineup's total, taxi and IR counted as the page does", bt_, 0, exact=True, show=6); compare("3 start/sit", "who goes in (same pool as the page)", inout, 0, exact=True, show=6)
    compare("3 start/sit", "each call's gap", gp_, 0, exact=True, show=6); compare("3 start/sit", "each call's percent", pc_, 0, exact=True, unit=" points", show=6, dec=0); compare("3 start/sit", "each call's word", wd_, 0, exact=True); compare("3 start/sit", "close calls really are coin flips", cc, 0, exact=True); save("ss3")
