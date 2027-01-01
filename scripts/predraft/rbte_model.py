"""RB and TE Prospect Models -> data/predraft-rb.json, data/predraft-te.json (Profile Buckets page).

RB: ridge (alpha 5) on log(draft pick) + final-season reception share + nf_d3, fit to log(1 + best two-year PPG
    average in Years 1-3); the score is turned into P(15+) and P(12+) (a 15+ / 12+ season at any point, the dataset's
    up / safe) with a 1-feature logistic fit on held-out scores. nf_d3 (Dec 9 2026, owner's call after Fable's lab) =
    no Combine forty on file (no_forty) AND a Day 3 pick (after pick 105). Day 3 only: an early pick who skipped the
    forty (Jacobs, Najee Harris, Mixon, Jeanty) isn't marked down. Held out by class: 15+ AUC 0.796 -> 0.817, 12+
    0.790 -> 0.812; trained on earlier classes only (2015-24): 0.799 -> 0.824 and 0.823 -> 0.848; better or equal in
    every class; 200 random Day 3 flags beat it 1 time in 200 (scripts/backtests/rb_no_forty.py). Before a class's
    Combine the flag is its expected value for his pick (see build()).
TE (v2, Dec 2026): direct L2 logistic per target, 1.5 TEP: P(12+) on log(pick) + lbs over 258; P(17+) adds final-season
    receiving-yard share capped at 22% (see TE_HEAVY below).
Drafted players only. Settled classes get leave-one-draft-class-out odds (every rate on the page is out-of-sample);
newer classes use the full fit. Tiers by the headline odds: Blue Chip 70+, Cornerstone 40-70, Contributor 20-40,
Upside 10-20, Longshot under 10 (same as the WR model). TE: four tiers (smaller sample): Blue Chip 50+,
Cornerstone 25-50, Upside 10-25, Longshot under 10.

Reception share = his receptions per game / his team's completions per game, in his last college season with 6+
games (else the one before). History: data/rb-rs.csv. Current class: ESPN box scores (sportsdataverse releases).

Current class (data/rb-board.json, data/te-board.json):
  before the draft: projected pick = the overall consensus big-board rank; a player without one gets the historical
                    median pick of the Nth player drafted at his position (N = his spot on the board, kept below the
                    ranked players). Never positional rank as a pick.
  after the draft:  real picks from draft_latest.json (40+ picks = draft done); grades final, undrafted drop off.
"""
import json, math, os, re, sys, urllib.request
from datetime import date
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mended, seasons  # noqa: E402
from wr_model import P, CACHE, NFLV, model_facts, norm, csv, class_ranks  # noqa: E402

TIERS = model_facts.tiers("one", "prospect", "RB")   # backs: the same lines as receivers'

# TE: four tiers (smaller sample), cut on P(12+) (NUMBERS.md N53, no source, R30)
TE_TIERS = model_facts.tiers("one", "prospect", "TE")
_F = model_facts.facts("one", "prospect")

CFG = {
    "RB": dict(cols=["log_pick", "rs", "nf_d3"], head=("up", _F["RB"]["hit"]), second=("safe", _F["RB"]["second"]), marks=_F["RB"]["marks"], b2m=_F["RB"]["b2m"], tep=False),
    "TE": dict(cols=["log_pick"], head=("safe", _F["TE"]["hit"]), second=("up", _F["TE"]["second"]), marks=_F["TE"]["marks"], b2m=_F["TE"]["b2m"], tep=True),
}
# TE odds (Dec 4 2026): direct L2 logistic per target instead of the ridge-on-best-2yr setup.
#   P(12+) = log(pick) + heavy;  P(17+) = log(pick) + heavy + receiving-yard share capped at 22%.
#   heavy = pounds over 258 (in-line blockers); share = final college season's share of team receiving yards.
# LOSO on 195 TEs (2011-24): 12+ AUC 0.857 vs pick 0.840 (log loss better in 94% of class bootstraps); 17+ AUC 0.801
# vs 0.718 (log loss better 100%); ranked probability score over <8 / 8-12 / 12-17 / 17+ better 91%. Tested and
# dropped: linear share for 12+, ratio to team WR1, 1.5 TEP fantasy share, consistency, gadget carries, vertical
# floor, play-by-play first-down / 3rd-down / 15+ yd / between-20s / EPA shares, RAS, HaSS and pick-by-production interactions.
TE_HEAVY, TE_CAP, TE_C = 258, 0.22, 0.3   # NUMBERS.md N55 (258 lbs, 22% cap; R31) and N49 (C)
FIELDS = ["n", "yr", "pk", "rd", "rk", "ep", "rs", "ph", "p2", "tier", "b2s", "up", "safe", "oof", "st", "bd", "sc6", "ht", "wt", "ms", "nf", "sc2"]   # nf: no Combine forty (1), ran one (0), not known yet (null); sc2: sc6 at Prospects 2.0's marks (site_two.py)
UNDRAFTED = 262   # stand-in pick: the largest draft since 2000 (2003, 2022); NUMBERS.md P16
D3_FROM = 105   # RB no-forty input: Day 3 picks only (after pick 105, the end of Round 3); NUMBERS.md N54
D3_RAMP = (90, 120)   # (Dec 10 audit R15-03) a projected pick (class not drafted yet): the cut fades in over picks 90-120; NUMBERS.md N54, no source (R31)


