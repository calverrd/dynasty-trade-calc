"""Trade half, shared: the two markets in a league's own format, FantasyCalc put on KTC's scale by rank, and the blend. From METHODS section 1, NUMBERS N79, N80 and the page's How it works (Values, Blend, FantasyCalc-only players, SF values in 1-QB leagues)."""
import re
from common import *
import ss3_lineups as S3
SUF = re.compile(r"\b(jr|sr|ii|iii|iv|v)\b\.?")
key = lambda n: re.sub(r"[^a-z]", "", SUF.sub("", plain(n).lower()))


def fmt(tag):
    """(superflex values?, points a catch, TE premium): a 1-QB league counts as superflex once 20 or more QBs start league-wide"""
    L = S3.league(tag)["league"]; rp = L["roster_positions"]; s = L["scoring_settings"]
    return "SUPER_FLEX" in rp or L["total_rosters"] * rp.count("QB") >= 20, s.get("rec") or 0., s.get("bonus_rec_te") or 0.


def market(sf, rec, tep, w=.5):
    """{key: dict(name, pos, k KTC, f FantasyCalc raw, fk FantasyCalc on KTC's scale, v the blend, rd FantasyCalc redraft, age)}; key = (position, letters of the name)"""
    M = {}
    for p in site("ktc.json")["players"]:
        if p["position"] not in ("QB", "RB", "WR", "TE"): continue
        x = p["superflexValues" if sf else "oneQBValues"]; v = x["value"] if tep < .25 else x["tep"]["value"] if tep < .75 else x["tepp"]["value"]
        M[(p["position"], key(p["playerName"]))] = dict(name=p["playerName"], also=set(), pos=p["position"], k=float(v), f=None, rd=None, age=p.get("age"), sid=p.get("sleeperId"))
    by = {m["sid"]: q for q, m in M.items() if m["sid"]}
    F = site(f"data/fc/fc-{'sf' if sf else '1qb'}-ppr{'1' if rec >= .75 else '05' if rec >= .25 else '0'}-{'none' if tep < .25 else 'tep1' if tep < .75 else 'tep2'}.json")
    for r in F["players"]:
        x = dict(zip(F["fields"], r))
        if x["pos"] not in ("QB", "RB", "WR", "TE"): continue
        q = by.get(x["sleeperId"]) or (x["pos"], key(x["name"])); m = M.setdefault(q, dict(name=x["name"], also=set(), pos=x["pos"], k=None, sid=x["sleeperId"], age=None)); m["also"].add((x["pos"], key(x["name"]))); m.update(f=float(x["val"]), rd=float(x["rval"] or 0), age=x["age"] if x["age"] is not None else m["age"])
    both = [m for m in M.values() if m["k"] and m["f"]]; ks, fs = np.sort([m["k"] for m in both]), np.sort([m["f"] for m in both])                           # rank for rank over the players both sources value
    u, i0, n_ = np.unique(fs, return_index=True, return_counts=True); tie = {float(f): (ks[i] + ks[i + n - 1]) / 2 for f, i, n in zip(u, i0, n_)}                          # players FantasyCalc prices the same share the middle of the KTC values at their ranks (first run: mine took one of them)
    low = {p: min(m["k"] for m in M.values() if m["pos"] == p and m["k"]) for p in ("QB", "RB", "WR", "TE")}
    for m in M.values():
        m["fk"] = None if m["f"] is None else math.floor(.5 + (tie[m["f"]] if m["f"] in tie else float(np.interp(m["f"], fs, ks)) if m["f"] >= fs[0] else ks[0] * m["f"] / fs[0]))                                      # under the lowest shared value: in proportion (mine)
        k = m["k"] if m["k"] else min(m["fk"], low[m["pos"]]); m["v"] = m["k"] if m["fk"] is None else w * k + (1 - w) * m["fk"]                                     # listed by one source: KTC alone, or KTC's lowest at his position at most
        m["kside"] = k
    return M


def named(M):
    """the same players by every name either source uses (KTC has Bam Knight, FantasyCalc and the page Zonovan Knight)"""
    o = dict(M)
    for q, m in M.items():
        for a in m["also"]: o.setdefault(a, m)
    return o
