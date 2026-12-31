"""WR model v3, step 1: raw public files -> wr_inputs.csv (one row per drafted WR 2005-2026 plus the upcoming class's board).

    python3 wr_build_inputs.py --raw DIR --board data/wr-board.json --live data/predraft-wr.json --out wr_inputs.csv

Sources (GitHub releases, no key): nflverse draft_picks, players, stats_player_week; sportsdataverse espn_cfb_player_box,
espn_cfb_team_box, espn_cfb_schedules, cfb_recruits (parquet, needs pyarrow). Missing files are downloaded into --raw.
Nothing here reads NFL results except season_ppg() and outcome(), whose columns are written last and never feed an input:
best_two (his best two seasons of Years 1-3 averaged, 7+ games in weeks 1-17: the site's B2S, what the model is trained on), best_any (his best
season in any year so far, 8+ games, and best_any_year: the site's hit-rate columns) and best_one (best of Years 1-3: what the first version used).

Hand-set numbers (value: where it comes from)
  5 games            a college season "counts" at 5+ games, or half the schedule in 2020. Tried 3 / 5 / 6 on classes 2011-2023: no difference.
  2 to 5 seasons     the count is kept in this range (7 of 414 WRs had 1; most came from junior college or a lower division).
  0.055              production credit per point of schedule strength. Fitted on 483 receivers who changed schools (-0.0545, se 0.007);
                     no draft or NFL data. The site's Breakout Score uses 0.15.
  0.35               production discount per year of age, in log points (a year later is worth 70%). Within-player growth in the
                     whole college pool is 0.5 / 0.29 / 0.13 / 0.15 a year; best fit on classes 2011-2023 was 0.3-0.5.
  20% by age 20.0    early breakout, the site's own rule (N50-N51).
  0.035              added before the log so a season with no production is finite.
  8 games on file    a team-season is FBS if ESPN has 8+ of its games (2020: if it had 8+ in 2019 or 2021).
  28 / ridge 1       schedule ratings, the site's own method (schedule_ratings in wr_model.py).
"""
import argparse, io, json, os, re, sys, unicodedata, urllib.request, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "predraft")); import mended, seasons
warnings.filterwarnings("ignore")
NFLV = "https://github.com/nflverse/nflverse-data/releases/download"
SDV = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download"
FIRST_COLLEGE, FIRST_CLASS = 2004, 2005
SOS, AGE, FLOOR, GAMES = 0.055, 0.35, 0.035, 5
# draft-file name (class) -> college-file name; None = the only name match is a different player or an unusable season
NAMES = {("Craig Davis", 2007): "Buster Davis", ("Mike Sims-Walker", 2007): "Mike Walker", ("Andre Caldwell", 2008): "Andre Jerome Caldwell",
         ("Kenny Moore", 2008): "Kenneth Moore", ("David Gettis", 2010): "David Alexander Gettis", ("T.J. Graham", 2012): "Trevor Graham",
         ("Shaquelle Evans", 2014): "Shaq Evans", ("Walt Powell", 2014): "Walter Powell", ("Will Fuller", 2016): "William Fuller V",
         ("Devin Fuller", 2016): "Devin Lewis Fuller", ("Marquise Brown", 2019): "Hollywood Brown", ("Olabisi Johnson", 2019): "Bisi Johnson",
         ("D'Wayne Eskridge", 2021): "Dee Eskridge", ("Josh Palmer", 2021): "Joshua Palmer",
         ("Jacoby Jones", 2007): None, ("Tremon Smith", 2018): None, ("Charles Johnson", 2013): None}
# high-school class for board prospects the recruiting file misses (school bios, checked Dec 21 2026); all three came up from a lower level
HS_CLASS = {"Griffin Wilde": 2023, "Tre Richardson": 2023, "Tony Diaz": 2024}
COLLEGE = {"mississippi": "ole miss", "miami fl": "miami hurricanes", "miami oh": "miami oh", "central florida": "ucf", "north carolina st": "nc state",
           "boston col": "boston college", "southern miss": "southern miss", "hawaii": "hawai", "brigham young": "byu", "southern methodist": "smu",
           "texas christian": "tcu", "ala birmingham": "uab", "nevada las vegas": "unlv", "usc": "usc trojans", "florida international": "florida intl"}


