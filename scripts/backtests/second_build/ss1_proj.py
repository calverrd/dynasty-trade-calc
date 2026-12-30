"""Start/sit 1 and 2: this week's projection for every player the page lists, in four scorings and in the six real leagues, and our own number underneath it.
Part A works the shown number out from the written rule: Sleeper's line in the scoring + the mix's points (proj.json "m"), a passer's points scaled where a passing TD pays 5+ (N179), 0 for a ruled-out tag, step 1 where there is no mix.
Part B throws the site's fitted numbers away and uses weekly.py's: my own number for him and my own correction.
usage: python3 ss1_proj.py"""
from common import *
from read_page import BASE, VARIANTS
import weekly as W
PJ = site("data/proj.json"); FEED = {str(x["player_id"]): x for x in page_feed()}; LG = priv("leagues.json")
SIX = {"pass_yd": .04, "pass_td": 6, "pass_int": -4, "rush_yd": .1, "rush_td": 6, "fum_lost": -2}                                 # N151


def rules(tag):
    for u, d in page_sleeper(f"/v1/league/{LG[tag]}").items():
        if u.rstrip("/").endswith(LG[tag]): return {k: v for k, v in d["scoring_settings"].items() if v}


def parts(x):
    s = x["stats"]
    if s.get("pts_ppr") is None: return 0., 0., 0.
    pi = float(s.get("pass_int") or 0); p4 = float(s["pts_ppr"]) - pi; return p4, p4 + 2 * float(s.get("pass_td") or 0), score(s, SIX)      # PPR at -2 an interception; the same with 6-point passing TDs; the 6-point scoring ours is fit in


def shown(sid, R, m=None, p=None, tags=True):
    """(Proj, Sleeper, Ours) for one player in scoring R, not rounded. m / p: other corrections and other numbers of ours than the file's"""
    x = FEED.get(sid)
    if not x: return None, None, None
    pos = x["player"]["position"]; pos = "RB" if pos == "FB" else pos; sl = score(x["stats"], R); p4, p6, s6 = parts(x); six = pos == "QB" and R.get("pass_td", 4) >= 5
    m = PJ["m"].get(sid) if m is None else m; p = PJ["p"].get(sid) if p is None else p; own = None
    if p and pos in W.SHARE: own = p[1] + sl - s6 if six and len(p) > 1 and p[1] is not None else p[0] + sl - p4
    if tags and x["player"].get("injury_status") in OUTS: return 0., sl, None
    if m is not None: v = sl + m * (min(1.6, max(.8, s6 / p4)) if six and p4 > 0 else 1)
    elif own is not None: v = sl + W.SHARE[pos] * (own - sl)
    else: v = sl
    return max(v, 0), sl, own


def cap(name): return priv(f"cap/proj_{name}.json")
pn = lambda t: None if t in ("—", "", "-") else float(t.replace("−", "-"))