def season_counts(first, last, marks, tep):
    """gsis_id -> seasons at or above each PPG mark (REG season, 8+ games; TE scored 1.5 TEP). At or above since
    Dec 11 (patch 122, owner on R29-02: "15+" includes exactly 15.0)."""
    out = {}
    for y in range(first, last + 1):
        f = os.path.join(CACHE, f"stats_player_week_{y}.csv")
        if not os.path.exists(f):
            os.makedirs(CACHE, exist_ok=True)
            open(f, "wb").write(urllib.request.urlopen(f"{NFLV}/stats_player/stats_player_week_{y}.csv", timeout=180).read())
        k = pd.read_csv(f, low_memory=False, usecols=["player_id", "season_type", "fantasy_points_ppr", "receptions", "week"])
        k = k[k.season_type == "REG"]
        k["pts"] = k.fantasy_points_ppr.fillna(0) + (0.5 * k.receptions.fillna(0) if tep else 0)
        k = k.groupby("player_id").agg(g=("week", "count"), p=("pts", "sum"))
        k = k[k.g >= 8]
        for pid, v in (k.p / k.g).items():
            c = out.setdefault(pid, [0] * len(marks))
            for i, t in enumerate(marks):
                c[i] += int(v >= t - 1e-9)
    return out


def rec_share_current(season, names):
    """Final-season (6+ games) reception share for board players, seasons season-6 .. season-1."""
    PB, TB = [], []
    for y in range(season - 6, season):
        try:   # a season not published yet (board rolled over before it was played): skip it
            p = csv("espn_cfb_player_box", "player_box", y)
            tb = csv("espn_cfb_team_box", "team_box", y)[["completionAttempts", "team_id", "game_id", "season"]]
        except Exception as e:
            print(f"  college {y}: not available ({e}); skipped")
            continue
        p = p[p.category.isin(["receiving", "rushing"])][["athlete_id", "athlete_name", "team_id", "game_id", "season", "receptions", "receivingYards", "rushingYards"]]
        PB.append(p)
        TB.append(tb)
    if not PB:
        return {n: None for n in names}
    PB, TB = pd.concat(PB), pd.concat(TB)
    for c in ("receptions", "receivingYards", "rushingYards"):
        PB[c] = pd.to_numeric(PB[c], errors="coerce").fillna(0)
    TB["cmp"] = pd.to_numeric(TB.completionAttempts.astype(str).str.split("/").str[0], errors="coerce")
    TB = TB[TB.cmp.notna()]   # an unreadable box score would count the game but not its completions
    tg = TB.groupby(["season", "team_id"]).agg(t_games=("game_id", "nunique"), t_cmp=("cmp", "sum")).reset_index()
    g = PB.groupby(["season", "athlete_id", "team_id", "game_id"]).agg(rec=("receptions", "sum"), yds=("receivingYards", "sum"), ry=("rushingYards", "sum")).reset_index()
    ps = g.groupby(["season", "athlete_id", "team_id"]).agg(games=("game_id", "nunique"), rec=("rec", "sum"), yds=("yds", "sum"), ry=("ry", "sum")).reset_index().merge(tg, on=["season", "team_id"])
    ps["nk"] = ps.athlete_id.map(PB.groupby("athlete_id").athlete_name.last().map(norm))
    out = {}
    for nm in names:
        q = ps[ps.nk.isin(mended.spellings(nm))]      # nicknames both ways
        if q.empty:
            out[nm] = None
            continue
        # Same name, several players: prefer one who played in the class's last college season (then the one
        # before), then the most rushing yards (it's an RB), then the most scrimmage yards.
        rec = q
        for y in (season - 1, season - 2):
            if (q.season == y).any():
                rec = q[q.season == y]; break
        if (rec.ry > 0).any():   # a same-name WR who played that season shouldn't beat the RB
            rec = rec[rec.ry > 0]
        cand = q[q.athlete_id.isin(rec.athlete_id)]
        aid = cand.groupby("athlete_id").agg(ry=("ry", "sum"), v=("yds", "sum")).assign(v=lambda x: x.ry + x.v).sort_values(["ry", "v"], ascending=False).index[0]
        q = q[(q.athlete_id == aid) & (q.games >= 6) & (q.t_cmp > 0)].sort_values("season")
        out[nm] = None if q.empty else float((q.rec / q.games / (q.t_cmp / q.t_games)).iloc[-1])
    return out


