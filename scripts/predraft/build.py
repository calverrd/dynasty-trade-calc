"""Pre-draft prospect model v1: dataset + validation report.

Pool: every WR / RB / TE drafted or invited to the Combine, draft classes PD_FIRST (2011) to the newest (2026 in Dec
2026). The college files start in 2004 and each class reads up to five college seasons, so 2009 is the earliest class
with the full window (Fable, Dec 11: a PD_FIRST=2009 run left every 2011+ row identical; test it at a refresh first).
Dec 28 2026: the owner set 2011 as the floor (CLAUDE.md rule 5), so the 2009 test is struck and PD_FIRST stays 2011 by rule.
Outcomes (settled classes, 2+ NFL seasons: 2011-2024 in Dec 2026): the repo owner's Hit Rates sheet tiers (scripts/refresh/sheet_tiers.json),
falling back to nflverse: best 8+ game season PPG (full PPR; TE + 0.5 / catch).
  Safe   = 12+ PPG (all three positions)
  Upside = 14+ WR, 15+ RB, 17+ TE
College data: SportsDataverse espn_cfb_usage_players / espn_cfb_usage_teams (seasons before the draft).
Validation: leave-one-draft-class-out logistic regression, AUC on pooled out-of-fold predictions,
paired bootstrap (3,000) vs both anchors (log draft pick, log class rank), 5-bin calibration + Brier.
Writes data/predraft_dataset.csv, data/predraft_report.md, data/predraft_models.json.
"""
import io, json, math, os, re, sys, unicodedata, urllib.request
from collections import defaultdict
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import seasons   # noqa: E402
import model_facts   # noqa: E402  (the marks, from model-facts.js: this model's own set, "one")

OUT = "data"
os.makedirs(OUT, exist_ok=True)
REPORT = []
def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    REPORT.append(s)

NFLV = "https://github.com/nflverse/nflverse-data/releases/download"
SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
# Classes roll forward by date: the last completed NFL season ends in February; a new draft class joins in May
from datetime import date as _date
_T = _date.today()
_LCS = seasons.last_finished(_T)              # last completed NFL season (2025 in Dec 2026)
FIRST = int(os.environ.get("PD_FIRST", "2011"))
LAST_SETTLED = int(os.environ.get("PD_SETTLED", _LCS - 1))  # classes with 2+ seasons count as settled (2024 in Dec 2026)
LAST = int(os.environ.get("PD_LAST", _T.year if _T.month >= 5 else _T.year - 1))   # newest draft class in the pool
POSS = ("WR", "RB", "TE")
_F = model_facts.facts("one", "prospect")
UP = {"WR": _F["WR"]["hit"], "RB": _F["RB"]["hit"], "TE": _F["TE"]["second"]}   # NUMBERS.md N47: the owner's Hit Rates sheet tiers
SAFE = {"WR": _F["WR"]["second"], "RB": _F["RB"]["second"], "TE": _F["TE"]["hit"]}   # Safe = 12+ for all three (N47)


def get(url, kind="csv"):
    data = urllib.request.urlopen(url, timeout=180).read()
    if kind == "parquet":
        return pd.read_parquet(io.BytesIO(data))
    return pd.read_csv(io.BytesIO(data), low_memory=False)


def norm(x):
    x = unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode().lower()
    x = re.sub(r"['’.]", "", x)
    x = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()


def school_key(s):
    s = norm(s).replace(" st", " state") if s else ""
    s = re.sub(r"\b(fl|oh)\b", "", s)
    s = {"ole miss": "mississippi", "pitt": "pittsburgh", "lsu": "louisiana state", "smu": "southern methodist",
         "tcu": "texas christian", "ucf": "central florida", "usc": "southern california", "byu": "brigham young",
         "uab": "alabama birmingham", "utsa": "texas san antonio", "utep": "texas el paso", "unlv": "nevada las vegas"}.get(s.strip(), s)
    return s.strip()


