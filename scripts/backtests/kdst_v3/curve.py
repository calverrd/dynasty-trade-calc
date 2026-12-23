"""Test I (PLAN.md amendment 2): where drives stop. `build`: one row per offense-game with stalls by band, touchdown drives, kicker points on them and field-goal tries by distance, from
play-by-play, and their opponent-adjusted ratings by kdst_v2's ratings(). `test`: I1 (the curve) and I2 (tries by band) against K2. usage: RAW_DIR=... LAB_DIR=... python3 curve.py {build|test}"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "kdst_v2"))
RAW, LAB = os.environ["RAW_DIR"], os.environ["LAB_DIR"]
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}
BANDS = [("u30", 1, 12), ("k30", 13, 22), ("k40", 23, 32), ("k50", 33, 43)]; STALL = ["Field goal", "Missed field goal", "Punt", "Turnover on downs"]; TRY = ["t_u40", "t_40", "t_50"]
USE = ["season", "week", "season_type", "posteam", "defteam", "play_type", "yardline_100", "fixed_drive", "fixed_drive_result", "field_goal_result", "kick_distance", "extra_point_result"]


def season(y):
    p = pd.read_csv(f"{RAW}/pbp/pbp_{y}.csv.gz", usecols=lambda c: c in USE, low_memory=False); p = p[(p.season_type == "REG") & p.posteam.notna() & p.defteam.notna()].copy()
    for c in ("posteam", "defteam"): p[c] = p[c].map(lambda t: TEAM.get(t, t))
    k = ["season", "week", "posteam", "defteam"]; fg = p.play_type.eq("field_goal"); made = fg & p.field_goal_result.eq("made"); d = p.kick_distance
    p["kp"] = np.where(made, np.where(d >= 50, 5, np.where(d >= 40, 4, 3)), np.where(fg, -1, 0)) + np.where(p.play_type.eq("extra_point"), np.where(p.extra_point_result.eq("good"), 1, -1), 0)
    p["t_u40"], p["t_40"], p["t_50"] = (fg & (d < 40)).astype(float), (fg & d.between(40, 49)).astype(float), (fg & (d >= 50)).astype(float)
    last = p[p.play_type.isin(["pass", "run", "punt", "field_goal"]) & p.yardline_100.notna()].drop_duplicates(k + ["fixed_drive"], keep="last")[k + ["fixed_drive", "yardline_100", "fixed_drive_result"]]
    dr = last.merge(p.groupby(k + ["fixed_drive"]).kp.sum().reset_index(), on=k + ["fixed_drive"], how="left"); st = dr.fixed_drive_result.isin(STALL); x = {}
    for b, lo, hi in BANDS: x[f"s_{b}"] = (st & dr.yardline_100.between(lo, hi)).astype(float); x[f"p_{b}"] = x[f"s_{b}"] * dr.kp
    x["s_td"] = dr.fixed_drive_result.eq("Touchdown").astype(float); x["p_td"] = x["s_td"] * dr.kp
    g = pd.concat([dr[k], pd.DataFrame(x)], axis=1).groupby(k).sum().reset_index().merge(p.groupby(k)[TRY].sum().reset_index(), on=k, how="outer").fillna(0.0)
    return g.rename(columns={"posteam": "tm", "defteam": "opp"})


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "build":
        import ratings as RT
        C = pd.concat([season(y) for y in range(1999, 2027)], ignore_index=True); g = pd.read_pickle(f"{LAB}/kd/feat0.pkl")[["season", "week", "tm", "opp", "home"]].copy(); n = len(g)
        g = g.merge(C.drop(columns=["opp"]), on=["season", "week", "tm"], how="left"); assert len(g) == n; miss = int(g.s_td.isna().sum()); g = g.fillna({c: 0.0 for c in C.columns if c not in ("season", "week", "tm", "opp")})
        print(f"offense-games {n} (1999-2026), with no drive on file {miss}"); cols = [f"s_{b}" for b, _, _ in BANDS] + ["s_td"] + TRY; dev = g.season.between(2002, 2017) & (g.week >= 3)
        print("a team-game by season:"); print(g.assign(tries=g[TRY].sum(1)).groupby("season")[cols + ["tries"]].mean().round(2).to_string())
        for c in cols:
            tab = {}
            for lam in (3, 6, 12, 24, 48): lg, O, D = RT.ratings(g, c, lam); e = (((lg + O + D) - g[c]) ** 2)[dev].mean(); tab[lam] = (e, lg, O, D)
            lam = min(tab, key=lambda z: tab[z][0]); _, lg, O, D = tab[lam]; g[f"lg_{c}"], g[f"O_{c}"], g[f"D_{c}"] = lg, O, D; v = g[c][dev]
            print(f"{c:7s} pull {lam:2d}  the ratings alone explain {100 * (1 - tab[lam][0] / ((v - lg[dev]) ** 2).mean()):+.2f}% of the stat on 2002-2017   sd of the offense rating {O[dev].std():.3f}, defense {D[dev].std():.3f}", flush=True)
        g.to_pickle(f"{LAB}/kd/curve.pkl")
    else:
        import lab as L
        T = L.T; L.outdoors(); ALL = range(2004, 2027); T["k2"] = L.k2base(ALL); g = pd.read_pickle(f"{LAB}/kd/curve.pkl"); L.head("I"); say = L.say; n = len(T)
        say("I (amendment 2). Where drives stop: K2 + the curve (I1), K2 + field-goal tries by band (I2); k = 2; kdst_v2's rule; no 2004-2017 gate")
        # each band's worth: league kicker points per stall there (per touchdown drive), all earlier seasons
        keys = [b for b, _, _ in BANDS] + ["td"]; tot = g.groupby("season")[[f"s_{b}" for b in keys] + [f"p_{b}" for b in keys]].sum().cumsum().shift(1); g["curve"] = 0.0
        for b in keys: g[f"v_{b}"] = g.season.map(tot[f"p_{b}"] / tot[f"s_{b}"]); g["curve"] += g[f"v_{b}"] * (g[f"O_s_{b}"] + g[f"D_s_{b}"])
        say("   a band's worth, kicker points per drive stalling there (per touchdown drive), league, seasons before 2026: " + ", ".join(f"{b} {tot.loc[2026, f'p_{b}'] / tot.loc[2026, f's_{b}']:.2f}" for b in keys))
        R = [f"{s}_{c}" for c in TRY for s in ("O", "D")]; M = T.merge(g[["season", "week", "tm", "curve"] + R], on=["season", "week", "tm"], how="left"); assert len(M) == n
        for c in ["curve"] + R: T[c] = M[c].values
        sc = T[T.season.between(2004, 2026) & T.k.notna() & T.k2.notna()]; say(f"   scored team-weeks {len(sc)}; with no curve on file {int(sc.curve.isna().sum())}; the curve's sd {sc.curve.std():.3f} kicker points")
        for lab, cols in (("I1 the curve", L.K2 + ["curve"]), ("I2 tries by band", L.K2 + R)):
            T["c"] = L.walk(T, "k", cols, ALL); say(f"   {lab}: weights by the fit through 2025: {L.weights(T, 'k', cols)}"); L.stage2(lab, T, "c", "k2", "k", 2)
            r = L.score(T, "c", "k2", "k", range(2004, 2018)); L.show(lab + ", 2004-2017 (for the record)", r)
        own = []
        for c in [f"s_{b}" for b in keys] + TRY:
            r = [100 * (1 - (((d[f"lg_{c}"] + d[f"O_{c}"] + d[f"D_{c}"]) - d[c]) ** 2).mean() / ((d[c] - d[f"lg_{c}"]) ** 2).mean()) for d in (g[g.season.between(a, b) & (g.week >= 3)] for a, b in ((2002, 2017), (2018, 2025)))]; own.append(f"{c} {r[0]:+.2f}% / {r[1]:+.2f}%")
        say("Report only: how much of each stat its own ratings explain, 2002-2017 / 2018-2025 (below 0 = worse than the league average alone): " + ", ".join(own))
        open(os.path.join(HERE, "out", "i.txt"), "w").write("\n".join(L.OUT) + "\n")
