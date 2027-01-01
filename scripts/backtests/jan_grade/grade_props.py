#!/usr/bin/env python3
"""PropLine Phase 3 grader (shadow; built Dec 18 2026, run after Week 18 on Weeks 15-18). Writes only OUT_FILE.

For every QB / RB / WR / TE with a pre-kickoff number, graded against nflverse's PPR box score (weekly stats_<season>.csv,
regular season; a week is graded only once all its games are final and every team has box scores, as scorecard.py
does). Sources, each the last one taken before that player's own kickoff (games.csv gameday + gametime, Eastern):
  ours      data/projlog/<season>-w<week>.json, the last snapshot before kickoff (row: ours_ppr, ours_qb6, sleeper_ppr,
            sleeper_qb6, status, team, pos); players marked Out / IR / Sus / PUP there are dropped
  sleeper   the same snapshot's Sleeper number
  blend     the page's number: sleeper + BLEND[pos] x (ours - sleeper), the log's own blend weights
  props     props_implied.py on data/propslog/<season>-w<week>.json.gz, games pulled before their commence_time only,
            players matched to Sleeper ids by props_implied.match_player (complete core markets only)
  props_cal props with a leave-one-week-out straight-line fix per position (actual ~ a + b x props, fit on the other
            weeks), for the slight low bias from the markets props can't price (fumbles, 2-point plays)
  ecr       FantasyPros' projected points, RAW_DIR/ecr/<season>-w<week>.json (fp_id -> Sleeper id by db_playerids). Kept on the owner's
            machine only: the public log of them came out on Jan 1 2027 (owner). No file: that column is empty
  mix3      ours + sleeper + props: (a) equal thirds, (b) leave-one-week-out least-squares weights per position
Measures per position and all four, on the rows every compared source has (each comparison says its rows):
MAE; Spearman within position-week; FantasyPros' accuracy gap (union of the source's top N and the actual top N,
|slot points at projected rank - slot points at actual rank| summed, slots = the average points at each finishing rank
over the 3 seasons before; N = 12 QB / TE, 24 RB, 36 WR); top-12 / 24 / 36 points (actual average of the source's top N).
Paired MAE differences get a game-cluster bootstrap (3,000, 90%); with 4 weeks the week is too coarse a cluster.
usage: python3 -I grade_props.py REPO RAW_DIR SEASON WEEKS OUT_FILE      (WEEKS like 15-18; RAW_DIR has games.csv,
       stats_<season>.csv for the season and the 3 before, db_playerids.csv)
"""
from __future__ import annotations

import csv, json, math, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ET = ZoneInfo("America/New_York")
POS = ("QB", "RB", "WR", "TE")
GAP_N = {"QB": 12, "RB": 24, "WR": 36, "TE": 12}          # starters in a 12-team league (lab convention, FantasyPros lab)
TOPS = (12, 24, 36)
OUT_ST = ("Out", "IR", "Sus", "PUP")                        # the scorecard's dropped statuses
TF = {"JAC": "JAX", "LAR": "LA", "WSH": "WAS", "LVR": "LV", "OAK": "LV", "GNB": "GB", "KAN": "KC", "NWE": "NE", "SFO": "SF", "TAM": "TB", "NOR": "NO"}
NB = 3000


def load_pi(repo):
    sys.path.insert(0, os.path.join(repo, "scripts", "proj"))
    import props_implied as PI  # noqa: E402
    return PI


def kickoffs(games, season, week):
    """({team: kickoff UTC}, all final?, teams) from games.csv rows; a TBD kickoff leaves its teams out."""
    g = games[(games.season == season) & (games.week == week) & (games.game_type == "REG")]
    ko = {}
    for r in g.itertuples():
        try:
            t = datetime.strptime(f"{r.gameday} {r.gametime}", "%Y-%m-%d %H:%M").replace(tzinfo=ET).astimezone(timezone.utc)
        except (TypeError, ValueError):
            continue
        ko[TF.get(r.home_team, r.home_team)] = ko[TF.get(r.away_team, r.away_team)] = t
    done = len(g) > 0 and g.home_score.notna().all()
    return ko, done, {TF.get(t, t) for t in set(g.home_team) | set(g.away_team)}


