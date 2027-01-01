#!/usr/bin/env python3
"""J142 (PLAN.md): the rest-of-season number with the projections, the experts' ranks, or both. usage: RAW_DIR= REDRAFT=<that site's repo> INJ=<injuries_<y>.csv> ROST=<roster_weekly_<y>.csv> python3 lab.py {--trial|--run}
--trial: made-up projections, made-up ranks: how often each look passes. --run: the real ones, once; out/run.txt. Needs next_number/prep.py's rows"""
import importlib.util, os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "proj"), os.path.join(HERE, ".."), os.path.expanduser(os.environ["REDRAFT"]) + "/scripts/proj"]
import ros_model as M, ros_blend as RB; from stamp import stamp; from season_final import once
argv, sys.argv = sys.argv, sys.argv[:1]; sp = importlib.util.spec_from_file_location("next_number", os.path.join(HERE, "..", "next_number", "lab.py")); J = importlib.util.module_from_spec(sp); sys.modules["next_number"] = J; sp.loader.exec_module(J); sys.argv = argv      # J141's rows; it reads 2026 only when asked with --jan
RAW, INJ, ROST = (os.path.expanduser(os.environ[k]) for k in ("RAW_DIR", "INJ", "ROST")); FLOOR, NEED, TAIL, DRAWS, DAYS = .01, 4, 1.25, 4000, 8      # N330
FORMS = {"T": (False, False), "P": (False, True), "E": (True, False), "PE": (True, True)}      # (ranks, projection)


def known(R):
    """R with the ranks and tags of each set: ecr_tue, tag_tue, ecr_end, tag_end, and whether a rank list was near enough (ok). The redraft lab's own reading (ros_lab/run4.py, attach)"""
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & (g.season < 2026)]; end = pd.to_datetime(g.gameday).groupby([g.season, g.week]).max()
    i = pd.read_csv(f"{RAW}/db_playerids.csv", dtype=str)[["fantasypros_id", "gsis_id"]].dropna(); i = i[(i.fantasypros_id != "NA") & (i.gsis_id != "NA")].drop_duplicates("fantasypros_id").set_index("fantasypros_id").gsis_id
    e = pd.read_parquet(f"{RAW}/fpecr.parquet", columns=["fp_page", "scrape_date", "id", "ecr"]); e = e[e.fp_page.isin(RB.PAGES)].assign(day=lambda x: pd.to_datetime(x.scrape_date), pid=lambda x: x.id.astype(str).map(i)).dropna(subset=["pid"]); days = np.sort(e.day.unique()); snap = {d: x.sort_values("ecr").drop_duplicates("pid").set_index("pid").ecr for d, x in e.groupby("day")}
    Y = range(2020, 2026); k = ["season", "week", "gsis_id"]; inj = pd.concat([pd.read_csv(f"{INJ}/injuries_{y}.csv", low_memory=False) for y in Y]); inj = inj[inj.game_type == "REG"].drop_duplicates(k).set_index(k).report_status.to_dict()
    ros = pd.concat([pd.read_csv(f"{ROST}/roster_weekly_{y}.csv", usecols=[*k, "status", "game_type"], low_memory=False) for y in Y]); ros = ros[ros.game_type == "REG"].drop_duplicates(k).set_index(k).status.to_dict()
    tag = lambda s, w, p: "IR" if ros.get((s, w, p)) == "RES" else (inj.get((s, w, p)) if isinstance(inj.get((s, w, p)), str) else ""); out = []
    for (s, c), x in R[R.season >= 2020].groupby(["season", "k0"]):
        x = x.copy(); t = end[(s, c)]; a, b = [d for d in days if d <= t][-1:], [d for d in days if d > t][:1]
        if not a or not b or max((t - a[0]).days, (b[0] - t).days) > DAYS: continue
        x["ecr_tue"], x["ecr_end"] = x.pid.map(snap[a[0]]), x.pid.map(snap[b[0]]); x["tag_tue"], x["tag_end"] = [tag(s, c, p) for p in x.pid], [tag(s, c + 1, p) for p in x.pid]; out.append(x)
    return pd.concat(out)


