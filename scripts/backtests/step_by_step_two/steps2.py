#!/usr/bin/env python3
"""The step-by-step projection again, with what the owner named put in (PLAN.md): pace of play, injuries that cost a man snaps, and weather; and the starting quarterback behind a receiver's yards (J164's "not tried").
Each season from the seasons before it, from 2013; 2026 is never read.
usage: RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab PBP_DIR=folder/of/pbpt_YYYY.pkl python3 steps2.py OUT.pkl [--without pace|injury|weather|starter ...]"""
import importlib.util, os, sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as GB
from sklearn.linear_model import Ridge
HERE = os.path.dirname(os.path.abspath(__file__)); s_ = importlib.util.spec_from_file_location("steps1", os.path.join(HERE, "..", "step_by_step", "steps.py")); A = importlib.util.module_from_spec(s_); s_.loader.exec_module(A); TEAMS = A.teams
K, T, FIRST, LAST, START, RAW = A.K, A.T, A.FIRST, A.LAST, A.START, A.RAW; PBP = os.path.expanduser(os.environ["PBP_DIR"]); OFF = set(sys.argv[3:]) if sys.argv[2:3] == ["--without"] else set(); assert OFF <= {"pace", "injury", "weather", "starter"}
PACE = ["plays", "near_pass", "near_sec", "nh", "poe", "sackr", "scrr"]; WX = ["rain", "snow", "breeze", "gale", "cold", "hot"]; QBS = ["q_ypa", "q_int", "q_scr", "q_new"]
HURT = ["practice", "listed", "missed", "since", "snap_last", "snap_drop", "soft", "joint", "head", "listed_last"]; MADE = {}; BACK = 5      # games since he came back are counted up to this many, then he's back (N353)


def line(t):
    """the betting line's side of each team-game, and who starts at quarterback"""
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & g.season.between(FIRST - 1, LAST)].replace({"home_team": A.MOVED, "away_team": A.MOVED})
    q = pd.concat([pd.DataFrame({"season": g.season, "week": g.week, "team": g[f"{s}_team"], "starter": g[f"{s}_qb_id"]}) for s in ("home", "away")]); return t.merge(q, on=T, how="left")


