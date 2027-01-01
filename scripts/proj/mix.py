"""The shown projection (Dec 22 2026): Sleeper and our number mixed, then a small learned correction. Since Dec 28 2026 the expert consensus ranks are a
third source in a week whose ranks are out (build_proj.CONSENSUS_ON; NUMBERS N237), with team context kept on: pick_model() below says which fitted model a run uses.

Why (scripts/backtests/stack_lab/PLAN.md): the page mixed ours and Sleeper with one fixed weight per position. On seasons this never saw,
2022-2025, squared error fell 0.14 against that blend (95% range -0.19 to -0.08, better in 4 of 4 seasons) and 0.16 in 2026 Weeks
1-15 (-0.32 to -0.01); start/sit pairs ordered right 57.1% against 56.8%. With the consensus ranks in: 0.28 (-0.38 to -0.17) and 0.32
(-0.51 to -0.12), pairs 56.8% against 56.2% (the pair counts differ because each comparison sets its own tiers).

  today    = Sleeper + BLEND x (ours - Sleeper)                                       (build_proj.py; Sleeper alone where we have no number)
  mixed    = today + WE x (consensus points - today)                                  (NUMBERS N177; = today for a player with no rank or that we
                                                                                        don't project ourselves (check 39), and for
                                                                                        everyone in a run with no ranks;
                                                                                        consensus points = a curve on his position rank)
  shown    = mixed + (ridge + boosting) / 2, both fit to what "mixed" missed           (NUMBERS N176; only where we have a number of ours)

All in full PPR, QBs at -2 an interception. The page gets `delta` = shown - Sleeper and adds it to Sleeper's live number, so late news in
Sleeper's feed moves the shown number in full. The fitted numbers live in three files, each trained on 2018-2025 (the exact model 2026 was checked with)
and refit each January: mix_model.json (scripts/backtests/stack_lab/export_model.py), mix_model_team.json (dec24_day/export_team.py) and
mix_model_team_cons.json (proj_dec28/export_cons.py).
Every function fails soft: no model, no feed or no ranks means fewer corrections, never a broken build.
"""
from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "mix_model.json")
MODEL_TEAM = os.path.join(HERE, "mix_model_team.json")   # (Dec 24 2026) the same form with team_context.py's inputs; build_proj.TEAM_ON picks it
MODEL_TEAM_CONS = os.path.join(HERE, "mix_model_team_cons.json")   # (Dec 28 2026) team context and the consensus ranks together (NUMBERS N237)
MODEL_ESPN = os.path.join(HERE, "mix_model_espn.json")   # (Jan 1 2027, held) those two and ESPN's weekly number (J24, J153). Not in the repo until J24's January exam: third_source/export_espn.py writes it
ESPN_IN = ["es", "esgap", "has_es"]   # its three inputs: ESPN's points (Sleeper's where it has none), those less Sleeper's, whether it has one
CONS_IN = ["ep", "epgap", "ecr_sd"]   # the three inputs made from a consensus rank; a model without them was fit without the ranks
POS = ["QB", "RB", "WR", "TE"]
LINE = {"s_rec_tgt": "rec_tgt", "s_rec": "rec", "s_rec_yd": "rec_yd", "s_rec_td": "rec_td", "s_rush_att": "rush_att", "s_rush_yd": "rush_yd",
        "s_rush_td": "rush_td", "s_pass_att": "pass_att", "s_pass_yd": "pass_yd", "s_pass_td": "pass_td", "s_int_": "pass_int"}


