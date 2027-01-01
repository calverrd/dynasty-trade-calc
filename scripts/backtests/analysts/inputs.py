#!/usr/bin/env python3
"""The four analysts' college inputs, rebuilt from free files (PLAN.md). NO NFL RESULT IS READ: result columns are dropped as each file opens.
usage: RAW=<folder: player_box, team_box, cfb_schedule, usage_players 2004-2022, combine.csv> python3 inputs.py -> out/inputs_{WR,RB,TE}.csv, out/inputs.txt"""
import os, sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); V3 = os.path.join(HERE, "..", "prospects_v3"); sys.path.insert(0, V3)
import numpy as np, pandas as pd, wr_build_inputs as B, pos_build_inputs as Q   # the site's own college readers, player match and constants
RAW = os.path.expanduser(os.environ["RAW"]); LAST = 2022; L = []; say = lambda s="": (print(s, flush=True), L.append(str(s))); z0 = lambda s: s.fillna(0.0)
FACTOR = {1: 1.25, 2: 1.05, 3: .80, 4: .75, 5: .50}                 # Analyst 4's class-year multipliers (N253)
SOS, AGE, FLOOR = dict(WR=B.SOS, RB=Q.SOS_YDS, TE=Q.SOS_TE), dict(WR=B.AGE, RB=Q.AGE, TE=Q.AGE), .10      # on file: prospects_v3
MIN_G, MIN_T, SHRINK = 6, 30, 30                                    # 6 games and 30 targets: prospect_ideas_lab. SHRINK: a career rate is pulled to average by 30 targets (N253)


def pool():
    P, fbs = B.college_seasons(B.Raw(RAW), LAST); U = pd.concat([pd.read_parquet(f"{RAW}/usage_players_{y}.parquet") for y in range(2004, LAST + 1)]); U = U[U.player_id > 0].astype({"player_id": "int64"})
    U["team_id"] = pd.to_numeric(U.pos_team_id, errors="coerce"); U = U[U.team_id.notna()].astype({"team_id": "int64"}); k = ["season", "team_id", "athlete_id"]
    U = U.rename(columns={"player_id": "athlete_id", "receptions": "u_rec", "receiving_yards": "u_yd", "first_downs": "u_fd", "successful_plays": "u_ok", "opportunities": "u_opp", "targets": "u_tg", "team_targets": "u_team", "target_epa": "u_epa"})
    P = P.merge(U.drop_duplicates(k)[k + ["u_rec", "u_yd", "u_fd", "u_ok", "u_opp", "u_tg", "u_team", "u_epa"]], on=k, how="left"); T = P.groupby(["season", "team_id"]).agg(t_car=("car", "sum"), t_rec=("rec", "sum")).reset_index(); P = P.merge(T, on=["season", "team_id"]); f = P.gp / P.tg
    P["att"], P["ply"], P["cmp"] = P.t_att * f, (P.t_att + P.t_car) * f, P.t_rec * f                             # what his team threw, ran and completed while he played
    # passer rating on throws to him, without interceptions (the free files don't say whose they were); yards and catches from the same file
    t = P.u_tg.where(P.u_tg >= 1); P["prt"] = ((((P.u_rec / t) - .3) * 5).clip(0, 2.375) + (((P.u_yd / t) - 3) * .25).clip(0, 2.375) + ((z0(P.rtd) / t) * 20).clip(0, 2.375) + 2.375) / 6 * 100; P["ok"], P["ept"], P["cr"], P["ypr"] = P.u_ok / P.u_opp.where(P.u_opp >= 1), P.u_epa / t, P.u_rec / t, P.u_yd / P.u_rec.where(P.u_rec >= 1)
    G = P[P.fbs & (P.gp >= MIN_G) & (P.u_tg >= MIN_T)]; P["cax"] = np.nan                                       # each rate against the same season's regulars: the share of misses that names the target swings by season
    for y, g in G.groupby("season"):
        i = P.season == y; b = np.polyfit(g.ypr, g.cr, 1); P.loc[i, "cax"] = P.cr[i] - np.polyval(b, P.ypr[i]); r = P[P.index.isin(g.index)]
        for c in ("prt", "ok", "ept", "cax"): P.loc[i, c] = (P.loc[i, c] - r[c].mean()) / r[c].std()
    return P, fbs


