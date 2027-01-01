#!/usr/bin/env python3
"""The rows J134's exam is scored on: 2026's Weeks 16-18 with our number, made exactly as the rehearsal's were (where_lose/dump.py), the model fit on the seasons before. Filed Dec 31 2026, before those weeks were played out.
usage, in January with the three weeks in the lab folders: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab python3 jan_rows.py {--check | ROWS.pkl}
--check: 2025's Weeks 16-18, built this way, are the rehearsal's rows to the digit, and a missing week or team stops the run"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.path[:0] = [os.path.join(HERE, "..", "proj_dec28")]; sys.argv = ["cons.py", "check"]
import numpy as np, pandas as pd            # noqa: E402,E401
import cons as C                            # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..")); from season_final import made      # noqa: E402,E702
WEEKS = (16, 17, 18)


def whole(N, games, season):
    """stops unless every game of the three weeks is over and every team that played in one has rows"""
    g = games[(games.season == season) & (games.game_type == "REG") & games.week.isin(WEEKS)]; assert set(g.week) == set(WEEKS) and len(g) == 48, f"{len(g)} games in the schedule file, 48 in three full weeks"
    assert g.home_score.notna().all(), f"{int(g.home_score.isna().sum())} games aren't over"; tm = "team" if "team" in N else "recent_team"
    for w in WEEKS: played = set(g[g.week == w].home_team) | set(g[g.week == w].away_team); miss = played - set(N[N.week == w][tm]); assert not miss, f"Week {w}: no rows for {sorted(miss)}"


RANKED = .7      # the least share of a week's rows with an experts' rank, Weeks 16 and 17: 93% and 81% in 2025 (Week 18 never has any). Hand-set
def fed(N):
    """stops if the experts' ranks or the team-context columns weren't rebuilt with the rest: both are joined on, and a row without them falls back without a word (Fable, Dec 31)"""
    r = N.ecr.notna().groupby(N.week).mean(); short = [w for w in WEEKS[:2] if r.get(w, 0) < RANKED]; assert not short, f"Weeks {short}: too few men with an experts' rank ({', '.join(f'{r.get(w, 0):.0%}' for w in short)}): ecr.pkl is old"
    t = N[C.TC.NEW].notna().all(axis=1).groupby(N.week).mean(); low = [w for w in WEEKS if t.get(w, 0) < .99]; assert not low, f"Weeks {low}: team context missing: tc_rows.pkl is old"


def build(season):
    G, F = C.rows(); FN = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW; FE1 = FN + C.CONS; FE0 = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.CONS; R = C.season(G, season, FN, FE0, FE1); return R[R.week.isin(WEEKS)].reset_index(drop=True)


if __name__ == "__main__":
    games = pd.read_csv(os.path.join(os.path.expanduser(os.environ["RAW_DIR"]), "games.csv"))
    if ARGS[0] == "--check":
        N = build(2025); R = pd.read_pickle(os.path.expanduser("~/proj_lab/where/R.pkl")); R = R[(R.season == 2025) & R.week.isin(WEEKS)].reset_index(drop=True); k = ["season", "week", "player_id"]; a, b = N.sort_values(k).reset_index(drop=True), R.sort_values(k).reset_index(drop=True); assert len(a) == len(b) and np.abs(a.S4 - b.S4).max() < 1e-9 and (a.ppr == b.ppr).all(); whole(N, games, 2025); fed(N); print(f"2025 Weeks 16-18: {len(N)} rows, the rehearsal's to the digit, whole")
        for what, bad, g in (("a missing week", N[N.week != 17], games), ("a missing team", N[~((N.week == 18) & (N["team" if "team" in N else "recent_team"] == "KC"))], games), ("a game not over", N, games.assign(home_score=games.home_score.where(~((games.season == 2025) & (games.week == 18) & (games.home_team == games[(games.season == 2025) & (games.week == 18)].home_team.iloc[0])))))):
            try: whole(bad, g, 2025)
            except AssertionError as e: print(f"{what}: stops ({str(e)[:60]})")
            else: raise SystemExit(f"{what} got through")
        for what, bad in (("old experts' ranks", N.assign(ecr=N.ecr.where(N.week != 17))), ("old team context", N.assign(**{C.TC.NEW[0]: N[C.TC.NEW[0]].where(N.week != 18)}))):
            try: fed(bad)
            except AssertionError as e: print(f"{what}: stops ({str(e)[:60]})")
            else: raise SystemExit(f"{what} got through")
        sys.exit()
    C.W26 = 18; N = build(2026); whole(N, games, 2026); fed(N); N["made_up"] = made(os.path.expanduser(os.environ["RAW_DIR"])) or made(os.path.expanduser(os.environ["LAB_DIR"])); N.to_pickle(os.path.expanduser(ARGS[0]));      # the mark goes with the rows: the pickle can be written anywhere, and a practice folder's rows were read as the real exam (Fable, Jan 1 2027)
    print(f"{len(N)} rows, 2026 Weeks 16-18")
