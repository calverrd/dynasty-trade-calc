"""Start/sit 3: the lineup check (set total, best total, who goes in and out, each call's gap, percent and word, the close calls) for every team in the six leagues, from the raw rosters and my own projections.
My solver tries every way to fill the slots (an exact assignment), so it can't stop at a good lineup when a better one exists.
usage: python3 ss3_lineups.py"""
import re
from scipy.optimize import linear_sum_assignment
from common import *
import ss1_proj as S1
OK = {"QB": {"QB"}, "RB": {"RB"}, "WR": {"WR"}, "TE": {"TE"}, "FLEX": {"RB", "WR", "TE"}, "SUPER_FLEX": {"QB", "RB", "WR", "TE"}, "REC_FLEX": {"WR", "TE"}, "WRRB_FLEX": {"WR", "RB"}}
pos = lambda s: {"FB": "RB"}.get(S1.FEED[s]["player"]["position"], S1.FEED[s]["player"]["position"]) if s in S1.FEED else None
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
    st_, bs_, gp_, pc_, wd_, inout, cc, tot = [], [], [], [], [], [], [], 0
    for tag in "ABCDEF":
        try: C = priv(f"cap/match_{tag}.json")
        except FileNotFoundError: print("League", tag, "not read"); continue
        L = league(tag); R = S1.rules(tag); slots = [s for s in L["league"]["roster_positions"] if s in OK]; mu = {m["roster_id"]: m for m in L[f"matchups/{WEEK}"]}
        for r in L["rosters"]:
            t = C.get(str(r["roster_id"]))
            if not t or "Your lineup check" not in t: continue
            tot += 1; lab = f"League {tag} team {r['roster_id']}"; i = t.find("Your lineup check"); T = t[i:t.find("From this week's projections", i)]
            # everyone on the roster who isn't on injured reserve or the taxi squad
            pool = [p for p in (r["players"] or []) if p in S1.FEED and pos(p) in ("QB", "RB", "WR", "TE") and p not in (r.get("reserve") or []) and p not in (r.get("taxi") or [])]; P = {p: (S1.shown(p, R)[0] or 0.) for p in set(pool) | set(r["players"] or []) if p in S1.FEED}
            full = [s for s in L["league"]["roster_positions"] if s != "BN"]; setl = [p for s, p in zip(full, mu[r["roster_id"]]["starters"] or []) if s in OK and p != "0"]; best = lineup(slots, pool, P)
            a = re.search(r"Set ([\d.,]+) · best ([\d.,]+)", T)
            if not a: print("   can't read", lab, T[:200]); continue
            st_.append((lab, fix(sum(P.get(p, 0) for p in setl)), float(a[1]))); bs_.append((lab, fix(sum(P[p] for p in best.values())), float(a[2])))
            byn = collections.defaultdict(list); [byn[key(name(p))].append(p) for p in P]; f = lambda n: (byn.get(key(n)) or [None])[0]
            wantin = {p for p in best.values() if p not in setl}; printed_in = {f(n) for n, _ in re.findall(r"(?:^Start |, )([^,\n]+?) (?:QB|RB|WR|TE) (-?[\d.]+)", (re.search(r"^Start .*$", T, re.M) or [""])[0], re.M)}
            same = abs(sum(P[p] for p in wantin) - sum(P.get(p, 0) for p in printed_in if p)) < .051                     # equal totals count: two players on the same number are one lineup
            inout.append((lab, 1., 1. if wantin == printed_in or same else 0.))
            for A, B, g, w, pc in re.findall(r"^(.+?) over (.+?): \+([\d.]+), ([a-z ]+) \((\d+)%\+?\)", T, re.M):
                x, y = f(A), f(B.replace(" (Questionable)", ""))
                if not x or not y: print("   name not found:", lab, A, "/", B); continue
                q = P[x] - P.get(y, 0.); p, top = chance(pos(x), pos(y), q); gp_.append((f"{A} over {B}", fix(q), float(g))); pc_.append((f"{A} over {B} ({g})", min(round(p), top), float(pc))); wd_.append((f"{A} over {B} ({g}, {w})", 1., float(word(p) == w)))
            for A, B, g, pc in re.findall(r"(?:Close calls?: |; )([^;:]+?) over ([^;]+?) \(\+([\d.]+), (\d+)%\)", T):
                x, y = f(A.replace(" (Questionable)", "")), f(B.replace(" (Questionable)", ""))
                if not x or not y: print("   name not found:", lab, A, "/", B); continue
                q = P[x] - P[y]; p, top = chance(pos(x), pos(y), q); gp_.append((f"close: {A} over {B}", fix(q), float(g))); pc_.append((f"close: {A} over {B} ({g})", min(round(p), top), float(pc)))
                cc.append((f"{lab} {A} / {B}", 1., float(p < 54)))
    print(tot, "lineup checks read")
    compare("3 start/sit", "the set lineup's total", st_, 0, exact=True); compare("3 start/sit", "the best lineup's total", bs_, 0, exact=True, show=6); compare("3 start/sit", "who goes in", inout, 0, exact=True, show=6)
    compare("3 start/sit", "each call's gap", gp_, 0, exact=True, show=6); compare("3 start/sit", "each call's percent", pc_, 0, exact=True, unit=" points", show=6); compare("3 start/sit", "each call's word", wd_, 0, exact=True); compare("3 start/sit", "close calls really are coin flips", cc, 0, exact=True); save("ss3")
