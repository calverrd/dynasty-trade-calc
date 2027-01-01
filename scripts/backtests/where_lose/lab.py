#!/usr/bin/env python3
"""PLAN.md: where the weekly number loses to the experts' consensus, 2022-2025. A reading: nothing is picked or changed from it.
Rows come from ~/proj_lab/where/R.pkl = proj_dec28/cons.py's season() for 2022-2025, each by a fit on the seasons before it (dump.py beside that file).
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab python3 lab.py > out/run.txt"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "proj_dec28"), os.path.join(HERE, "..")]
from stamp import stamp                     # noqa: E402
ARG = sys.argv[1:]; sys.argv = ["cons.py", "check"]
import cons as C                            # noqa: E402
import numpy as np, pandas as pd            # noqa: E402,E401
RAW = os.path.expanduser(os.environ["RAW_DIR"])


def read():
    R = pd.read_pickle(os.path.expanduser("~/proj_lab/where/R.pkl")); assert set(R.season) == {2022, 2023, 2024, 2025}
    A = R.copy(); R = R[R.ecr.notna()].copy()
    P = pd.read_csv(RAW + "/players.csv", low_memory=False)[["gsis_id", "rookie_season"]].dropna(); R["yr"] = R.season - R.player_id.map(P.drop_duplicates("gsis_id").set_index("gsis_id").rookie_season) + 1
    R["place"] = R.groupby(["season", "week", "position"]).ecr.rank(method="first")
    # his team's last game: did he play in it (any snap row), from every projected or played row in the frame
    F = pd.read_pickle(os.path.expanduser(os.environ["LAB_DIR"]) + "/frame.pkl")["df"]
    F = F[F.season.between(2022, 2025)]; on = F[F.offense_pct > 0][["season", "week", "player_id", "team", "offense_pct", "ppr"]]
    tw = {(s, t): sorted(g.week.unique()) for (s, t), g in F[F.offense_pct > 0].groupby(["season", "team"])}; last = {}
    for (s, t), ws in tw.items():
        for w in range(2, 19): b = [x for x in ws if x < w]; last[(s, t, w)] = b[-1] if b else None
    key = on.set_index(["season", "player_id", "week"]); sn = key.offense_pct.groupby(level=[0, 1, 2]).first().to_dict(); pp = key.ppr.groupby(level=[0, 1, 2]).first().to_dict()
    lw = [last.get((s, t, w)) for s, t, w in zip(R.season, R.team, R.week)]; R["lastw"] = lw
    R["missed"] = [float(w is not None and (s, p, w) not in sn) for s, p, w in zip(R.season, R.player_id, lw)]; R.loc[R.lastw.isna(), "missed"] = np.nan
    R["lsnap"] = [sn.get((s, p, w)) if w is not None else np.nan for s, p, w in zip(R.season, R.player_id, lw)]; R["lpts"] = [pp.get((s, p, w)) if w is not None else np.nan for s, p, w in zip(R.season, R.player_id, lw)]
    R["lsnap"] = R.lsnap.astype(float); R["lpts"] = R.lpts.astype(float); R["sdq"] = R.groupby("position").ecr_sd.rank(pct=True)
    return A, R.reset_index(drop=True)


def kinds(R):
    pl, k = R.place, {}
    for p in C.POS: k[p] = R.position == p
    for a, b in ((1, 6), (7, 12), (13, 24), (25, 36), (37, 999)): k[f"experts' place {a}-{b}" if b < 999 else "experts' place 37 on"] = pl.between(a, b)
    for a, b in ((2, 4), (5, 9), (10, 13), (14, 17)): k[f"Weeks {a}-{b}"] = R.week.between(a, b)
    usual = R.snap_std.astype(float); many = R.games_played_std >= 3
    k["listed Questionable"] = R.questionable > 0; k["missed his team's last game"] = R.missed == 1
    sc = 100 if usual.median() > 1.5 and R.lsnap.median() <= 1.5 else 1; rat = R.lsnap * sc / usual.where(usual > 0)
    k["last game under 60% of his usual snaps"] = many & (rat < .6); k["last game over 140% of his usual snaps"] = many & (rat > 1.4)
    k["rookies"] = R.yr == 1; k["second year"] = R.yr == 2; k["another quarterback than last time"] = (R.same == 0) & (R.position != "QB"); k["work at his position newly out"] = R.mt_d_pos > .15
    k["favored by 6+"] = R.team_spread.abs().ge(6) & (R.implied_team_total > R.opp_implied); k["underdog by 6+"] = R.team_spread.abs().ge(6) & (R.implied_team_total < R.opp_implied)
    k["game total 48+"] = R.total_line >= 48; k["game total 41 or less"] = R.total_line <= 41; k["10+ days of rest"] = R.rest >= 10
    av = R.ppr_std.astype(float); k["last game double his average or more"] = many & (av >= 4) & (R.lpts >= 2 * av); k["last game under half his average"] = many & (av >= 4) & (R.lpts < .5 * av)
    k["experts disagree most (top fifth)"] = R.sdq > .8; k["we are 2+ over the experts"] = R.S4 - R.ep >= 2; k["we are 2+ under the experts"] = R.S4 - R.ep <= -2
    return k


def main():
    print(stamp(__file__)); A, R = read(); print(f"{len(R)} ranked player-games of {len(A)}, 2022-2025; ours = the live form (S4), each season by a fit on the seasons before; experts = their consensus turned into points")
    K = kinds(R); print(f"{len(K)} kinds\n"); print(f"{'kind':44s} {'games':>6s} {'ours less experts, squared':>34s} {'seasons':>8s} {'pairs ours':>10s} {'experts':>8s} {'pairs':>7s} {'our lean':>8s} {'theirs':>7s}")
    out = []
    for nm, m in [("everybody", pd.Series(True, index=R.index)), *K.items()]:
        Q = R[m.fillna(False).astype(bool)].reset_index(drop=True); assert 0 < len(Q) and (nm == "everybody" or len(Q) < len(R)), nm
        if len(Q) < 150: print(f"{nm:44s} {len(Q):6d}  too few"); continue
        d = (Q.S4 - Q.ppr) ** 2 - (Q.ep - Q.ppr) ** 2; lo, hi, _ = C.W25.rng_(d, Q); s = d.groupby(Q.season).mean()
        # start / sit: pairs with one man of this kind at least, both ranked, same position and week, as ss() takes them
        try: a, b, n, _, _ = C.ss(Q, "S4", "ep")
        except Exception: a = b = np.nan; n = 0
        lose = lo > 0 and (s > 0).sum() >= 3; out.append((nm, d.mean(), lo, hi, lose))
        print(f"{nm:44s} {len(Q):6d} {d.mean():+10.2f} [{lo:+7.2f}, {hi:+7.2f}]{'':7s} {(s < 0).sum()} of {len(s)} {100 * a:10.1f} {100 * b:8.1f} {n:7d} {(Q.S4 - Q.ppr).mean():+8.2f} {(Q.ep - Q.ppr).mean():+7.2f}" + ("   <- we lose" if lose else ""))
    print("\nplaces where we lose, by the plan's rule: " + (", ".join(o[0] for o in out[1:] if o[4]) or "none"))


if __name__ == "__main__": main()
