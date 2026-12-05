#!/usr/bin/env python3
"""Year 2 rookie model: weekly odds that a rookie WR / RB / TE has a 12+ PPG season (8+ games) in Year 2 or Year 3.

Usage: python scripts/y2/y2_model.py RAW_DIR data/rookie-y2.json   (downloads nflverse files into RAW_DIR; shares
the cache names build_proj.py uses)

Separate from the frozen weekly rookie model (data/rookie-odds.json, 12+ in Years 1-3): this one never counts the
rookie season in the outcome. After each of his team's games from Game 4 on (2+ games played), odds from:
  RB: logit(prospect-model odds, data/predraft-rb.json; held out by class for past classes) + PPR points per game
      played to date + share of team games played
  WR: log(pick) + usage per team game (2.2 x targets + catches + 0.12 x yards + 0.5 x TDs) + share of games played
  TE: log(pick) + (targets + 10 x snap share) per team game + share of games played, scored 1.5 TEP
Each input also enters times t = game / 17, plus t and t^2 (one pooled fit across games, like the live model).
L2 logistic, C = 0.3. Classes 2011-2023 (TE 2013-2023: snap counts). Research Dec 4 2026 (~/y2): RB beats the
live model's inputs at every game (13 classes held out one at a time, 93-99% of bootstraps; 2011-15 holdout with
prospect models refit on 2016-23 only: 99-100%). WR / TE keep the live inputs, refit to this target.
Past classes' lines are held out by class. Season-end tiers by the final odds: A 50%+, B 25-50, C 10-25, D under 10.
Rookies with 0-1 games show their prospect-model tier and odds only. 2-5 games: odds shown but flagged thin, and no
season-end tier (past R1-2 WRs like that, e.g. Ross, Doctson, Treadwell, score ~1-2%: right so far, 0 of 4 hit 12+,
but on too few games to call).
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

RAW, OUT = sys.argv[1], sys.argv[2]
DATA = os.path.dirname(OUT) or "data"
REL = "https://github.com/nflverse/nflverse-data/releases/download"
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}
FIRST, FIRST_SNAP = 2011, 2013
C, MARK = 0.3, 12
MARKS = [8, 10, 12, 14, 16, 18]
TIERS = [("A", 50, 101), ("B", 25, 50), ("C", 10, 25), ("D", 0, 10)]
FEAT = {"RB": ["pdl", "ppg", "A"], "WR": ["lp", "U", "A"], "TE": ["lp", "U", "A"]}
os.makedirs(RAW, exist_ok=True)


def get(url, name, fresh_hours=None, optional=False):
    path = os.path.join(RAW, name)
    if os.path.exists(path) and os.path.getsize(path) > 200:
        if fresh_hours is None or time.time() - os.path.getmtime(path) < fresh_hours * 3600:
            return path
    for a in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dynasty-trade-calc-y2"})
            with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as f:
                f.write(r.read())
            return path
        except Exception as e:  # noqa: BLE001
            if a == 3:
                if optional:
                    print(f"  [skip] {name}: {e}")
                    return None
                raise
            time.sleep(5 * (a + 1))


games = pd.read_csv(get(f"{REL}/schedules/games.csv", "games.csv", fresh_hours=3), low_memory=False)
games = games[(games.game_type == "REG") & (games.season >= FIRST)].copy()
for c in ("home_team", "away_team"):
    games[c] = games[c].replace(TEAM)
CUR = int(games.season.max())
done_season = games.groupby("season").home_score.apply(lambda s: s.notna().all())
LAST_DONE = int(max(s for s, ok in done_season.items() if ok))
played = games[games.home_score.notna()]
wk_done = games[games.season == CUR].groupby("week").home_score.apply(lambda s: s.notna().all())
THROUGH = int(max([w for w, ok in wk_done.items() if ok] or [0]))   # last week with every game final
g2 = pd.concat([played[["season", "week", "home_team"]].rename(columns={"home_team": "team"}),
                played[["season", "week", "away_team"]].rename(columns={"away_team": "team"})]).sort_values(["season", "team", "week"])
TW = {k: list(d.week) for k, d in g2.groupby(["season", "team"])}

fresh = lambda y: 3 if y == CUR else None
wk = pd.concat([pd.read_csv(get(f"{REL}/stats_player/stats_player_week_{y}.csv", f"stats_{y}.csv", fresh(y)), low_memory=False)
                for y in range(FIRST, CUR + 1)])
wk = wk[wk.season_type == "REG"].copy()
wk["team"] = wk.team.replace(TEAM)
for c in ["targets", "receptions", "receiving_yards", "receiving_tds", "carries", "fantasy_points_ppr"]:
    wk[c] = wk[c].fillna(0)
wk["tep"] = wk.fantasy_points_ppr + 0.5 * wk.receptions
sn = []
for y in range(FIRST_SNAP, CUR + 1):
    p = get(f"{REL}/snap_counts/snap_counts_{y}.csv", f"snaps_{y}.csv", fresh(y), optional=True)
    if p:
        sn.append(pd.read_csv(p, low_memory=False))
sn = pd.concat(sn)
sn = sn[sn.game_type == "REG"]
pl = pd.read_csv(get(f"{REL}/players/players.csv", "players.csv", fresh_hours=24 * 7), low_memory=False)
pl = pl[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id")
sn = sn.merge(pl, left_on="pfr_player_id", right_on="pfr_id", how="left").dropna(subset=["gsis_id"])
SN = {(g, s, w): v for g, s, w, v in zip(sn.gsis_id, sn.season, sn.week, sn.offense_pct)}

ss = wk.groupby(["player_id", "season"]).agg(gp=("week", "count"), ppr=("fantasy_points_ppr", "sum"), tep=("tep", "sum")).reset_index()
ss = ss[ss.gp >= 8].copy()
ss["ppr"] /= ss.gp
ss["tep"] /= ss.gp
SS = {(p, s): (a, b) for p, s, a, b in zip(ss.player_id, ss.season, ss.ppr, ss.tep)}

dp = pd.read_csv(get(f"{REL}/draft_picks/draft_picks.csv", "draft_picks.csv", fresh_hours=24 * 7), low_memory=False)
dp = dp[(dp.season >= FIRST) & dp.position.isin(["WR", "RB", "TE"]) & dp.gsis_id.notna()]
PD = {}
for pos, f in [("WR", "wr"), ("RB", "rb"), ("TE", "te")]:
    d = json.load(open(os.path.join(DATA, f"predraft-{f}.json")))
    for r in d["rows"]:
        o = dict(zip(d["fields"], r))
        if o.get("pk"):
            PD[(pos, o["yr"], o["pk"])] = (o.get("p14") if pos == "WR" else o.get("ph"), o.get("tier"))

W = {g: d for g, d in wk.groupby("player_id")}
rows = []
for r in dp.itertuples():
    pos, y, gid, pk = r.position, int(r.season), r.gsis_id, int(r.pick)
    me = W.get(gid)
    me = me[me.season == y] if me is not None else wk.iloc[0:0]
    tm = me.team.mode().iloc[0] if len(me) else TEAM.get(r.team, r.team)
    weeks = TW.get((y, tm), [])
    byw = {int(x.week): x for x in me.itertuples()}
    y2, y3 = SS.get((gid, y + 1)), SS.get((gid, y + 2))
    best = max([v[1 if pos == "TE" else 0] for v in (y2, y3) if v] or [0])
    pdo, ptier = PD.get((pos, y, pk), (None, None))
    base = dict(pos=pos, yr=y, gid=gid, n=r.pfr_player_name, pk=pk, pd=pdo, ptier=ptier, best=best,
                done=y + 2 <= LAST_DONE, y2done=y + 1 <= LAST_DONE, y2=(y2[1 if pos == "TE" else 0] if y2 else None))
    for k in range(4, min(17, len(weeks)) + 1):
        ws = weeks[:k]
        R = [byw[w] for w in ws if w in byw and (byw[w].targets + byw[w].carries > 0 or SN.get((gid, y, w), 0) > 0)]
        gp = len(R)
        sm = lambda c: float(sum(getattr(x, c) for x in R))
        snp = sum(SN.get((gid, y, w), 0) for w in ws) / k
        rows.append(dict(base, k=k, gp=gp, tgt=sm("targets"), rec=sm("receptions"), ryd=sm("receiving_yards"), rtd=sm("receiving_tds"),
                         car=sm("carries"), ppr=sm("fantasy_points_ppr"), tep=sm("tep"), snp=snp, snapdata=y >= FIRST_SNAP))
    if not weeks or len(weeks) < 4:
        rows.append(dict(base, k=len(weeks), gp=len([w for w in weeks if w in byw]), tgt=0, rec=0, ryd=0, rtd=0, car=0, ppr=0, tep=0, snp=0, snapdata=y >= FIRST_SNAP))
F = pd.DataFrame(rows)
lg = lambda p: np.log(np.clip(p, .5, 99.5) / (100 - np.clip(p, .5, 99.5)))
F["pdl"] = lg(F.pd.astype(float))
F["lp"] = np.log(F.pk.clip(upper=262))
kk = F.k.clip(lower=1)
F["A"] = F.gp / kk
F["t"] = F.k / 17
U = np.where(F.pos == "WR", 2.2 * F.tgt + F.rec + .12 * F.ryd + .5 * F.rtd, F.tgt + 10 * F.snp * kk)
F["U"] = U / kk
F["ppg"] = np.where(F.pos == "TE", F.tep, F.ppr) / F.gp.clip(lower=1)
F["scored"] = (F.k >= 4) & (F.gp >= 2) & F.pdl.notna()
last = F.groupby("gid").k.transform("max")
F["fin"] = (F.k == last) & (F.k >= 16)


def X_(D, cols):
    X = D[cols].astype(float).copy()
    t = D.t.values
    for c in cols:
        X[c + "_t"] = X[c] * t
    X["t"], X["t2"] = t, t * t
    return X.values


def fit(D, y):
    X = X_(D, FEAT[D.pos.iloc[0]])
    mu, sd = X.mean(0), X.std(0) + 1e-9
    return LogisticRegression(C=C, max_iter=4000).fit((X - mu) / sd, y), mu, sd


def pred(M, D):
    m, mu, sd = M
    return m.predict_proba((X_(D, FEAT[D.pos.iloc[0]]) - mu) / sd)[:, 1]


tier_of = lambda p: next(t for t, lo, hi in TIERS if lo <= p < hi)
out = {"built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "season": CUR, "through": THROUGH, "last_done": LAST_DONE,
       "mark": MARK, "marks": MARKS, "tiers": [[t, lo, min(hi, 100)] for t, lo, hi in TIERS], "pos": {}}
for pos in ["WR", "RB", "TE"]:
    P = F[(F.pos == pos) & F.scored & (F.snapdata | (pos != "TE"))].reset_index(drop=True)
    H = P[P.done & (P.yr <= LAST_DONE - 2)].reset_index(drop=True)
    y = (H.best >= MARK).astype(int).values
    H["p"] = np.nan
    for c in sorted(H.yr.unique()):   # held out by class
        tr, te = (H.yr != c).values, (H.yr == c).values
        H.loc[te, "p"] = pred(fit(H[tr], y[tr]), H[te])
    M = fit(H, y)
    N = P[~P.yr.isin(H.yr.unique())].reset_index(drop=True)   # classes still inside Year 2-3: full fit
    if len(N):
        N["p"] = pred(M, N)
    A = pd.concat([H, N], ignore_index=True)
    A["p"] = (100 * A.p).round(1)
    # season-end tiers, past classes (held out): best Year 2-3 PPG over each mark
    E = H[H.fin & (H.gp > 5)].copy()
    E["p"] = 100 * E.p
    tiers = []
    for t, lo, hi in TIERS:
        s = E[(E.p >= lo) & (E.p < hi)].best
        tiers.append({"t": t, "n": int(len(s)), "over": [round(100 * float((s > v).mean()), 1) if len(s) else None for v in MARKS]})
    # per player: odds after each team game 4..17
    players = []
    for gid, d in A.groupby("gid"):
        d = d.sort_values("k")
        r0 = d.iloc[-1]
        v = [None] * 14
        for k, p in zip(d.k, d.p):
            v[int(k) - 4] = float(p)
        fin = bool(r0.fin)
        players.append({"n": r0.n, "yr": int(r0.yr), "pk": int(r0.pk), "gid": gid, "pd": None if pd.isna(r0.pd) else round(float(r0.pd), 1),
                        "ptier": r0.ptier, "v": v, "now": float(r0.p), "k": int(r0.k), "gp": int(r0.gp), "ppg": round(float(r0.ppg), 1),
                        "fin": fin, "thin": int(r0.gp) <= 5, "tier": tier_of(r0.p) if fin and int(r0.gp) > 5 else None,
                        "best": round(float(r0.best), 1) if r0.done else None, "y2": None if r0.y2 is None or pd.isna(r0.y2) else round(float(r0.y2), 1),
                        "settled": bool(r0.done)})
    # this season's rookies with 0-1 games (or under 4 team games): prospect-model odds only
    seen = {p["gid"] for p in players}
    for r in F[(F.pos == pos) & (F.yr == CUR) & ~F.gid.isin(seen)].drop_duplicates("gid").itertuples():
        players.append({"n": r.n, "yr": CUR, "pk": int(r.pk), "gid": r.gid, "pd": None if pd.isna(r.pd) else round(float(r.pd), 1), "ptier": r.ptier,
                        "v": [None] * 14, "now": None, "k": int(F[F.gid == r.gid].k.max()), "gp": int(F[F.gid == r.gid].gp.max()), "ppg": None,
                        "fin": False, "tier": None, "best": None, "y2": None, "settled": False})
    players.sort(key=lambda p: (-p["yr"], -(p["now"] or -1)))
    ll = lambda yy, pp: float(-np.mean(yy * np.log(np.clip(pp, 1e-4, 1)) + (1 - yy) * np.log(np.clip(1 - pp, 1e-4, 1))))
    hk = H[H.k == 8]
    out["pos"][pos] = {"feat": FEAT[pos], "classes": [int(H.yr.min()), int(H.yr.max())], "n_train": int(H.gid.nunique()),
                       "hits": int((H.drop_duplicates("gid").best >= MARK).sum()), "tiers": tiers,
                       "ll_g8": round(ll((hk.best >= MARK).astype(int).values, hk.p.values), 3), "players": players}
    print(f"{pos}: trained {int(H.yr.min())}-{int(H.yr.max())} ({out['pos'][pos]['n_train']} players), {len(players)} rows; "
          f"season-end tiers " + " ".join(f"{t['t']} n={t['n']} 12+={t['over'][2]}%" for t in tiers))
with open(OUT, "w") as f:
    json.dump(out, f, separators=(",", ":"))
print(f"Wrote {OUT}: season {CUR} through week {THROUGH}")