# ------------------------------------------------------------------ pool: drafted + combine
say("# Pre-draft prospect model v1: build + validation report\n")
dp = get(f"{NFLV}/draft_picks/draft_picks.csv")
dp = dp[dp.season.between(FIRST, LAST) & dp.position.isin(POSS)]
cb = get(f"{NFLV}/combine/combine.csv")
# (Dec 18; root cause of the no_forty disagreements, p04_years13/PLAN.md "Decisions") a drafted WR / RB / TE keeps his
# combine row whatever position he worked out at (FB, CB/WR): matched by pfr id. The position filter stays for
# undrafted rows only. Before: 11 drafted players lost ht, wt and forty and got no_forty = 1.
drafted_pfr = set(dp.pfr_player_id.dropna().astype(str))
cb = cb[cb.draft_year.fillna(cb.season).between(FIRST, LAST)
        & (cb.pos.isin(POSS) | cb.pfr_id.astype(str).isin(drafted_pfr))].copy()
cb["yr"] = cb.draft_year.fillna(cb.season).astype(int)
pl = get(f"{NFLV}/players/players.csv")
birth = dict(zip(pl.gsis_id, pl.birth_date))
pfr_birth = {}
if "pfr_id" in pl.columns:
    pfr_birth = dict(zip(pl.pfr_id, pl.birth_date))

rows = {}
for r in dp.itertuples():
    k = r.pfr_player_id if isinstance(r.pfr_player_id, str) else f"{norm(r.pfr_player_name)}|{r.season}"
    rows[k] = dict(name=r.pfr_player_name, pos=r.position, yr=int(r.season), pick=int(r.pick), rd=int(r.round),
                   school=r.college, gsis=r.gsis_id, pfr=r.pfr_player_id if isinstance(r.pfr_player_id, str) else None,
                   birth=birth.get(r.gsis_id) or pfr_birth.get(r.pfr_player_id))
for r in cb.itertuples():
    k = r.pfr_id if isinstance(r.pfr_id, str) and r.pfr_id in rows else (r.pfr_id if isinstance(r.pfr_id, str) else f"{norm(r.player_name)}|{r.yr}")
    if k not in rows:
        # try name + year match with a drafted row
        hit = [kk for kk, v in rows.items() if v["yr"] == r.yr and norm(v["name"]) == norm(r.player_name) and v["pos"] == r.pos]
        k = hit[0] if hit else k
    o = rows.setdefault(k, dict(name=r.player_name, pos=r.pos, yr=int(r.yr), pick=None, rd=None, school=r.school,
                                gsis=None, pfr=r.pfr_id if isinstance(r.pfr_id, str) else None, birth=pfr_birth.get(r.pfr_id)))
    ht = r.ht
    if isinstance(ht, str) and "-" in ht:
        a, b = ht.split("-")[:2]
        ht = int(a) * 12 + int(b)
    o.update(ht=float(ht) if ht == ht and ht is not None else None, wt=r.wt, forty=r.forty, combine=1)
df = pd.DataFrame(rows.values())
for c in ("ht", "wt", "forty", "combine"):
    if c not in df:
        df[c] = np.nan
df["combine"] = df["combine"].fillna(0)
say(f"Pool: {len(df)} players ({(df.pick.notna()).sum()} drafted, {int(df["combine"].sum())} at the Combine), classes {FIRST}-{LAST}")
say(df.groupby(["pos"]).size().to_string())

# ------------------------------------------------------------------ outcomes: sheet tiers, nflverse fallback
sheet = json.load(open("scripts/refresh/sheet_tiers.json"))
weeks = []
for y in range(FIRST, LAST_SETTLED + 2):
    try:
        w = get(f"{NFLV}/stats_player/stats_player_week_{y}.csv")
        weeks.append(w[w.season_type == "REG"][["player_id", "player_display_name", "position", "season", "week", "fantasy_points_ppr", "receptions"]])
    except Exception as e:
        say(f"stats {y} failed: {e}")