def load_model(path=MODEL):
    try:
        with open(path) as f:
            m = json.load(f)
        assert m["features"] and m["trees"] and set(m["ridge"]) == set(POS) and set(m["curve"]) == set(POS)
        # (Dec 28 2026, Opus's checks) the parts shown() and correction() read, their shapes, that every number is a number, that no spread is 0 and that
        # every tree link points inside its tree: a file that parses but has lost or spoiled one is turned down here and pick_model() goes to the next
        # model down. Before, it passed here, failed in the build, and the page fell all the way to the fixed blend. Not caught: whole trees missing
        num = lambda a: bool(np.isfinite(np.asarray(a, dtype=float)).all())
        assert num([m["trees_base"], m["we"]]) and str(m["form"]) and len(list(m["trained"])) == 2
        for t in m["trees"]:
            assert len(t) == 6 and len({len(a) for a in t}) == 1 and all(num(a) for a in t)
            assert -1 <= min(t[0]) and max(t[0]) < len(m["features"]) and 0 <= min(min(t[3]), min(t[4])) and max(max(t[3]), max(t[4])) < len(t[0])
        for p in POS:
            r = m["ridge"][p]
            assert len(m["curve"][p]) == 4 and all(c in m["features"] for c in r["f"]) and len(r["f"]) == len(r["med"]) == len(r["mu"]) == len(r["sd"]) == len(r["b"])
            assert num(m["curve"][p]) and all(num(r[k]) for k in ("med", "mu", "sd", "b")) and num([r["b0"]]) and float(np.min(np.abs(r["sd"]))) > 0
        return m
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as e:
        print(f"  mix: no usable model ({type(e).__name__}: {str(e)[:120]}); the page keeps the fixed-weight blend")
        return None


def pick_model(team, ranked, espn=False):
    """(the fitted model this run uses, whether it may be handed the ranks). NUMBERS N237; scripts/backtests/proj_dec28/PLAN.md, Amendment 2.
      (held) those and ESPN's number    -> mix_model_espn.json. Without the ranks or team context it isn't used: it was never scored that way
      team context made and ranks in    -> mix_model_team_cons.json, with the ranks (a player with no rank keeps a blank, as it was scored).
                                           "Ranks in" means a rank for a player Sleeper projects this run: the builder drops the others before it asks
      team context made, no rank at all -> mix_model_team.json, no ranks: the number as it was before Dec 28 (the list is last week's, or the feed is down)
      no team context                   -> mix_model.json; it takes the ranks when there are any (it was fit with them: N177)
    A file that can't be read, or has lost a part load_model() checks for, falls to the next line down. A model fit without the ranks is never handed them: the 0.35 step would move a player
    and nothing fitted would answer for it."""
    for want, path in ((team and ranked and espn, MODEL_ESPN), (team and ranked, MODEL_TEAM_CONS), (team, MODEL_TEAM), (True, MODEL)):
        m = load_model(path) if want else None
        if m is not None:
            return m, bool(ranked) and all(c in m["features"] for c in CONS_IN)
    return None, False


def consensus_points(model, pos, ecr):
    """Expected PPR points for a consensus position rank (average rank, 1 = first): a + b ln(r) + c r + d sqrt(r)."""
    if ecr is None or not np.isfinite(ecr) or ecr <= 0:
        return np.nan
    a, b, c, d = model["curve"][pos]
    return a + b * math.log(ecr) + c * ecr + d * math.sqrt(ecr)


def _trees(model, X):
    """The boosting part: plain decision trees, numpy only (no scikit-learn version to match)."""
    out = np.full(len(X), float(model["trees_base"]))
    for t in model["trees"]:
        f, th, ml, lt, rt, v = (np.asarray(a) for a in t)      # feature (-1 = leaf), threshold, missing goes left, left, right, value
        at = np.zeros(len(X), dtype=int)
        for _ in range(12):
            leaf = f[at] < 0
            if leaf.all():
                break
            x = X[np.arange(len(X)), np.where(leaf, 0, f[at])]
            left = np.where(np.isnan(x), ml[at].astype(bool), x <= th[at])
            at = np.where(leaf, at, np.where(left, lt[at], rt[at]))
        out += v[at]
    return out


OWN = ["sl", "oursf", "gap", "has_ours", *LINE, "ep", "epgap", "ecr_sd", *ESPN_IN, "isQB", "isRB", "isWR"]   # made in shown(); every other input comes from the builder