def norm(x):
    x = unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode().lower()
    x = re.sub(r"['’.]", "", x); x = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()


class Raw:
    def __init__(self, d): self.d = d; os.makedirs(d, exist_ok=True)
    def path(self, url, name):
        f = os.path.join(self.d, name)
        if not os.path.exists(f):
            data = urllib.request.urlopen(url, timeout=300).read(); open(f + ".part", "wb").write(data); os.replace(f + ".part", f)
        return f
    def csv(self, url, name, **k): return pd.read_csv(self.path(url, name), low_memory=False, **k)


num = lambda s: pd.to_numeric(s, errors="coerce")


def college_seasons(raw, last):
    """one row per player-season-team at FBS teams: games, production, team passing totals, schedule strength"""
    PG, TG, SC = [], [], []
    k = ["season", "game_id", "team_id", "athlete_id"]
    for y in range(FIRST_COLLEGE, last + 1):
        p = raw.csv(f"{SDV}/espn_cfb_player_box/player_box_{y}.csv", f"player_box_{y}.csv")
        for c in ("kickReturns",):
            if c not in p: p[c] = np.nan
        p = p[p.athlete_id.notna() & p.team_id.notna()].astype({"athlete_id": "int64", "team_id": "int64"})
        part = lambda cat, m: p[p.category == cat].assign(**{a: num(p[p.category == cat][b]) for a, b in m.items()}).groupby(k)[list(m)].max()
        g = p[k + ["athlete_name"]].drop_duplicates(k)
        for cat, m in (("receiving", dict(rec="receptions", ryd="receivingYards", rtd="receivingTouchdowns")),
                       ("rushing", dict(car="rushingAttempts", uyd="rushingYards", utd="rushingTouchdowns")),
                       ("puntReturns", dict(pr="puntReturns")), ("kickReturns", dict(kr="kickReturns"))):
            g = g.merge(part(cat, m), on=k, how="left")
        PG.append(g)
        t = k[:3]; pa = p[p.category == "passing"]; att = num(pa["completions/passingAttempts"].astype(str).str.extract(r"\d+\D+(\d+)")[0])
        rec = p[p.category == "receiving"]
        a = pd.concat([pa.assign(a1=att).groupby(t).a1.sum(), rec.assign(t_ryd=num(rec.receivingYards)).groupby(t).t_ryd.sum()], axis=1)
        b = raw.csv(f"{SDV}/espn_cfb_team_box/team_box_{y}.csv", f"team_box_{y}.csv"); b = b[b.team_id.notna()].astype({"team_id": "int64"})
        b["a2"] = num(b.completionAttempts.astype(str).str.extract(r"\d+\D+(\d+)")[0]); b["y2"] = num(b.netPassingYards)
        a = a.join(b.groupby(t)[["a2", "y2"]].max(), how="outer").reset_index()
        a["att"] = np.where(a.a2 > 0, a.a2, a.a1); a["tyd"] = a.t_ryd.where(a.t_ryd.notna(), a.y2)
        TG.append(a[(a.att.fillna(0) > 0) | (a.t_ryd.fillna(0) != 0)])            # drop postponed and cancelled games
        SC.append(raw.csv(f"{SDV}/espn_cfb_schedules/cfb_schedule_{y}.csv", f"cfb_schedule_{y}.csv",
                          usecols=["game_id", "season", "home_id", "away_id", "home_team", "away_team", "home_score", "away_score", "neutral_site"]))
    PG, TG, SC = pd.concat(PG, ignore_index=True), pd.concat(TG, ignore_index=True), pd.concat(SC, ignore_index=True)
    names = pd.concat([SC[["home_id", "home_team"]].set_axis(["i", "n"], axis=1), SC[["away_id", "away_team"]].set_axis(["i", "n"], axis=1)]).dropna()
    names = names.groupby("i").n.agg(lambda x: x.value_counts().index[0])
    T = TG.groupby(["season", "team_id"]).agg(tg=("game_id", "nunique"), t_att=("att", "sum"), t_yd=("tyd", "sum")).reset_index()
    full = set(map(tuple, T[T.tg >= 8][["season", "team_id"]].values))
    T["fbs"] = [(s, t) in full or (s == 2020 and ((2019, t) in full or (2021, t) in full)) for s, t in zip(T.season, T.team_id)]
    # schedule strength: mean rating of the teams he faced
    SC = SC[SC.home_score.notna() & SC.away_score.notna() & (SC.home_score + SC.away_score > 0)]; sos = {}
    for y, g in SC.groupby("season"):
        ix = pd.Index(sorted(set(g.home_id) | set(g.away_id))); n = len(ix); X = np.zeros((len(g), n + 1)); r = np.arange(len(g))
        X[r, ix.get_indexer(g.home_id)] = 1; X[r, ix.get_indexer(g.away_id)] = -1; X[:, n] = np.where(g.neutral_site.astype(str).str.lower() == "true", 0, 1)
        q = dict(zip(ix, np.linalg.solve(X.T @ X + np.eye(n + 1), X.T @ np.clip((g.home_score - g.away_score).values.astype(float), -28, 28))[:n])); o = {}
        for h, a in zip(g.home_id, g.away_id): o.setdefault(h, []).append(q[a]); o.setdefault(a, []).append(q[h])
        sos.update({(y, t): float(np.mean(v)) for t, v in o.items()})
    c = ["rec", "ryd", "rtd", "car", "uyd", "utd", "pr", "kr"]; g = PG.groupby(["season", "team_id", "athlete_id"])
    P = g[c].sum().reset_index(); P["g"] = g.game_id.nunique().values; P["name"] = g.athlete_name.last().values
    P = P.merge(T, on=["season", "team_id"]); P["sos"] = [sos.get((a, b), np.nan) for a, b in zip(P.season, P.team_id)]; P["team"] = P.team_id.map(names)
    # games played: a box score only lists him if he touched the ball, so add back the blanks (zero-truncated Poisson on touches)
    touch = P[["rec", "car", "pr", "kr"]].sum(axis=1).values; gp = P.g.values.astype(float)
    for _ in range(60): gp = np.minimum(P.tg.values, P.g.values / np.maximum(1 - np.exp(-touch / np.maximum(gp, 1e-9)), 1e-6))
    P["gp"] = gp
    return P, set(P[P.fbs].team_id)


