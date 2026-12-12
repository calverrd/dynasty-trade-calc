"""Build the open B2S challenge package for an outside reviewer (Dec 11 2026). Writes, to the folder given:
players.csv (one row per drafted WR / RB / TE / QB, classes 2011-2026, pre-draft inputs only; B2S for the development
classes 2011-2020 only), college_seasons.csv (each player's college seasons, matched as scripts/predraft/build.py
matches them), college_teams.csv (team-season totals), and lockbox_b2s.csv (B2S for 2021-2023, kept by the builder,
NOT sent). Usage: python3 make_gemini_package.py OUTDIR CACHEDIR LOCKBOX_CSV
Excluded on purpose: every column built from NFL results (odds, tiers, hit marks, similar-player counts sc / sc6,
draft_picks.csv career totals) and the board rank (only the coming class has one)."""
import glob, json, os, re, sys
from collections import defaultdict
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
from wr_model import norm  # noqa: E402

OUT, CACHE = sys.argv[1], sys.argv[2]
DEV_LAST, LOCK = 2020, (2021, 2023)

# same aliases and matching rules as build.py (copied; build.py fetches on import)
COLLEGE_NAME = {("walt powell", 2014): "walter powell", ("will fuller", 2016): "william fuller",
                ("olabisi johnson", 2019): "bisi johnson", ("marquise brown", 2019): "hollywood brown",
                ("dwayne eskridge", 2021): "dee eskridge", ("josh palmer", 2021): "joshua palmer"}


def school_key(s):
    s = norm(s).replace(" st", " state") if s else ""
    s = re.sub(r"\b(fl|oh)\b", "", s)
    s = {"ole miss": "mississippi", "pitt": "pittsburgh", "lsu": "louisiana state", "smu": "southern methodist",
         "tcu": "texas christian", "ucf": "central florida", "usc": "southern california", "byu": "brigham young",
         "uab": "alabama birmingham", "utsa": "texas san antonio", "utep": "texas el paso", "unlv": "nevada las vegas"}.get(s.strip(), s)
    return s.strip()


# ---- players
ds = pd.read_csv(os.path.join(ROOT, "data", "predraft_dataset.csv"))
ds["k"] = ds.name.map(norm) + "|" + ds.yr.astype(int).astype(str)
DROP_DS = {"safe", "up", "b2s", "outcome_src", "gsis", "pfr", "match", "k", "name", "pos", "yr", "pick", "rd"}
SITE = {"wr": ["rk", "ed", "bo", "eb", "bsp"], "rb": ["rk", "ep", "rs", "nf"], "te": ["rk", "ep", "ms"], "qb": ["rk", "ep", "cs"]}
dp = pd.read_csv(os.path.join(CACHE, "draft_picks.csv"), usecols=["season", "pick", "team"])
team_at = {(int(s), int(p)): t for s, p, t in dp.itertuples(index=False)}
P, LB = [], []
for f in ("wr", "rb", "te", "qb"):
    d = json.load(open(os.path.join(ROOT, "data", f"predraft-{f}.json")))
    R = pd.DataFrame([dict(zip(d["fields"], r)) for r in d["rows"]])
    R = R[R.pk.notna()].copy()                           # drafted players only (the coming class has no picks yet)
    R["pos"] = f.upper()
    R["b2s"] = np.where(R.st == "oof", R.b2s, np.nan).astype(float)
    R["k"] = R.n.map(norm) + "|" + R.yr.astype(int).astype(str)
    keep = ["n", "pos", "yr", "pk", "rd", "ht", "wt", "b2s", "k"] + SITE[f]
    R = R[keep].rename(columns={"n": "name", "yr": "draft_class", "pk": "pick", "rd": "round", "rk": "slot_in_pos",
                                "ht": "height_in", "wt": "weight_lb", "ep": "pick_used", "rs": "rb_rec_share_final",
                                "nf": "no_forty", "ms": "te_rec_yd_share_final", "cs": "qb_rush_share", "ed": "early_declare_flag",
                                "bo": "breakout_age_site", "eb": "early_breakout_flag", "bsp": "breakout_score_pct"})
    if f != "qb":
        x = ds[ds.pos == f.upper()][[c for c in ds.columns if c not in DROP_DS - {"k"} and c not in ("wt", "ht", "no_forty")]]
        R = R.merge(x.drop_duplicates("k"), on="k", how="left")
    R["draft_team"] = [team_at.get((int(y), int(p))) for y, p in zip(R.draft_class, R.pick)]
    R["player_id"] = R.pos + "-" + R.draft_class.astype(int).astype(str) + "-" + R.pick.astype(int).astype(str).str.zfill(3)
    lock = R.draft_class.between(*LOCK) & R.b2s.notna()
    LB.append(R.loc[lock, ["player_id", "b2s"]])
    R.loc[R.draft_class > DEV_LAST, "b2s"] = np.nan        # outcomes after the development classes are withheld
    P.append(R)
