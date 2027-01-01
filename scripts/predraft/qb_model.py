"""QB Prospect Model -> data/predraft-qb.json (Profile Buckets page, QB on the WR / RB / TE / QB toggle).

L2 logistic on log(draft pick) + final-season rushing-yard share, one fit per target: P(20+ PPG season) and P(16+) in Years
1-3 (8+ games, 6-point passing TDs); a class is settled once it has three NFL seasons. C = 0.3. (Not the RB / TE ridge-on-Years-1-3 setup: most QBs don't start in Years 1-2, which mutes rushing.) Drafted QBs only, 2011 on; a class is settled once it has three NFL seasons. Settled
classes get leave-one-draft-class-out odds; newer classes use the full fit. Tiers by P(20+), four like TE's (Dec 14
2026): Blue Chip 50+, Cornerstone 25-50, Upside 10-25, Longshot under 10 (QB_TIERS below).

Rushing-yard share = his rushing yards per game / his team's rushing yards per game, sacks taken out of both, in his
last college season with 6+ games. College stats count sacks as runs, so with them in, a sacked pocket passer looks
like a runner by carries (Goff 2015: 12.8% of team carries) and a scrambler behind a bad line looks like a statue by
yards (Caleb 2023: 8.8%). Box scores: ESPN; sacks: ESPN play-by-play (sack plays by passer id). Seasons whose
play-by-play doesn't mark sacks (2013; a season still filling in) use 0.795 x the sacks-in share + 0.079 (fit on
2010-2024 QBs, r 0.94, residual sd 0.04).
Tested Dec 4 2026, LOSO, 129 QBs (2011-2023 classes minus 2014): 20+ AUC carries 0.847, yards with sacks 0.859, yards
without sacks 0.860 (Brier skill 0.361 / 0.377 / 0.377); 16+ AUC 0.861 / 0.868 / 0.871. Yards beat carries in
85-93% of class bootstraps; with vs without sacks is a coin flip, so without (the cleaner read of running) won.
Type label from the same number: Konami 25%+, Scramble 12-25%, Pocket under 12%. Earlier tests: college passing
efficiency and draft age added nothing.

Sources: nflverse draft picks + weekly stats, sportsdataverse college box scores. History: data/qb-cs.csv.
Current class: data/qb-board.json (overall big-board rank -> projected pick; unranked = typical pick for his spot on
the QB list), then real picks from draft_latest.json after the draft.
"""
import json, os, re, sys, urllib.request
from datetime import date, datetime, timezone
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seasons  # noqa: E402
from wr_model import P, CACHE, NFLV, model_facts, norm, csv, class_ranks  # noqa: E402
from rbte_model import UNDRAFTED  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

FIELDS = ["n", "yr", "pk", "rd", "rk", "ep", "cs", "ty", "ph", "p2", "tier", "b2s", "up", "safe", "oof", "st", "bd", "sc6", "ht", "wt", "pe", "sc2"]   # sc2: sc6 at Prospects 2.0's marks (site_two.py)
_F = model_facts.facts("one", "prospect")["QB"]   # marks and tier lines: model-facts.js
ELITE = _F["top"]   # extra column: P(24+ PPG in Years 1-3), an "elite season" read beside the 20+ headline (tiers stay on 20+) (NUMBERS.md N47: no source)
MARKS2 = model_facts.facts("two", "prospect")["QB"]["marks"]
MARKS = _F["marks"]   # index 1 = second mark (16), index 2 = headline (20): the chart reads them by position
HEAD, SECOND = _F["hit"], _F["second"]   # NUMBERS.md N47: the owner's Hit Rates sheet tiers
FIRST = 2011
# QB: four tiers, TE's cuts, on P(20+) (NUMBERS.md N53). Owner, Dec 14 2026, from the R30 lab (scripts/backtests/qb_tiers/:
# 150 QBs, classes 2011-2023): with WR's five, Blue Chip (70+) and Cornerstone (40-70) hit 20+ at the same rate (70% / 71%);
# with these, 71% / 43% / 9% / 5%, the top two apart in 92% of class resamples. Its plan's full rule wasn't met (the
# bottom pair 76%, Cornerstone 14 QBs). Its own list, not TE's, so a TE change doesn't move QBs.
QB_TIERS = model_facts.tiers("one", "prospect", "QB")