def te_yard_share(season, names):
    """TE elite signal: final-season (6+ games) share of his team's receiving yards, seasons season-6 .. season-1.
    Shown on the page beside the odds, not in them: 2011-24 TEs at 20%+ reached 17+ PPG 11% of the time, 15-20% 5%,
    under 15% 0 of 71 (every 17+ TE had 17%+). Tested as a model input: no gain at 12+ (AUC 0.830 vs pick 0.840),
    17+ AUC 0.786 vs 0.718 but on 10 elite TEs, so it stays a displayed signal."""
    PB = []
    for y in range(season - 6, season):
        try:
            p = csv("espn_cfb_player_box", "player_box", y)
        except Exception as e:  # noqa: BLE001
            print(f"  college {y}: not available ({e}); skipped")
            continue
        PB.append(p[p.category == "receiving"][["athlete_id", "athlete_name", "team_id", "game_id", "season", "receivingYards"]])
    if not PB:
        return {n: None for n in names}
    PB = pd.concat(PB)
    PB["yds"] = pd.to_numeric(PB.receivingYards, errors="coerce").fillna(0)
    tm = PB.groupby(["season", "team_id"]).agg(t_games=("game_id", "nunique"), t_yds=("yds", "sum")).reset_index()
    ps = PB.groupby(["season", "athlete_id", "team_id"]).agg(games=("game_id", "nunique"), yds=("yds", "sum")).reset_index().merge(tm, on=["season", "team_id"])
    ps["nk"] = ps.athlete_id.map(PB.groupby("athlete_id").athlete_name.last().map(norm))
    out = {}
    for nm in names:
        q = ps[ps.nk.isin(mended.spellings(nm))]
        rec = q
        for y in (season - 1, season - 2):   # same name, several players: the one who played most recently, then most yards
            if (q.season == y).any():
                rec = q[q.season == y]; break
        if rec.empty:
            out[nm] = None
            continue
        aid = q[q.athlete_id.isin(rec.athlete_id)].groupby("athlete_id").yds.sum().idxmax()
        q = q[(q.athlete_id == aid) & (q.games >= 6) & (q.t_yds > 0)].sort_values("season")
        out[nm] = None if q.empty else float((q.yds / q.games / (q.t_yds / q.t_games)).iloc[-1])
    return out