def check_inputs(model, test):
    """(inputs the model expects from the builder that aren't columns of its frame, the ones there but blank for everyone, how many it expects).
    correction() fills a gap with the input's usual value, so a renamed column would change the number quietly."""
    need = [c for c in model["features"] if c not in OWN]
    return [c for c in need if c not in test.columns], [c for c in need if c in test.columns and pd.to_numeric(test[c], errors="coerce").isna().all()], len(need)


def correction(model, df):
    """df: one row a player with `position` and every column in model["features"] (missing allowed). Points to add to `mixed`."""
    F = model["features"]
    X = df.reindex(columns=F).apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    lin = np.zeros(len(df))
    for p in POS:
        m = (df.position == p).to_numpy()
        if not m.any():
            continue
        r = model["ridge"][p]
        ix = [F.index(c) for c in r["f"]]
        x = X[np.ix_(m, ix)]
        x = np.where(np.isnan(x), np.asarray(r["med"]), x)
        lin[m] = ((x - np.asarray(r["mu"])) / np.asarray(r["sd"])) @ np.asarray(r["b"]) + r["b0"]
    return (lin + _trees(model, X)) / 2


def sleeper_lines(feed):
    """{Sleeper id: {pos, sl (PPR, QBs at -2 an interception), s_* line parts}} from Sleeper's weekly projections."""
    out = {}
    for x in feed or []:
        st, pl = x.get("stats") or {}, x.get("player") or {}
        pos = pl.get("position")
        if pos not in POS or not x.get("player_id"):
            continue
        g = lambda k: float(st[k]) if st.get(k) is not None else np.nan
        sl = g("pts_ppr") - (0.0 if pos != "QB" or st.get("pass_int") is None else float(st["pass_int"]))
        if not np.isfinite(g("pts_ppr")) or g("pts_ppr") <= 0:
            continue
        r = {c: g(k) for c, k in LINE.items()}
        out[str(x["player_id"])] = {"pos": pos, "team": x.get("team") or "", "sl": sl, **{c: (v if c == "s_rec_tgt" or np.isfinite(v) else 0.0) for c, v in r.items()}}
    return out


def consensus(rows, week_key, season, week, sid_of, teams):
    """{Sleeper id: (average rank, spread)} for this week's games still to play. rows: fetch_fp_ecr.parse(). An older week's list (it turns over
    midweek) or a game already kicked off gives nothing."""
    if week_key != (season, week):
        return {}
    now, out = datetime.now(timezone.utc), {}
    for r in rows:
        if r["pos"] not in POS or r.get("ecr") is None or r.get("team") not in teams:
            continue
        if r.get("kickoff_utc") and datetime.fromisoformat(r["kickoff_utc"]) <= now:
            continue
        sid = sid_of.get(str(r.get("fp_id")))
        if sid:
            out[sid] = (float(r["ecr"]), float(r["sd"]) if r.get("sd") is not None else np.nan)
    return out


