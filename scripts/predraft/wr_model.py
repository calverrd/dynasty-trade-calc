"""WR Prospect Model: writes data/predraft-wr.json for the Profile Buckets tab. Drafted WRs only (2011 on).

Model: L2 logistic (C=0.2) on three inputs, refit from settled classes on every run:
  log_rank       log(WR rank in his draft class + 2)
  early_declare  3 or fewer college seasons, at any school, with a catch or a carry in them (mended.college_seasons), or under 21.5 at the draft
  early_breakout breakout age <= 20.0 (first 6+ game season with 20%+ of team receiving yards; none = 21.5)
Targets: 14+ PPG season (up) and 12+ PPG season (safe), from data/predraft_dataset.csv (Hit Rates sheet, nflverse fallback).
Settled classes get leave-one-draft-class-out odds (out-of-sample); later classes the full-pool fit.
Tiers by P(14+): Blue Chip 70+, Cornerstone 40-70, Contributor 20-40, Upside 10-20, Longshot under 10.

Current class (the season in data/wr-board.json), until build.py adds it to the dataset:
  before the draft: WR rank projected from the consensus big-board ranks in data/wr-board.json
  after the draft:  real WR rank from draft_latest.json (written daily by update-ktc), grades marked final
Breakout Score (context only, not in the odds): receiving yards per team pass attempt per 6+ game season, prorated,
x exp(0.15 x (opponent SRS - 4)) x exp(-0.7 x (age - 20)), best season; percentile vs every WR in the file.
Historical raw scores are cached in data/wr-bs.csv; the current class is computed from sportsdataverse CSVs.
Prospect ages are estimated (18.7 at Sept 1 of his first college season) until the draft brings birth dates.
"""
import io, json, math, os, re, sys, unicodedata, urllib.request
from datetime import date
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mended  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
CACHE = os.environ.get("WRM_CACHE", P(".cache", "cfb"))
SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
# tier cuts 70 / 40 / 20 / 10: NUMBERS.md N53, no source (R30)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import model_facts   # noqa: E402  (the marks and tier lines, from model-facts.js: this model's own set, "one", whatever the pages go by)
TIERS = model_facts.tiers("one", "prospect", "WR")
_F = model_facts.facts("one", "prospect")["WR"]
COLS = ["log_rank", "early_declare", "eb"]
FIELDS = ["n", "yr", "pk", "rd", "rk", "ed", "bo", "eb", "p14", "p12", "tier", "b2s", "up", "safe", "oof", "bsp", "st", "bd", "sc", "sc6", "ht", "wt"]
NFLV = "https://github.com/nflverse/nflverse-data/releases/download"


def norm(x):
    x = unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode().lower()
    x = re.sub(r"['’.]", "", x)
    x = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()


def tier(p):
    return next(t["name"] for t in TIERS if p >= t["min"])


def fit(X, y):
    mu, sd = X.mean(0), X.std(0) + 1e-9
    # C 0.2: NUMBERS.md N49 (weaker / stronger tried Dec 10, no change; values not recorded, R27)
    return LogisticRegression(C=0.2, max_iter=2000).fit((X - mu) / sd, y), mu, sd


def csv(kind, name, y):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, f"{name}_{y}.csv")
    if not os.path.exists(f) or (y >= date.today().year - 1 and os.path.getmtime(f) < __import__("time").time() - 6 * 86400):
        data = urllib.request.urlopen(f"{SDV}/{kind}/{name}_{y}.csv", timeout=180).read()
        open(f, "wb").write(data)
    return pd.read_csv(f, low_memory=False)


def season_counts(first, last):
    """gsis_id -> seasons with 12+ / 14+ / 16+ / 18+ PPR PPG (8+ games, regular season), the matrix's fallback when
    the page's bucket sheet has no row for the player (the page prefers the sheet's counts)."""
    out = {}
    for y in range(first, last + 1):
        f = os.path.join(CACHE, f"stats_player_week_{y}.csv")
        if not os.path.exists(f):
            os.makedirs(CACHE, exist_ok=True)
            open(f, "wb").write(urllib.request.urlopen(f"{NFLV}/stats_player/stats_player_week_{y}.csv", timeout=180).read())
        k = pd.read_csv(f, low_memory=False, usecols=["player_id", "season_type", "fantasy_points_ppr", "week"])
        k = k[k.season_type == "REG"].groupby("player_id").agg(g=("week", "count"), p=("fantasy_points_ppr", "sum"))
        k = k[k.g >= 8]
        ppg = k.p / k.g
        for pid, v in ppg.items():
            c = out.setdefault(pid, [0] * 10)
            # (Dec 11, patch 122; owner on R29-02: a mark includes the season that lands exactly on it, "15+" = 15.0 or
            # more) both counts are at-or-above, with a hair of slack for float sums (240.0 / 16 games = 15.0)
            for i, t in enumerate((12, 14, 16, 18)):       # sc: 12+ / 14+ / 16+ / 18+ (the matrix fallback)
                c[i] += int(v >= t - 1e-9)
            for i, t in enumerate((10, 12, 14, 16, 18, 20)):   # sc6: 10+ ... 20+ (the popup's season toggle)
                c[4 + i] += int(v >= t - 1e-9)
    return out


