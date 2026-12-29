#!/usr/bin/env python3
"""Weekly Report -> Movers -> Usage 2.0: who is gaining and losing work, picked by a forecast of usage (not of points).

Usage: python scripts/report/build_usage.py RAW_DIR REPO_DIR [--week N] [--no-injuries]   (--no-injuries: an old edition built late, when today's injury list would be wrong for it)
Reads   data/stats/<season>.json; scripts/report/usage_model.json (frozen: fit_usage.py); RAW_DIR/play_by_play_<season>.csv.gz and ftn_charting_<season>.csv
        when they are there (inside-10 carries, end-zone targets, first looks); depth.json (Sleeper's injury list); ktc.json.
Writes  data/reports/usage/<season>-wNN.json (NN = the coming week, as the report's own editions). The list stays in that file, so it can be graded later.

The rules and their record (J70, 2016-2025, scripts/backtests/usage_moves on swarm/dec-updates) are NUMBERS.md N261-N264. Nothing else on the site reads this file."""
import csv, gzip, json, os, re, sys, urllib.request
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_report as br

MEAS, QMEAS = ["snap", "car", "tgt", "air", "xf"], ["pxf", "rxf", "carn", "att", "snap"]
FLOOR = 35                        # role score in one of the three windows: NUMBERS N37's floor
MOVE = 8                          # usage must have moved this much, on the role score's scale without its points term: N261
TOP, QTOP = 15, 5                 # players a side: N261 (QBs N262)
LIMITED, USUAL = 0.5, 40          # newest game at or under half of usual snaps, usual 40%+ (N41's own flag), and the same against the other games of his last 3, so an old role doesn't count as usual: N263
OUTISH = re.compile(r"^(IR|PUP|NFI|Sus|Out|Doubtful)", re.I)
MATE_XF = 5                       # a teammate counts as having had a role at 5+ XFP a game over 2+ games: N38's figure, text only
CHARTED = .95                     # share of targets charted before first looks count, for a game and for the season: N263
FTN = "https://github.com/nflverse/nflverse-data/releases/download/ftn_charting/ftn_charting_{}.csv"
avg = lambda v: sum(v) / len(v)
names = lambda M: [f"{w}_{k}" for w in ("before", "last3", "newest") for k in M]


class Season:
    """one season's rows, with the windows the forecast reads"""
    def __init__(self, root, season):
        self.d, P = br.load_stats(root, season); self.tc = br.team_carries(P); self.P = P
        self.SK = {i: p for i, p in P.items() if p["pos"] in br.UTIL_W}
        self.QB = {i: dict(p, rows=[r for r in p["rows"] if r["att"] >= 10 or r["snpp"] >= 50]) for i, p in P.items() if p["pos"] == "QB"}   # games he really quarterbacked
        for p in P.values():
            for r in p["rows"]:
                t = self.tc.get((r["w"], r["tm"])); r["carsh"] = r["car"] / t if t else 0.0; r["xf"] = (r["pxfp"] or 0) + (r["rxfp"] or 0) if p["pos"] == "QB" else float(r["xfp"] or 0)
        self.team = {}
        for i, p in self.SK.items():
            for r in p["rows"]: self.team.setdefault(r["tm"], {}).setdefault(i, []).append(r)

    @staticmethod
    def win(rows, M):
        k = dict(snap="snpp", car="carsh", tgt="tsh", air="aysh", xf="xf", pxf="pxfp", rxf="rxfp", carn="car", att="att"); return {m: avg([float(r[k[m]] or 0) for r in rows]) for m in M}

    @staticmethod
    def cut(rows, W):
        """(all games so far, earlier games, last 3 inside 4 weeks) or None: the report's own windows (N37)"""
        g = [r for r in rows if r["w"] <= W]; now = [r for r in g if W - 3 <= r["w"]][-3:]
        if len(now) < 2 or now[-1]["w"] < W - 1: return None
        be = g[:len(g) - len(now)]; return (g, be, now) if len(be) >= 3 else None

    def after(self, r, W): return [q for q in (self.QB if r["pos"] == "QB" else self.SK)[r["id"]]["rows"] if W < q["w"] <= W + 4][:3]

    def players(self, W):
        out, self.upto = [], W
        for i, p in self.SK.items():
            c = self.cut(p["rows"], W)
            if not c: continue
            g, be, now = c; pos, nw = p["pos"], now[-1]; b, n3, n1, e1 = (self.win(x, MEAS) for x in (be, now, [nw], g[:-1])); U = br.UTIL_W[pos]
            u = lambda v: 100 * sum(w * v[k] for w, k in zip(U["w"][:4], MEAS[:4])) / U["top"]
            role = [br.role(pos, x, self.tc)["score"] for x in (be, now, [nw])]
            out.append(dict(id=i, n=p["n"], sl=p.get("sl"), pos=pos, tm=nw["tm"], lw=nw["w"], wk=[[(q["tm"], q["w"]) for q in x] for x in (be, now, [nw])], avg=avg([r["xf"] for r in g]), xf3=n3["xf"], x=[v[k] for v in (b, n3, n1) for k in MEAS], win={k: [b[k], n3[k], n1[k]] for k in MEAS},
                            floor=max(role) >= FLOOR, u3=u(n3) - u(b), u1=u(n1) - u(e1), low=all(nw["snpp"] <= LIMITED * v and v >= USUAL for v in (e1["snap"], avg([float(r["snpp"]) for r in now[:-1]]))), usual=e1["snap"], g=len(g)))
        return out

    def qbs(self, W):
        out = []
        for i, p in self.QB.items():
            c = self.cut(p["rows"], W)
            if not c: continue
            g, be, now = c; b, n3, n1 = (self.win(x, QMEAS) for x in (be, now, now[-1:])); a = avg([r["xf"] for r in g]); xf = lambda v: v["pxf"] + v["rxf"]
            out.append(dict(id=i, n=p["n"], sl=p.get("sl"), pos="QB", tm=now[-1]["tm"], lw=now[-1]["w"], avg=a, xf3=xf(n3), x=[v[k] for v in (b, n3, n1) for k in QMEAS], win={k: [b[k], n3[k], n1[k]] for k in QMEAS}, floor=True, u3=xf(n3) - xf(b), u1=xf(n1) - a, low=False, usual=100, g=len(g)))
        return out