def combine_forty(season, names):
    """(Dec 9 2026, RB no-forty input) 1 = no Combine forty for him, 0 = ran one, for a class the dataset doesn't have yet.
    Until the season's RBs have plainly run it returns nothing, and build() fills each RB with the flag's expected value
    for his pick (model.nf, a logistic of no_forty on log pick from settled classes), so a class isn't marked down early.
    "Plainly run" (Dec 10 audit R15-04): 10+ RB / FB forties in nflverse's combine file and at least 40% of its RB / FB
    rows (2016-26: 10-42 forties, 48-100% of rows), so an invite list or a part-posted RB day returns nothing. From
    February to April the file is re-downloaded daily (6 days otherwise), so a part-posted file can't sit in the cache.
    The count uses RB / FB rows only; but a board RB with a forty listed at another position (a WR / ATH listing) counts
    as having run, because a wrong "no forty" cuts his odds far more than a namesake's forty lifts them, and each such
    match is printed. Nicknames (sync_boards.ALIAS) match both ways. Every board RB it marks "no forty" is printed."""
    try:
        f = os.path.join(CACHE, "combine.csv")
        max_age = (1 if date.today().month in (2, 3, 4) else 6) * 86400   # Combine season: daily (R15-04)
        if not os.path.exists(f) or os.path.getmtime(f) < __import__("time").time() - max_age:
            os.makedirs(CACHE, exist_ok=True)
            open(f, "wb").write(urllib.request.urlopen(f"{NFLV}/combine/combine.csv", timeout=180).read())
        c = pd.read_csv(f, low_memory=False)
        c = c[c.season == season]
        c40 = pd.to_numeric(c.forty, errors="coerce").notna().values
        rb = c.pos.isin(["RB", "FB"]).values   # some backs are listed FB at the Combine
        ran = {norm(n) for n in c.player_name[rb & c40]}
        if len(ran) < 10 or len(ran) < 0.4 * rb.sum():   # (patch 93 review, R15-04) not all the RBs have run yet
            if len(c):
                print(f"  combine {season}: {len(ran)} RB forties of {int(rb.sum())} RB rows; waiting (expected values stay)")
            return {}
        other = {norm(n): p for n, p in zip(c.player_name[~rb & c40], c.pos[~rb & c40])}
        try:
            from sync_boards import ALIAS   # what the big board calls him -> what our files call him
            ran |= {b for a, b in ALIAS.items() if a in ran} | {a for a, b in ALIAS.items() if b in ran}
        except Exception:  # noqa: BLE001
            pass
        out, via, flagged = {}, [], []
        for n in names:
            k = norm(n)
            if k in ran:
                out[n] = 0
            elif k in other:
                out[n] = 0; via.append(f"{n} ({other[k]})")
            else:
                out[n] = 1; flagged.append(n)
        print(f"  combine {season}: {len(ran)} RB forties; no forty for {len(flagged)} board RBs: " + ", ".join(flagged[:40]))
        if via:
            print("  combine: counted as running from another position's row (check these are the same player): " + ", ".join(via))
        return out
    except Exception as e:  # noqa: BLE001
        print(f"  combine {season}: not available ({e})")
        return {}


def combine_wt(season, names):
    """Combine weight for a class's TEs (nflverse combine file), for players the dataset doesn't have yet."""
    try:
        f = os.path.join(CACHE, "combine.csv")
        if not os.path.exists(f) or os.path.getmtime(f) < __import__("time").time() - 6 * 86400:
            os.makedirs(CACHE, exist_ok=True)
            open(f, "wb").write(urllib.request.urlopen(f"{NFLV}/combine/combine.csv", timeout=180).read())
        c = pd.read_csv(f, low_memory=False)
        c = c[(c.pos == "TE") & (c.season == season)]
        m = dict(zip(c.player_name.map(norm), pd.to_numeric(c.wt, errors="coerce")))
        return {n: m.get(norm(n)) for n in names}
    except Exception as e:  # noqa: BLE001
        print(f"  combine {season}: not available ({e})")
        return {}