# ---------------------------------------------------------------- current-class college features
def class_ranks(ranked, rest):
    """(Dec 9 Prospects audit PD-01) Class rank (position rank) for the current class: the board's own position rank
    ("posrank", written by sync_boards.py) for a ranked row, so a board player missing from our file doesn't move
    everyone behind him up one; else his place among our ranked rows. Unranked (Pending) rows follow, after both."""
    out = [int(r["posrank"]) if r.get("posrank") else i + 1 for i, r in enumerate(ranked)]
    k = max(out + [len(ranked)])
    return out + [k + j + 1 for j in range(len(rest))]


def schedule_ratings(SC):
    """(season, team_id) -> mean rating of that team's opponents that season. Ratings: ridge (1) on game margins capped
    at 28 with a home edge (neutral sites 0), from espn_cfb_schedules rows. Moved out of current_class unchanged
    (Dec 18) so the prospect labs (backtests/feb_prospect_challengers) use the same code; the 28 cap and ridge 1:
    NUMBERS.md N52's Breakout Score inputs, no source (R29)."""
    sos = {}
    SC = SC[SC.home_score.notna() & SC.away_score.notna()]
    for y, g in SC.groupby("season"):
        teams = pd.Index(sorted(set(g.home_id) | set(g.away_id))); n = len(teams)
        X = np.zeros((len(g), n + 1)); yv = np.clip((g.home_score - g.away_score).values, -28, 28)
        X[np.arange(len(g)), teams.get_indexer(g.home_id)] = 1; X[np.arange(len(g)), teams.get_indexer(g.away_id)] = -1
        X[:, n] = np.where(g.neutral_site.astype(str).str.lower() == "true", 0, 1)
        r = dict(zip(teams, np.linalg.solve(X.T @ X + np.eye(n + 1), X.T @ yv)[:n]))
        opp = {}
        for h, a in zip(g.home_id, g.away_id):
            opp.setdefault(h, []).append(r[a]); opp.setdefault(a, []).append(r[h])
        for t in teams:
            sos[(y, t)] = float(np.mean(opp[t]))
    return sos


def current_class(season, names):
    """College features for board prospects: seasons season-6 .. season-1."""
    yrs = range(season - 6, season)
    U = pd.concat([csv("espn_cfb_usage_players", "usage_players", y) for y in yrs], ignore_index=True)
    tot = U.groupby(["season", "pos_team_id"]).receiving_yards.sum().rename("t_rec").reset_index()
    U = U.merge(tot, on=["season", "pos_team_id"])
    U["nk"] = U.player_name.map(norm)
    # Breakout Score inputs
    PB, TB, SC, ALL = [], [], [], []
    for y in yrs:
        p = csv("espn_cfb_player_box", "player_box", y)
        ALL.append(p[[c for c in ("athlete_id", "team_id", "game_id", "season", "category", "receptions", "rushingAttempts", "puntReturns", "kickReturns") if c in p]])
        PB.append(p[p.category.isin(["receiving"])][["athlete_id", "team_id", "game_id", "season", "receivingYards"]])
        TB.append(csv("espn_cfb_team_box", "team_box", y)[["completionAttempts", "team_id", "game_id", "season"]])
        SC.append(csv("espn_cfb_schedules", "cfb_schedule", y)[["game_id", "season", "home_id", "away_id", "home_score", "away_score", "neutral_site"]])
    PB, TB, SC = pd.concat(PB), pd.concat(TB), pd.concat(SC)
    PB["receivingYards"] = pd.to_numeric(PB.receivingYards, errors="coerce").fillna(0)
    TB["att"] = pd.to_numeric(TB.completionAttempts.astype(str).str.split("/").str[1], errors="coerce")
    tg = TB.groupby(["season", "team_id"]).agg(t_games=("game_id", "nunique"), t_att=("att", "sum")).reset_index()
    pg = PB.groupby(["season", "athlete_id", "team_id"]).agg(games=("game_id", "nunique"), ry=("receivingYards", "sum")).reset_index().merge(tg, on=["season", "team_id"])
    sos = schedule_ratings(SC); played = mended.college_seasons(pd.concat(ALL), TB)      # (J107) not `six`: that drops a quiet year and a first school
    out = {}
    for nm in names:
        g = U[U.nk == norm(nm)]
        if g.empty:
            out[nm] = None
            continue
        pid = g.groupby("player_id").receiving_yards.sum().idxmax()   # same name: the most receiving yards
        g = g[g.player_id == pid].sort_values("season")
        first = int(g.season.min())
        # 18.7 at Sept 1 of the first college season; the Breakout Score terms below (0.15, SRS 4, 0.7, age 20): NUMBERS.md N52, no source (R29)
        age = lambda s: 18.7 + (s - first)
        six = g[g.games.fillna(0) >= 6]
        bo = None
        for r in six.itertuples():
            if r.t_rec and (r.receiving_yards or 0) / r.t_rec >= 0.20:
                bo = age(r.season); break
        nseas = sum(i == pid for i, _ in played) or None
        q = pg[(pg.athlete_id == pid) & (pg.games >= 6) & (pg.t_att > 0)]
        bs = None
        if len(q):
            v = [(r.ry / r.games) / (r.t_att / r.t_games) * math.exp(0.15 * (sos.get((r.season, r.team_id), 4.0) - 4.0) - 0.7 * (age(r.season) - 20.0)) for r in q.itertuples()]
            bs = max(v)
        out[nm] = dict(bo=bo, seasons=nseas, draft_age=age(season) - 0.35, bs=bs)
    return out