def recruits(raw, last):
    R = []
    for y in range(2002, last + 1):
        try: R.append(pd.read_parquet(raw.path(f"{SDV}/cfb_recruits/cfb_recruits_{y}.parquet", f"cfb_recruits_{y}.parquet"))[["season", "team_id", "player_name"]])
        except Exception as e: print(f"recruits {y}: {e}")
    R = pd.concat(R, ignore_index=True); R["nk"] = R.player_name.map(norm); return R


def high_school_class(P, R):
    """athlete id -> high-school class: name + first school, class within three years before his first season; else a unique name match"""
    A = P.sort_values("season").groupby("athlete_id").agg(first=("season", "min"), name=("name", "last"), t0=("team_id", "first")).reset_index(); A["nk"] = A.name.map(norm)
    a = A.merge(R[R.team_id.notna()].astype({"team_id": "int64"}).rename(columns={"season": "hs"}), left_on=["nk", "t0"], right_on=["nk", "team_id"])
    a = a[(a.hs <= a["first"]) & (a.hs >= a["first"] - 3)].sort_values(["athlete_id", "hs"], ascending=[True, False]).drop_duplicates("athlete_id")
    b = A[~A.athlete_id.isin(a.athlete_id)].merge(R.rename(columns={"season": "hs"})[["hs", "nk"]], on="nk"); b = b[(b.hs <= b["first"]) & (b.hs >= b["first"] - 3)]
    b = b[b.groupby("athlete_id").hs.transform("size") == 1]
    return pd.concat([a[["athlete_id", "hs"]], b[["athlete_id", "hs"]]]).set_index("athlete_id").hs.to_dict()


def same_college(c, t):
    c, t = norm(c), norm(t); c = COLLEGE.get(c, re.sub(r"\bst$", "state", c)); return bool(c) and (t.startswith(c) or c in t)