def qtype(cs):
    if cs is None or pd.isna(cs):
        return None
    # type labels 25% / 12%: NUMBERS.md N56, labels only, no source
    # Type label only (the odds use the share itself). 25% / 12%: NUMBERS.md N56, set Dec 4 for carry share and not re-derived
    # for rushing-yard share; no data reason on record. How they will be decided: NOTES F13 (R50).
    return "Konami" if cs >= 0.25 else "Scramble" if cs >= 0.12 else "Pocket"


def draft_picks():
    f = os.path.join(CACHE, "draft_picks.csv")
    if not os.path.exists(f) or os.path.getmtime(f) < __import__("time").time() - 6 * 86400:
        os.makedirs(CACHE, exist_ok=True)
        open(f, "wb").write(urllib.request.urlopen(f"{NFLV}/draft_picks/draft_picks.csv", timeout=180).read())
    d = pd.read_csv(f, low_memory=False)
    return d[(d.position == "QB") & (d.season >= FIRST)].rename(columns={"pfr_player_name": "name", "season": "yr", "round": "rd", "gsis_id": "gsis"})


def nfl_seasons(last):
    """gsis -> {season: ppg} (regular season, 8+ games)."""
    out = {}
    for y in range(FIRST, last + 1):
        f = os.path.join(CACHE, f"stats_player_week_{y}.csv")
        if not os.path.exists(f):
            os.makedirs(CACHE, exist_ok=True)
            open(f, "wb").write(urllib.request.urlopen(f"{NFLV}/stats_player/stats_player_week_{y}.csv", timeout=180).read())
        k = pd.read_csv(f, low_memory=False, usecols=["player_id", "season_type", "fantasy_points_ppr", "passing_tds", "week"])
        k = k[k.season_type == "REG"]
        # 6-point passing TDs (nflverse scores 4): the league's QB scoring, and what the legacy QB buckets used
        k = k.assign(p=k.fantasy_points_ppr.fillna(0) + 2 * k.passing_tds.fillna(0)).groupby("player_id").agg(g=("week", "count"), p=("p", "sum"))
        for pid, r in k[k.g >= 8].iterrows():
            out.setdefault(pid, {})[y] = r.p / r.g
    return out


PBP = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_cfb_pbp/play_by_play_{y}.csv"
SACK_MIN = 2000          # a full FBS season has ~3,000+ sacks; fewer = play-by-play not marking them (use the fallback)


LOGGED = set()


def live_log(y, what, info):
    """(Dec 14, Gemini's Ask A) a live college season's inputs (this year and last, the ones refetched once a cached copy is
    over 6 days old): each file's fetch time and size, once per run, so two runs that disagree can be told apart from the log
    (JJ Kohl's rushing share came out 13.8 on GitHub and 13.5 here on the same day)."""
    if y < date.today().year - 1 or (y, what) in LOGGED:
        return
    LOGGED.add((y, what))
    f = os.path.join(CACHE, f"{what}_{y}.csv")
    when = datetime.fromtimestamp(os.path.getmtime(f), timezone.utc).strftime("%Y-%m-%d %H:%MZ") if os.path.exists(f) else "not cached"
    print(f"  college {y} {what}: fetched {when}, {info}")


