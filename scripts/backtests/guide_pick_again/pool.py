"""J169: every signal the guide's calls could have been built from, rebuilt (PLAN.md). Each is known before the season: last season's stats, this summer's prices, teams, coaches and schedule, and the
Week 1 injury list and betting line. None: unknown, no push either way. The December list had about 65, and its code wasn't kept; these 60 come from the lists in the guide's reports and J90.

NUMBERS.md N357: the least work for a rate to count is J90's (N298) and the guide's own; the rest of the numbers here (250 and 200 as the ends of a draft, 6 games as "late") are the guide's or J90's too."""
import json, math, os, sys
from collections import defaultdict
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); GUIDE = os.path.expanduser(os.environ.get("GUIDE", "~/code/redraft-guide"))
sys.path[:0] = [os.path.join(HERE, "..", "guide_signals"), f"{GUIDE}/scripts/preseason"]
import history, fit_model as F, preseason as P      # the guide's own code first, so J90's lab and bench use it too
_lab = sys.modules.pop("lab", None); import lab as J90
if _lab is not None: sys.modules["lab"] = _lab
RAW, LAB, POS, M = os.path.expanduser("~/dec22_raw"), os.path.expanduser("~/guide_lab"), P.POS, J90.MIN
ELEVEN = tuple(P.SIGNALS)
LEFT_OUT = ("age", "second", "third", "rookie", "offense", "line1", "left_tgt", "left_car", "ahead", "td_luck", "ppg", "beat_last", "ypc", "ypt", "touches", "last_adp", "hurt1", "split")      # the report's "tried and left out"
J90S = ("crowd", "passer", "depth", "after", "burst", "epa", "capital", "growth", "missed2", "tds", "swing")
CLAIMS = ("snaps", "air", "late_tgt", "routes", "per_route", "yards_route", "xppg", "luck", "att_g", "ypa", "int_rate", "sack_rate", "new_coach", "new_qb", "pass_vol", "run_vol", "goal", "weight", "alone", "sched")      # the usual claims of draft guides, in our words
POOL = (*ELEVEN, *LEFT_OUT, *J90S, *CLAIMS)
EXPERTS = ("expert", "split")      # made from the experts' August ranks: off in the 2027 guide
SEASONS = range(2012, 2027)


def files():
    """what the signals need beyond the rows, once: last season by team and by man, Week 1's rosters, coaches, lines and injuries, the schedule"""
    tc = P.team_code; g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[g.game_type == "REG"]; out = {}
    long = pd.concat([g.assign(team=g.home_team, opp=g.away_team, coach=g.home_coach, pts=g.home_score, imp=g.total_line / 2 + g.spread_line / 2), g.assign(team=g.away_team, opp=g.home_team, coach=g.away_coach, pts=g.away_score, imp=g.total_line / 2 - g.spread_line / 2)])
    long["team"] = long.team.map(tc); long["opp"] = long.opp.map(tc)
    for y in SEASONS:
        w = pd.read_csv(J90.WEEKLY.format(y - 1), usecols=["player_id", "position", "season", "season_type", "week", "team", "opponent_team", "attempts", "carries", "targets", "target_share", "sacks_suffered", "fantasy_points_ppr"], low_memory=False)
        assert set(w.season) == {y - 1}; w = w[w.season_type == "REG"].copy(); w["team"] = w.team.map(tc); w["opponent_team"] = w.opponent_team.map(tc)
        now, was = long[long.season == y], long[long.season == y - 1]; n = was.groupby("team").size(); t = w.groupby("team")[["attempts", "carries"]].sum().div(n, axis=0)
        ro = pd.read_csv(f"{LAB}/raw/rosters/rw_{y}.csv", usecols=["team", "gsis_id", "week", "weight", "game_type"], low_memory=False); ro = ro[(ro.game_type == "REG") & ro.gsis_id.notna()]; ro = ro[ro.week == ro.week.min()]; ro["team"] = ro.team.map(tc); here = set(zip(ro.team, ro.gsis_id))
        gone = {}      # the share of last season's team targets and carries (and its main passer) no longer there in Week 1
        for c in ("targets", "carries"):
            s = w.groupby(["team", "player_id"])[c].sum(); tot = s.groupby("team").sum(); gone[c] = (s, tot)
        q = w.groupby(["team", "player_id"]).attempts.sum().reset_index().sort_values("attempts").groupby("team").tail(1); passer = dict(zip(q.team, q.player_id))
        al = w[w.position.isin(POS)].groupby(["opponent_team", "position"]).fantasy_points_ppr.sum(); allowed = {k: v / n[k[0]] for k, v in al.items()}
        opp = now[now.week <= P.WEEKS].groupby("team").opp.apply(list).to_dict(); last = was.sort_values("week").groupby("team").coach.last(); first = now.sort_values("week").groupby("team").coach.first()
        inj = pd.read_csv(f"{RAW}/inj_{y}.csv", usecols=["week", "gsis_id", "report_status", "game_type"], low_memory=False); inj = inj[(inj.week == 1) & (inj.game_type == "REG") & inj.report_status.isin(["Questionable", "Doubtful", "Out"])]
        ts = w[w.targets > 0].sort_values("week").groupby("player_id").target_share; six = {k: float(v.tail(6).mean() - v.mean()) for k, v in ts if len(v) >= M["long"]}
        out[y] = dict(pts=was.groupby("team").pts.mean().to_dict(), imp=now[now.week == 1].set_index("team").imp.to_dict(), att=t.attempts.to_dict(), car=t.carries.to_dict(), here=here, gone=gone, passer=passer,
                      sched={(tm, p): float(np.mean([allowed.get((o, p), np.nan) for o in os_])) for tm, os_ in opp.items() for p in POS}, coach={tm: float(first[tm] != last.get(tm)) for tm in first.index}, hurt=set(inj.gsis_id), six=six,
                      weight=dict(zip(ro.gsis_id, ro.weight)), sacks=w.groupby("player_id").sacks_suffered.sum().to_dict())
    return out