wk = pd.concat(weeks)
# Best two seasons in years 1-3 (7+ games, weeks 1-17 only; a non-qualifying season counts as 0)
w17 = wk[wk.week <= 17]
wk["pts"] = np.where(wk.position == "TE", wk.fantasy_points_ppr + 0.5 * wk.receptions.fillna(0), wk.fantasy_points_ppr)
w17 = w17.assign(pts=np.where(w17.position == "TE", w17.fantasy_points_ppr + 0.5 * w17.receptions.fillna(0), w17.fantasy_points_ppr))
s17 = w17.groupby(["player_id", "season"]).agg(gp=("week", "count"), pts=("pts", "sum")).reset_index()
s17["ppg"] = np.where(s17.gp >= 7, s17.pts / s17.gp, 0.0)
PPG17 = {(a, b): c for a, b, c in zip(s17.player_id, s17.season, s17.ppg)}
ss = wk.groupby(["player_id", "season"]).agg(gp=("week", "count"), pts=("pts", "sum")).reset_index()
ss = ss[ss.gp >= 8]
ss["ppg"] = ss.pts / ss.gp
best = ss.groupby("player_id").ppg.max().to_dict()
safe, up, src = [], [], []
for r in df.itertuples():
    if r.yr > LAST_SETTLED:
        safe.append(np.nan); up.append(np.nan); src.append("tbd"); continue
    h = sheet.get(f"{r.pos}|{norm(r.name)}|{r.yr}")
    if h:
        safe.append(1 if h[0] else 0); up.append(1 if h[2] else 0); src.append("sheet")
    else:
        b = best.get(r.gsis, 0) if isinstance(r.gsis, str) else 0
        safe.append(1 if b >= SAFE[r.pos] else 0); up.append(1 if b >= UP[r.pos] else 0); src.append("nflverse")
df["safe"], df["up"], df["outcome_src"] = safe, up, src
def b2s(g, yr):
    if not isinstance(g, str) or yr > LAST_SETTLED - 1:   # needs three seasons
        return np.nan
    v = sorted([PPG17.get((g, yr + k), 0.0) for k in range(3)], reverse=True)
    return (v[0] + v[1]) / 2
df["b2s"] = [b2s(g, y) for g, y in zip(df.gsis, df.yr)]
# undrafted / unmatched with no NFL id: 0 if the class is complete
df.loc[df.b2s.isna() & (df.yr <= LAST_SETTLED - 1), "b2s"] = 0.0
st = df[df.yr <= LAST_SETTLED]
say(f"\nOutcomes 2015-{LAST_SETTLED}: {len(st)} players; source: {st.outcome_src.value_counts().to_dict()}; "
    f"safe rate {st.safe.mean():.1%}, upside rate {st.up.mean():.1%}")

# ------------------------------------------------------------------ college stats
pc, tc = [], []
for y in range(FIRST - 5, LAST):
    try:
        p = get(f"{SDV}/espn_cfb_usage_players/usage_players_{y}.parquet", "parquet")
        pc.append(p)
    except Exception as e:
        say(f"college players {y}: {e}")
cp = pd.concat(pc, ignore_index=True)
tt = []
for y in range(FIRST - 5, LAST):
    try:
        t = get(f"{SDV}/espn_cfb_usage_teams/usage_teams_{y}.parquet", "parquet")[["season", "pos_team_id", "plays"]]
        tt.append(t)
    except Exception as e:
        say(f"college teams {y}: {e}")