def pbp_sacks(y):
    """ESPN play-by-play -> sacks per (game, passer): [game_id, athlete_id, sk, sky (yards, negative)], or None when the
    season's file is missing or doesn't mark sacks. Cached as a small CSV (the source file is ~0.5 GB)."""
    f = os.path.join(CACHE, f"sacks_{y}.csv")
    fresh = y >= date.today().year - 1
    if os.path.exists(f) and not (fresh and os.path.getmtime(f) < __import__("time").time() - 6 * 86400):
        d = pd.read_csv(f)
    else:
        big = os.path.join(CACHE, f"pbp_{y}.csv")
        try:
            os.makedirs(CACHE, exist_ok=True)
            with urllib.request.urlopen(PBP.format(y=y), timeout=900) as r, open(big, "wb") as o:
                while True:
                    b = r.read(1 << 22)
                    if not b:
                        break
                    o.write(b)
            parts = []
            for ch in pd.read_csv(big, low_memory=False, usecols=["game_id", "type.text", "passer_player_id", "yds_sacked"], chunksize=500000):
                k = ch[(ch["type.text"] == "Sack") & ch.passer_player_id.notna()]
                parts.append(k.groupby(["game_id", "passer_player_id"]).agg(sk=("yds_sacked", "size"), sky=("yds_sacked", "sum")).reset_index())
            d = pd.concat(parts).groupby(["game_id", "passer_player_id"], as_index=False)[["sk", "sky"]].sum().rename(columns={"passer_player_id": "athlete_id"})
            d.to_csv(f, index=False)
        except Exception as e:  # noqa: BLE001
            print(f"  play-by-play {y}: not available ({e}); sacks estimated")
            return None
        finally:
            if os.path.exists(big):
                os.remove(big)
    live_log(y, "sacks", f"{len(d)} rows, {int(d.sk.sum())} sacks")
    if d.sk.sum() < SACK_MIN:
        print(f"  play-by-play {y}: only {int(d.sk.sum())} sacks marked; sacks estimated")
        return None
    d["athlete_id"] = d.athlete_id.astype(float).astype(int)
    return d


def carry_share(pairs):
    """(name, draft season) -> final-season rushing-yard share (last college season with 6+ games; None without one)."""
    need = {}
    for nm, s in pairs:
        need.setdefault(int(s), []).append(nm)
    out = {}
    for s, names in need.items():
        PB, TB = [], []
        for y in range(s - 6, s):
            try:
                p = csv("espn_cfb_player_box", "player_box", y)
                tb = csv("espn_cfb_team_box", "team_box", y)[["completionAttempts", "rushingAttempts", "rushingYards", "team_id", "game_id", "season"]]
            except Exception as e:
                print(f"  college {y}: not available ({e}); skipped")
                continue
            live_log(y, "player_box", f"{len(p)} rows"); live_log(y, "team_box", f"{len(tb)} rows")
            PB.append(p[p.category.isin(["passing", "rushing"])][["athlete_id", "athlete_name", "team_id", "game_id", "season", "completions/passingAttempts", "rushingAttempts", "rushingYards"]])
            TB.append(tb)
        if not PB:
            continue
        PB, TB = pd.concat(PB), pd.concat(TB)
        PB["att"] = pd.to_numeric(PB["completions/passingAttempts"].astype(str).str.split("/").str[1], errors="coerce")
        PB["ra"] = pd.to_numeric(PB.rushingAttempts, errors="coerce")
        PB["ry"] = pd.to_numeric(PB.rushingYards, errors="coerce")
        TB["tra"] = pd.to_numeric(TB.rushingAttempts, errors="coerce")
        TB["try"] = pd.to_numeric(TB.rushingYards, errors="coerce")
        TB = TB[TB.tra.notna()]
        g = PB.groupby(["season", "athlete_id", "team_id", "game_id"]).agg(att=("att", "sum"), ra=("ra", "sum"), ry=("ry", "sum")).reset_index()
        # sacks (only the final season is used, but which season that is depends on the player: load each as needed)
        SK, ok = [], set()
        for y in sorted(g.season.unique()):
            if y < s - 2:
                continue
            d = pbp_sacks(int(y))
            if d is not None:
                SK.append(d); ok.add(int(y))
        SK = pd.concat(SK) if SK else pd.DataFrame(columns=["game_id", "athlete_id", "sk", "sky"])
        g["athlete_id"] = g.athlete_id.astype(int)
        g = g.merge(SK, on=["game_id", "athlete_id"], how="left").fillna({"sk": 0, "sky": 0})
        tsk = g.groupby(["game_id", "team_id"], as_index=False)[["sk", "sky"]].sum().rename(columns={"sk": "tsk", "sky": "tsky"})
        TB = TB.merge(tsk, on=["game_id", "team_id"], how="left").fillna({"tsk": 0, "tsky": 0})
        tg = TB.groupby(["season", "team_id"]).agg(tg=("game_id", "nunique"), tra=("tra", "sum"), tryd=("try", "sum"), tsky=("tsky", "sum")).reset_index()
        ps = g.groupby(["season", "athlete_id", "team_id"]).agg(games=("game_id", "nunique"), att=("att", "sum"), ra=("ra", "sum"), ry=("ry", "sum"), sky=("sky", "sum")).reset_index().merge(tg, on=["season", "team_id"])
        ps["nk"] = ps.athlete_id.map(PB.groupby("athlete_id").athlete_name.last().map(norm))
        for nm in names:
            q = ps[(ps.nk == norm(nm)) & (ps.att > 0)]
            if q.empty:
                continue
            # same name, several players: prefer one who played in the class's last college season (then the one
            # before), then the one who threw the most
            rec = q
            for y in (s - 1, s - 2):
                if (q.season == y).any():
                    rec = q[q.season == y]; break
            aid = q[q.athlete_id.isin(rec.athlete_id)].groupby("athlete_id").att.sum().idxmax()
            q6 = q[(q.athlete_id == aid) & (q.games >= 6)].sort_values("season")
            if q6.empty:   # no 6-game season: a cameo sample would invent a type, so leave it to the imputation
                continue
            f = q6.iloc[-1]
            if int(f.season) in ok:   # sacks out of his yards and his team's (sky is negative)
                ty = f.tryd - f.tsky
                out[(nm, s)] = float((f.ry - f.sky) / f.games / (ty / f.tg)) if ty > 0 else None
            else:                     # play-by-play without sacks: estimate from the sacks-in share
                out[(nm, s)] = float(0.795 * (f.ry / f.games / (f.tryd / f.tg)) + 0.079) if f.tryd > 0 else None
    return out