def link(W, P):
    """drafted WR -> college athlete id: name, then his college, then the latest season, then the most yards"""
    P = P[P.rec > 0].assign(nk=P[P.rec > 0].name.map(norm)); by = dict(list(P.groupby("nk"))); out = []
    for r in W.itertuples():
        nm = NAMES.get((r.name, r.yr), r.name)
        c = by.get(norm(nm)) if nm else None
        if c is not None: c = c[(c.season < r.yr) & (c.season >= r.yr - 7)]
        if c is None or not len(c): out.append(np.nan); continue
        z = c.groupby("athlete_id").agg(yd=("ryd", "sum"), last=("season", "max"), tm=("team", lambda x: list(x))); z["ok"] = [any(same_college(r.college, t) for t in q) for q in z.tm]
        out.append(z.sort_values(["ok", "last", "yd"], ascending=False).index[0])
    return out


def career(S, yr, birth, hs):
    """the model's college inputs from FBS seasons before the draft year"""
    S = S[(S.season < yr) & S.fbs & (S.gp >= np.minimum(GAMES, 0.5 * S.tg))].sort_values("season")
    if not len(S): return {}
    if pd.isna(hs) and pd.isna(birth):     # no birth date and no recruiting row (often a lower-division transfer): his age is unknown, so
        return dict(seasons_seen=S.season.nunique(), first_season=int(S.season.min()), last_college=S.team.iloc[-1], age_unknown=1)   # early production is too
    if pd.isna(hs): hs = int(S.season.min())
    age = np.array([(pd.Timestamp(f"{s}-09-01") - birth).days / 365.25 if pd.notna(birth) else 18.6 + s - hs for s in S.season])
    clock = 0.5 * (age - 18.6) + 0.5 * (S.season.values - hs)
    pts = (S.rec + .1 * S.ryd + 6 * S.rtd + .1 * S.uyd + 6 * S.utd) / (S.gp * S.t_att / S.tg)       # PPR points per team pass attempt while he played
    prod = np.log(pts + FLOOR).values + SOS * (S.sos.values - 4) - AGE * clock; share = (S.ryd / S.t_yd).values
    return dict(seasons_seen=S.season.nunique(), first_season=int(S.season.min()), production=float(prod.max()), best_season=int(S.season.values[prod.argmax()]),
                breakout_age=float(age[share >= .20].min()) if (share >= .20).any() else 24.0, last_college=S.team.iloc[-1], hs_used=hs)


def season_ppg(raw, first, last, label, tep=False):
    """(player, season) -> PPR points a game (tep: 1.5 a catch), by the site's two rules: "one" = every regular-season week, 8+ games; "two" = weeks 1-17, 7+ games.
    A game is a week with a snap, a target, a carry or a pass (mended.games; the owner, Dec 21). A shorter season counts as 0."""
    k = pd.concat([raw.csv(f"{NFLV}/stats_player/stats_player_week_{y}.csv", f"nfl_week_{y}.csv", usecols=["player_id", "season", "week", "season_type", "fantasy_points_ppr", "receptions", "targets", "carries", "attempts"]) for y in range(first, last + 1)])
    s = pd.concat([raw.csv(f"{NFLV}/snap_counts/snap_counts_{y}.csv", f"snaps_{y}.csv", usecols=["season", "week", "game_type", "pfr_player_id", "offense_snaps"]) for y in range(max(first, mended.SNAPS), last + 1)] or [pd.DataFrame(columns=["season", "week", "game_type", "pfr_player_id", "offense_snaps"])])
    end = 17 if label == "two" else 99; k, s = k[(k.season_type == "REG") & (k.week <= end)], s[(s.game_type == "REG") & (s.week <= end)]; i = ["player_id", "season"]
    p = (k.fantasy_points_ppr.fillna(0) + (.5 * k.receptions.fillna(0) if tep else 0)).groupby([k[c] for c in i]).sum(); g = mended.games(k, s, raw.csv(f"{NFLV}/players/players.csv", "players.csv")).groupby(i).size(); p = p.reindex(g.index).fillna(0)
    return (p / g).where(g >= (7 if label == "two" else 8), 0.0).to_dict()


