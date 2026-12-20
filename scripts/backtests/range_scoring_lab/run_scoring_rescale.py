"""Do full-PPR weekly ranges carry over to other scoring? (Dec 19 2026, lab only)

The page hides ranges unless a league scores exactly full PPR (NUMBERS N137). Owner, Dec 19: his league doesn't, so he
never sees them. Test two ways of moving a full-PPR range into a league's scoring, on Sleeper's archive (2022-2025), which
has each player's projection in PPR, half PPR and standard:
  ratio  P_q(league) = P_q(PPR) x proj(league) / proj(PPR)
  shift  P_q(league) = P_q(PPR) + proj(league) - proj(PPR)
Full-PPR ranges here: the `scaled` band around Sleeper's PPR number (Stage 3's scaled form, fit walk-forward on earlier
seasons per position; 2022 is fit on 2022 itself and flagged). Actuals: nflverse PPR, half = PPR - 0.5 x receptions,
standard = PPR - receptions. Coverage target 20% below P20 / 20% above P80, the Stage 3 tolerance of 3 points.
Population: QB / RB / WR / TE player-weeks with Sleeper's PPR projection 3+ (hand-set: rostered-range players).
"""
import sys, glob, numpy as np, pandas as pd
REPO, FR, IDS, OUT = sys.argv[1:5]
QS, TOL, MINP = [0.2, 0.8], 0.03, 3.0
D = pd.read_pickle(f"{FR}/D.pkl")[["player_id", "season", "week", "position", "ppr", "receptions", "passing_yards", "passing_tds", "rushing_yards", "receiving_yards"]]
D = D[D.season.between(2021, 2025) & D.position.isin(["QB", "RB", "WR", "TE"])]
ids = pd.read_csv(IDS, low_memory=False)[["gsis_id", "sleeper_id"]].dropna(); ids["sleeper_id"] = pd.to_numeric(ids.sleeper_id, errors="coerce"); ids = ids.dropna()
D["sid"] = D.player_id.map(dict(zip(ids.gsis_id, ids.sleeper_id.astype(int).astype(str))))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4])) for f in sorted(glob.glob(f"{REPO}/data/archive/sleeper-proj-*.csv.gz"))]).drop_duplicates(["season", "week", "sleeper_id"])
D = D.merge(SA[["season", "week", "sleeper_id", "pts_ppr", "pts_half_ppr", "pts_std", "pass_td", "rec"]].rename(columns={"sleeper_id": "sid"}), on=["season", "week", "sid"])
D = D[D.pts_ppr >= MINP].copy()
D["y_ppr"], D["y_half"], D["y_std"] = D.ppr, D.ppr - 0.5 * D.receptions.fillna(0), D.ppr - D.receptions.fillna(0)
# (Dec 19) a common Sleeper custom scoring: full PPR + 6-point passing TDs + yardage bonuses (100 / 200 rushing or
# receiving: +1 / +2 more; 300 / 400 passing: +1 / +2 more), and a 0.5 TE premium for TEs. Its projection is what Sleeper's
# stat line gives: PPR + 2 x projected pass TDs (+ 0.5 x projected catches for TEs); no bonus is projected.
yb = lambda y, a, b: (y.fillna(0) >= a).astype(float) + 2 * (y.fillna(0) >= b)
D["y_bonus"] = D.ppr + 2 * D.passing_tds.fillna(0) + yb(D.rushing_yards, 100, 200) + yb(D.receiving_yards, 100, 200) + yb(D.passing_yards, 300, 400) + np.where(D.position == "TE", 0.5 * D.receptions.fillna(0), 0)
D["pts_bonus"] = D.pts_ppr + 2 * D.pass_td.fillna(0) + np.where(D.position == "TE", 0.5 * D.rec.fillna(0), 0)
lines = []; say = lambda t="": (print(t), lines.append(t))
say(f"population: {len(D)} player-weeks 2022-2025 (Sleeper PPR projection {MINP:g}+), {D.player_id.nunique()} players; seasons " + ", ".join(f"{s} {n}" for s, n in D.season.value_counts().sort_index().items()))
for c in ["p20", "p80"]: D[c] = np.nan
for S in sorted(D.season.unique()):
    for p in ["QB", "RB", "WR", "TE"]:
        tr = D[(D.position == p) & ((D.season < S) if S > 2022 else (D.season == S))]
        z = (tr.y_ppr - tr.pts_ppr) / np.sqrt(tr.pts_ppr + 1); zq = z.quantile(QS).values
        m = (D.position == p) & (D.season == S)
        D.loc[m, "p20"] = D.loc[m, "pts_ppr"] + np.sqrt(D.loc[m, "pts_ppr"] + 1) * zq[0]; D.loc[m, "p80"] = D.loc[m, "pts_ppr"] + np.sqrt(D.loc[m, "pts_ppr"] + 1) * zq[1]
say("(2022's band is fit on 2022 itself: no earlier archive season. Rows below are 2023-2025 unless marked.)\n")
T = D[D.season >= 2023]
def cov(y, lo, hi): return (y < lo).mean(), (y > hi).mean()
for sc, proj in [("half", "pts_half_ppr"), ("std", "pts_std"), ("bonus", "pts_bonus")]:
    say(f"## {sc} scoring")
    for p in ["ALL", "QB", "RB", "WR", "TE"]:
        X = T if p == "ALL" else T[T.position == p]
        out = [f"{p:4} n {len(X):5d}"]
        b, a = cov(X.y_ppr, X.p20, X.p80); out.append(f"PPR itself {b:.0%}/{a:.0%}")
        b, a = cov(X["y_" + sc], X.p20, X.p80); out.append(f"PPR range unchanged {b:.0%}/{a:.0%}")
        r = X[proj] / X.pts_ppr
        for nm, lo, hi in [("ratio", X.p20 * r, X.p80 * r), ("shift", X.p20 + X[proj] - X.pts_ppr, X.p80 + X[proj] - X.pts_ppr)]:
            b, a = cov(X["y_" + sc], lo, hi); good = abs(b - .2) <= TOL and abs(a - .2) <= TOL
            out.append(f"{nm} {b:.0%}/{a:.0%}{' ok' if good else ''}")
        say("  " + " · ".join(out))
    say()
say("read: below P20 / above P80; 'ok' = both within 3 points of 20%.")
open(f"{OUT}/scoring_rescale_out.txt", "w").write("\n".join(lines) + "\n")