def teams(S):
    """A's table (throws, runs, touchdowns), its inputs widened: how fast each side plays and how often it throws while the game is close, the weather, the starter; then plays, then how many of them are throws"""
    if "t" in MADE: return MADE["t"]
    t = line(TEAMS(S)); B = pd.concat([pd.read_pickle(f"{PBP}/pbpt_{y}.pkl") for y in range(FIRST - 1, LAST + 1)]).rename(columns={"posteam": "team", "defteam": "opp"}); B["sackr"], B["scrr"], B["prate"] = B.sacks / B["drop"].clip(lower=1), B.scr / B["drop"].clip(lower=1), B["drop"] / B.plays
    B[["o_" + c for c in PACE]] = A.ew(B, "team", PACE, A.HALF_T); B[["d_" + c for c in PACE]] = A.ew(B, "opp", PACE, A.HALF_T)
    out = B.roof.isin(["outdoors", "open"]); w = B.wind.where(out, 0).fillna(0); d = B.temp.where(out, 70).fillna(70); B["breeze"], B["gale"], B["cold"], B["hot"] = (w.between(10, 19)) * 1.0, (w >= 20) * 1.0, ((32 - d).clip(lower=0) / 10), ((d - 85).clip(lower=0) / 10); B[["rain", "snow"]] = B[["rain", "snow"]].fillna(0)      # the Weather tab's own lines (N203): 10 and 20 mph, 32 and 85 degrees
    n = len(t); t = t.merge(B[T + ["plays", "prate"] + WX + [a + c for a in ("o_", "d_") for c in PACE]], on=T, how="left"); assert len(t) == n and t.loc[t.season >= FIRST, "plays"].notna().mean() > .995, t.plays.isna().sum()
    # the starter's own record before this game, pulled toward the average man; new: he threw less than half of his team's passes lately
    p = S[S.attempts > 0].merge(B[T + ["scrr"]], on=T, how="left").sort_values(["season", "week"]); g = p.groupby("player_id", sort=False); c = ["attempts", "passing_yards", "ints", "carries"]; t["starter"] = t.starter.astype(object); run = g[c].cumsum(); last = p[K[:2]].assign(player_id=p.player_id, at=p.season * 100 + p.week).join(run)
    last = last.sort_values("at"); t["at"] = t.season * 100 + t.week; t = t.sort_values("at"); a = pd.merge_asof(t[["at", "starter"]].reset_index().sort_values("at"), last[["at", "player_id"] + c].rename(columns={"player_id": "starter"}).astype({"starter": object}).sort_values("at"), on="at", by="starter", allow_exact_matches=False).set_index("index")
    b = p[p.season < START]; yb, ib, cb = b.passing_yards.sum() / b.attempts.sum(), b.ints.sum() / b.attempts.sum(), b.carries.sum() / b.attempts.sum(); m = a[c].fillna(0); t["q_ypa"], t["q_int"], t["q_scr"] = ((m[x] + k * y) / (m.attempts + k) for x, k, y in (("passing_yards", 200, yb), ("ints", 300, ib), ("carries", 200, cb)))
    top = p.sort_values(["attempts", "player_id"]).groupby(T).tail(1)[T + ["player_id"]].rename(columns={"player_id": "threw"}); u = t[T].merge(top, on=T, how="left").sort_values(["season", "week"]); u["was"] = u.groupby("team").threw.shift(); t = t.merge(u[T + ["was"]], on=T, how="left"); t["q_new"] = ((t.starter != t.was) & t.was.notna()) * 1.0
    base = ["o_" + x for x in ("attempts", "carries", "passing_tds", "rushing_tds", "passing_yards")] + ["d_" + x for x in ("attempts", "carries", "passing_tds", "rushing_tds", "passing_yards")] + ["spread", "total", "imp", "oimp", "home", "dome"]
    more = ([] if "pace" in OFF else [a + c for a in ("o_", "d_") for c in PACE]) + ([] if "weather" in OFF else WX) + ([] if "starter" in OFF else QBS)
    def walk(y, X, first):
        o = pd.Series(np.nan, index=t.index)
        for s in range(first + 1, LAST + 1):
            tr = t[(t.season < s) & (t.season >= first)].dropna(subset=X + [y]); te = t[t.season == s]; m, sd = tr[X].mean(), tr[X].std().replace(0, 1); o[te.index] = Ridge(10.).fit((tr[X] - m) / sd, tr[y]).predict((te[X].fillna(m) - m) / sd)
        return o
    t["e_plays"], t["e_rate"] = walk("plays", base + more, FIRST), walk("prate", base + more, FIRST); t["e_throw"] = t.e_plays * t.e_rate; X = base + more + ([] if "pace" in OFF else ["e_plays", "e_rate", "e_throw"])
    for y, n in (("attempts", "t_att"), ("carries", "t_car"), ("passing_tds", "t_ptd"), ("rushing_tds", "t_rtd")): new = walk(y, X, FIRST + 1); t[n] = new.fillna(t[n])      # the first season these can be learned for is a year later than A's: A's number stands in there
    MADE["t"] = t; return t


def hurt(X):
    """what was known about his body: the last practice, whether he was listed, how many games he just missed, how many he has played since, his last game's snaps against his usual, and what kind of injury"""
    I = pd.concat([pd.read_csv(f"{RAW}/inj_{y}.csv", low_memory=False) for y in range(FIRST, LAST + 1)]); I = I[I.game_type == "REG"].rename(columns={"gsis_id": "player_id"}).drop_duplicates(K, keep="last"); s = I.practice_status.fillna("").str
    I["practice"] = np.select([s.startswith("Full"), s.startswith("Limited"), s.startswith("Did Not")], [1, 2, 3], 0); I["listed"] = (I.report_status == "Questionable") * 1.0; b = I.practice_primary_injury.fillna(I.report_primary_injury).fillna("").str.lower().str
    I["soft"], I["joint"], I["head"] = b.contains("hamstring|calf|groin|quad|achilles") * 1.0, b.contains("knee|ankle|foot|hip|toe") * 1.0, b.contains("concussion|head") * 1.0; X = X.merge(I[K + ["practice", "listed", "soft", "joint", "head"]], on=K, how="left"); X[["practice", "listed", "soft", "joint", "head"]] = X[["practice", "listed", "soft", "joint", "head"]].fillna(0)
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & g.season.between(FIRST, LAST)].replace({"home_team": A.MOVED, "away_team": A.MOVED}); w = pd.concat([g[["season", "week", f"{s}_team"]].rename(columns={f"{s}_team": "team"}) for s in ("home", "away")]).sort_values(["season", "week"]); w["tmg"] = w.groupby(["season", "team"]).cumcount() + 1      # his team's games, byes left out
    X = X.merge(w, on=T, how="left").sort_values(["player_id", "season", "week"]); on = X[X.onfield.astype(bool)]; q = on.groupby(["player_id", "season"], sort=False); gap = (on.tmg - q.tmg.shift().fillna(0) - 1).clip(lower=0); run = (gap > 0).groupby([on.player_id, on.season]).cumsum(); since = on.groupby([on.player_id, on.season, run]).cumcount()
    X.loc[on.index, "missed"] = gap.clip(upper=8); X.loc[on.index, "since"] = np.where(run > 0, since.clip(upper=BACK), BACK); X.loc[on.index, "snap_last"] = q.offense_pct.shift(); X.loc[on.index, "listed_last"] = q.listed.shift(); X["snap_drop"] = X.snap_last - X.snap_ew; return X