def career(S, yr, age, hs, pos):
    S = S[(S.season < yr) & S.fbs & (S.gp >= np.minimum(B.GAMES, .5 * S.tg))].sort_values("season")
    if not len(S): return {}
    if pd.isna(hs): hs = int(S.season.min())
    a = np.array([age - (yr - s) + (4 / 12 + 3 / 365) if pd.notna(age) else 18.6 + s - hs for s in S.season]); clock = .5 * (a - 18.6) + .5 * (S.season.values - hs); cy = np.clip(S.season.values - hs + 1, 1, 5).astype(int); w = np.array([FACTOR[c] for c in cy]); sos, ag, s4 = SOS[pos], AGE[pos], S.sos.values - 4      # age: at the draft (28 April) less the time since 1 September
    ryd, yds = z0(S.ryd).values, (z0(S.ryd) + z0(S.uyd)).values; adj = lambda x: np.log(np.maximum(x, 0) + FLOOR) + sos * s4 - ag * clock; yp = ryd / S.att.values; o = dict(n_s=len(S), hs=hs); A = adj(yp)
    o["best1"], o["best2"] = A.max(), np.sort(A)[-2:].mean()                                                    # Analyst 2: his two best seasons of adjusted yards per team pass, averaged
    o["fd"] = np.log(z0(S.u_fd).sum() / S.att.sum() + .02) if S.u_fd.notna().any() else np.nan                    # Analyst 2: first downs, a team pass standing in for a route
    o["early"] = np.log((w * ryd * np.exp(sos * s4)).sum() / (w * S.att.values).sum() + FLOOR)                    # Analyst 1: career, early years counting more
    rate = lambda c, n: (lambda v, m: (v[m] * n[m]).sum() / (n[m].sum() + SHRINK) if m.any() else np.nan)(S[c].values, np.isfinite(S[c].values) & (n > 0)); tg, op = z0(S.u_tg).values, z0(S.u_opp).values
    o["rating"], o["ok"] = rate("prt", tg), rate("ok", op); g = (S.gp.values >= MIN_G) & (tg >= MIN_T)
    if g.any(): i = np.where(g)[0][np.argmax((ryd / S.t_yd.values)[g])]; o["epa"], o["catch"] = S.ept.values[i] * FACTOR[cy[i]], .67 * S.cax.values[i] * FACTOR[cy[i]] + .33 * rate("cax", tg)      # Analyst 4: his peak season by the class-year factor
    x = np.log(np.maximum(ryd / S.att.values if pos != "RB" else yds / S.ply.values, 0) + FLOOR) + sos * s4; o["seas"] = list(zip(cy.tolist(), x.tolist()))      # Analyst 3: each season, scored below
    o["rshare"] = (np.log(z0(S.rec).values / S.cmp.values + .02) + sos * s4 - ag * clock).max(); o["scrim"] = yds.sum() / S.gp.sum(); o["tshare"] = (z0(S.u_tg) / S.u_team).values[-1] if S.u_tg.notna().values[-1] else np.nan; return o


def main():
    P, fbs = pool(); PR = P[(P.team_id.isin(fbs) | (P.tg > 1)) & P.team.notna() & ~P.team.astype(str).str.contains(r"All-Star|^National$|^American$")]; by = dict(list(P.groupby("athlete_id"))); say(f"# college inputs, seasons 2004-{LAST}; {len(P)} player-seasons; no NFL result read")
    cb = pd.read_csv(f"{RAW}/combine.csv"); cb = cb[cb.season.between(2005, 2023)]; h = cb.ht.astype(str).str.extract(r"(\d+)-(\d+)").astype(float); cb["ss"] = cb.wt * 200 / cb.forty ** 4; cb["k"] = cb.player_name.map(B.norm)
    for pos in ("WR", "RB", "TE"):
        D = pd.read_csv(os.path.join(V3, f"{pos.lower()}_inputs.csv")); D = D.drop(columns=[c for c in D if c.startswith("best_") and c not in ("best_ypg",)]); D = D[D.yr.between(2011, 2023)].reset_index(drop=True); D["aid"] = B.link(D, PR) if pos == "WR" else D.aid
        R = pd.DataFrame([career(by[int(r.aid)], r.yr, r.age, r.hs, pos) if pd.notna(r.aid) and int(r.aid) in by else {} for r in D.itertuples()]); O = pd.concat([D[["yr", "pick", "name"]], R.drop(columns=["hs"])], axis=1)
        # Analyst 3: each season against drafted players' seasons in the same college year; the average over his seasons, and whether it's above 0
        a = pd.DataFrame([(i, c, v) for i, s in enumerate(O.seas) if isinstance(s, list) for c, v in s], columns=["i", "c", "v"]); a["z"] = a.groupby("c").v.transform(lambda v: (v - v.mean()) / v.std()); O["xp"] = a.groupby("i").z.mean(); O["xpos"] = (O.xp > 0).astype(float).where(O.xp.notna()); O = O.drop(columns="seas")
        c = cb[cb.pos.isin(["TE", "FB", "WR"] if pos == "TE" else [pos, "FB"] if pos == "RB" else [pos])].copy(); z = lambda v: (v - v.mean()) / v.std(); c["ath"] = pd.concat([z(c.ss), z(c.broad_jump), z(c.vertical)], axis=1).mean(axis=1); m = O.assign(k=O.name.map(B.norm)).merge(c.drop_duplicates(["season", "k"])[["season", "k", "ss", "ath", "broad_jump"]], left_on=["yr", "k"], right_on=["season", "k"], how="left"); O["ss"], O["ath"] = m.ss.values, m.ath.values
        say(f"\n{pos}: {len(O)} drafted, classes 2011-2023; matched to college seasons {O.n_s.notna().mean():.0%}")
        if pos == "WR": prod = D.production; say(f"  best single season against the file's own `production` (PPR points, same constants): correlation {O.best1.corr(prod):.3f}")
        else: say(f"  best single season rebuilt against the file's own `ryd_adj`: " + (f"correlation {O.best1.corr(D.ryd_adj):.3f}, average gap {(O.best1 - D.ryd_adj).abs().mean():.3f}"))
        for c in ("best1", "best2", "fd", "early", "rating", "ok", "epa", "catch", "xp", "xpos", "rshare", "scrim", "tshare", "ss", "ath"): v = O[c]; say(f"  {c:7s} on file {v.notna().mean():4.0%}  average {v.mean():+7.2f}  sd {v.std():6.2f}  with log pick {v.corr(np.log(O.pick)):+.2f}  by half (2011-16 / 2017-23) {v[O.yr <= 2016].mean():+.2f} / {v[O.yr > 2016].mean():+.2f}")
        O.round(5).to_csv(os.path.join(HERE, "out", f"inputs_{pos}.csv"), index=False)
    open(os.path.join(HERE, "out", "inputs.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