def forecast(model, r):
    m = model["pos"][r["pos"]]; r["pred"] = m["c"] + sum(w * v for w, v in zip(m["w"], r["x"])); r["exp"] = m["line"][0] + m["line"][1] * r["avg"] + r["pred"]; return r


def lists(R):
    """J70's list E for RB / WR / TE (usage moved 8+ in the last 3 games or the newest one, the forecast agrees, biggest forecast first; a faller held under half his usual snaps is set apart) and its QB list"""
    out = {}
    for k, sg in (("up", 1), ("down", -1)):
        f = [r for r in R if r["pos"] != "QB" and r["floor"] and max(r["u3"] * sg, r["u1"] * sg) >= MOVE and r["pred"] * sg > 0]
        if sg < 0: out["hurt"] = sorted([r for r in R if r["pos"] != "QB" and r["floor"] and r["low"] and r["u1"] <= -MOVE], key=lambda r: -r["avg"]); f = [r for r in f if not r["low"]]
        out[k] = sorted(f, key=lambda r: -r["pred"] * sg)[:TOP]
        out["qb_" + k] = sorted([r for r in R if r["pos"] == "QB" and max(r["u3"] * sg, r["u1"] * sg) > 0 and r["pred"] * sg > 0], key=lambda r: -r["pred"] * sg)[:QTOP]
    for k, l in out.items():
        for r in l: r["list"] = k
    return out


