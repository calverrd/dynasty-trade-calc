#!/usr/bin/env python3
"""Year 2 rookie model: weekly odds that a rookie WR / RB / TE / QB has a hit season (WR 14+, RB 15+, TE 12+ at 1.5 TEP,
QB 20+ with 6-point passing TDs; 8+ games) in Year 2 or Year 3, starter odds (WR / RB 12+, TE 10+, QB 16+), and a projected PPG
(median best Year 2-3 season).

Usage: python scripts/y2/y2_model.py RAW_DIR data/rookie-y2.json   (downloads nflverse files into RAW_DIR; shares
the cache names build_proj.py uses)

Separate from the frozen weekly rookie model (data/rookie-odds.json, 12+ in Years 1-3): this one never counts the
rookie season in the outcome. After each of his team's games from Game 4 on (2+ games played), odds from:
  RB: logit(prospect-model odds, data/predraft-rb.json; held out by class for past classes) + PPR points per game
      played to date + share of team games played
  WR: logit(prospect-model odds, data/predraft-wr.json; held out by class for past classes, as RB does)
      + usage per team game (2.2 x targets + catches + 0.12 x yards + 0.5 x TDs) + share of games played
  TE: log(pick) + (targets + 10 x snap share) per team game + share of games played, scored 1.5 TEP
  QB (Dec 9 2026): logit(prospect-model 20+ odds, data/predraft-qb.json; held out by class for past classes) + points per game
      played (PPR + 2 x passing TDs) + share of team games played; a game counts when he threw a pass or ran. Research
      (~/y2qb): 84 QBs from the 2011-23 classes with 2+ rookie games, held out by class: 20+ at season end AUC 0.71 -> 0.80,
      Brier 0.187 -> 0.164 against the pre-draft odds refit (94-95% of class bootstraps); 16+ 0.82 -> 0.90 (99-100%).
      QBs who sat (0-1 rookie games) keep their prospect-model odds here; y2_stage2.py moves them once they play.
Each input also enters times t = game / 17, plus t and t^2 (one pooled fit across games, like the live model).
L2 logistic, C = 0.3 (QB 0.03: Fable brief 35, Dec 11 2026). Classes 2011-2023 (TE 2013-2023: snap counts). Research Dec 4 2026 (~/y2): RB beats the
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
from sklearn.linear_model import LogisticRegression, QuantileRegressor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "refresh"))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from check_games import no_stats   # noqa: E402  (tested in tests/site/check_tuesday_games.py)
import model_facts   # noqa: E402  (the marks and letters, from model-facts.js: this model's own set, "one", whatever the pages go by)
from y2_rules import SEASON_END_GAMES, current_season, season_end, team_season_games, write_json_atomic   # noqa: E402  (Dec 14: tested in tests/site/check_y2_rules.py)

RAW, OUT = sys.argv[1], sys.argv[2]
DATA = os.path.dirname(OUT) or "data"
REL = "https://github.com/nflverse/nflverse-data/releases/download"
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}
FIRST, FIRST_SNAP = 2011, 2013   # NUMBERS.md N21: data limits (prospect odds from the 2011 class, snap counts from 2013)
C = 0.3   # NUMBERS.md N22: no comparison on record for WR / RB / TE (rework R13); QB below was tested
# QB: a stronger penalty (Fable brief 35, Dec 11 2026). The QB fit was too spread out (calibration slope about 0.65 on
# the weekly rows, 0.80 at season end): its share-of-games input marks down late starters (Foles, Purdy, Goff,
# Tagovailoa) and QBs hurt while playing well (Watson, Burrow), who hit anyway. C = 0.03, held out by class: better on
# every view (season end 57 QBs, 84 QBs, every weekly row), clears zero at season end (9 of 13 classes), weekly slope
# 0.65 -> 0.79, and close to "each QB counts once", as stage 2 weighs its rows. No current QB moves more than 3 points
# (Mendoza 22 -> 25). C = 0.01 closes more of the gap but was chosen after looking; Platt lines and input changes did
# not clear zero. Tested on the 20+ mark; the other QB marks use the same penalty so the tier table stays consistent.
C_POS = {"QB": 0.03}
MARKS = [8, 10, 12, 14, 15, 16, 18]   # NUMBERS.md N29: which lines the odds table shows; no source (display only)
TIERS = [(t["name"], t["min"], 101 if t["max"] == 100 else t["max"]) for t in model_facts.tiers("one", "rookie")]   # NUMBERS.md N27: no source for the cuts (R16)
# WR moved from lp (log draft pick) to pdl (our own pre-draft odds) on Dec 7 2026: held out by class, pdl beats lp
# on AUC and Brier in 97% of class bootstraps and in both eras, and adding lp back alongside it is worse than pdl
# alone. TE stays on lp: same direction but 75% on Brier over 118 players, which is not enough. RB was already pdl,
# and running that one backwards is a wash (56%), which is what says the result is about WR and not the harness.
FEAT = {"RB": ["pdl", "ppg", "A"], "WR": ["pdl", "U", "A"], "TE": ["lp", "U", "A"], "QB": ["pdl", "ppg", "A"]}
POS_MARKS = {"QB": [12, 16, 20, 22, 24, 26]}   # QB tier table marks (the prospect model's); the others use MARKS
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


GAMES = get(f"{REL}/schedules/games.csv", "games.csv", fresh_hours=3)
games = pd.read_csv(GAMES, low_memory=False)
games = games[(games.game_type == "REG") & (games.season >= FIRST)].copy()
for c in ("home_team", "away_team"):
    games[c] = games[c].replace(TEAM)
CUR = current_season(zip(games.season, games.home_score))   # (Dec 14, Gemini's Rookies audit) the newest season with a game played, not May's posted schedule
fresh = lambda y: 3 if y == CUR else None
STATS = lambda y: get(f"{REL}/stats_player/stats_player_week_{y}.csv", f"stats_{y}.csv", fresh(y))
# (Dec 22 2026, owner) a game counts once its stats are in: the schedule can have its final score first, and counted then, both
# teams' rookies had sat one out. Until then it has no score here: both teams are a game behind instead of a game short, and
# THROUGH stops before that week, so weekly_state.py runs this again
LATE = [g["game_id"] for g, _ in no_stats(GAMES, STATS(CUR), CUR)]
if LATE:
    print(f"not counted yet, a final score but no stats: {', '.join(LATE)}")
    games.loc[games.game_id.isin(LATE), ["home_score", "away_score"]] = np.nan
done_season = games.groupby("season").home_score.apply(lambda s: s.notna().all())
LAST_DONE = int(max(s for s, ok in done_season.items() if ok))
played = games[games.home_score.notna()]
wk_done = games[games.season == CUR].groupby("week").home_score.apply(lambda s: s.notna().all())
THROUGH = int(max([w for w, ok in wk_done.items() if ok] or [0]))   # last week with every game final
g2 = pd.concat([played[["season", "week", "home_team"]].rename(columns={"home_team": "team"}),
                played[["season", "week", "away_team"]].rename(columns={"away_team": "team"})]).sort_values(["season", "team", "week"])
TW = {k: list(d.week) for k, d in g2.groupby(["season", "team"])}
TL = team_season_games(zip(games.season, games.home_team, games.away_team))   # (Dec 18, R51) each team's own season length

wk = pd.concat([pd.read_csv(STATS(y), low_memory=False) for y in range(FIRST, CUR + 1)])
wk = wk[(wk.season_type == "REG") & ~wk.game_id.isin(LATE)].copy()   # and what little of it is in stays out with it
wk["team"] = wk.team.replace(TEAM)
for c in ["targets", "receptions", "receiving_yards", "receiving_tds", "carries", "fantasy_points_ppr", "attempts", "passing_tds"]:
    wk[c] = wk[c].fillna(0)
wk["tep"] = wk.fantasy_points_ppr + 0.5 * wk.receptions
wk["qbp"] = wk.fantasy_points_ppr + 2 * wk.passing_tds     # QB: 6-point passing TDs (the QB prospect model's scoring)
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

ss = wk.groupby(["player_id", "season"]).agg(gp=("week", "count"), ppr=("fantasy_points_ppr", "sum"), tep=("tep", "sum"), qbp=("qbp", "sum")).reset_index()
ss = ss[ss.gp >= 8].copy()
ss["ppr"] /= ss.gp
ss["tep"] /= ss.gp
ss["qbp"] /= ss.gp
SS = {(p, s): (a, b, c) for p, s, a, b, c in zip(ss.player_id, ss.season, ss.ppr, ss.tep, ss.qbp)}
SCI = {"TE": 1, "QB": 2}   # which season PPG counts: PPR, TE at 1.5 TEP, QB with 6-point passing TDs

dp = pd.read_csv(get(f"{REL}/draft_picks/draft_picks.csv", "draft_picks.csv", fresh_hours=24 * 7), low_memory=False)
dp = dp[(dp.season >= FIRST) & dp.position.isin(["WR", "RB", "TE", "QB"]) & dp.gsis_id.notna()]
PD = {}
for pos, f in [("WR", "wr"), ("RB", "rb"), ("TE", "te"), ("QB", "qb")]:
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
    si = SCI.get(pos, 0)
    best = max([v[si] for v in (y2, y3) if v] or [0])
    pdo, ptier = PD.get((pos, y, pk), (None, None))
    base = dict(pos=pos, yr=y, gid=gid, n=r.pfr_player_name, pk=pk, pd=pdo, ptier=ptier, best=best,
                done=y + 2 <= LAST_DONE, y2done=y + 1 <= LAST_DONE, y2=(y2[si] if y2 else None), tl=TL.get((y, tm), SEASON_END_GAMES))
    for k in range(4, min(17, len(weeks)) + 1):
        ws = weeks[:k]
        if pos == "QB":   # a QB's game counts when he threw a pass or ran (research rule; snaps would count kneel-down holders)
            R = [byw[w] for w in ws if w in byw and byw[w].attempts + byw[w].carries > 0]
        else:
            R = [byw[w] for w in ws if w in byw and (byw[w].targets + byw[w].carries > 0 or SN.get((gid, y, w), 0) > 0)]
        gp = len(R)
        sm = lambda c: float(sum(getattr(x, c) for x in R))
        snp = sum(SN.get((gid, y, w), 0) for w in ws) / k
        rows.append(dict(base, k=k, gp=gp, tgt=sm("targets"), rec=sm("receptions"), ryd=sm("receiving_yards"), rtd=sm("receiving_tds"),
                         car=sm("carries"), ppr=sm("fantasy_points_ppr"), tep=sm("tep"), qbp=sm("qbp"), att=sm("attempts"), snp=snp, snapdata=y >= FIRST_SNAP))
    if not weeks or len(weeks) < 4:
        rows.append(dict(base, k=len(weeks), gp=len([w for w in weeks if w in byw]), tgt=0, rec=0, ryd=0, rtd=0, car=0, ppr=0, tep=0, qbp=0, att=0, snp=0, snapdata=y >= FIRST_SNAP))
F = pd.DataFrame(rows)
lg = lambda p: np.log(np.clip(p, .5, 99.5) / (100 - np.clip(p, .5, 99.5)))   # 0.5-99.5%: NUMBERS.md N108 (a guard)
F["pdl"] = lg(F.pd.astype(float))
F["lp"] = np.log(F.pk.clip(upper=262))
kk = F.k.clip(lower=1)
F["A"] = F.gp / kk
F["t"] = F.k / 17
# usage weights: NUMBERS.md N24 (WR from the Nov usage tab, a refit did worse; TE 10 x snap share no source, R14)
U = np.where(F.pos == "WR", 2.2 * F.tgt + F.rec + .12 * F.ryd + .5 * F.rtd, np.where(F.pos == "QB", F.att + F.car, F.tgt + 10 * F.snp * kk))
F["U"] = U / kk      # QB: pass attempts + carries per team game (not a model input; kept so every row has U)
F["ppg"] = np.where(F.pos == "TE", F.tep, np.where(F.pos == "QB", F.qbp, F.ppr)) / F.gp.clip(lower=1)
# odds from team game 4 with 2+ games played: NUMBERS.md N25, no source (R15)
F["scored"] = (F.k >= 4) & (F.gp >= 2) & F.pdl.notna()
last = F.groupby("gid").k.transform("max")
# (Dec 14, Gemini's Rookies audit) season end only once his season is over: every team has 16 games after Week 17
# (Dec 18, R51) and at his team's own season length (16 / 17 / 2022's 16 for BUF and CIN), not a fixed 16; on 2011-2025
# no team-season's season-end row moves (480 team-seasons checked against the schedule)
F["fin"] = season_end(F.k, last, F.yr, LAST_DONE, F.tl)


def X_(D, cols):
    X = D[cols].astype(float).copy()
    t = D.t.values
    for c in cols:
        X[c + "_t"] = X[c] * t
    X["t"], X["t2"] = t, t * t
    return X.values


HIT = model_facts.marks("one", "rookie", "hit")        # Year 2 hit marks = the Profile Buckets / prospect-model hit marks
STARTER = model_facts.marks("one", "rookie", "starter")     # starter level (Profile Buckets: WR / RB 12+, TE 10+ at 1.5 TEP; QB 16+)


def fit(D, y, kind="logit"):
    X = X_(D, FEAT[D.pos.iloc[0]])
    mu, sd = X.mean(0), X.std(0) + 1e-9
    if kind == "logit":
        return LogisticRegression(C=C_POS.get(D.pos.iloc[0], C), max_iter=4000).fit((X - mu) / sd, y), mu, sd, kind
    # projected PPG: median of his best Year 2-3 season (0 when he never had an 8-game season)
    # median regression; alpha 0.01: NUMBERS.md N30, no source (R17)
    return QuantileRegressor(quantile=0.5, alpha=0.01, solver="highs").fit((X - mu) / sd, y), mu, sd, kind


def pred(M, D):
    m, mu, sd, kind = M
    Z = (X_(D, FEAT[D.pos.iloc[0]]) - mu) / sd
    return m.predict_proba(Z)[:, 1] if kind == "logit" else np.clip(m.predict(Z), 0, None)


def held_out(H, N, y, kind="logit"):
    """past classes: each scored by a fit that never saw its class; classes still inside Years 2-3: the full fit"""
    ph = np.full(len(H), np.nan)
    for c in sorted(H.yr.unique()):
        tr, te = (H.yr != c).values, (H.yr == c).values
        ph[te] = pred(fit(H[tr], y[tr], kind), H[te])
    pn = pred(fit(H, y, kind), N) if len(N) else np.array([])
    return ph, pn


tier_of = lambda p: next(t for t, lo, hi in TIERS if lo <= p < hi)


def shown(v, pos):
    """(Dec 9 audit) A PPG as the page shows it: 1 decimal, but never rounded UP onto the hit or starter mark (11.98 at a
    12 mark is written 11.9, not 12.0). The page's badges, tier bars, tables and lists all test this number with >=, so a
    season under the mark can't display as a hit, and every count on the page agrees with the build's.
    (Dec 9, How it works audit) every table mark too (8+ ... 18+, QB 12+ ... 26+), so a 15.96 isn't counted at 16+."""
    r = round(float(v), 1)
    for m in {HIT[pos], STARTER.get(pos), *POS_MARKS.get(pos, MARKS)}:
        if m is not None and r >= m and m - float(v) > 1e-9:   # 1e-9: a sum that lands a hair under the mark is on it
            r = round(m - 0.1, 1)
    return r