TP = pd.concat(tt, ignore_index=True).rename(columns={"plays": "team_plays"}) if tt else None
cp = cp[cp.position_group.isin(["WR", "RB", "TE", "QB", "ATH", "FB"]) | cp.position_group.isna()]
cp["nk"] = cp.player_name.map(norm)
cp["sk"] = cp.pos_team.map(lambda s: norm(s))
# team totals from the player file itself
tot = cp.groupby(["season", "pos_team_id"]).agg(t_rec=("receiving_yards", "sum"), t_rush=("rushes", "sum"), t_rushyd=("rush_yards", "sum")).reset_index()
cp = cp.merge(tot, on=["season", "pos_team_id"], how="left")
if TP is not None:
    cp = cp.merge(TP, on=["season", "pos_team_id"], how="left")
else:
    cp["team_plays"] = np.nan
say(f"\nCollege rows: {len(cp)} player-seasons {cp.season.min()}-{cp.season.max()}; columns ok: "
    f"{all(c in cp.columns for c in ['targets','receptions','receiving_yards','rushes','rush_yards','team_targets','games'])}")
by_name = defaultdict(list)
for r in cp.itertuples():
    by_name[r.nk].append(r)


# (Dec 11, R40-03 and Fable's cleaned-ages addendum) drafted WRs the college file lists under another name (draft
# name, class -> college-file name), checked by hand. Not added: David Moore (2017; a last-name match found a different
# Moore at another school: he played at East Central).
COLLEGE_NAME = {("walt powell", 2014): "walter powell",        # Murray State
                ("will fuller", 2016): "william fuller",       # "William Fuller V", Notre Dame
                ("olabisi johnson", 2019): "bisi johnson",     # Colorado State
                ("marquise brown", 2019): "hollywood brown",   # Oklahoma
                ("dwayne eskridge", 2021): "dee eskridge",     # Western Michigan
                ("josh palmer", 2021): "joshua palmer"}        # Tennessee


def name_key(o):
    k = norm(o["name"])
    return COLLEGE_NAME.get((k, int(o["yr"])), k)


def candidates(o):
    return [r for r in by_name.get(name_key(o), []) if o["yr"] - 6 <= r.season <= o["yr"] - 1]


def career_rows(cands):
    """(Dec 11, R40-01) A transfer's seasons at every school. college_rows keeps one team when a name shows up at two
    ("recent"), so a receiver who broke out before he moved (Pittsburgh > USC, Kentucky > LSU) lost those seasons and
    read as a late breakout or none found. When the name's receiving rows sit at two or more teams but never at two
    teams in one season, within six seasons and with at most one season missing, they read as one career: keep them
    all. Returns None otherwise. Used for the WR breakout age only (what the lab tested); the other features keep
    college_rows' choice."""
    rec = [r for r in cands if (r.receiving_yards or 0) > 0 or (r.targets or 0) > 0]
    if not rec:
        return None
    per = defaultdict(set)
    for r in rec:
        per[r.season].add(r.pos_team_id)
    span = max(per) - min(per) + 1
    if len({r.pos_team_id for r in rec}) >= 2 and max(len(v) for v in per.values()) == 1 and span <= 6 and span - len(per) <= 1:
        return rec
    return None


# the shares (20% / TE 15% / RB 30% carries or 10% yards), 6 games, 24.0 and the 20.5 stand-in: NUMBERS.md N51, no source (R28)
def breakout_age(o, rows):
    """Age (Sep 1) of the first 6+ game season with a 20%+ share of team receiving yards (TE 15%; RB 30% of carries or
    10% of yards); 24.0 = none found; None = no 6+ game season."""
    seasons = sorted((r for r in rows if (r.games or 0) >= 6), key=lambda r: r.season)
    if not seasons:
        return None
    for r in seasons:
        ys = (r.receiving_yards or 0) / r.t_rec if r.t_rec else 0
        rs = (r.rushes or 0) / r.t_rush if r.t_rush else 0
        if (ys >= (0.15 if o["pos"] == "TE" else 0.20)) if o["pos"] != "RB" else (rs >= 0.30 or ys >= 0.10):
            a = age_at(o.get("birth"), r.season)
            return a if a else 20.5 + (r.season - (o["yr"] - 4))
    return 24.0


