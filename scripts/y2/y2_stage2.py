#!/usr/bin/env python3
"""Year 2 model, stage 2: update a young player's hit odds after his rookie season with what he has done since.

Runs after y2_model.py and adds fields to data/rookie-y2.json. y2_model.py's own numbers (`now`, the frozen end-of-rookie-year
odds, and everything on the Rookies tab) are not changed.

Usage: python scripts/y2/y2_stage2.py RAW_DIR data/rookie-y2.json     (reads the nflverse files y2_model.py cached in RAW_DIR)

Two small logistic models per position (WR / RB C = 0.3, TE C = 0.1), fit on every finished season since 2012:
  F  finishes THIS season at his mark (WR 14, RB 15 PPR; TE 12 at 1.5 TEP; 8+ games). Inputs: the frozen rookie-end odds, PPG so
     far (pulled toward last season with 3 games of weight), PPG needed over the games left, share of team games played, time,
     a clinched flag (8+ games at or above the mark), and each of those x time. Rows: Year 2 seasons (everyone) and Year 3
     seasons (players who missed in Year 2) after team games 4, 8 and 12; each player-season's rows weigh 1 in total.
     By rule: 0 when 8 games can no longer be reached; the known result once his team has played its last game.
  N  hits NEXT season, for a player who misses this one: fit only on players who missed in Year 2.
Year 2 in season:  odds = F + (1 - F) x N  (exact: N is conditional on missing).   After Year 2: 100 if he hit, else N.
Year 3 (missed Year 2):  odds = F, a this-season number.
Held until there is something to read: RB / WR / QB before team game 4 and TE before team game 8 keep the previous number.
QB (Dec 9 2026): mark 20+ with 6-point passing TDs (PPR + 2 x passing TDs; games = weekly stat rows, as y2_model.py's best
  season and the QB prospect model count them), C = 0.3.
  QBs who sat as rookies (0-1 games, listed by y2_model.py with "sat") start from their prospect-model odds, with a "sat" input
  so the fit can price them apart, and last season's PPG taken as 12 for the 3-game pull. Validation: ~/y2qb/s2_live.py.
Offline validation (Dec 6 2026, ~/y2s2): held out by class 2011-2023 and fit on earlier classes only 2017-2023.

Fields added to each Year 2 / Year 3 player:  s2 (odds, %), s2_stage ('y2' | 'y3' | 'offseason' | 'settled' | 'hold'),
s2_this, s2_next (%, when they apply), s2_thru (team games), s2_g, s2_ppg (this season).  Top level: "s2": {built, ...}.
The file is rewritten only if every check passes (temp file, re-read, replace); on any problem it is left exactly as it was.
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "refresh"))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from check_games import no_stats   # noqa: E402  (tested in tests/site/check_tuesday_games.py)
import model_facts   # noqa: E402  (the marks, from model-facts.js: this model's own set, "one")
from y2_rules import league_weeks   # noqa: E402  (Dec 14: tested in tests/site/check_y2_rules.py)

REL = "https://github.com/nflverse/nflverse-data/releases/download"
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}
HIT = model_facts.marks("one", "rookie", "hit")
C_POS = {"WR": 0.3, "RB": 0.3, "TE": 0.1, "QB": 0.3}   # NUMBERS.md N31: compared at 0.1 / 0.3 / 1.0 by class
FIRST_K = {"WR": 4, "RB": 4, "TE": 8, "QB": 4}        # first team game at which the in-season number replaces the previous one (NUMBERS.md N25: no source, R15)
POS = ("WR", "RB", "TE", "QB")
SAT_PRIOR = 12.0   # QB sitters: the "last season" PPG for the 3-game pull (they have none)
PRIOR_G = 3        # games of weight on last season's PPG in sp
# Both hand-set in the stage 2 lab, the only values ever run (C was compared at 0.1 / 0.3 / 1.0): NUMBERS.md P4-P5.
FX = ["l0", "l0_t", "m", "cush", "avail", "t", "m_t", "cush_t", "avail_t", "y3", "clinch", "cl_m"]
NX = ["l0", "l0_t", "sp", "avail", "t", "sp_t", "avail_t"]
FXP = {p: FX + (["sat"] if p == "QB" else []) for p in POS}   # QB adds the sat flag (rookie-year sitters start from pre-draft odds)
NXP = {p: NX + (["sat"] if p == "QB" else []) for p in POS}


def get(raw, url, name, fresh_hours=None):
    path = os.path.join(raw, name)
    if os.path.exists(path) and os.path.getsize(path) > 200 and (fresh_hours is None or time.time() - os.path.getmtime(path) < fresh_hours * 3600):
        return path
    os.makedirs(raw, exist_ok=True)
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "dynasty-trade-calc-y2"}), timeout=180) as r, open(path, "wb") as f:
                f.write(r.read())
            return path
        except Exception:  # noqa: BLE001
            if a == 3: raise
            time.sleep(5 * (a + 1))


def season_games(season):
    return 16 if season <= 2020 else 17


def load_inputs(raw, first=2011):
    path = get(raw, f"{REL}/schedules/games.csv", "games.csv", 3)
    games = pd.read_csv(path, low_memory=False)
    games = games[(games.game_type == "REG") & (games.season >= first)].copy()
    for c in ("home_team", "away_team"): games[c] = games[c].replace(TEAM)
    played = games[games.home_score.notna()] if "home_score" in games else games[games.result.notna()]
    # (Dec 22 2026, owner) a game counts once its stats are in, as in y2_model.py: until then it hasn't been played here
    now = int(played.season.max())
    late = [g["game_id"] for g, _ in no_stats(path, get(raw, f"{REL}/stats_player/stats_player_week_{now}.csv", f"stats_{now}.csv", 3), now)]
    played = played[~played.game_id.isin(late)]
    tw = {}
    for r in played.itertuples():
        for t in (r.home_team, r.away_team): tw.setdefault((int(r.season), t), []).append(int(r.week))
    tw = {k: sorted(v) for k, v in tw.items()}
    # a season is finished when every scheduled regular-season game has a score (not "week 17 was played": 18-week seasons)
    sched = games.groupby("season").size(); fin = played.groupby("season").size()
    done = {int(s): bool(fin.get(s, 0) == sched[s] and sched[s] > 200) for s in sched.index}
    started = {int(s): bool(fin.get(s, 0) > 0) for s in sched.index}
    cur = max([s for s, ok in started.items() if ok])
    weekly = {}
    for s in range(first, cur + 1):
        fresh = 3 if s == cur and not done[s] else None
        d = pd.read_csv(get(raw, f"{REL}/stats_player/stats_player_week_{s}.csv", f"stats_{s}.csv", fresh), low_memory=False,
                        usecols=["player_id", "game_id", "season", "week", "season_type", "team", "receptions", "fantasy_points_ppr", "passing_tds"])
        d = d[(d.season_type == "REG") & ~d.game_id.isin(late)].copy(); d["tep"] = d.fantasy_points_ppr + 0.5 * d.receptions.fillna(0); d["team"] = d.team.replace(TEAM)
        d["qbp"] = d.fantasy_points_ppr + 2 * d.passing_tds.fillna(0)                 # QB scoring: 6-point passing TDs
        for gid, x in d.groupby("player_id"): weekly[(gid, s)] = x.sort_values("week")
    return tw, done, started, cur, weekly


def build_panel(Y, tw, done, started, weekly):
    """One row per player x season (2 = Year 2, 3 = Year 3) x checkpoint: after his team's 4th, 8th, 12th and last game for
    finished seasons, plus the latest state (live = 1) for a season in progress."""
    lg = lambda p: float(np.log(np.clip(p, 0.005, 0.995) / (1 - np.clip(p, 0.005, 0.995))))   # 0.5-99.5%: NUMBERS.md N108
    rows = []
    for pos in POS:
        if pos not in Y["pos"]: continue
        col = {"TE": "tep", "QB": "qbp"}.get(pos, "fantasy_points_ppr")
        for p in Y["pos"][pos]["players"]:
            sat = int(bool(p.get("sat")) and p.get("now") is None and p.get("pd") is not None)
            if p.get("now") is None and not sat: continue
            p0 = p["pd"] / 100 if sat else p["now"] / 100
            d0 = weekly.get((p["gid"], p["yr"])); team = d0.team.iloc[-1] if d0 is not None and len(d0) else None
            prev_ppg = SAT_PRIOR if sat else (p.get("ppg") or 0.0); hit_prev = 0
            for si, season in ((2, p["yr"] + 1), (3, p["yr"] + 2)):
                if not started.get(season, False): break
                d = weekly.get((p["gid"], season)); has = d is not None and len(d) > 0
                if has: team = d.team.mode().iloc[0]
                weeks = tw.get((season, team), []) if team else []
                if not weeks:   # no team on record: use the league's weeks so far
                    weeks = league_weeks(tw, season, season_games(season))   # (Dec 14, Gemini) the median team's games, not every week number (byes)
                fin_season = bool(done.get(season, False))
                total = len(weeks) if fin_season else max(season_games(season), len(weeks))   # a finished 16-game team season ends at 16
                fin_g = len(d) if has else 0; fin_ppg = float(d[col].mean()) if has else 0.0
                team_done = fin_season or len(weeks) >= total
                hit_s = int(team_done and fin_g >= 8 and fin_ppg >= HIT[pos])
                base = dict(pos=pos, gid=p["gid"], n=p["n"], yr=p["yr"], si=si, season=season, total=total, done=fin_season, p0=p0, l0=lg(p0), sat=sat,
                            prev_ppg=prev_ppg, hit_prev=hit_prev, fin_g=fin_g, fin_ppg=fin_ppg, hit_s=hit_s, mark=HIT[pos])
                def state(k):
                    wk = weeks[k - 1]; x = d[d.week <= wk] if has else None; g = len(x) if x is not None else 0; pts = float(x[col].sum()) if g else 0.0
                    return dict(k=k, g=g, pts=pts, ppg=pts / g if g else 0.0)
                if fin_season:
                    # training rows at games 4 / 8 / 12 / season end; last season counts with 4+ games: NUMBERS.md N32, no source (R18)
                    for k in sorted({4, 8, 12, total}):
                        if k <= len(weeks): rows.append({**base, **state(k), "end": int(k == total), "live": 0})
                elif weeks:
                    k = len(weeks); rows.append({**base, **state(k), "end": int(k >= total), "live": 1})
                if team_done:
                    prev_ppg = fin_ppg if fin_g >= 4 else prev_ppg; hit_prev = hit_s
    T = pd.DataFrame(rows)
    e2 = T[(T.si == 2) & (T.end == 1)].drop_duplicates("gid").set_index("gid"); e3 = T[(T.si == 3) & (T.end == 1) & T.done].drop_duplicates("gid").set_index("gid")
    T["hit2"] = T.gid.map(e2.hit_s); T["hit3"] = T.gid.map(e3.hit_s)
    return T


def feats(D):
    D = D.copy(); rem = (D.total - D.k).clip(lower=0)
    D["sp"] = (D.pts + PRIOR_G * D.prev_ppg) / (D.g + PRIOR_G)
    D["m"] = D.sp - D.mark
    need = pd.Series(np.where(rem > 0, (D.mark * (D.g + rem) - D.pts) / rem.replace(0, np.nan), np.nan), index=D.index)
    # the clips (-30..40, -40..40, 0..6): NUMBERS.md N33, no source (R19)
    D["cush"] = (D.sp - need.clip(-30, 40)).fillna(0).clip(-40, 40)
    D["avail"] = D.g / D.k.clip(lower=1); D["t"] = D.k / D.total; D["y3"] = (D.si == 3).astype(int)
    D["clinch"] = ((D.g >= 8) & (D.ppg >= D.mark)).astype(int)
    D["imposs"] = (D.g + rem < 8).astype(int)
    D["over"] = (rem <= 0).astype(int)                                        # his team has played its last game: the result is known
    for c in ("m", "cush", "avail", "l0", "sp"): D[c + "_t"] = D[c] * D.t
    D["cl_m"] = D.clinch * (D.ppg - D.mark).clip(0, 6)
    return D


def _fit(X, y, w, C):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    m = LogisticRegression(C=C, max_iter=5000).fit((X - mu) / sd, y, sample_weight=w)
    return lambda Z: m.predict_proba((np.asarray(Z, float) - mu) / sd)[:, 1]


def fit_models(train, c_pos=None):
    """train: feats() rows of finished seasons only."""
    c_pos = c_pos or C_POS; out = {}
    for pos in POS:
        P = train[(train.pos == pos) & (train.live == 0) & train.done]
        if pos == "QB" and not len(P): continue                               # no QB block in the file: the others run as before
        Fr = P[(P.end == 0) & ((P.si == 2) | (P.hit_prev == 0)) & (P.imposs == 0)]
        Nr = P[(P.si == 2) & (P.hit2 == 0) & P.hit3.notna()]
        if Fr.hit_s.sum() < 8 or Nr.hit3.sum() < 5:
            if pos == "QB":   # (Dec 9) QBs are few: a thin year skips QB stage 2 rather than every position's
                print(f"stage 2: QB skipped, too few hits to fit ({int(Fr.hit_s.sum())} / {int(Nr.hit3.sum())})"); continue
            raise ValueError(f"{pos}: too few hits to fit ({int(Fr.hit_s.sum())} / {int(Nr.hit3.sum())})")
        out[pos] = (_fit(Fr[FXP[pos]].values, Fr.hit_s.values, (1 / Fr.groupby(["gid", "si"]).k.transform("size")).values, c_pos[pos]),
                    _fit(Nr[NXP[pos]].values, Nr.hit3.astype(int).values, (1 / Nr.groupby("gid").k.transform("size")).values, c_pos[pos]))
    return out


def apply_models(M, R):
    """Returns (odds, F, N) for feats() rows R."""
    p = np.full(len(R), np.nan); f = np.full(len(R), np.nan); nx = np.full(len(R), np.nan)
    for pos in POS:
        i = (R.pos == pos).values
        if not i.any() or pos not in M: continue
        Fm, Nm = M[pos]; S = R[i]
        known = ((S.g >= 8) & (S.ppg >= S.mark)).astype(float)
        F = np.where(S.over == 1, known, np.where(S.imposs == 1, 0.0, Fm(S[FXP[pos]].values)))
        Nn = Nm(S[NXP[pos]].values)
        f[i] = F; nx[i] = Nn; p[i] = np.where(S.si == 2, F + (1 - F) * Nn, F)
    return p, f, nx


def stage2(Y, tw, done, started, weekly):
    """Returns {gid: fields} for every Year 2 / Year 3 player, and a summary dict."""
    D = feats(build_panel(Y, tw, done, started, weekly))
    M = fit_models(D[(D.live == 0) & D.done])
    last = D.sort_values(["season", "k"]).groupby("gid").tail(1).copy()       # each player's latest state
    last["s2"], last["F"], last["N"] = apply_models(M, last)
    e2 = D[(D.si == 2) & (D.end == 1)].drop_duplicates("gid").set_index("gid")
    e2 = e2.assign(Nend=apply_models(M, e2)[2]) if len(e2) else e2
    out = {}; r1 = lambda v: round(float(np.clip(v, 0, 1)) * 100, 1)
    last = last[last.s2.notna()]                                              # a position with no model (QB skipped) gets no s2
    for r in last.itertuples():
        y3_started = started.get(r.yr + 2, False); y3_done = done.get(r.yr + 2, False)
        if r.si == 3 and y3_done: continue                                    # past Year 3: the veteran model takes over
        f = dict(s2_thru=int(r.k), s2_g=int(r.g), s2_ppg=round(float(r.ppg), 1))
        hit2 = int(e2.hit_s.get(r.gid, 0)) if r.gid in e2.index else 0
        if r.si == 2 and not r.over:                                          # Year 2 in progress
            if r.k < FIRST_K[r.pos]: f.update(s2=round(r.p0 * 100, 1), s2_stage="hold")
            else: f.update(s2=r1(r.s2), s2_stage="y2", s2_this=r1(r.F), s2_next=r1(r.N))
        elif r.si == 2:                                                       # Year 2 finished, Year 3 not started
            f.update(s2=100.0, s2_stage="settled") if hit2 else f.update(s2=r1(r.N), s2_stage="offseason", s2_next=r1(r.N))
        elif hit2: f.update(s2=100.0, s2_stage="settled")                     # Year 3, already hit in Year 2
        elif r.k < FIRST_K[r.pos] and not r.over: f.update(s2=r1(e2.Nend[r.gid]) if r.gid in e2.index else round(r.p0 * 100, 1), s2_stage="offseason")
        else: f.update(s2=r1(r.F), s2_stage="y3", s2_this=r1(r.F))
        out[r.gid] = f
    stages = pd.Series([v["s2_stage"] for v in out.values()]).value_counts().to_dict() if out else {}
    return out, dict(players=len(out), stages=stages, train_rows=int(((D.live == 0) & D.done).sum()))


def main():
    raw, path = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as fh: Y = json.load(fh)
    tw, done, started, cur, weekly = load_inputs(raw)
    fields, info = stage2(Y, tw, done, started, weekly)
    # checks before anything is written
    vals = [v["s2"] for v in fields.values()]
    if len(fields) < 20: sys.exit(f"stage 2: only {len(fields)} players; file left as it was")
    if not all(isinstance(v, float) and 0 <= v <= 100 for v in vals): sys.exit("stage 2: an odds value is out of range; file left as it was")
    n = 0
    for pos in POS:
        if pos not in Y["pos"]: continue
        for p in Y["pos"][pos]["players"]:
            for k in ("s2", "s2_stage", "s2_this", "s2_next", "s2_thru", "s2_g", "s2_ppg"): p.pop(k, None)
            if p["gid"] in fields: p.update(fields[p["gid"]]); n += 1
    Y["s2"] = {"built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "season": cur, "players": n, "stages": info["stages"], "c": C_POS, "first_game": FIRST_K}
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh: json.dump(Y, fh, separators=(",", ":"), allow_nan=False)
    with open(tmp, encoding="utf-8") as fh: json.load(fh)
    os.replace(tmp, path)
    print(f"stage 2: {n} players updated ({info['stages']}); season {cur}")


if __name__ == "__main__":
    main()