def blurb(H, M, r0, hm):
    """(Dec 8 2026) What sits behind one rookie's odds, for the Rookies tab's line under each card (classes still in Years
    2-3 only). Everything is measured against past rookies at his position (the held-out classes, H) after the same
    number of team games (16 at most: before 2021 a season had 16):
      pu / pa  percentile of his usage per team game (RB: PPR points per game) / share of games played
      dr       each input's pull on his hit odds, in points: his odds minus his odds with that one input set to the
               past rookies' average at this point (full fit, before the hit <= starter cap), largest first; games played
               is left out when its pull runs against the obvious direction (see below)
      cm, c10  the three past rookies closest to him on the model's inputs (standardised, same game count) with their
               best Year 2-3 PPG, and how many of the ten closest reached the hit mark"""
    feat = FEAT[r0.pos]
    kk_ = min(int(r0.k), 16)
    Hk = H[H.k == kk_].drop_duplicates("gid")
    if len(Hk) < 20:   # 20 past players, the 10 closest counted, 3 named: NUMBERS.md N106 (no source, R53)
        return None
    one = pd.DataFrame([r0])
    base = float(pred(M, one)[0])
    dr = []
    for f in feat:
        cf = one.copy()
        cf[f] = float(Hk[f].mean())
        v = 100 * (base - float(pred(M, cf)[0]))
        # usage is per TEAM game, so with usage held fixed the fit can score more games played as a minus (and fewer as
        # a plus); "held back by games played" for a rookie who played every game reads as nonsense, so games played
        # only counts as a reason when it points the obvious way (missed games down, a full season up)
        if f == "A" and (float(r0.A) - float(Hk.A.mean())) * v < 0:
            continue
        dr.append([f, round(v, 1)])
    dr.sort(key=lambda x: -abs(x[1]))
    pct = lambda c: int(round(100 * float((Hk[c] < float(getattr(r0, c))).mean())))
    use = "ppg" if r0.pos in ("RB", "QB") else "U"
    Z = Hk[feat].astype(float)
    mu, sd = Z.mean(), Z.std() + 1e-9
    d = (((Z - mu) / sd - (one[feat].astype(float).iloc[0] - mu) / sd) ** 2).sum(axis=1) ** 0.5
    near = Hk.assign(dist=d.values).sort_values("dist").head(10)
    return {"k": kk_, "n": int(len(Hk)), "pu": pct(use), "pa": pct("A"), "dr": dr,
            "cm": [[x.n, int(x.yr), shown(x.best, r0.pos)] for x in near.head(3).itertuples()],
            "c10": int((near.best >= hm).sum())}