def college_rows(o):
    cands = candidates(o)
    if not cands:
        return [], "none"
    teams = {r.pos_team_id for r in cands}
    if len(teams) == 1:
        return cands, "name"
    sk = school_key(o.get("school") or "")
    if sk:
        m = [r for r in cands if sk and (sk in school_key(r.pos_team) or school_key(r.pos_team).startswith(sk.split(" ")[0]))]
        if m:
            # keep the matched school plus any transfer seasons that follow the same name in adjacent years
            return [r for r in cands if r.season >= min(x.season for x in m) - 3], "school"
    # ambiguous: take the team with the most recent season
    last = max(cands, key=lambda r: r.season).pos_team_id
    return [r for r in cands if r.pos_team_id == last], "recent"


def age_at(birth, season):
    try:
        b = pd.Timestamp(birth)
        return (pd.Timestamp(f"{season}-09-01") - b).days / 365.25
    except Exception:
        return None


feat = []
match_kind = []
career_bo = []
for o in df.to_dict("records"):
    cr, how = college_rows(o)
    match_kind.append(how)
    f = {}
    # a WR who transferred reads every school's seasons for his breakout age (career_rows, R40-01)
    cc = career_rows(candidates(o)) if o["pos"] == "WR" else None
    bo = breakout_age(o, cc) if cc else None
    if bo is None:
        bo = breakout_age(o, cr)
    elif repr(bo) != repr(breakout_age(o, cr)):   # repr: a missing birth date gives nan on both sides
        career_bo.append(f'{o["name"]} ({o["yr"]})')
    seasons = [r for r in cr if (r.games or 0) >= 6]
    if seasons:
        def yshare(r): return (r.receiving_yards or 0) / r.t_rec if r.t_rec else 0
        def ypta(r): return (r.receiving_yards or 0) / r.team_targets if r.team_targets else 0
        def rshare(r): return (r.rushes or 0) / r.t_rush if r.t_rush else 0
        def tshare(r): return r.target_share or 0
        def scrim(r): return ((r.receiving_yards or 0) + (r.rush_yards or 0)) / max(1, r.games)
        f["best_yard_share"] = max(map(yshare, seasons))
        f["best_ypta"] = max(map(ypta, seasons))
        f["best_target_share"] = max(map(tshare, seasons))
        f["best_rush_share"] = max(map(rshare, seasons))
        f["best_scrim_pg"] = max(map(scrim, seasons))
        def ytpp(r): return ((r.receiving_yards or 0) + (r.rush_yards or 0)) / r.team_plays if r.team_plays and r.team_plays == r.team_plays else np.nan
        v = [ytpp(r) for r in seasons if ytpp(r) == ytpp(r)]
        f["best_yds_per_team_play"] = max(v) if v else np.nan
        f["best_rec_share"] = max(((r.receptions or 0) / max(1, (r.team_targets or 0) * 0.62)) for r in seasons)
        last = max(seasons, key=lambda r: r.season)
        f["final_yard_share"] = yshare(last)
        f["final_ypta"] = ypta(last)
        f["college_seasons"] = len({r.season for r in seasons})
        f["breakout_age"] = bo
        f["college_rush_capped"] = min(250.0, sum((r.rush_yards or 0) for r in seasons)) if o["pos"] == "WR" else None
    if bo is not None and "breakout_age" not in f:
        f["breakout_age"] = bo
    feat.append(f)
F = pd.DataFrame(feat)
say(f"WR breakout ages read across transfers (R40-01): {len(career_bo)}: {', '.join(career_bo) or 'none'}")
df = pd.concat([df.reset_index(drop=True), F], axis=1)
df["match"] = match_kind
drafted_fbs = df[(df.pick.notna())]
say(f"College match rate: {(df.match != 'none').mean():.1%} of pool, {(drafted_fbs.match != 'none').mean():.1%} of drafted players "
    f"(by name only {(df.match=='name').mean():.0%}, school-disambiguated {(df.match=='school').mean():.0%}, most-recent-team {(df.match=='recent').mean():.0%})")