def outcome(q, gsis, yr, label, years=3):
    """best season ("one") or best two seasons averaged ("two") of his first `years`; with one season played, "two" is that season"""
    B = np.array([sorted((q.get((g, y + i), 0.0) for i in range(years)), reverse=True) for g, y in zip(gsis, yr)]); return B[:, 0] if label == "one" else B[:, :2].mean(1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--raw", default="raw"); ap.add_argument("--board"); ap.add_argument("--live"); ap.add_argument("--out", default="wr_inputs.csv")
    ap.add_argument("--last-college", type=int, default=seasons.NOW); ap.add_argument("--last-nfl", type=int, default=seasons.DONE); a = ap.parse_args(); raw = Raw(a.raw)
    dp = raw.csv(f"{NFLV}/draft_picks/draft_picks.csv", "draft_picks.csv"); pl = raw.csv(f"{NFLV}/players/players.csv", "players.csv")
    W = dp[(dp.position == "WR") & (dp.season >= 1999)].rename(columns={"season": "yr", "round": "rd", "pfr_player_name": "name", "gsis_id": "gsis", "pfr_player_id": "pfr"})
    W = W[["name", "yr", "rd", "pick", "college", "gsis", "pfr"]].sort_values(["yr", "pick"]).reset_index(drop=True); W["rank"] = W.groupby("yr").cumcount() + 1
    pf = pl[pl.pfr_id.notna()].drop_duplicates("pfr_id").set_index("pfr_id"); W["gsis"] = W.gsis.fillna(W.pfr.map(pf.gsis_id))
    W["birth"] = pd.to_datetime(W.gsis.map(pl.drop_duplicates("gsis_id").set_index("gsis_id").birth_date).fillna(W.pfr.map(pf.birth_date)), errors="coerce"); W["birth"] = [pd.Timestamp(mended.BIRTHDAYS.get(q, b)) for q, b in zip(zip(W.name, W.yr), W.birth)]
    P, fbs = college_seasons(raw, a.last_college); R = recruits(raw, a.last_college); PR = P[P.team_id.isin(fbs) | (P.tg > 1)]; HS = high_school_class(PR, R)
    C = W[W.yr >= FIRST_CLASS].copy(); C["aid"] = link(C, PR[PR.team.notna() & ~PR.team.astype(str).str.contains("All-Star|^National$|^American$")]); by = dict(list(P.groupby("athlete_id")))
    # high-school class: the recruiting file, unless his birth date disagrees by two years or more (junior-college re-listings)
    hb = C.birth.dt.year + 18 + (C.birth.dt.month >= 9); hr = C.aid.map(HS); C["hs"] = hr.where(hr.notna() & ((hr - hb).abs().fillna(0) < 2), hb).fillna(hr)
    rows = [career(by[int(r.aid)], r.yr, r.birth, r.hs) if pd.notna(r.aid) and int(r.aid) in by else {} for r in C.itertuples()]
    C = pd.concat([C.reset_index(drop=True), pd.DataFrame(rows)], axis=1); C["hs"] = C.hs.fillna(C.hs_used); C["age"] = (pd.to_datetime(C.yr.astype(str) + "-04-28") - C.birth).dt.days / 365.25
    # classes 2005-2007: seasons before 2004 aren't on file. Add the chance he also played in them (rates from classes 2008+).
    t, seen = {}, {i: set(g[g.fbs & (g.gp >= np.minimum(GAMES, .5 * g.tg))].season) for i, g in by.items() if i in set(C.aid.dropna().astype("int64"))}
    for late in (0, 1):
        q = C[(C.yr >= 2008) & (C.hs >= FIRST_COLLEGE) & C.aid.notna() & (((C.yr - C.hs) >= 5) == bool(late))]
        for y in range(4): m = [(r.hs + y) in seen[int(r.aid)] for r in q.itertuples() if r.hs + y + 1 < r.yr and (r.hs + y + 1) in seen[int(r.aid)]]; t[late, y] = float(np.mean(m)) if m else 0.0
    add = []
    for r in C.itertuples():
        s, p = 0.0, 1.0
        if pd.notna(r.seasons_seen) and pd.notna(r.hs) and r.hs < FIRST_COLLEGE:
            for y in range(int(FIRST_COLLEGE - 1 - r.hs), -1, -1): p *= t[int(r.yr - r.hs >= 5), min(y, 3)]; s += p
        add.append(s)
    C["unseen"] = add; C["seasons"] = np.where(C.seasons_seen.notna(), np.clip(C.seasons_seen + C.unseen, 2, 5), np.nan)
    blind = (C.hs <= FIRST_COLLEGE - 2) & C.seasons_seen.notna(); C["breakout"] = np.where(C.breakout_age.notna(), (C.breakout_age <= 20.0) * 1.0, np.nan); C.loc[blind, ["breakout", "production"]] = np.nan
    C["status"] = np.where(C.yr <= min(a.last_nfl - 2, seasons.THREE), "finished", "drafted")
    if a.live:
        j = json.load(open(a.live)); L = pd.DataFrame([dict(zip(j["fields"], r)) for r in j["rows"]])
    if a.board:
        b = json.load(open(a.board)); Y = int(b["season"]); Q = P[(P.season == a.last_college) & P.fbs].assign(nk=lambda x: x.name.map(norm)); rows = []
        for r in sorted((r for r in b["wr"] if r.get("rank")), key=lambda r: r["rank"]):
            z = Q[Q.nk == norm(r["name"])].sort_values("ryd")
            d = dict(name=r["name"], yr=Y, pick=float(r["rank"]), rank=int(r["posrank"]), status="projected")
            if len(z): d["aid"] = int(z.athlete_id.iloc[-1]); d["hs"] = HS_CLASS.get(r["name"], HS.get(d["aid"], np.nan)); d.update(career(by[d["aid"]], Y, pd.NaT, d["hs"])); d["hs"] = d["hs"] if pd.notna(d["hs"]) else d.get("hs_used")
            else: print("no college match:", r["name"])
            d["seasons"] = np.clip(d.get("seasons_seen", np.nan), 2, 5); d["breakout"] = float(d["breakout_age"] <= 20.0) if "breakout_age" in d else np.nan; rows.append(d)
            if d.get("age_unknown"): print("age unknown, early production left neutral:", r["name"])
        C = pd.concat([C, pd.DataFrame(rows)], ignore_index=True)
        if a.live: L.loc[L.yr == Y, "pk"] = L[L.yr == Y].bd
    O = W[W.yr < FIRST_CLASS].assign(status="finished"); C = pd.concat([O, C], ignore_index=True)
    # the current model's flags: as the site has them (2011 on), and the same two rules on these inputs
    C["flag_early_declare"] = np.where(C.seasons_seen.isna() & C.age.isna(), np.nan, ((np.round(C.seasons_seen + C.unseen.fillna(0)) <= 3) | (C.age < 21.5)) * 1.0); C["flag_breakout"] = C.breakout
    if a.live: L["pk"] = L.pk.astype(float); C = C.merge(L[["yr", "pk", "ed", "eb", "bsp"]].rename(columns={"pk": "pick", "ed": "site_early_declare", "eb": "site_breakout", "bsp": "site_breakout_score"}).dropna(subset=["pick"]), on=["yr", "pick"], how="left")
    done = (C.yr <= min(a.last_nfl - 2, seasons.THREE)).values                                    # results only for classes whose three years are over
    q1, q2 = (season_ppg(raw, 1999, a.last_nfl, label) for label in ("one", "two")); C["best_one"], C["best_two"] = (np.where(done, outcome(q, C.gsis, C.yr, l), np.nan) for q, l in ((q1, "one"), (q2, "two")))
    peak = [max(((q1.get((g, y), 0.0), -y) for y in range(int(d), a.last_nfl + 1)), default=(0.0, 0)) for g, d in zip(C.gsis, C.yr)]
    C["best_any"] = np.where(done, [c[0] for c in peak], np.nan); C["best_any_year"] = np.where(done & (C.best_any > 0), [-c[1] for c in peak], np.nan)
    keep = ["name", "yr", "rd", "pick", "rank", "gsis", "college", "last_college", "status", "age", "hs", "seasons_seen", "unseen", "seasons", "breakout_age", "breakout", "production", "best_season", "age_unknown", "flag_early_declare", "flag_breakout", "site_early_declare", "site_breakout", "site_breakout_score", "best_two", "best_any", "best_any_year", "best_one"]
    C[[c for c in keep if c in C]].round(4).to_csv(a.out, index=False); print(f"wrote {a.out}: {len(C)} rows,", C.status.value_counts().to_dict(), "| drafted since 2005 with FBS seasons found:", f"{C[(C.yr >= 2005) & (C.status != 'projected')].seasons_seen.notna().mean():.1%}")


if __name__ == "__main__":
    main()