def why(S, R, r):
    """facts about the teammates at his position (a back's backs; for WR and TE, both) who had a role (MATE_XF): who missed his newest game and since when, who plays for another team now, who came back, whose work moved the other way (his newest game too).
    out: [name, last week he played for this team, his status on the day of the run, True when he has played since the listed man's newest game] (more than 4 weeks before counts for a riser only); gone: [name, new team]; other: [name, played under half his usual snaps, status]"""
    grp = ("RB",) if r["pos"] == "RB" else ("WR", "TE"); out, gone, back, st = [], [], [], lambda i: getattr(S, "inj", {}).get(str(S.SK[i].get("sl") or ""), [""])[0]
    for j, rs in S.team.get(r["tm"], {}).items():
        if j == r["id"] or S.SK[j]["pos"] not in grp: continue
        bf = [q for q in rs if q["w"] < r["lw"]]
        if len(bf) < 2 or avg([q["xf"] for q in bf]) < MATE_XF: continue
        here = any(q["w"] == r["lw"] for q in rs); x = avg([q["xf"] for q in bf]); n, last = S.SK[j]["n"], max(q["w"] for q in bf); late = last < r["lw"] - 4
        new = [q for q in S.SK[j]["rows"] if last < q["w"] <= S.upto and q["tm"] != r["tm"]]
        if not here and new: gone.append((not late, x, [n, new[-1]["tm"]]))
        elif not here: out.append((not late, x, [n, last, st(j), any(r["lw"] < q["w"] <= S.upto for q in rs)]))
        elif not any(q["w"] >= r["lw"] - 2 for q in bf): back.append((True, x, n))
    sg = 1 if r["list"] == "up" else -1; miss = {o[2][0] for o in out + gone}
    opp = sorted([(max(-q["u3"] * sg, -q["u1"] * sg), q["n"], [q["n"], bool(q["low"]), q["inj"] if OUTISH.match(q["inj"]) else ""]) for q in R if q["tm"] == r["tm"] and q["pos"] in grp and q["id"] != r["id"] and q["floor"] and q["n"] not in miss
                  and max(-q["u3"] * sg, -q["u1"] * sg) >= MOVE and -q["u1"] * sg > 0 and not (sg > 0 and q["lw"] < r["lw"])], reverse=True)
    top = lambda l, k: [n for _, _, n in sorted(l, key=lambda t: (t[0], t[1]), reverse=True)[:k]]; keep = lambda l: [o for o in l if o[0]] if sg < 0 else l      # a man long gone doesn't bear on a fall
    return dict(out=top(keep(out), 2), gone=top(keep(gone), 1), back=top(back, 1), other=[o[2] for o in opp[:1]])