def main():
    ds = pd.read_csv(P("data", "predraft_dataset.csv"))
    w = ds[(ds.pos == "WR") & ds.pick.notna()].copy()   # drafted WRs only (no undrafted WR 2011-2024 ever had a 14+ season)
    w["eb"] = (w.breakout_age.fillna(21.5) <= 20.0).astype(float)   # no breakout age = not early (NUMBERS.md P17)
    w.loc[w.breakout_age >= 23.9, "breakout_age"] = np.nan   # 24.0 = no breakout season found
    w["st"], w["bd"] = "", None
    board = json.load(open(P("data", "wr-board.json")))
    C = int(board["season"])
    drafted = json.load(open(P("draft_latest.json"))) if os.path.exists(P("draft_latest.json")) else {}
    phase = "dataset"
    if not (w.yr == C).any():
        # current class from the board (+ real picks once the draft is in)
        picks = drafted.get("picks", {}) if int(drafted.get("season", 0)) == C else {}
        wrp = sorted([(v["pick"], v.get("rd"), k.split("|")[0]) for k, v in picks.items() if k.endswith("|WR")])
        done = len(picks) >= 40
        phase = "final" if done else "projected"
        names = [r["name"] for r in board["wr"]]
        cf = current_class(C, names + [n for _, _, n in wrp if n not in {norm(x) for x in names}] if done else names)
        rows = []
        if done:
            rank = {n: i + 1 for i, (_, _, n) in enumerate(wrp)}
            pk = {n: (p, rd) for p, rd, n in wrp}
            byk = {norm(x): x for x in names}
            pool = {n: byk.get(n, n.title()) for _, _, n in wrp}   # drafted only: board WRs who went undrafted drop off
            for k, nm in pool.items():
                p, rd = pk.get(k, (None, None))
                rows.append(dict(name=nm, pick=p, rd=rd, class_rank=rank[k], bd=None))
        else:
            ranked = [r for r in board["wr"] if r.get("rank")]
            ranked.sort(key=lambda r: r["rank"])
            rest = [r for r in board["wr"] if not r.get("rank")]
            cr = class_ranks(ranked, rest)   # (Dec 9 audit PD-01) the board's position rank, not the count of our rows
            for i, r in enumerate(ranked + rest):
                rows.append(dict(name=r["name"], pick=None, rd=None, class_rank=cr[i], bd=r.get("rank")))
        for r in rows:
            f = cf.get(r["name"]) or cf.get(norm(r["name"])) or {}
            bo = f.get("bo")
            r.update(pos="WR", yr=C, breakout_age=bo, eb=float(bo is not None and bo <= 20.0),
                     early_declare=float((f.get("seasons") or 9) <= 3 or (f.get("draft_age") or 99) < 21.5),
                     log_rank=np.log(r["class_rank"] + 2), up=np.nan, safe=np.nan, b2s=np.nan, st="final" if done else "proj", bs_new=f.get("bs"))
        w = pd.concat([w, pd.DataFrame(rows)], ignore_index=True)
    # Breakout Score percentiles (context only)
    hb = pd.read_csv(P("data", "wr-bs.csv"))
    w["k"] = w.name.map(norm) + "|" + w.yr.astype(int).astype(str)
    w["bs"] = w.k.map(dict(zip(hb.name.map(norm) + "|" + hb.yr.astype(str), hb.bs)))
    if "bs_new" in w:
        w["bs"] = w.bs.fillna(w.bs_new)
    w["bsp"] = w.bs.rank(pct=True) * 100
    # fit
    S = w[w.up.notna()].copy(); U = w[w.up.isna()].copy(); y = S.yr.values
    model = {}
    for t, col in (("up", "p14"), ("safe", "p12")):
        o = np.zeros(len(S))
        for yr in sorted(set(y)):
            tr = y != yr
            m, mu, sd = fit(S.loc[tr, COLS].values, S.loc[tr, t].astype(int))
            o[~tr] = m.predict_proba((S.loc[~tr, COLS].values - mu) / sd)[:, 1]
        S[col] = o * 100
        m, mu, sd = fit(S[COLS].values, S[t].astype(int))
        U[col] = m.predict_proba((U[COLS].values - mu) / sd)[:, 1] * 100
        model[t] = dict(coef=np.round(m.coef_[0], 4).tolist(), intercept=round(float(m.intercept_[0]), 4))
        model["mu"], model["sd"] = np.round(mu, 4).tolist(), np.round(sd, 4).tolist()
    lcs = date.today().year - (1 if date.today().month >= 3 else 2)   # last completed NFL season
    SC = season_counts(2011, lcs)
    for D in (S, U):
        full = [SC.get(g, [0] * 10) if isinstance(g, str) else [0] * 10 for g in D.gsis]
        D["sc"], D["sc6"] = [c[:4] for c in full], [c[4:] for c in full]
    S["oof"], U["oof"] = 1, 0
    S["st"] = "oof"
    U.loc[U.st.fillna("") == "", "st"] = "fit"
    A = pd.concat([S, U]).sort_values(["yr", "pick", "class_rank"], na_position="last")
    # (Dec 2026 audit) separate up / safe fits can put P(14+) above P(12+) (17 rows, all under 4%): a 14+ season is a
    # 12+ season, so cap the 14+ odds at the 12+ odds
    A["p14"] = np.minimum(A.p14, A.p12)
    # unranked prospects (not on the consensus board) are Pending, like RB / TE / QB: their draft slot would only be
    # the Prospects tab's order, not a projection
    pend = (A.st == "proj") & A.bd.isna()
    A.loc[pend, ["p14", "p12"]] = np.nan
    A["tier"] = A.p14.map(lambda v: None if pd.isna(v) else tier(v))
    assert not A.duplicated(["name", "yr"]).any()
    r1 = lambda v: None if pd.isna(v) else round(float(v), 1)
    ri = lambda v: None if pd.isna(v) else int(v)
    last_b2s = int(A[A.b2s.notna()].yr.max()) if A.b2s.notna().any() else None
    rows = [[r.name, int(r.yr), ri(r.pick), ri(r.rd), ri(r.class_rank), int(r.early_declare), r1(r.breakout_age), int(r.eb), r1(r.p14), r1(r.p12),
             r.tier if isinstance(r.tier, str) else None, r1(r.b2s) if last_b2s and r.yr <= last_b2s else None, ri(r.up), ri(r.safe), int(r.oof), r1(r.bsp), r.st, ri(r.bd), r.sc, r.sc6, ri(r.ht), ri(r.wt)] for r in A.itertuples()]
    out = dict(version=f"wr-v2 {date.today().isoformat()}", lcs=int(lcs),   # last finished NFL season, as qb_model.py writes (Dec 14, Gemini): the pages read it, not a guess from the rows
               model=dict(cols=["log_rank", "early_declare", "early_breakout"], **model, note="L2 logistic C=0.2; early_breakout = breakout age <= 20.0 (missing = 21.5); refit from settled classes on every run"),
               current=dict(season=C, phase=phase, board=board.get("updated"), source=board.get("source")),
               head=_F["hit"], second=_F["second"], marks=_F["marks"], b2m=_F["b2m"], last_b2s=last_b2s,   # (Dec 31) as the other three files say them: a page needn't be told elsewhere
               tiers=TIERS, fields=FIELDS, rows=rows)
    new = json.dumps(out, separators=(",", ":"), allow_nan=False)
    f = P("data", "predraft-wr.json")
    old = open(f).read() if os.path.exists(f) else ""
    strip = lambda s: re.sub(r'"version":"[^"]*",', "", s)
    if strip(old) == strip(new):
        print("No change."); return
    open(f, "w").write(new)
    cur = A[A.yr == C].sort_values("p14", ascending=False)
    print(f"Wrote {len(rows)} rows; class {C} {phase}: " + ", ".join(f"{r.name} {r.p14:.0f}%" for r in cur.head(6).itertuples()))


if __name__ == "__main__":
    main()