for pos in POSS:
    x = df[(df.pos == pos) & df.pick.notna()]
    say(f"  {pos}: drafted matched {(x.match != 'none').mean():.1%} (n={len(x)}); 6+ game season found {x.best_yard_share.notna().mean():.1%}")

# ------------------------------------------------------------------ derived features
df["draft_age"] = [age_at(b, y) for b, y in zip(df.birth, df.yr)]
df["draft_age"] = df.draft_age - (9 - 4.8) / 12  # Sep 1 -> late April
df["log_pick"] = np.log(df.pick.fillna(262))   # undrafted = pick 262 (NUMBERS.md P16)
df["class_rank"] = np.nan
for (pos, yr), g in df.groupby(["pos", "yr"]):
    dr = g[g.pick.notna()].sort_values("pick")
    df.loc[dr.index, "class_rank"] = np.arange(1, len(dr) + 1)
    df.loc[g[g.pick.isna()].index, "class_rank"] = len(dr) + 6
df["log_rank"] = np.log(df.class_rank + 2)
df["speed_score"] = np.where(df.forty > 0, df.wt * 200 / df.forty.pow(4), np.nan)
df["bmi"] = np.where((df.ht > 0) & (df.wt > 0), df.wt / df.ht.pow(2) * 703, np.nan)
df["no_forty"] = df.forty.isna().astype(int)
df["hass"] = df.speed_score * (df.ht / 73.5).pow(1.5)
df["early_declare"] = ((df.college_seasons <= 3) | (df.draft_age < 21.5)).astype(float)   # 3 seasons / 21.5: NUMBERS.md N50, no source (R28)
# teammate draft capital: same school + position drafted in [yr-2, yr], excluding the player
dc = df[df.pick.notna()][["school", "pos", "yr", "pick", "name"]]
def tdc(o):
    m = dc[(dc.school == o.school) & (dc.pos == o.pos) & dc.yr.between(o.yr - 2, o.yr) & (dc.name != o.name)]
    return float(((263 - m.pick) / 262).sum())
df["teammate_dc"] = [tdc(o) for o in df.itertuples()]
df["early_rd"] = (df.rd.fillna(9) <= 2).astype(float)   # undrafted = not early (NUMBERS.md P17)
df.to_csv(f"{OUT}/predraft_dataset.csv", index=False)
say(f"\nWrote {OUT}/predraft_dataset.csv ({len(df)} rows)")

# ------------------------------------------------------------------ validation
CANDS = {
    "WR": ["best_yard_share", "best_ypta", "final_ypta", "best_target_share", "breakout_age", "draft_age", "college_rush_capped", "wt", "speed_score"],
    "RB": ["best_yard_share", "best_target_share", "best_rush_share", "best_scrim_pg", "draft_age", "wt", "speed_score", "breakout_age"],
    "TE": ["best_yard_share", "best_ypta", "breakout_age", "draft_age", "wt", "speed_score", "ht"],
}
RNG = np.random.default_rng(7)


def prep(x, cols):
    X = x[cols].astype(float).copy()
    for c in cols:
        X[c] = X[c].fillna(X[c].median())
    return X.values


def loso(x, cols, y):
    p = np.zeros(len(x))
    yrs = x.yr.values
    for yr in sorted(set(yrs)):
        tr = yrs != yr
        X = prep(x, cols)
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
        if len(set(x[y].values[tr])) < 2:
            p[~tr] = x[y].values[tr].mean(); continue
        m = LogisticRegression(C=1.0, max_iter=2000).fit((X[tr] - mu) / sd, x[y].values[tr])
        p[~tr] = m.predict_proba((X[~tr] - mu) / sd)[:, 1]
    return p