def te_odds(w, settled, yrs):
    """TE P(12+) and P(17+): leave-one-class-out for settled classes, full fit for the rest."""
    wt = w.wt.astype(float)
    heavy = (wt - TE_HEAVY).clip(lower=0).values            # missing weight -> imputed below (median: not heavy)
    cap = w.ms.astype(float).clip(upper=TE_CAP).values
    X12 = np.column_stack([w.log_pick.values, heavy]); X17 = np.column_stack([w.log_pick.values, heavy, cap])
    y12, y17 = w.safe.astype(float).values, w.up.astype(float).values
    def fitp(X, y, tr, te):
        med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
        lr = LogisticRegression(C=TE_C, max_iter=2000).fit((Xf[tr] - mu) / sd, y[tr].astype(int))
        lr.scale_ = (mu, sd, med)   # (Dec 14, Gemini Prospects audit) kept so calib below can carry this fit's own scaling
        return lr.predict_proba((Xf[te] - mu) / sd)[:, 1] * 100, lr
    p12, p17 = np.full(len(w), np.nan), np.full(len(w), np.nan)
    for yr in sorted(set(yrs[settled])):
        te = settled & (yrs == yr); tr = settled & (yrs != yr)
        p12[te] = fitp(X12, y12, tr, te)[0]; p17[te] = fitp(X17, y17, tr, te)[0]
    U = ~settled
    a, m12 = fitp(X12, y12, settled, U if U.any() else settled)
    b, m17 = fitp(X17, y17, settled, U if U.any() else settled)
    if U.any():
        p12[U], p17[U] = a, b
    p17 = np.minimum(p17, p12)   # 17+ can't be likelier than 12+
    # (Dec 14, Gemini Prospects audit) each fit's own scaling (mu, sd) and missing-value fill (impute = the training
    # median) go in calib with its coefficients. The out["model"] mu / sd belong to the ridge fit (b2s-known rows only),
    # not these, so before this the Prospects page had to back two offsets out of rows the file had already scored.
    # With these it recalculates an edited pick exactly, imputes a missing yard share as this fit does, and can rescale
    # a TE over 258 lb. Output fields only: the fits and the file's odds are unchanged.
    sc = lambda m: {k: np.round(v, 4).tolist() for k, v in zip(("mu", "sd", "impute"), m.scale_)}
    cal = [dict(target="12+", cols=["log_pick", f"lbs_over_{TE_HEAVY}"], coef=np.round(m12.coef_[0], 4).tolist(), intercept=round(float(m12.intercept_[0]), 4), **sc(m12)),
           dict(target="17+", cols=["log_pick", f"lbs_over_{TE_HEAVY}", f"rec_yd_share_cap_{TE_CAP}"], coef=np.round(m17.coef_[0], 4).tolist(), intercept=round(float(m17.intercept_[0]), 4), **sc(m17))]
    return p12, p17, cal


def pick_ladder(ds, pos):
    """Median overall pick of the Nth player drafted at the position (settled classes)."""
    d = ds[(ds.pos == pos) & ds.pick.notna()].copy()
    d["n"] = d.groupby("yr").pick.rank(method="first")
    m = d.groupby("n").pick.median()
    return [float(m[i]) for i in sorted(m.index) if (d.n == i).groupby(d.yr).any().sum() >= len(d.yr.unique()) / 2]


def zfit(X):
    med = np.nanmedian(X, 0)
    Xf = np.where(np.isnan(X), med, X)
    mu, sd = Xf.mean(0), Xf.std(0) + 1e-9
    return med, mu, sd


def zapp(X, s):
    med, mu, sd = s
    return (np.where(np.isnan(X), med, X) - mu) / sd


def scores(X, b2, yrs, train, test):
    """Ridge on b2-known training rows -> scores for test rows."""
    k = train & ~np.isnan(b2)
    s = zfit(X[k])
    # ridge alpha 5: NUMBERS.md N49 (R27)
    m = Ridge(alpha=5).fit(zapp(X[k], s), b2[k])
    return m.predict(zapp(X[test], s)), m, s


def calibrated(X, b2, yrs, ys, train, test):
    """Held-out-class ridge scores inside the training classes -> logistic for each target -> odds for test rows."""
    inner = np.full(len(X), np.nan)
    for y2 in sorted(set(yrs[train])):
        inner[train & (yrs == y2)] = scores(X, b2, yrs, train & (yrs != y2), train & (yrs == y2))[0]
    st, m, s = scores(X, b2, yrs, train, test)
    out, cal = [], []
    for y in ys:
        k = train & ~np.isnan(y)
        lr = LogisticRegression(C=1.0).fit(inner[k].reshape(-1, 1), y[k].astype(int))
        out.append(lr.predict_proba(st.reshape(-1, 1))[:, 1] * 100)
        cal.append(dict(coef=round(float(lr.coef_[0][0]), 4), intercept=round(float(lr.intercept_[0]), 4)))
    return out, m, s, cal