def ladder(hist):
    d = hist.copy()
    d["n"] = d.groupby("yr").pick.rank(method="first")
    m = d.groupby("n").pick.median()
    return [float(m[i]) for i in sorted(m.index) if (d.n == i).groupby(d.yr).any().sum() >= d.yr.nunique() / 2]


def main():
    today = date.today()
    lcs = seasons.last_finished(today)   # last completed NFL season
    settled_max = lcs - 2                                # three NFL seasons played (targets use Years 1-3)
    b2s_max = lcs - 2
    dp = draft_picks()
    w = dp[["name", "yr", "pick", "rd", "gsis"]].copy()
    hist = pd.read_csv(P("data", "qb-cs.csv"))
    w["cs"] = (w.name.map(norm) + "|" + w.yr.astype(str)).map(dict(zip(hist.name.map(norm) + "|" + hist.yr.astype(str), hist.cs)))
    miss = w[w.cs.isna() & (w.yr > hist.yr.max())]
    if len(miss):
        got = carry_share(list(zip(miss.name, miss.yr)))
        w.loc[miss.index, "cs"] = [got.get((n, int(y))) for n, y in zip(miss.name, miss.yr)]
    w["ep"], w["st"], w["bd"] = w.pick.astype(float), "", None
    w["class_rank"] = w.groupby("yr").pick.rank(method="first")
    board = json.load(open(P("data", "qb-board.json")))
    C = int(board["season"])
    drafted = json.load(open(P("draft_latest.json"))) if os.path.exists(P("draft_latest.json")) else {}
    phase = "dataset"
    if not (w.yr == C).any():
        picks = drafted.get("picks", {}) if int(drafted.get("season", 0)) == C else {}
        pp = sorted([(v["pick"], v.get("rd"), k.split("|")[0]) for k, v in picks.items() if k.endswith("|QB")])
        done = len(picks) >= 40
        phase = "final" if done else "projected"
        names = [r["name"] for r in board["players"]]
        rows = []
        if done:
            byk = {norm(x): x for x in names}
            for i, (p, rd, k) in enumerate(pp):
                rows.append(dict(name=byk.get(k, k.title()), pick=p, rd=rd, ep=float(p), class_rank=i + 1, bd=None))
        else:
            lad = ladder(w[w.yr <= settled_max])
            ranked = sorted([r for r in board["players"] if r.get("rank")], key=lambda r: r["rank"])
            rest = [r for r in board["players"] if not r.get("rank")]
            prev = 0
            cr = class_ranks(ranked, rest)   # (Dec 9 audit PD-01) the board's position rank, not the count of our rows
            for i, r in enumerate(ranked + rest):
                ep = float(r["rank"]) if r.get("rank") else max(lad[i] if i < len(lad) else UNDRAFTED, prev + 1)
                ep = min(ep, UNDRAFTED); prev = ep
                rows.append(dict(name=r["name"], pick=None, rd=None, ep=ep, class_rank=cr[i], bd=r.get("rank")))
        cs = carry_share([(r["name"], C) for r in rows])
        for r in rows:
            r.update(yr=C, cs=cs.get((r["name"], C)), gsis=None, st="final" if done else "proj")
        w = pd.concat([w, pd.DataFrame(rows)], ignore_index=True)
    # outcomes
    NS = nfl_seasons(lcs)
    def outc(g, y):
        s = NS.get(g, {}) if isinstance(g, str) else {}
        first3 = sorted([s.get(y + i, 0.0) for i in range(3)], reverse=True)
        y3 = [v for k, v in s.items() if y <= k <= y + 2]   # Years 1-3: the window the odds predict
        at = lambda marks: [sum(1 for v in s.values() if v >= t - 1e-9) for t in marks]
        return at(MARKS), (first3[0] + first3[1]) / 2, max(y3) if y3 else 0.0, at(MARKS2)
    oc = [outc(g, int(y)) for g, y in zip(w.gsis, w.yr)]
    w["sc6"] = [o[0] for o in oc]
    w["sc2"] = [o[3] for o in oc]
    settled = (w.yr <= settled_max).values
    w["b2s"] = np.where(w.yr <= b2s_max, [o[1] for o in oc], np.nan)
    best = np.array([o[2] for o in oc])
    # (Dec 11, patch 122; owner on R29-02) at or above the mark, the same as the chart's season counts: "20+" includes
    # exactly 20.0 (a hair of slack for float sums)
    w["up"] = np.where(settled, (best >= HEAD - 1e-9).astype(float), np.nan)
    w["safe"] = np.where(settled, (best >= SECOND - 1e-9).astype(float), np.nan)
    w["el"] = np.where(settled, (best >= ELITE - 1e-9).astype(float), np.nan)
    w["log_pick"] = np.log(w.ep.astype(float))
    w = w.reset_index(drop=True)
    X = w[["log_pick", "cs"]].astype(float).values
    yrs = w.yr.values.astype(int)
    settled = w.up.notna().values
    ys = [w.up.values.astype(float), w.safe.values.astype(float), w.el.values.astype(float)]
    ph, p2, pe = np.full(len(w), np.nan), np.full(len(w), np.nan), np.full(len(w), np.nan)
    def fitp(tr, te, y):
        med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
        # C 0.3: NUMBERS.md N49 (R27)
        lr = LogisticRegression(C=0.3, max_iter=2000).fit((Xf[tr] - mu) / sd, y[tr].astype(int))
        return lr.predict_proba((Xf[te] - mu) / sd)[:, 1] * 100, lr, (med, mu, sd)
    for yr in sorted(set(yrs[settled])):   # leave one draft class out
        te = settled & (yrs == yr); tr = settled & (yrs != yr)
        ph[te], p2[te], pe[te] = fitp(tr, te, ys[0])[0], fitp(tr, te, ys[1])[0], fitp(tr, te, ys[2])[0]
    U = ~settled
    tgt = U if U.any() else settled
    a, m, s = fitp(settled, tgt, ys[0]); b, m2, _ = fitp(settled, tgt, ys[1])
    c = fitp(settled, tgt, ys[2])[0]
    if U.any():
        ph[U], p2[U], pe[U] = a, b, c
    w["ph"], w["p2"], w["pe"] = ph, p2, pe
    w["oof"] = settled.astype(int)
    w.loc[settled, "st"] = "oof"
    w.loc[U & (w.st.fillna("") == ""), "st"] = "fit"
    pend = (w.st == "proj") & w.bd.isna()   # no big-board rank: no odds or tier until one is added
    w.loc[pend, ["ph", "p2", "pe"]] = np.nan
    w["tier"] = w.ph.map(lambda p: None if pd.isna(p) else next((t["name"] for t in QB_TIERS if p >= t["min"]), "Longshot"))
    w["ty"] = w.cs.map(qtype)
    w = w.sort_values(["yr", "ep", "class_rank"], na_position="last")
    assert not w.duplicated(["name", "yr"]).any()
    r1 = lambda v: None if pd.isna(v) else round(float(v), 1)
    ri = lambda v: None if pd.isna(v) else int(v)
    rows = [[r.name, int(r.yr), ri(r.pick), ri(r.rd), ri(r.class_rank), ri(r.ep), r1(r.cs * 100) if not pd.isna(r.cs) else None, r.ty if isinstance(r.ty, str) else None, r1(r.ph), r1(r.p2), r.tier if isinstance(r.tier, str) else None,
             r1(r.b2s), ri(r.up), ri(r.safe), int(r.oof), r.st, ri(r.bd), r.sc6, None, None, r1(r.pe), r.sc2] for r in w.itertuples()]
    out = dict(version=f"qb-v1 {today.isoformat()}", pos="QB", head=HEAD, second=SECOND, elite=ELITE, marks=MARKS, b2m=MARKS, tep=False, last_b2s=int(b2s_max), window="Years 1-3", lcs=int(lcs), scoring="6-pt passing TDs",
               model=dict(cols=["log_pick", "rush_yard_share"], up=dict(coef=np.round(m.coef_[0], 4).tolist(), intercept=round(float(m.intercept_[0]), 4)),
                          safe=dict(coef=np.round(m2.coef_[0], 4).tolist(), intercept=round(float(m2.intercept_[0]), 4)),
                          mu=np.round(s[1], 4).tolist(), sd=np.round(s[2], 4).tolist(), impute=np.round(s[0], 4).tolist(),
                          types="Konami 25%+ rushing-yard share, Scramble 12-25%, Pocket under 12%",
                          note="L2 logistic (C 0.3) per target on standardized inputs; refit on every run"),
               current=dict(season=C, phase=phase, board=board.get("updated"), source=board.get("source")),
               tiers=QB_TIERS, fields=FIELDS, rows=rows)
    new = json.dumps(out, separators=(",", ":"), allow_nan=False)   # a NaN would break the page's JSON parse
    f = P("data", "predraft-qb.json")
    old = open(f).read() if os.path.exists(f) else ""
    strip = lambda x: re.sub(r'"version":"[^"]*",', "", x)
    if strip(old) == strip(new):
        print("QB: no change."); return
    open(f, "w").write(new)
    cur = w[w.yr == C].sort_values("ph", ascending=False)
    graded = cur[cur.ph.notna()]
    print(f"QB: wrote {len(rows)} rows; class {C} {phase}: {len(graded)} graded, {int(cur.ph.isna().sum())} waiting for a board rank" + (": " + ", ".join(f"{r.name} {r.ph:.0f}%" for r in graded.head(6).itertuples()) if len(graded) else ""))


if __name__ == "__main__":
    main()