def boot(y, pa, pb, n=3000):
    ds = []
    for _ in range(n):
        i = RNG.integers(0, len(y), len(y))
        if y[i].min() == y[i].max():
            continue
        ds.append(roc_auc_score(y[i], pb[i]) - roc_auc_score(y[i], pa[i]))
    lo, hi = np.percentile(ds, [2.5, 97.5])
    return float(np.mean(ds)), float(lo), float(hi)


MODELS = {}
for pos in POSS:
    for pool_name, sel in (("Drafted + Combine", lambda d: d), ("Rounds 1-3", lambda d: d[d.rd <= 3])):
        x = sel(df[(df.pos == pos) & (df.yr <= LAST_SETTLED)]).reset_index(drop=True)
        if len(x) < 40:
            continue
        say(f"\n## {pos} · {pool_name} (n={len(x)}; safe {x.safe.mean():.0%}, upside {x.up.mean():.0%})")
        for tgt in ("safe", "up"):
            y = x[tgt].values.astype(int)
            if y.sum() < 8:
                say(f"- {tgt}: too few hits ({y.sum()})"); continue
            base = {}
            for nm, cols in (("log_pick", ["log_pick"]), ("log_rank", ["log_rank"]), ("pick+rank", ["log_pick", "log_rank"])):
                base[nm] = loso(x, cols, tgt)
            aucs = {k: roc_auc_score(y, v) for k, v in base.items()}
            anchor = max(("log_pick", "log_rank"), key=lambda k: aucs[k])
            say(f"- **{tgt}** anchors: log_pick {aucs['log_pick']:.3f} · log_rank {aucs['log_rank']:.3f} · both {aucs['pick+rank']:.3f} → anchor = {anchor}")
            kept = []
            cur = base[anchor]
            for c in CANDS[pos]:
                if x[c].notna().mean() < 0.5:
                    say(f"  - {c}: skipped ({x[c].notna().mean():.0%} coverage)"); continue
                p = loso(x, [anchor] + kept + [c], tgt)
                d, lo, hi = boot(y, cur, p)
                ok = lo > 0
                say(f"  - +{c}: AUC {roc_auc_score(y, p):.3f} (Δ {d:+.3f} [{lo:+.3f}, {hi:+.3f}]) {'KEEP' if ok else 'drop'}")
                if ok:
                    kept.append(c); cur = p
            final_cols = [anchor] + kept
            pf = cur
            d_pick = boot(y, base["log_pick"], pf); d_rank = boot(y, base["log_rank"], pf)
            say(f"  - FINAL {final_cols}: AUC {roc_auc_score(y, pf):.3f}; vs log_pick Δ {d_pick[0]:+.3f} [{d_pick[1]:+.3f}, {d_pick[2]:+.3f}]; "
                f"vs log_rank Δ {d_rank[0]:+.3f} [{d_rank[1]:+.3f}, {d_rank[2]:+.3f}]; Brier {brier_score_loss(y, pf):.3f} (base {brier_score_loss(y, np.full(len(y), y.mean())):.3f})")
            cal = []
            for lo_, hi_ in ((0, .15), (.15, .35), (.35, .6), (.6, .8), (.8, 1.01)):
                m = (pf >= lo_) & (pf < hi_)
                if m.sum():
                    cal.append(f"{int(lo_*100)}-{int(min(hi_,1)*100)}%: {pf[m].mean():.0%} pred / {y[m].mean():.0%} actual (n={m.sum()})")
            say("  - calibration: " + " · ".join(cal))
            if pool_name == "Drafted + Combine":
                X = prep(x, final_cols)
                mu, sd = X.mean(0), X.std(0) + 1e-9
                m = LogisticRegression(C=1.0, max_iter=2000).fit((X - mu) / sd, y)
                med = {c: float(x[c].astype(float).median()) for c in final_cols}
                MODELS[f"{pos}|{tgt}"] = dict(cols=final_cols, mu=mu.tolist(), sd=sd.tolist(), coef=m.coef_[0].tolist(),
                                              intercept=float(m.intercept_[0]), median=med, auc=float(roc_auc_score(y, pf)), n=int(len(x)))