def build(pos, ds, drafted):
    cfg = CFG[pos]
    w = ds[(ds.pos == pos) & ds.pick.notna()].copy()
    w["rs"] = np.nan
    if "rs" in cfg["cols"]:
        rsh = pd.read_csv(P("data", "rb-rs.csv"))
        w["rs"] = (w.name.map(norm) + "|" + w.yr.astype(int).astype(str)).map(dict(zip(rsh.name.map(norm) + "|" + rsh.yr.astype(str), rsh.rs)))
    if "rs" in cfg["cols"]:   # classes newer than data/rb-rs.csv (e.g. added by the May rebuild): from box scores
        for y in sorted(set(w[w.rs.isna() & (w.yr > rsh.yr.max())].yr.astype(int))):
            got = rec_share_current(y, list(w[w.yr == y].name))
            w.loc[w.yr == y, "rs"] = w[w.yr == y].name.map(got)
    w["ms"] = np.nan
    if pos == "TE":   # elite signal (display only): history file, then box scores for newer classes
        msh = pd.read_csv(P("data", "te-ms.csv"))
        w["ms"] = (w.name.map(norm) + "|" + w.yr.astype(int).astype(str)).map(dict(zip(msh.name.map(norm) + "|" + msh.yr.astype(str), msh.ms)))
        for y in sorted(set(w[w.ms.isna() & (w.yr > msh.yr.max())].yr.astype(int))):
            got = te_yard_share(y, list(w[w.yr == y].name))
            w.loc[w.yr == y, "ms"] = w[w.yr == y].name.map(got)
    w["st"], w["bd"], w["ep"] = "", None, w.pick
    w["class_rank"] = w.groupby("yr").pick.rank(method="first")
    board = json.load(open(P("data", f"{pos.lower()}-board.json")))
    C = int(board["season"])
    phase = "dataset"
    if not (w.yr == C).any():
        picks = drafted.get("picks", {}) if int(drafted.get("season", 0)) == C else {}
        pp = sorted([(v["pick"], v.get("rd"), k.split("|")[0]) for k, v in picks.items() if k.endswith("|" + pos)])
        done = len(picks) >= 40
        phase = "final" if done else "projected"
        names = [r["name"] for r in board["players"]]
        rows = []
        if done:
            byk = {norm(x): x for x in names}
            for i, (p, rd, k) in enumerate(pp):
                rows.append(dict(name=byk.get(k, k.title()), pick=p, rd=rd, ep=p, class_rank=i + 1, bd=None))
        else:
            lad = pick_ladder(ds[ds.up.notna()], pos)
            ranked = sorted([r for r in board["players"] if r.get("rank")], key=lambda r: r["rank"])
            rest = [r for r in board["players"] if not r.get("rank")]
            prev = 0
            cr = class_ranks(ranked, rest)   # (Dec 9 audit PD-01) the board's position rank, not the count of our rows
            for i, r in enumerate(ranked + rest):
                ep = float(r["rank"]) if r.get("rank") else max(lad[i] if i < len(lad) else UNDRAFTED, prev + 1)
                ep = min(ep, UNDRAFTED); prev = ep
                rows.append(dict(name=r["name"], pick=None, rd=None, ep=ep, class_rank=cr[i], bd=r.get("rank")))
        rs = rec_share_current(C, [r["name"] for r in rows]) if "rs" in cfg["cols"] else {}
        ms = te_yard_share(C, [r["name"] for r in rows]) if pos == "TE" else {}
        cw = combine_wt(C, [r["name"] for r in rows]) if pos == "TE" else {}
        cf = combine_forty(C, [r["name"] for r in rows]) if "nf_d3" in cfg["cols"] else {}
        for r in rows:
            r.update(pos=pos, yr=C, rs=rs.get(r["name"]), ms=ms.get(r["name"]), wt=cw.get(r["name"]), no_forty=cf.get(r["name"], np.nan), up=np.nan, safe=np.nan, b2s=np.nan, st="final" if done else "proj")
        w = pd.concat([w, pd.DataFrame(rows)], ignore_index=True)
    w["log_pick"] = np.log(w.ep.astype(float))
    w = w.reset_index(drop=True)
    nf_fit = None
    if "nf_d3" in cfg["cols"]:
        # (Dec 9 2026) a class whose Combine hasn't happened yet: no_forty isn't known, so it gets its expected value
        # for his pick (a logistic of the flag on log(pick) over the settled RBs: about 2% at pick 15, 30% at pick 200),
        # not the median (0, "ran"), which would lift every unknown Day 3 RB as if he'd been invited
        unk = w.no_forty.isna().values
        if unk.any():
            kn = w.up.notna().values & ~unk
            lr_nf = LogisticRegression(C=1.0).fit(w.loc[kn, ["log_pick"]].values, w.loc[kn, "no_forty"].astype(int).values)
            w.loc[unk, "no_forty"] = lr_nf.predict_proba(w.loc[unk, ["log_pick"]].values)[:, 1]
            nf_fit = dict(coef=round(float(lr_nf.coef_[0][0]), 4), intercept=round(float(lr_nf.intercept_[0]), 4))
    if "nf_d3" in cfg["cols"]:
        # drafted players: Day 3 or not (pick > 105). A projected pick is a guess that moves a few spots a week, so the
        # cut fades in over picks 90-120 instead of switching on between 105 and 106 (2.6 points at that step)
        d3 = (w.ep.astype(float) > D3_FROM).astype(float)
        proj = w.pick.isna().values & w.ep.notna().values
        d3[proj] = ((w.ep[proj].astype(float) - D3_RAMP[0]) / (D3_RAMP[1] - D3_RAMP[0])).clip(0, 1)
        w["nf_d3"] = w.no_forty.astype(float) * d3
    X = w[cfg["cols"]].astype(float).values
    b2 = np.where(w.yr <= w[w.b2s.notna()].yr.max(), np.log1p(w.b2s.fillna(0)), np.nan) if w.b2s.notna().any() else np.full(len(w), np.nan)
    b2 = np.where(w.up.notna(), b2, np.nan)
    yrs = w.yr.values.astype(int)
    settled = w.up.notna().values
    ys = [w[cfg["head"][0]].astype(float).values, w[cfg["second"][0]].astype(float).values]
    ph, p2 = np.full(len(w), np.nan), np.full(len(w), np.nan)
    for yr in sorted(set(yrs[settled])):
        te = settled & (yrs == yr)
        (a, b), _, _, _ = calibrated(X, b2, yrs, ys, settled & (yrs != yr), te)
        ph[te], p2[te] = a, b
    U = ~settled
    if U.any():
        (a, b), m, s, cal = calibrated(X, b2, yrs, ys, settled, U)
        ph[U], p2[U] = a, b
    else:
        _, m, s, cal = calibrated(X, b2, yrs, ys, settled, settled)
    if pos == "TE":   # direct logistic with weight (and capped receiving share for 17+): see TE_HEAVY above
        if w.wt.isna().any():   # classes the dataset doesn't cover yet: combine weights
            for y in sorted(set(w[w.wt.isna()].yr.astype(int))):
                cw = combine_wt(y, list(w[(w.yr == y) & w.wt.isna()].name))
                idx = w.index[(w.yr == y) & w.wt.isna()]
                w.loc[idx, "wt"] = w.loc[idx, "name"].map(cw)
        ph, p2, cal = te_odds(w, settled, yrs)
    w["ph"], w["p2"] = ph, p2
    w["oof"] = settled.astype(int)
    w.loc[settled, "st"] = "oof"
    w.loc[U & (w.st.fillna("") == ""), "st"] = "fit"
    lcs = seasons.last_finished(date.today())
    SC = season_counts(2011, lcs, cfg["marks"], cfg["tep"])
    w["sc6"] = [SC.get(g, [0] * 6) if isinstance(g, str) else [0] * 6 for g in w.gsis]
    S2 = season_counts(2011, lcs, model_facts.facts("two", "prospect")[pos]["marks"], cfg["tep"])   # the same seasons at 2.0's marks: backs 14, tight ends 14 and 16
    w["sc2"] = [S2.get(g, [0] * 6) if isinstance(g, str) else [0] * 6 for g in w.gsis]
    TT = TE_TIERS if pos == "TE" else TIERS
    pend = (w.st == "proj") & w.bd.isna()   # no big-board rank: no odds or tier until one is added
    w.loc[pend, ["ph", "p2"]] = np.nan
    w["tier"] = w.ph.map(lambda p: None if pd.isna(p) else next((t["name"] for t in TT if p >= t["min"]), "Longshot"))
    w = w.sort_values(["yr", "ep", "class_rank"], na_position="last")
    assert not w.duplicated(["name", "yr"]).any()
    r1 = lambda v: None if pd.isna(v) else round(float(v), 1)
    ri = lambda v: None if pd.isna(v) else int(v)
    last_b2s = int(w[w.b2s.notna()].yr.max()) if w.b2s.notna().any() else None
    rows = [[r.name, int(r.yr), ri(r.pick), ri(r.rd), ri(r.class_rank), ri(r.ep), r1(r.rs * 100) if not pd.isna(r.rs) else None, r1(r.ph), r1(r.p2), r.tier if isinstance(r.tier, str) else None,
             r1(r.b2s) if last_b2s and r.yr <= last_b2s else None, ri(r.up), ri(r.safe), int(r.oof), r.st, ri(r.bd), r.sc6, ri(r.ht), ri(r.wt), None if pd.isna(r.ms) else round(float(r.ms), 4), None if pd.isna(r.no_forty) or r.no_forty not in (0, 1) else int(r.no_forty), r.sc2] for r in w.itertuples()]
    out = dict(version=f"{pos.lower()}-{'v2' if pos == 'TE' else 'v1'} {date.today().isoformat()}", pos=pos,
               head=cfg["head"][1], second=cfg["second"][1], marks=cfg["marks"], b2m=cfg["b2m"], tep=cfg["tep"], last_b2s=last_b2s, lcs=int(lcs),   # lcs: last finished NFL season, as qb_model.py writes (Dec 14, Gemini)
               model=dict(cols=cfg["cols"], coef=np.round(m.coef_, 4).tolist(), intercept=round(float(m.intercept_), 4), mu=np.round(s[1], 4).tolist(), sd=np.round(s[2], 4).tolist(), impute=np.round(s[0], 4).tolist(),
                          calib={cfg["head"][0]: cal[0], cfg["second"][0]: cal[1]},
                          **({"nf": nf_fit} if nf_fit else {}), **({"d3_from": D3_FROM, "d3_ramp": list(D3_RAMP)} if "nf_d3" in cfg["cols"] else {}),   # P(no forty) from log(pick): the page's pre-Combine flag
                          note=("TE: direct L2 logistic (C 0.3) per target: 12+ on log(pick) + lbs over 258; 17+ adds final-season receiving-yard share capped at 22% (calib holds the coefficients; the ridge fields are unused for TE)" if pos == "TE" else "ridge (alpha 5) on log(1 + best 2-yr avg), calibrated to odds by a logistic on held-out scores; refit from settled classes on every run")),
               current=dict(season=C, phase=phase, board=board.get("updated"), source=board.get("source")),
               tiers=TT, fields=FIELDS, rows=rows)
    new = json.dumps(out, separators=(",", ":"), allow_nan=False)   # a NaN would break the page's JSON parse
    f = P("data", f"predraft-{pos.lower()}.json")
    old = open(f).read() if os.path.exists(f) else ""
    strip = lambda s: re.sub(r'"version":"[^"]*",', "", s)
    if strip(old) == strip(new):
        print(f"{pos}: no change."); return
    open(f, "w").write(new)
    cur = w[w.yr == C].sort_values("ph", ascending=False); graded = cur[cur.ph.notna()]
    print(f"{pos}: wrote {len(rows)} rows; class {C} {phase}: {len(graded)} graded, {int(cur.ph.isna().sum())} waiting for a board rank" + (": " + ", ".join(f"{r.name} {r.ph:.0f}%" for r in graded.head(6).itertuples()) if len(graded) else ""))


def main():
    ds = pd.read_csv(P("data", "predraft_dataset.csv"))
    drafted = json.load(open(P("draft_latest.json"))) if os.path.exists(P("draft_latest.json")) else {}
    for pos in sys.argv[1:] or ["RB", "TE"]:
        build(pos, ds, drafted)


if __name__ == "__main__":
    main()