def made(K, form, which, N, ecr, g, pts, n):
    """a form's chance to play and points a game for 2021 to 2025, each season by earlier ones. which: tue or end"""
    ranks, heard = FORMS[form]; av, pg = np.full(len(K), np.nan), np.full(len(K), np.nan); has = ~np.isnan(N); gap = np.where(has, N - K.spg.values, 0.0); se, po, tg = K.season.values, K.position.values, K[f"tag_{which}"].values
    for p in M.POS:
        m = np.flatnonzero(po == p); A, G = RB.features(K.av.values[m], K.spg.values[m], ecr[m], tg[m], n[m], ranks); G = np.column_stack([G, has[m].astype(float), *([gap[m]] if heard else [])]); y = n[m] > 0
        for S in range(2021, 2026):
            t, h = (se[m] < S) & y, se[m] == S; u = t & (g[m] > 0); a = M.lstsq(A[t], g[m][t] / n[m][t], np.ones(t.sum())); b = M.lstsq(G[u], pts[m][u] / g[m][u], g[m][u]); av[m[h]] = np.clip(A[h] @ a[:-1] + a[-1], .01, 1); pg[m[h]] = np.clip(G[h] @ b[:-1] + b[-1], .1, None)
    return av, pg


def grade(K, new, old, g, pts, n, draws=DRAWS):
    """new against old, each (chance, points a game), on the graded men of 2021 to 2025"""
    D = K[["pid", "season", "k0", "position", "std_pts"]].assign(g=g, pts=pts, n=n, a1=new[0], p1=new[1], a0=old[0], p0=old[1]); D = D[(D.season > 2020) & (D.n > 0)]; D = pd.concat([x.sort_values("std_pts", ascending=False).head(J.POOL[p]) for (_, _, p), x in D.groupby(["season", "k0", "position"])], ignore_index=True); assert not D[["a1", "p1", "a0", "p0"]].isna().any().any()
    y = D.pts / D.n; D["old"] = (D.a0 * D.p0 - y).abs(); D["d"] = (D.a1 * D.p1 - y).abs() - D.old; z = (D.g > 0).values; r = (D.pts / D.g.where(D.g > 0, 1)).values; q = float((((D.p1 - r) ** 2 - (D.p0 - r) ** 2)[z]).mean())
    def rng(x, al=TAIL): v = x.groupby("pid").d.agg(["sum", "count"]).values; v = v[np.random.default_rng(7).integers(0, len(v), (draws, len(v)))].sum(1); return tuple(np.percentile(v[:, 0] / v[:, 1], [al, 100 - al]))
    s = D.groupby("season").d.mean(); pos = {p: (x.d.mean(), *rng(x)) for p, x in D.groupby("position")}; R = dict(n=len(D), men=D.pid.nunique(), old=D.old.mean(), d=D.d.mean(), r=rng(D), s=s, pos=pos, q=q, D=D); R["rules"] = [R["d"] <= -FLOOR * R["old"] and R["r"][1] < 0, int((s < 0).sum()) >= NEED, q < 0, not any(lo > 0 for _, lo, _ in pos.values())]; return R


def line(nm, r):
    s = r["s"]; se = s.std(ddof=1) / np.sqrt(len(s)) * 2.776; print(f"  {nm}: {r['old']:.3f} -> {r['old'] + r['d']:.3f}, {r['d']:+.3f} [97.5% {r['r'][0]:+.3f}, {r['r'][1]:+.3f}] | " + " ".join(f"{k} {v:+.3f}" for k, v in s.items()) + f" | the five seasons alone (95%) [{s.mean() - se:+.3f}, {s.mean() + se:+.3f}] | " + "; ".join(f"{p} {d:+.3f} [{a:+.3f}, {b:+.3f}]" for p, (d, a, b) in r["pos"].items()) + f" | games played, squared {r['q']:+.2f}")