if __name__ == "__main__":
    print("PART A: the written rule, every player on the page")
    sets = [(v, {**BASE, **c}) for v, c in VARIANTS.items()] + [("league_" + t, rules(t)) for t in LG if len(t) == 1]
    for name, R in sets:
        rowsP = [r for r in cap(name)["ALL"] if r["id"]]; pr, sl, ow, lost, noline = [], [], [], [], []
        for r in rowsP:
            a, b, c = shown(r["id"], R)
            if a is None: lost.append(r["txt"]); continue
            pr.append((r["txt"], a, pn(r["proj"]))); sl.append((r["txt"], b, pn(r["sl"])))
            if (c is None) != (pn(r["ours"]) is None): print("   one side has no number of ours:", r["txt"], c, r["ours"])
            elif c is not None: ow.append((r["txt"], c, pn(r["ours"])))
            if FEED[r["id"]]["stats"].get("pts_ppr") is None: noline.append(r)
        t = name.replace("league_", "League "); on = {r["id"] for r in rowsP}
        if lost: print("   on the page, not in Sleeper's feed:", len(lost), lost[:5])
        if name == "ppr": print(f"   {len(noline)} of the page's players have no line from Sleeper at all (it doesn't expect them to play); the page counts that as 0 and shows its share of our number:", [f"{r['txt'].split(' ·')[0]} {r['proj']}" for r in noline[:8]])
        miss = [f"{x['player']['first_name']} {x['player']['last_name']} {x['stats']['pts_ppr']}" for s, x in FEED.items() if x["player"]["position"] in ("QB", "RB", "WR", "TE") and (x["stats"].get("pts_ppr") or 0) > 0 and s not in on]
        compare("1 projections", f"{t}: Proj", pr, 0, exact=True); compare("1 projections", f"{t}: Sleeper", sl, 0, exact=True, show=2); compare("1 projections", f"{t}: Ours", ow, 0, exact=True, show=2)
        if miss: print("   Sleeper projects him above 0 and the page doesn't list him:", len(miss), miss[:6])

    print("\nPART B: my own number and my own correction in place of the file's (full PPR)")
    F, O = W.build(); A = W.cached("archive", W.archive); R, Q, Y = W.mixrows(F, O, A); print(f"   correction fit on {len(R)} player-games, 2018-2025 ({len(set(F['M'][i][1] for i in R))} seasons)"); go = W.mixfit(F, R, Q, Y)
    MY, MM = {}, {}
    for i, m in enumerate(F["M"]):
        if m[5] != 2: continue
        sid = F["g2s"].get(m[0])
        if not sid: print("   no Sleeper id for", F["nm"].get(m[0]), m[3:5], round(O[i][0], 1)); continue
        MY[sid] = (O[i][0], O[i][1]); x = FEED.get(sid); r = W.sleeper_row(x) if x else None
        if r and r[0] > 0: st1 = r[0] + W.SHARE[m[4]] * (O[i][0] - r[0]); MM[sid] = st1 + go(m[4], np.array([r[0], O[i][0], st1] + r[1]), F["X"][i]) - r[0]
    pickle_ = dict(my=MY, mm=MM); W.pickle.dump(pickle_, open(os.path.join(W.WORK, "mine.pkl"), "wb"))
    nm = lambda s: f"{FEED[s]['player']['first_name']} {FEED[s]['player']['last_name']} {FEED[s]['player']['position']}"
    P = cap("ppr")["ALL"]; full = {**BASE}; pr = []
    for r in P:
        s = r["id"]
        if s in MM and s in PJ["m"] and FEED[s]["player"].get("injury_status") not in OUTS: pr.append((r["txt"], shown(s, full, m=MM[s])[0], pn(r["proj"])))
    compare("1 projections", "full PPR, my model against the page's Proj", pr, .3, big=1.5, unit=" PPG", show=8)
    for v in ("half", "tep", "six"):
        R_ = {**BASE, **VARIANTS[v]}; pr = [(r["txt"], shown(r["id"], R_, m=MM[r["id"]])[0], pn(r["proj"])) for r in cap(v)["ALL"] if r["id"] in MM and r["id"] in PJ["m"] and FEED[r["id"]]["player"].get("injury_status") not in OUTS]
        compare("1 projections", f"{v}, my model against the page's Proj", pr, .3, big=1.5, unit=" PPG", show=3)

    print("\nSTART/SIT 2: our own number from raw stats")
    top = {p: [s for s, x in sorted(FEED.items(), key=lambda z: -(z[1]["stats"].get("pts_ppr") or 0)) if x["player"]["position"] == p and s in PJ["p"]][:n] for p, n in (("QB", 8), ("RB", 12), ("WR", 14), ("TE", 6))}
    forty = [s for v in top.values() for s in v]
    compare("2 our own number", "the 40 starters (top 8 QB, 12 RB, 14 WR, 6 TE by Sleeper), PPR", [(nm(s), MY.get(s, (None,))[0], PJ["p"][s][0]) for s in forty], .3, big=1.5, unit=" PPG", show=10)
    compare("2 our own number", "the 8 passers, 6-point scoring", [(nm(s), MY[s][1], PJ["p"][s][1]) for s in top["QB"] if s in MY], .3, big=1.5, unit=" PPG")
    allp = [s for s in PJ["p"] if s in MY]; print("   players with a number of ours: the file", len(PJ["p"]), "mine", len(MY), "both", len(allp), "only the file:", [nm(s) for s in PJ["p"] if s not in MY and s in FEED][:12], "only mine:", [nm(s) for s in MY if s not in PJ["p"] and s in FEED][:12])
    for p in ("QB", "RB", "WR", "TE"): compare("2 our own number", f"every {p} with a number", [(nm(s), MY[s][0], PJ["p"][s][0]) for s in allp if s in FEED and FEED[s]["player"]["position"] == p], .3, big=1.5, unit=" PPG", show=4)
    save("ss1_ss2")