def pbp_counts(raw, season, W):
    """per game: carries inside the 10, end-zone targets, and first looks (FTN charting: the quarterback's first read or a play designed for him), by player and by team; None where the file is missing"""
    p, f = os.path.join(raw, f"play_by_play_{season}.csv.gz"), os.path.join(raw, f"ftn_charting_{season}.csv"); read = {}
    if not os.path.exists(p): return None, None
    if not os.path.exists(f):
        try:
            with urllib.request.urlopen(urllib.request.Request(FTN.format(season), headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as q: b = q.read()
            with open(f, "wb") as q: q.write(b)
        except Exception as e: print(f"first looks skipped: {e}")
    if os.path.exists(f):
        with open(f, newline="", encoding="utf-8") as q:
            for r in csv.DictReader(q): read[(r["nflverse_game_id"], str(int(float(r["nflverse_play_id"]))))] = r["read_thrown"]
    C, plays, hit, G = {}, 0, 0, {}      # G: (team, week) -> [targets, charted]: FTN charts game by game, so a late game can still be missing
    def add(i, t, w, k):
        for key in ((i, w), (t, w)): C.setdefault(key, dict(i10=0, ez=0, fr=0))[k] += 1
    with gzip.open(p, "rt", newline="", encoding="utf-8") as q:
        for r in csv.DictReader(q):
            if r["season_type"] != "REG" or r["two_point_attempt"] == "1" or not r["posteam"] or int(r["week"]) > W: continue
            t, w = r["posteam"], int(r["week"])
            if r["play_type"] == "run" and r["rusher_player_id"] and r["qb_kneel"] != "1" and r["qb_scramble"] != "1" and r["yardline_100"] and float(r["yardline_100"]) <= 10: add(r["rusher_player_id"], t, w, "i10")
            if r["play_type"] == "pass" and r["receiver_player_id"]:
                if r["air_yards"] and r["yardline_100"] and float(r["air_yards"]) >= float(r["yardline_100"]): add(r["receiver_player_id"], t, w, "ez")
                v = read.get((r["game_id"], str(int(float(r["play_id"]))))); plays += 1; g = G.setdefault((t, w), [0, 0]); g[0] += 1
                if v is not None: hit += 1; g[1] += 1
                if v in ("1", "DES"): add(r["receiver_player_id"], t, w, "fr")
    late = sorted(t for (t, w), g in G.items() if w == W and g[1] < CHARTED * g[0]); now = sum(w == W for _, w in G); ok = plays and hit >= CHARTED * plays and len(late) < now / 2
    print(f"first looks: {hit} of {plays} targets charted" + (f"; Week {W} not yet for {', '.join(late)}" if late else "") + ("" if ok else "; left out (under 95%, or half of the newest week's teams missing)"))
    C["charted"] = {k for k, g in G.items() if g[1] >= CHARTED * g[0]}; return C, bool(ok)


def looks(C, i, ws, whole, mine=None):
    """his share of the team's first looks over (team, week) games: None when one of them isn't charted (whole: the season so far, which leaves those games out instead). mine: the weeks he played for this team, so a traded man's old team doesn't count"""
    on = [k for k in ws if k in C["charted"]]
    if not on or (len(on) < len(ws) and not whole): return None
    t = sum(C.get(k, {}).get("fr", 0) for k in on); return 100 * sum(C.get((i, w), {}).get("fr", 0) for _, w in on if mine is None or w in mine) / t if t else None


def teams(S, R, W, C, reads):
    """every team's backs and receivers: season, last 3 team games, newest game. Shares are per team game: one he missed, or played for another team, counts as zero."""
    out = {}
    for tm, pl in sorted(S.team.items()):
        wk = sorted({r["w"] for rs in pl.values() for r in rs if r["w"] <= W})
        if not wk: continue
        W3 = [wk, wk[-3:], wk[-1:]]; T = dict(w=wk[-1], rb=[], rec=[])
        rbx = {w: sum(r["xf"] for i, rs in pl.items() if S.SK[i]["pos"] == "RB" for r in rs if r["w"] == w) for w in wk}
        for i, rs in pl.items():
            p = S.SK[i]; by = {r["w"]: r for r in rs if r["w"] <= W}
            if not by or not any(w in by for w in wk[-4:]): continue      # on the field in one of the team's last 4 games
            mean = lambda ws, k, s=1: round(s * avg([float(by[w][k] or 0) if w in by else 0.0 for w in ws]), 1) if any(w in by for w in ws) else None
            cnt = lambda ws, k: sum(C.get((i, w), {}).get(k, 0) for w in ws if w in by) if any(w in by for w in ws) else None; fl = lambda j, ws: (lambda v: None if v is None else round(v))(looks(C, i, [(tm, w) for w in ws], j == 0, by)) if any(w in by for w in ws) else None
            q = dict(n=p["n"], pos=p["pos"], sl=p.get("sl"), g=len(by), snap=[mean(ws, "snpp") for ws in W3], tgt=[mean(ws, "tsh", 100) for ws in W3], xf=[mean(ws, "xf") for ws in W3])
            if p["pos"] == "RB":
                q |= dict(car=[mean(ws, "carsh", 100) for ws in W3], bx=[round(100 * sum(by[w]["xf"] for w in ws if w in by) / t) if (t := sum(rbx[w] for w in ws)) and any(w in by for w in ws) else None for ws in W3])
                if C is not None: q["i10"] = [cnt(ws, "i10") for ws in W3]
            else:
                q |= dict(air=[mean(ws, "aysh", 100) for ws in W3])
                if C is not None: q["ez"] = [cnt(ws, "ez") for ws in W3]
                if reads: q["fr"] = [fl(j, ws) for j, ws in enumerate(W3)]
            T["rb" if p["pos"] == "RB" else "rec"].append(q)
        for k, n, key in (("rb", 4, "car"), ("rec", 7, "tgt")): T[k] = sorted([q for q in T[k] if max(v or 0 for v in q["snap"]) >= 10], key=lambda q: -max(q["xf"][0], q["xf"][1] or 0, q["xf"][2] or 0))[:n]
        out[tm] = T
    return out


def main():
    a = sys.argv[1:]; raw, root = a[0], a[1]; ss = sorted(int(f[:4]) for f in os.listdir(os.path.join(root, "data/stats")) if f[:4].isdigit() and f.endswith(".json")); season = ss[-1]
    S = Season(root, season); W = int(a[a.index("--week") + 1]) - 1 if "--week" in a else int(S.d["weeks"])
    if S.d.get("final"): print(f"{season} is final: no weekly list"); return
    if W < 5: print("fewer than 5 weeks played: the forecast needs 3 earlier games and 2 recent ones"); return
    model = json.load(open(os.path.join(root, "scripts/report/usage_model.json")))
    assert model["inputs"] == dict(skill=names(MEAS), QB=names(QMEAS)) and model["through"] < season, "the frozen forecast doesn't match this code, or has seen this season"
    S.inj = inj = {} if "--no-injuries" in a else br.sleeper_injuries(root); R = [forecast(model, r) for r in S.players(W) + S.qbs(W)]
    for r in R: r["inj"] = inj.get(str(r["sl"] or ""), [""])[0]
    ups = [r for r in R if not OUTISH.match(r["inj"])]; L = lists(R); U = lists(ups)
    L = dict(up=U["up"], down=U["down"], qb_up=U["qb_up"], qb_down=U["qb_down"], hurt=L["hurt"] + sorted([r for r in R if r["pos"] != "QB" and r["floor"] and OUTISH.match(r["inj"]) and min(r["u3"], r["u1"]) <= -MOVE and r not in L["hurt"]], key=lambda r: -r["avg"]))
    for k, l in L.items():
        for r in l: r["list"] = k
    try: KV = {str(p.get("sleeperId")): (p.get("superflexValues") or {}).get("value") for p in json.load(open(os.path.join(root, "ktc.json")))["players"] if p.get("sleeperId")}
    except Exception: KV = {}
    C, reads = pbp_counts(raw, season, W); T = teams(S, R, W, C, reads)
    def card(r):
        sc = dict(snap=1, car=100, tgt=100, air=100); w = {k: [round(sc.get(k, 1) * v, 1) for v in vs] for k, vs in r["win"].items()}
        o = dict(n=r["n"], pos=r["pos"], tm=r["tm"], w=r["lw"], avg=round(r["avg"], 1), exp=round(r["exp"], 1), win=w, u=[round(r["u3"], 1), round(r["u1"], 1)], inj=r["inj"])
        o["log"] = [[q["w"], q["opp"], round(q["snpp"]), round(q["xf"], 1), round(q["fp"], 1)] + ([int(q["att"]), int(q["car"])] if r["pos"] == "QB" else [int(q["car"]), int(q["tgt"])]) for q in (S.QB if r["pos"] == "QB" else S.SK)[r["id"]]["rows"] if q["w"] <= W][-6:]
        if r["pos"] != "QB":
            o["why"] = why(S, R, r); tw = [w for w in sorted({q["w"] for rs in S.team[r["tm"]].values() for q in rs}) if w < r["lw"]]; o["prev"] = tw[-1] if tw else None      # his team's game before
            if reads and r["pos"] != "RB": o["win"]["fr"] = [None if (v := looks(C, r["id"], ws, n == 0)) is None else round(v, 1) for n, ws in enumerate(r["wk"])]
        if KV.get(str(r["sl"] or "")): o["ktc"] = int(KV[str(r["sl"])])
        return o
    out = dict(season=season, week=W + 1, recap=W, built=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), model=model["through"], reads=bool(reads), **{k: [card(r) for r in l] for k, l in L.items()}, teams=T)
    n_ok = len(out["up"]) >= 5 and len(out["down"]) >= 5 and len(T) >= 28
    if not n_ok: sys.exit(f"too few players or teams ({len(out['up'])} up, {len(out['down'])} down, {len(T)} teams): nothing written")
    dr = os.path.join(root, "data/reports/usage"); os.makedirs(dr, exist_ok=True); f = os.path.join(dr, f"{season}-w{W + 1:02d}.json")
    if os.path.exists(f):   # a rerun with nothing new leaves the file alone; a rerun in the same week keeps each player's KTC value (no daily churn), as the report does
        old = json.load(open(f)); kv = {(p["n"], p["pos"]): p.get("ktc") for k in L for p in old.get(k, [])}
        for k in L:
            for p in out[k]:
                if kv.get((p["n"], p["pos"])): p["ktc"] = kv[(p["n"], p["pos"])]
        if {k: v for k, v in old.items() if k != "built"} == json.loads(json.dumps({k: v for k, v in out.items() if k != "built"})): out["built"] = old["built"]
    tmp = f + ".tmp"
    with open(tmp, "w") as q: json.dump(out, q, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    json.load(open(tmp)); os.replace(tmp, f); print(f"wrote {f}: " + ", ".join(f"{k} {len(l)}" for k, l in L.items()) + f", teams {len(T)}, {os.path.getsize(f) // 1024} KB")


if __name__ == "__main__": main()