def build(rows, X=None, W=None, T=None):
    """adds r['pool'] = {signal: value or None} to every row"""
    J90.world(rows, W, T); X = X or files(); last = {(r["season"], r["gsis"]): r for r in rows}; side = defaultdict(list)
    for r in rows: side[r["season"], r["team"], r["pos"]].append(r)
    for r in rows:
        y, g, pos, tm, x = r["season"], r["gsis"], r["pos"], r["team"], X[r["season"]]; p = r.get("prev") or {}; n = p.get("g", 0); qb, rb = pos == "QB", pos == "RB"; yr = r["yexp"]; before = last.get((y - 1, g)) if y > SEASONS[0] else None
        rate = lambda a, b, least, ok=True: p[a] / p[b] if ok and p.get(b, 0) >= least else None
        team = lambda k, ok=True: x[k].get(tm) if ok and tm else None; pg = lambda v: v / n if n >= M["g"] else None; routes = p.get("rt", 0) if not r.get("routes_unpublished") else 0
        def left(c):
            s, tot = x["gone"][c]
            return None if not tm or tm not in tot.index else float(sum(v for k, v in s[tm].items() if k != g and (tm, k) not in x["here"]) / tot[tm])
        mates = [m["adp"] for m in side[y, tm, pos] if m is not r] if tm else []
        v = {**P.signals(r), **r["new"], "split": r["risk"]["split"], "age": r["age"], "missed2": r["risk"]["missed2"], "tds": r["risk"]["tds"], "swing": r["risk"]["swing"], "touches": r["risk"]["touches"], "rookie": r["risk"]["rookie"],
             "second": None if yr is None else float(yr == 1), "third": None if yr is None else float(yr == 2), "offense": team("pts"), "line1": team("imp"), "left_tgt": left("targets") if not qb else None, "left_car": left("carries") if rb else None,
             "ahead": float(sum(a < r["adp"] for a in mates)) if tm else None, "td_luck": pg(p["rtd"] + p["ctd"] + (p["ptd"] if qb else 0) - p["td_x"]) if p.get("td_x") else None, "ppg": pg(p.get("fp", 0)), "beat_last": before.get("vs_price_ppr") if before else None,
             "ypc": rate("ry", "car", M["car"], rb), "ypt": rate("cy", "tgt", M["tgt"], not qb), "last_adp": math.log(before["adp"] / r["adp"]) if before else None, "hurt1": float(g in x["hurt"]),
             "snaps": pg(p["snpp"] / 100) if p.get("snpp") else None, "air": pg(p["aysh"]) if not qb and p.get("tgt", 0) >= M["tgt"] else None, "late_tgt": x["six"].get(g) if not qb else None, "routes": pg(routes) if routes and not qb else None,
             "per_route": p["tgt"] / routes if not qb and routes >= 50 else None, "yards_route": p["cy"] / routes if not qb and routes >= 50 else None, "xppg": pg(p["xfp"]) if p.get("xfp") else None, "luck": pg(p["fp"] - p["xfp"]) if p.get("xfp") else None,
             "att_g": pg(p["att"]) if qb and p.get("att") else None, "ypa": rate("py", "att", M["att"], qb), "int_rate": rate("int", "att", M["att"], qb), "sack_rate": x["sacks"].get(g, 0) / (p["att"] + x["sacks"].get(g, 0)) if qb and p.get("att", 0) >= M["att"] else None,
             "new_coach": team("coach"), "new_qb": None if qb or tm not in x["passer"] else float((tm, x["passer"][tm]) not in x["here"]), "pass_vol": team("att", not rb), "run_vol": team("car", rb), "goal": pg(p["td_x"]) if not qb and p.get("td_x") else None,
             "weight": float(x["weight"][g]) if not qb and x["weight"].get(g, float("nan")) == x["weight"].get(g, float("nan")) and g in x["weight"] else None, "alone": math.log(min([a for a in mates if a > r["adp"]] + [250.0]) / r["adp"]) if rb and tm and r["adp"] < 250 else None, "sched": x["sched"].get((tm, pos)) if tm else None}
        r["pool"] = {k: None if v[k] is None or v[k] != v[k] else float(v[k]) for k in POOL}
    return rows