def shown(test, lines, ranks, model, blend, espn=None):
    """One row a Sleeper player: sid, sleeper, today, consensus, mixed, shown, delta. test: this run's players with sleeper_id, position, proj
    and the builder's inputs; players Sleeper projects but we don't get the mix without the correction. espn: {Sleeper id: ESPN's points}, read only by a model fit with them."""
    T = test[test.sleeper_id.map(lambda v: isinstance(v, str)) & test.proj.notna()].drop_duplicates("sleeper_id").set_index("sleeper_id")
    L = pd.DataFrame.from_dict(lines, orient="index")
    if L.empty:
        return pd.DataFrame(columns=["sid", "position", "sleeper", "today", "consensus", "mixed", "shown", "delta"])
    D = L.join(T.drop(columns=[c for c in L.columns if c in T.columns]), how="left")
    D["position"] = D.pos
    has = D.proj.notna()
    D["oursf"] = D.proj.where(has, D.sl)
    D["gap"], D["has_ours"] = D.oursf - D.sl, has.astype(float)
    D["today"] = D.sl + D.pos.map(blend).astype(float) * D.gap
    # (Jan 1 2027, Fable's check 39) only a man we project ourselves hears his rank. Anyone else keeps Sleeper's number, so nothing
    # the site saves rests on his rank alone: about 9 men a week, 0.4 points away on average (2022-2025: they missed by 4.31 with the rank, root mean squared, and by 4.36 without; NUMBERS N237)
    D["ecr"] = [ranks.get(s, (np.nan, np.nan))[0] if h else np.nan for s, h in zip(D.index, has)]
    D["ecr_sd"] = [ranks.get(s, (np.nan, np.nan))[1] if h else np.nan for s, h in zip(D.index, has)]
    D["ep"] = [consensus_points(model, p, e) for p, e in zip(D.pos, D.ecr)]
    D["epgap"] = D.ep - D.sl
    D["mixed"] = (D.today + model["we"] * (D.ep - D.today)).fillna(D.today)
    e = pd.Series([(espn or {}).get(s, np.nan) for s in D.index], index=D.index, dtype=float)
    D["has_es"], D["es"] = e.notna().astype(float), e.fillna(D.sl)
    D["esgap"] = D.es - D.sl
    for p in POS[:3]:
        D[f"is{p}"] = (D.pos == p).astype(float)
    add = pd.Series(0.0, index=D.index)
    if has.any():
        add[has] = correction(model, D[has])
    D["shown"] = (D.mixed + add).clip(lower=0)
    out = D.assign(sid=D.index, sleeper=D.sl, consensus=D.ep, delta=D.shown - D.sl)
    out = out[np.isfinite(out.delta)]
    return out[["sid", "position", "sleeper", "today", "consensus", "mixed", "shown", "delta"]].reset_index(drop=True)


# (Dec 29 2026, owner; NUMBERS N260) Questionable on the final report and "did not participate" at his team's last practice, for his body: 1.0 full-PPR
# point off the shown number. 259 such men who then played, 2016-2026 Week 15, scored 0.95 below their number [95% 0.20 to 1.65 below]; 1.0 is those misses
# from 2018 on (220 games) pulled toward zero. It did NOT pass the rule filed for it (scripts/backtests/no_practice on swarm/dec-updates): the owner's call.
MISSED_CUT = 1.0
NOT_BODY = ("not injury related", "rest", "coach", "personal")   # the reasons in the report that say nothing about his body (the lab's list, matched as parts of words)
MISSED_COLS = ("season", "week", "gsis_id", "report_status", "practice_status", "report_primary_injury", "practice_primary_injury")


def missed_last_practice(inj, season, week):
    """gsis ids of this week's men listed Questionable whose last practice line is "did not participate" for a body reason. The word Questionable is only on
    a final report, so a midweek day off can't set it off. A report without the columns gives nobody, and says so."""
    gone = [c for c in MISSED_COLS if c not in inj.columns]
    if gone:
        print(f"  missed practice: the injury report has no {', '.join(gone)}; nobody's number is cut")
        return set()
    i = inj[(pd.to_numeric(inj.season, errors="coerce") == season) & (pd.to_numeric(inj.week, errors="coerce") == week) & (inj.report_status == "Questionable") & inj.gsis_id.notna()]
    why = i.report_primary_injury.fillna(i.practice_primary_injury).fillna("").astype(str).str.strip().str.lower()
    body = (why != "") & ~why.map(lambda w: any(n in w for n in NOT_BODY)).astype(bool)
    did_not = i.practice_status.fillna("").astype(str).str.strip().str.lower().str.startswith("did not")
    return set(i[body & did_not].gsis_id.astype(str))


def cut_missed(D, sids, points=MISSED_CUT):
    """D (shown's table, no_ranks added) with `points` off the shown number of the Sleeper ids in sids, never below 0; everyone else is untouched."""
    D, hit = D.copy(), D.sid.isin(set(sids))
    for c in ("shown", "no_ranks", "no_espn"):
        if c in D:
            D.loc[hit, c] = (D.loc[hit, c] - points).clip(lower=0)
    D.loc[hit, "delta"] = D.loc[hit, "shown"] - D.loc[hit, "sleeper"]
    return D