def actuals(raw, season, week, g2s, teams):
    """{sleeper id: PPR} for the week, or None if the box scores don't cover every team yet."""
    f = os.path.join(raw, f"stats_{season}.csv")
    if not os.path.exists(f):
        return None
    st = pd.read_csv(f, low_memory=False)
    st = st[(st.week == week) & (st.season_type == "REG")] if "season_type" in st.columns else st[st.week == week]
    tcol = "team" if "team" in st.columns else "recent_team"
    if not teams <= {TF.get(t, t) for t in st[tcol].astype(str)}:
        return None
    return {g2s[str(p)]: float(v) for p, v in zip(st.player_id, pd.to_numeric(st.fantasy_points_ppr, errors="coerce").fillna(0)) if str(p) in g2s}


def slot_points(raw, season):
    """{pos: array of average PPR at finishing rank 1..n} over the 3 regular seasons before `season`."""
    out = {}
    fr = []
    for y in range(season - 3, season):
        f = os.path.join(raw, f"stats_{y}.csv")
        if os.path.exists(f):
            s = pd.read_csv(f, low_memory=False, usecols=lambda c: c in ("season_type", "week", "position", "fantasy_points_ppr", "season"))
            fr.append(s[s.season_type == "REG"] if "season_type" in s.columns else s)
    if not fr:
        return {}
    S = pd.concat(fr)
    for pos in POS:
        arrs = [np.sort(g.fantasy_points_ppr.values)[::-1] for _, g in S[S.position == pos].groupby(["season", "week"])]
        n = min(len(a) for a in arrs) if arrs else 0
        if n:
            out[pos] = np.mean([a[:n] for a in arrs], axis=0)
    return out