def rows():
    """A's rows with the team table above and the injuries in"""
    A.teams = teams; d = A.rows(); A.teams = TEAMS; n = len(d); S = A.load(); t = teams(S); more = ["starter", "e_plays", "e_rate"] + WX + QBS; d = d.merge(t[T + more], on=T, how="left"); H = hurt(d[K + ["team", "onfield", "offense_pct", "snap_ew"]].copy())
    d = d.merge(H[K + HURT], on=K, how="left"); assert len(d) == n; d["tps"], d["cps"] = d.target_share_ew / d.snap_ew.clip(lower=.1), d.carry_share_ew / d.snap_ew.clip(lower=.1); d["qb_start"] = (d.player_id == d.starter) * 1.0; return d


def snaps(d):
    """how much of his team's plays he is on the field for"""
    X = ["snap_ew", "snap_l3", "snap_l4", "snap_std", "vacated_target_share", "vacated_carry_share", "questionable", "games_played_std", "prior_yr_games", "prior_yr_xfp", "n_past", "target_share_ew", "carry_share_ew", "isQB", "isRB", "isWR", "spr", "week"] + ([] if "injury" in OFF else HURT) + ([] if "starter" in OFF else ["qb_start"])
    o = pd.Series(np.nan, index=d.index); y = d.offense_pct
    for s in range(FIRST + 1, LAST + 1): tr, te = d.index[(d.season < s) & y.notna()], d.index[d.season == s]; o[te] = GB(**A.GBK).fit(d.loc[tr, X], y[tr]).predict(d.loc[te, X])
    return o.clip(0, 1)


def build(d):
    """A's chain with the new inputs at the step each belongs to: snaps into the shares, weather and the starter into what a throw is worth"""
    d["p_snap"] = snaps(d); d["tps_s"], d["cps_s"], d["snap_up"] = d.tps * d.p_snap, d.cps * d.p_snap, d.p_snap - d.snap_ew; SH, GBK, GB0 = A.SH, A.GBK, A.GB
    body = ["p_snap", "tps_s", "cps_s", "snap_up"] + ([] if "injury" in OFF else ["practice", "missed", "since"]) + ([] if "starter" in OFF else ["qb_start", "q_new"]); air = ([] if "weather" in OFF else WX) + ([] if "starter" in OFF else ["q_ypa", "q_new"]); d = d.copy(); A.SH = SH + body
    class G(GB0):      # A.build picks the columns; the ones a step should also see are added here, by the step's own list
        def fit(self, X, y, sample_weight=None): self.more_ = [c for c in air if c not in X] if {"d_ypa"} & set(X) or "r_ypc" in X else []; return super().fit(X.join(d[self.more_]), y, sample_weight=sample_weight)
        def predict(self, X): return super().predict(X.join(d[self.more_]))
    A.GB = G
    try: P = A.build(d)
    finally: A.SH, A.GB = SH, GB0
    return P


if __name__ == "__main__":
    d = rows(); P = build(d); out = d[K + ["position", "ppr", "targets", "carries", "attempts", "offense_pct", "p_snap", "snap_ew"] + HURT + WX].join(P); out = out[out.season >= START]; assert out.steps.notna().all(), out.steps.isna().sum(); out.to_pickle(sys.argv[1]); print(len(out), "rows,", out.season.min(), "to", out.season.max(), "| without:", ", ".join(sorted(OFF)) or "nothing")
    q = out[out.season <= 2017]; say = lambda a, b: f"{np.corrcoef(a, b)[0, 1]:.3f}"      # the check on the steps reads 2016 and 2017 only
    z = q[q.offense_pct.notna()]; print("2016-2017, how close each step comes (correlation): snaps", say(z.p_snap, z.offense_pct), " targets", say(q.p_tgt, q.targets), " carries", say(q.p_car, q.carries), " a quarterback's throws", say(q.p_att[q.position == "QB"], q.attempts[q.position == "QB"]), " points", say(q.steps, q.ppr), "| average:", ", ".join(f"{a} {q[b].mean():.2f} for {q[a].mean():.2f}" for a, b in (("targets", "p_tgt"), ("carries", "p_car"), ("ppr", "steps"))))