json.dump(MODELS, open(f"{OUT}/predraft_models.json", "w"), indent=1, allow_nan=False)

# ------------------------------------------------------------------ continuous target: best two seasons, years 1-3
from sklearn.linear_model import Ridge
from scipy.stats import spearmanr
say("\n# Continuous check: best two seasons (years 1-3) PPG, classes %d-2023" % FIRST)
CONT = {
    "WR": [["best_ypta"], ["breakout_age"], ["teammate_dc"], ["early_declare"], ["best_ypta", "teammate_dc", "early_declare"], ["best_yard_share"], ["draft_age"]],
    "RB": [["best_rec_share"], ["best_target_share"], ["best_yds_per_team_play"], ["best_rec_share", "best_yds_per_team_play"], ["best_target_share", "tgt_x_early"], ["ypp_x_late"], ["wt"], ["speed_score"]],
    "TE": [["breakout_age"], ["best_ypta"], ["hass"], ["hass", "pick_x_hass"], ["breakout_age", "best_ypta"], ["wt"]],
}
df["tgt_x_early"] = df.best_target_share * df.early_rd
df["ypp_x_late"] = df.best_yds_per_team_play * (1 - df.early_rd)
df["pick_x_hass"] = df.log_pick * df.hass


def loso_reg(x, cols):
    p = np.zeros(len(x)); yrs = x.yr.values
    X = prep(x, cols); y = x.b2s.values
    for yr in sorted(set(yrs)):
        tr = yrs != yr
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
        m = Ridge(alpha=1.0).fit((X[tr] - mu) / sd, y[tr])
        p[~tr] = m.predict((X[~tr] - mu) / sd)
    return p


def r2(y, p): return 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()


def rho_within(x, p):
    m = (x.rd <= 3).values
    return spearmanr(x.b2s.values[m], p[m]).correlation if m.sum() > 10 else np.nan


for pos in POSS:
    x = df[(df.pos == pos) & (df.yr <= seasons.THREE) & df.b2s.notna()].reset_index(drop=True)
    anchor = ["log_rank"] if pos == "WR" else ["log_pick"]
    base = loso_reg(x, anchor); y = x.b2s.values
    say(f"\n## {pos} (n={len(x)}, mean B2S {y.mean():.1f}) anchor {anchor}: LOSO R² {r2(y, base):.3f}, MAE {np.abs(y-base).mean():.2f}, R1-3 Spearman {rho_within(x, base):.3f}")
    for add in CONT[pos]:
        if any(x[c].notna().mean() < 0.5 for c in add):
            say(f"  - +{add}: skipped (coverage)"); continue
        p = loso_reg(x, anchor + add)
        ds = []
        for _ in range(1000):
            i = RNG.integers(0, len(x), len(x))
            ds.append(r2(y[i], p[i]) - r2(y[i], base[i]))
        lo, hi = np.percentile(ds, [2.5, 97.5])
        # within rounds 1-3 rank correlation gain
        m = (x.rd <= 3).values; dr = []
        for _ in range(1000):
            i = RNG.choice(np.where(m)[0], m.sum())
            dr.append(spearmanr(y[i], p[i]).correlation - spearmanr(y[i], base[i]).correlation)
        rlo, rhi = np.percentile(dr, [2.5, 97.5])
        verdict = "KEEP" if (lo > 0 or rlo > 0) else "drop"
        say(f"  - +{add}: R² {r2(y, p):.3f} (Δ {r2(y,p)-r2(y,base):+.3f} [{lo:+.3f}, {hi:+.3f}]); R1-3 Spearman {rho_within(x, p):.3f} (Δ [{rlo:+.3f}, {rhi:+.3f}]) {verdict}")
open(f"{OUT}/predraft_report.md", "w").write("\n".join(REPORT) + "\n")
say("\nDone.")