P = pd.concat(P, ignore_index=True)
assert P.player_id.is_unique

# ---- college seasons (build.py's candidates / college_rows, plus career_rows for transfers)
cp = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(os.path.join(CACHE, "usage_players_*.csv")))], ignore_index=True)
cp = cp[cp.position_group.isin(["WR", "RB", "TE", "QB", "ATH", "FB"]) | cp.position_group.isna()]
cp = cp.rename(columns={"player_id": "college_player_id"})
tm = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(os.path.join(CACHE, "usage_teams_*.csv")))], ignore_index=True)
tot = cp.groupby(["season", "pos_team_id"]).agg(team_rec_yards=("receiving_yards", "sum"), team_rushes=("rushes", "sum"),
                                                 team_rush_yards=("rush_yards", "sum")).reset_index()
cp = cp.merge(tot, on=["season", "pos_team_id"], how="left")
cp["nk"] = cp.player_name.map(norm)
by_name = defaultdict(list)
for i, r in enumerate(cp.itertuples()):
    by_name[r.nk].append(i)
rows = []
for o in P.itertuples():
    nk = norm(o.name); nk = COLLEGE_NAME.get((nk, int(o.draft_class)), nk)
    idx = [i for i in by_name.get(nk, []) if o.draft_class - 6 <= cp.season.iat[i] <= o.draft_class - 1]
    if not idx:
        continue
    c = cp.iloc[idx]
    rec = c[(c.receiving_yards.fillna(0) > 0) | (c.targets.fillna(0) > 0)]
    per = rec.groupby("season").pos_team_id.nunique()
    how = None
    if len(rec) and rec.pos_team_id.nunique() >= 2 and per.max() == 1:
        span = per.index.max() - per.index.min() + 1
        if span <= 6 and span - len(per) <= 1:
            c, how = rec, "career (transfer, one name)"
    if how is None:
        if c.pos_team_id.nunique() == 1:
            how = "name"
        else:
            sk = school_key(getattr(o, "school", "") if isinstance(getattr(o, "school", ""), str) else "")
            m = c[[bool(sk) and (sk in school_key(t) or school_key(t).startswith(sk.split(" ")[0])) for t in c.pos_team]] if sk else c.iloc[:0]
            if len(m):
                c, how = c[c.season >= m.season.min() - 3], "school"
            else:
                c, how = c[c.pos_team_id == c.loc[c.season.idxmax(), "pos_team_id"]], "most recent team (ambiguous)"
    c = c.drop(columns=["nk"]).copy()
    c.insert(0, "player_id", o.player_id); c.insert(1, "match", how)
    rows.append(c)
C = pd.concat(rows, ignore_index=True)
assert C.season.max() <= P.draft_class.max() - 1 and (C.merge(P[["player_id", "draft_class"]]).eval("season < draft_class")).all()

os.makedirs(OUT, exist_ok=True)
P.drop(columns=["k"]).to_csv(os.path.join(OUT, "players.csv"), index=False)
C.to_csv(os.path.join(OUT, "college_seasons.csv"), index=False)
tm.to_csv(os.path.join(OUT, "college_teams.csv"), index=False)
pd.concat(LB).to_csv(sys.argv[3], index=False)   # kept by the builder, never sent
print("players", P.groupby("pos").size().to_dict(), "| with B2S (dev 2011-2020):", P[P.b2s.notna()].groupby("pos").size().to_dict())
print("college seasons", len(C), "for", C.player_id.nunique(), "players; match:", C.drop_duplicates("player_id").match.value_counts().to_dict())
print("lockbox kept back:", pd.concat(LB).merge(P[["player_id", "pos"]]).groupby("pos").size().to_dict())