def rows():
    """the rows with a rank list near enough; the two sets' targets"""
    R = J.today(); R["i"] = np.arange(len(R)); g, pts, n = R.ros_games.values.astype(float), R.ros_pts.values.astype(float), R.ros_team_games.values.astype(float); g2, pts2, n2 = J.later(R); K = known(R); i = K.i.values; return R, K, i, {"tue": (g[i], pts[i], n[i]), "end": (g2[i], pts2[i], n2[i])}


def look(K, Y, N, E, new, old, draws=DRAWS):
    """a look on both sets: N, E the projection and the rank by set"""
    r = {w: grade(K, *(made(K, f, w, N[w], E[w], *Y[w]) for f in (new, old)), *Y[w], draws=draws) for w in Y}; rules = r["tue"]["rules"] + [r["end"]["d"] <= 0]; return r, rules, all(rules)


def main(real):
    R, K, i, Y = rows(); print(f"{len(K)} rows with a rank list near enough, seasons " + " ".join(f"{s}:{c}" for s, c in K.groupby('season').size().items())); E = {w: K[f"ecr_{w}"].values.astype(float) for w in Y}
    P = J.sleeper(); a, b = J.numbers(R, P); N = {"tue": a[i], "end": b[i]}
    if not real:
        rg = np.random.default_rng(1); y = {w: np.where(g > 0, p / np.maximum(g, 1), K.spg) for w, (g, p, n) in Y.items()}; near = lambda c: K.spg.values + c * (y["tue"] - K.spg.values) + rg.normal(0, 3.0, len(K)); T = {}
        for _ in range(40):
            for nm, c in (("nothing new", 0.0), ("a sixth of the way", 1 / 6)):
                v = {w: np.clip(near(c), .1, None) for w in Y}; k = {w: pd.Series(-near(c)).groupby([K.season.values, K.k0.values, K.position.values]).rank().values for w in Y}
                for lk, (x, _, ok) in (("look 1, a projection", look(K, Y, v, E, "PE", "E", 400)), ("look 2, a rank", look(K, Y, N, k, "PE", "P", 400))): T.setdefault((lk, nm), []).append((ok, x["tue"]["d"]))
        for (lk, nm), v in T.items(): print(f"trial, {lk} that knows {nm}: passes {sum(o for o, _ in v)} of 40, moves the miss {np.mean([d for _, d in v]):+.3f}")
        return
    print("ranked, of the graded pool's rows: " + ", ".join(f"{w} {100 * np.mean(~np.isnan(E[w][K.std_pts.values > 0])):.0f} in 100" for w in Y) + " | with a tag: " + ", ".join(f"{w} {100 * np.mean(K[f'tag_{w}'].values != ''):.0f}" for w in Y))
    for nm, x, o in (("Look 1, the projection beside the ranks (PE against E)", "PE", "E"), ("Look 2, the ranks beside the projection (PE against P)", "PE", "P")):
        r, rules, ok = look(K, Y, N, E, x, o); print(f"\n{nm}: {r['tue']['n']} rows of {r['tue']['men']} men, 2021-2025"); line("Tuesday", r["tue"]); line("weekend", r["end"]); print(f"  (a) 1% and its range under 0: {rules[0]} | (b) {int((r['tue']['s'] < 0).sum())} of 5 seasons: {rules[1]} | (c) games played: {rules[2]} | (d) no position shown worse: {rules[3]} | (e) weekend not higher: {rules[4]} -> {'PASSES' if ok else 'no pass'}")
    print("\nReadings, no verdict:")
    for nm, x, o in (("the projection with the tags in, no ranks (P against T; J141 with the tags)", "P", "T"), ("the ranks without the projection (E against T)", "E", "T")): r, _, _ = look(K, Y, N, E, x, o); print(nm); line("Tuesday", r["tue"]); line("weekend", r["end"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--trial"]: print(stamp(__file__)); main(False)
    elif sys.argv[1:] == ["--run"]:
        with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); main(True)
    else: sys.exit(__doc__)