def snap_rows(log, ko):
    """{sid: (row, run)}: each player's last snapshot row taken before his team's kickoff."""
    snaps = sorted(log.get("snaps", []), key=lambda s: s["run"])
    out = {}
    for s in snaps:
        t = datetime.strptime(s["run"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
        for sid, r in s["p"].items():
            tm = TF.get(r[5], r[5])
            if tm in ko and t < ko[tm]:
                out[sid] = (r, s["run"])
    return out


def props_week(PI, path, idx):
    """{sid: (props PPR, pos)} from one props log week: games pulled before kickoff, complete core markets only.
    Also returns counts (games kept / dropped as pulled after kickoff, players matched / not)."""
    if not os.path.exists(path):
        return {}, dict(file=False)
    import gzip
    doc = json.load(gzip.open(path, "rt", encoding="utf-8"))
    cols = doc.get("cols") or []
    rows, kept, late = [], 0, 0
    for g in doc.get("games", {}).values():
        try:
            pre = datetime.fromisoformat(str(g["pulled_at"]).replace("Z", "+00:00")) < datetime.fromisoformat(str(g["commence_time"]).replace("Z", "+00:00"))
        except (KeyError, ValueError):
            pre = False
        if not pre:
            late += 1; continue
        kept += 1; rows += [dict(zip(cols, r)) for r in g.get("rows", [])]
    C = PI.consensus(rows)
    spell = {}
    for r in rows:
        spell.setdefault(PI.player_key(r["player"])[0], r["player"])
    out, miss = {}, 0
    for k, st in C.items():
        if PI.team_defense(spell.get(k, k)):
            continue
        m = PI.match_player(spell.get(k, k), idx, set(st))
        if not m or m[1] not in POS:
            miss += int(bool(set(st) - {"td"})); continue
        im = PI.implied(st, m[1])
        if im["complete"] and im.get("prop_implied_ppr") is not None:
            out[m[0]] = (float(im["prop_implied_ppr"]), m[1])
    return out, dict(file=True, games_kept=kept, games_after_kickoff=late, players=len(out), unmatched_with_markets=miss)


def ecr_week(path, fp2s):
    if not os.path.exists(path):
        return {}
    E = json.load(open(path)); cols = E.get("cols_logged") or E["cols"]
    out = {}
    for v in (E["rows"].values() if isinstance(E["rows"], dict) else E["rows"]):
        d = dict(zip(cols, v))
        sid = fp2s.get(str(d.get("fp_id")))
        if sid and d.get("pos") in POS and d.get("proj_pts") is not None:
            out[sid] = float(d["proj_pts"])
    return out


def build_rows(repo, raw, season, weeks, PI=None):
    """One row per graded player-week with every source it has. Returns (DataFrame, notes)."""
    PI = PI or load_pi(repo)
    games = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False)
    db = list(csv.DictReader(open(os.path.join(raw, "db_playerids.csv"), encoding="utf-8")))
    g2s = {r["gsis_id"]: str(int(float(r["sleeper_id"]))) for r in db if r.get("gsis_id") and r.get("sleeper_id") not in (None, "", "NA")}
    fp2s = {str(int(float(r["fantasypros_id"]))): str(int(float(r["sleeper_id"]))) for r in db
            if r.get("fantasypros_id") not in (None, "", "NA") and r.get("sleeper_id") not in (None, "", "NA")}
    sn = os.path.join(repo, "data", "sleeper-names.json")
    idx = PI.id_index(db, (json.load(open(sn)) or {}).get("p", {}) if os.path.exists(sn) else {})
    out, notes = [], {}
    for wk in weeks:
        ko, done, teams = kickoffs(games, season, wk)
        lf = os.path.join(repo, "data", "projlog", f"{season}-w{wk}.json")
        if not done:
            notes[wk] = "not final"; continue
        act = actuals(raw, season, wk, g2s, teams)
        if act is None:
            notes[wk] = "box scores incomplete"; continue
        if not os.path.exists(lf):
            notes[wk] = "no projlog"; continue
        log = json.load(open(lf)); bw = log.get("blend", {})
        props, pn = props_week(PI, os.path.join(repo, "data", "propslog", f"{season}-w{wk}.json.gz"), idx)
        ecr = ecr_week(os.path.join(raw, "ecr", f"{season}-w{wk}.json"), fp2s)
        game = {}
        for r in games[(games.season == season) & (games.week == wk)].itertuples():
            game[TF.get(r.home_team, r.home_team)] = game[TF.get(r.away_team, r.away_team)] = r.game_id
        n0 = len(out)
        for sid, (r, run) in snap_rows(log, ko).items():
            if r[6] not in POS or str(r[4] or "").startswith(OUT_ST) or sid not in act:
                continue
            o, s = r[0], r[2]
            rec = dict(season=season, week=wk, sid=sid, pos=r[6], team=TF.get(r[5], r[5]), game=game.get(TF.get(r[5], r[5])), actual=act[sid],
                       ours=o, sleeper=s, blend=(s + float(bw.get(r[6], 0)) * (o - s)) if o is not None and s is not None else None,
                       props=props[sid][0] if sid in props else None, ecr=ecr.get(sid))
            out.append(rec)
        notes[wk] = dict(graded=len(out) - n0, **pn, ecr_rows=len(ecr))
    return pd.DataFrame(out), notes


def add_calibrated(D):
    """props_cal and mix3_fit by leave-one-week-out, per position; mix3_eq = equal thirds."""
    D = D.copy(); D["props_cal"] = np.nan; D["mix3_fit"] = np.nan
    have = D.ours.notna() & D.sleeper.notna() & D.props.notna()
    D["mix3_eq"] = np.where(have, (D.ours + D.sleeper + D.props) / 3, np.nan)
    for pos in POS:
        for wk in sorted(D.week.unique()):
            tr = D[(D.pos == pos) & (D.week != wk) & D.props.notna()]
            te = (D.pos == pos) & (D.week == wk) & D.props.notna()
            if len(tr) >= 20 and te.any():
                b, a = np.polyfit(tr.props, tr.actual, 1)
                D.loc[te, "props_cal"] = a + b * D.loc[te, "props"]
            trm = tr[tr.ours.notna() & tr.sleeper.notna()]
            tem = te & have
            if len(trm) >= 20 and tem.any():
                X = np.c_[trm.ours, trm.sleeper, trm.props]
                w = np.linalg.lstsq(X, trm.actual.values, rcond=None)[0]
                D.loc[tem, "mix3_fit"] = D.loc[tem, ["ours", "sleeper", "props"]].values @ w
    return D


def gap(score, actual, sl, n):
    pr = (-np.asarray(score)).argsort().argsort(); ar = pd.Series(-np.asarray(actual)).rank(method="min").values.astype(int) - 1
    sel = set(np.where(pr < n)[0]) | set(np.where(ar < n)[0]); cap = len(sl) - 1
    return float(sum(abs(sl[min(pr[i], cap)] - sl[min(ar[i], cap)]) for i in sel))


def measures(X, col, slots):
    """Per-row-set measures for one source column (rows already restricted to the comparison's common rows)."""
    res = dict(n=len(X), mae=float((X[col] - X.actual).abs().mean()) if len(X) else float("nan"))
    rho, gp, tops = [], [], {n: [] for n in TOPS}
    for (wk, pos), g in X.groupby(["week", "pos"]):
        if len(g) >= 5:
            rho.append(g[col].corr(g.actual, method="spearman"))
        if pos in slots and len(g) >= GAP_N[pos]:
            gp.append(gap(g[col].values, g.actual.values, slots[pos], GAP_N[pos]))
        for n in TOPS:
            if len(g) >= n:
                tops[n].append(g.nlargest(n, col).actual.mean())
    res.update(rho=float(np.nanmean(rho)) if rho else float("nan"), gap=float(np.mean(gp)) if gp else float("nan"),
               **{f"top{n}": float(np.mean(v)) if v else float("nan") for n, v in tops.items()})
    return res


def boot_diff(X, a, b, rng):
    d = (X[a] - X.actual).abs() - (X[b] - X.actual).abs()
    if not len(d):
        return float("nan"), float("nan"), float("nan")
    W = d.groupby(X.game.astype(str)).agg(["sum", "count"]).values
    ix = rng.integers(0, len(W), (NB, len(W))); bs = W[ix, 0].sum(1) / W[ix, 1].sum(1)
    return float(d.mean()), float(np.percentile(bs, 5)), float(np.percentile(bs, 95))


COMPARE = [("props", "ours"), ("props", "sleeper"), ("props", "blend"), ("props_cal", "props"), ("props_cal", "blend"),
           ("mix3_eq", "blend"), ("mix3_fit", "blend"), ("blend", "ecr"), ("props", "ecr")]


def report(D, notes, slots, season, weeks):
    rng = np.random.default_rng(53); L = []
    say = L.append
    say(f"# PropLine Phase 3 grade, {season} Weeks {weeks[0]}-{weeks[-1]}, run {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%MZ')} (shadow)")
    for wk in weeks:
        say(f"Week {wk}: {notes.get(wk)}")
    if D.empty:
        say("\nNo graded rows yet."); return "\n".join(L) + "\n"
    D = add_calibrated(D)
    say(f"\nrows: {len(D)} player-weeks; with props {int(D.props.notna().sum())}, with ECR {int(D.ecr.notna().sum())}, "
        f"with ours + Sleeper + props {int(D.mix3_eq.notna().sum())}")
    P = D[D.props.notna()]
    cal = {pos: round(float((g.actual - g.props).mean()), 2) for pos, g in P.groupby("pos")}
    say(f"props bias (actual - props, mean) by position: {cal}")
    for a, b in COMPARE:
        X = D[D[a].notna() & D[b].notna()]
        say(f"\n## {a} vs {b} ({len(X)} common rows)")
        if not len(X):
            continue
        say("pos    n      MAE a / b        rho a / b        gap a / b         top12 a / b     top24 a / b     top36 a / b")
        for pos in POS + ("ALL",):
            Y = X if pos == "ALL" else X[X.pos == pos]
            if not len(Y):
                continue
            ma, mb = measures(Y, a, slots), measures(Y, b, slots)
            f = lambda k: f"{ma[k]:6.2f} / {mb[k]:6.2f}"
            say(f"{pos:<5} {len(Y):>5}  {f('mae')}  {ma['rho']:6.3f} / {mb['rho']:6.3f}  {f('gap')}  {f('top12')}  {f('top24')}  {f('top36')}")
        dm, lo, hi = boot_diff(X, a, b, rng)
        say(f"MAE {a} - {b}: {dm:+.3f} (full sample), game-cluster bootstrap 90% [{lo:+.3f}, {hi:+.3f}]")
    say("\n## Where I'd look hardest for my own error")
    say("- Four weeks is a small sample: the ranges are wide and one bad week can flip a sign.")
    say("- props are only players with every core market; players missing one are left out, so props' rows lean to starters.")
    say("- props_cal and mix3_fit are fit leave-one-week-out on these same four weeks; nothing outside them checks the fit.")
    return "\n".join(L) + "\n"


def main(argv):
    repo, raw, season, wk, out = argv[1], argv[2], int(argv[3]), argv[4], argv[5]
    a, b = (int(x) for x in wk.split("-")) if "-" in wk else (int(wk), int(wk))
    weeks = list(range(a, b + 1))
    D, notes = build_rows(repo, raw, season, weeks)
    txt = report(D, notes, slot_points(raw, season), season, weeks)
    open(out, "w").write(txt); print(txt)


if __name__ == "__main__":
    main(sys.argv)