out = {"built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "season": CUR, "through": THROUGH, "last_done": LAST_DONE,
       "mark": 12, "marks": MARKS, "tiers": [[t, lo, min(hi, 100)] for t, lo, hi in TIERS], "pos": {}}
for pos in ["WR", "RB", "TE", "QB"]:
    MK = POS_MARKS.get(pos, MARKS)
    P = F[(F.pos == pos) & F.scored & (F.snapdata | (pos != "TE"))].reset_index(drop=True)
    H = P[P.done & (P.yr <= LAST_DONE - 2)].reset_index(drop=True)
    N = P[~P.yr.isin(H.yr.unique())].reset_index(drop=True)   # classes still inside Year 2-3
    hm, sm = HIT[pos], STARTER.get(pos)
    a, b = held_out(H, N, (H.best >= hm).astype(int).values)
    H["p"], N["p"] = a, b
    M_hit = fit(H, (H.best >= hm).astype(int).values)   # the full fit the current classes are scored by, for blurb()
    if sm:
        a, b = held_out(H, N, (H.best >= sm).astype(int).values)
        H["p12"], N["p12"] = a, b
        # (Dec 2026 audit) separate fits can put the hit odds above the starter odds (86 rows, e.g. Breece Hall 2022
        # 73.6 vs 68.4): a hit season is a starter season, so cap the hit odds at the starter odds
        H["p"], N["p"] = np.minimum(H.p, H.p12), np.minimum(N.p, N.p12)
    a, b = held_out(H, N, H.best.values.astype(float), "median")
    H["proj"], N["proj"] = a, b
    A = pd.concat([H, N], ignore_index=True)
    A["p"] = (100 * A.p).round(1)
    if sm:
        A["p12"] = (100 * A.p12).round(1)
    # season-end tiers, past classes (held out): best Year 2-3 PPG over each mark
    # (Dec 9 audit) grouped and counted on the numbers the file carries (odds to 1 decimal, PPG as shown()), "at or above"
    # each mark like the model's target, so the page's own lists (which read the same player rows) give the same counts
    E = H[H.fin & (H.gp > 5)].copy()
    E["p"] = (100 * E.p).round(1)
    E["bs"] = [shown(v, pos) for v in E.best]
    tiers = []
    for t, lo, hi in TIERS:
        sb = E[(E.p >= lo) & (E.p < hi)].bs
        tiers.append({"t": t, "n": int(len(sb)), "over": [round(100 * float((sb >= v).mean()), 1) if len(sb) else None for v in MK]})
    # projected PPG check, season end (held out): median miss vs the actual best Year 2-3 season
    proj_mae = round(float(np.mean(np.abs(E.proj - E.best))), 2)
    # per player: odds after each team game 4..17
    players = []
    for gid, d in A.groupby("gid"):
        d = d.sort_values("k")
        r0 = d.iloc[-1]
        v = [None] * 14
        for k, pv in zip(d.k, d.p):
            v[int(k) - 4] = float(pv)
        fin = bool(r0.fin)
        bl = None if r0.done else blurb(H, M_hit, r0, hm)
        players.append({"n": r0.n, "yr": int(r0.yr), "pk": int(r0.pk), "gid": gid, "pd": None if pd.isna(r0.pd) else round(float(r0.pd), 1),
                        "ptier": r0.ptier, "v": v, "now": float(r0.p), "now12": float(r0.p12) if sm else None, "proj": round(float(r0.proj), 1),
                        "k": int(r0.k), "gp": int(r0.gp), "ppg": round(float(r0.ppg), 1),
                        "fin": fin, "thin": int(r0.gp) <= 5, "tier": tier_of(r0.p) if fin and int(r0.gp) > 5 else None,
                        "best": shown(r0.best, pos) if r0.done else None, "y2": None if r0.y2 is None or pd.isna(r0.y2) else shown(r0.y2, pos),
                        "settled": bool(r0.done), **({"bl": bl} if bl else {})})
    # this season's rookies with 0-1 games (or under 4 team games): prospect-model odds only
    seen = {p["gid"] for p in players}
    for r in F[(F.pos == pos) & (F.yr == CUR) & ~F.gid.isin(seen)].drop_duplicates("gid").itertuples():
        players.append({"n": r.n, "yr": CUR, "pk": int(r.pk), "gid": r.gid, "pd": None if pd.isna(r.pd) else round(float(r.pd), 1), "ptier": r.ptier,
                        "v": [None] * 14, "now": None, "now12": None, "proj": None, "k": int(F[F.gid == r.gid].k.max()), "gp": int(F[F.gid == r.gid].gp.max()), "ppg": None,
                        "fin": False, "tier": None, "best": None, "y2": None, "settled": False})
    # (Dec 9) QBs who sat as rookies (0-1 games), every past class: no Year 2 odds of their own (now = None), listed with their
    # prospect-model odds so y2_stage2.py can start them from those once they play in Year 2 (and train on past sitters)
    if pos == "QB":
        seen = {p["gid"] for p in players}
        for gid, d in F[(F.pos == pos) & (F.yr < CUR) & F.pdl.notna() & ~F.gid.isin(seen)].groupby("gid"):
            r = d.sort_values("k").iloc[-1]
            if int(d.gp.max()) >= 2: continue
            players.append({"n": r.n, "yr": int(r.yr), "pk": int(r.pk), "gid": gid, "pd": round(float(r.pd), 1), "ptier": r.ptier, "v": [None] * 14,
                            "now": None, "now12": None, "proj": None, "k": int(r.k), "gp": int(r.gp), "ppg": None, "fin": False, "tier": None,
                            "best": shown(r.best, pos) if r.done else None, "y2": None if r.y2 is None or pd.isna(r.y2) else shown(r.y2, pos),
                            "settled": bool(r.done), "sat": True})
    players.sort(key=lambda p: (-p["yr"], -(p["now"] or -1)))
    ll = lambda yy, pp: float(-np.mean(yy * np.log(np.clip(pp, 1e-4, 1)) + (1 - yy) * np.log(np.clip(1 - pp, 1e-4, 1))))
    hk = H[H.k == 8]
    out["pos"][pos] = {"feat": FEAT[pos], "mark": hm, "starter": sm, **({"marks": MK} if pos in POS_MARKS else {}), "classes": [int(H.yr.min()), int(H.yr.max())], "n_train": int(H.gid.nunique()),
                       "hits": int((H.drop_duplicates("gid").best >= hm).sum()), "tiers": tiers, "proj_mae": proj_mae,
                       "ll_g8": round(ll((hk.best >= hm).astype(int).values, hk.p.values), 3), "players": players}
    print(f"{pos}: hit {hm}+, trained {int(H.yr.min())}-{int(H.yr.max())} ({out['pos'][pos]['n_train']} players), proj PPG MAE {proj_mae}; "
          f"season-end tiers " + " ".join(f"{t['t']} n={t['n']} {hm}+={t['over'][MK.index(hm) if hm in MK else 2]}%" for t in tiers))
write_json_atomic(OUT, out, separators=(",", ":"), allow_nan=False)   # (Dec 14) a failed write leaves the old file
print(f"Wrote {OUT}: season {CUR} through week {THROUGH}")
