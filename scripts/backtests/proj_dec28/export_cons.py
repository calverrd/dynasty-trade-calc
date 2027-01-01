#!/usr/bin/env python3
"""PLAN.md, Amendment 2: the build the owner asked for on Dec 28 2026 ("turn the consensus on with team context kept on").
Writes scripts/proj/mix_model_team_cons.json (S4 exactly as cons.py scored it, fit on 2018-2025) and tests/proj/fixtures/mix_team_cons_parity.json into REPO,
then checks the page's own code (REPO's scripts/proj/mix.py) against the scikit-learn fit on every 2026 row through Week 15, and prints the number as the page will
build it (S4 in a week with ranks, today's number in a week with none).
usage: SL=<stack_lab + role_v3 scripts> REPO=<the checkout to write into: main plus the build> RAW_DIR=... LAB_DIR=... python3 export_cons.py {check|export}
check = rows and counts only: no fit, nothing written. Never reads 2026 past Week 15."""
import ast, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
assert len(sys.argv) == 2 and sys.argv[1] in ("check", "export"), __doc__
GO = sys.argv[1]; sys.argv = [sys.argv[0], "check"]     # cons.py and sk.py read their own modes on import: both get "check", so neither scores nor shuffles
import cons                                             # noqa: E402
from cons import *                                      # noqa: E402,F403  rows, season, against, say, L, WE, CONS, curve, Fit, ss, POS, LINE, TC, pd, np
from mixlib import basis                                # noqa: E402  stack_lab: the curve's four terms
REPO = os.environ["REPO"]; import mix                   # noqa: E402  REPO/scripts/proj is on the path already (sk.py)
BLEND = next(ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(REPO, "scripts/proj/build_proj.py"), encoding="utf-8").read()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "BLEND")   # the builder's own shares, read from its source (it can't be imported: it runs)
TOL = 1e-6                                              # the parity bar, in points (PLAN.md, Amendment 2)
OUT = os.path.join(HERE, "out", "export_cons.txt")
r9 = lambda o: [r9(x) for x in o] if isinstance(o, list) else ({k: r9(v) for k, v in o.items()} if isinstance(o, dict) else (float(f"{o:.9g}") if isinstance(o, float) else o))


def stop(ok, what):
    say(("ok   " if ok else "FAIL ") + what)
    if not ok:
        open(OUT, "w").write("\n".join(L) + "\n"); sys.exit("stopped: " + what)


def through_page(m, te):
    """The shown number for every row of te, made by mix.shown() a week at a time from the same things the builder hands it: Sleeper's lines, our number and inputs, the ranks."""
    out = pd.Series(np.nan, index=te.index)
    for _, g in te.groupby("week"):
        g = g.assign(sleeper_id=g.sid.astype(str)); assert not g.sleeper_id.duplicated().any(), "a player twice in one week"
        lines = g.set_index("sleeper_id")[["position", "sl"] + LINE].rename(columns={"position": "pos"}).assign(team="").to_dict("index")
        test = g[g.has_ours > 0].assign(proj=lambda d: d.oursf)[["sleeper_id", "position", "proj"] + [c for c in m["features"] if c not in mix.OWN]]
        ranks = {s: (float(e), float(d) if pd.notna(d) else np.nan) for s, e, d in zip(g.sleeper_id, g.ecr, g.ecr_sd) if pd.notna(e)}
        D = mix.shown(test, lines, ranks, m, BLEND).set_index("sid"); out[g.index] = D.shown.reindex(g.sleeper_id).values
    return out


def as_built(R):
    """What the page will show: S4 in a season-week that has any rank, today's number in one that has none (the builder falls back to mix_model_team.json)."""
    has = R.groupby(["season", "week"]).ecr.transform(lambda x: x.notna().any()).astype(bool); R["built"] = np.where(has, R.S4, R.live); return has


def pairs(R, c, b, lab):
    a, bb, k, _, _ = ss(R, c, b); by = []
    for s, g in R.groupby("season"): x, y, *_ = ss(g.reset_index(drop=True), c, b); by.append(x > y)
    say(f"   {lab}: close start / sit pairs right {100 * a:.2f}% vs {100 * bb:.2f}% ({k} pairs), ahead in {sum(by)} of {len(by)} seasons")


def main():
    G, F = rows(); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; FE0 = ["sl", "oursf", "gap", "has_ours"] + LINE + F + CONS; FE1 = FN + CONS; FH = FE1 + ["isQB", "isRB", "isWR"]
    live = mix.load_model(mix.MODEL_TEAM); tr, te = G[G.season <= 2025].copy(), G[(G.season == 2026) & (G.week <= 15)].copy(); tc = tr[tr.season >= 2020]
    say(f"# The consensus with team context, as built; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; trained on 2018-2025 ({len(tr)} player-games, {int(tc.ecr.notna().sum())} with a rank, 2020-2025); checked on 2026 Weeks 1-15 ({len(te)} player-games, {te.ecr.notna().mean():.0%} with a rank)")
    stop(FN + ["isQB", "isRB", "isWR"] == live["features"], f"the live team model's {len(live['features'])} inputs are this fit's inputs without the consensus three, in the same order")
    stop(not ((G.season == 2026) & (G.week > 15)).any(), "no 2026 row past Week 15")
    if GO == "check": return
    for x in (tr, te): x["ep"] = curve(tc, x); x["E"] = (x.inc + WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl
    fit = Fit(tr, FE1, base="E"); C, R_, T = {}, {}, []
    for p in POS:
        t = tc[(tc.position == p) & tc.ecr.notna()]; A = basis(t.ecr); C[p] = [float(v) for v in np.linalg.solve(A.T @ A + 1e-3 * len(t) * np.diag([0, 1e-3, 1e-3, 1e-3]), A.T @ t.ppr)]   # mixlib.curve's own fit, kept as numbers
        ff, r = fit.R[p]; R_[p] = dict(f=ff, med=[float(v) for v in r[0].statistics_], mu=[float(v) for v in r[1].mean_], sd=[float(v) for v in r[1].scale_], b=[float(v) for v in r[2].coef_], b0=float(r[2].intercept_))
    for it in fit.h._predictors:
        n = it[0].nodes; leaf = n["is_leaf"].astype(bool)
        T.append([[int(-1 if l else f) for l, f in zip(leaf, n["feature_idx"])], [float(0 if l else v) for l, v in zip(leaf, n["num_threshold"])], [int(v) for v in n["missing_go_to_left"]], [int(v) for v in n["left"]], [int(v) for v in n["right"]], [float(v if l else 0) for l, v in zip(leaf, n["value"])]])
    # the curve and the trees' cut points stay at full precision: a rounded cut point flips a player who sits exactly on it
    M = dict(what="scripts/proj/mix.py with team context and the expert consensus ranks: the shown projection in a week whose ranks are out. Written by scripts/backtests/proj_dec28/export_cons.py; don't edit by hand.",
             form="consensus + team context (proj_dec28 PLAN.md: S4 of Amendment 1, built under Amendment 2, Dec 28 2026)", trained=[2018, 2025], rows=len(tr), consensus_from=2020, we=WE, features=FH, curve=C,
             ridge=r9(R_), trees=[[*t[:5], r9(t[5])] for t in T], trees_base=float(np.ravel(fit.h._baseline_prediction)[0]))
    f = os.path.join(REPO, "scripts/proj/mix_model_team_cons.json"); json.dump(M, open(f, "w"), separators=(",", ":"))
    say(f"wrote scripts/proj/mix_model_team_cons.json: {os.path.getsize(f) // 1024} KB, sha256 {hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]}, {len(FH)} inputs, {len(T)} trees")
    m = mix.load_model(f); stop(m is not None, "the page's loader accepts the file"); ref = fit(te).values; h = (te.has_ours > 0).values

    say("\n## Parity (every check must hold or the build stops)")
    epm = np.array([mix.consensus_points(m, p, e) for p, e in zip(te.position, te.ecr)]); k = te.ecr.notna().values
    stop(float(np.abs(epm[k] - te.ep.values[k]).max()) < TOL and np.isnan(epm[~k]).all(), f"A. rank to points: the module's curve against the lab's on {int(k.sum())} ranked rows, largest gap {float(np.abs(epm[k] - te.ep.values[k]).max()):.2e}; no rank gives no points")
    g = float(np.abs(ref - mix.correction(m, te)).max()); stop(g < TOL, f"B. the correction, module against scikit-learn on {len(te)} rows of 2026: largest gap {g:.2e}")
    Y = season(G, 2026, FN, FE0, FE1); assert (Y.index == te.index).all()
    mine = (te.E + np.where(h, mix.correction(m, te), 0)).clip(lower=0).values; g = float(np.abs(mine - Y.S4.values).max()); stop(g < TOL, f"C. base + correction against the S4 that cons.py scores on 2026 (its own fit, made again here): largest gap {g:.2e}")
    pg = through_page(m, te); g = float(np.abs(pg.values - Y.S4.values).max()); stop(pg.notna().all() and g < TOL, f"D. mix.shown() fed a week at a time (lines, our number, inputs, ranks) against the same S4: largest gap {g:.2e} on {len(te)} rows")
    # the ranks really matter, and a missing piece is handled as the lab handles it
    b = te.assign(ep=np.nan, epgap=np.nan, ecr_sd=np.nan); g = float(np.abs(fit(b).values - mix.correction(m, b)).max()); mv = float(np.abs(fit(b).values - ref)[k].max())
    stop(g < TOL and mv > 0.05, f"E. ranks blanked: module against scikit-learn largest gap {g:.2e}; and blanking them moves a ranked player's correction by up to {mv:.2f} (so the ranks are read)")
    b = te.assign(**{c: np.nan for c in TC.MATES}); g = float(np.abs(fit(b).values - mix.correction(m, b)).max()); mv = float(np.abs(fit(b).values - ref).max())
    stop(g < TOL and mv > 0.01, f"F. roster inputs blanked (no roster file): largest gap {g:.2e}; moves a correction by up to {mv:.2f}")
    # G was first "against today's number as the lab makes it" and stopped the first run at 0.66: that compares the file fit on Dec 24's rows with a refit on today's (PLAN.md, Amendment 2, "First run")
    pl = through_page(live, te.assign(ecr=np.nan, ecr_sd=np.nan)); own = (te.inc + np.where(h, mix.correction(live, te), 0)).clip(lower=0); g = float(np.abs(pl.values - own.values).max())
    stop(g < TOL, f"G. the fallback: mix.shown() with no ranks and the team model already on main against the blend plus that file's own correction: largest gap {g:.2e}")
    d = np.abs(pl.values - Y.live.values)[h]; dv = (pl - te.ppr) ** 2 - (Y.live - te.ppr) ** 2; lo, hi, _ = W25.rng_(dv.reset_index(drop=True), te.reset_index(drop=True))
    say(f"     beside: the file on main (fit Dec 24) against the same form fit again on today's rows, {int(h.sum())} player-games with a number of ours: average gap {d.mean():.3f} points, largest {d.max():.2f}; squared error {dv.mean():+.4f} [95% {lo:+.4f}, {hi:+.4f}] (file minus refit; point difference, range by bootstrap)")
    gap = max(abs(mix.consensus_points(m, p, r) - mix.consensus_points(live, p, r)) for p, n in (("QB", 32), ("RB", 60), ("WR", 80), ("TE", 32)) for r in range(1, n + 1))
    say(f"     beside: this file's curve against the one in the models on main (fit Dec 22 from another join of the same archive), ranks 1 to 32 / 60 / 80 / 32: largest gap {gap:.3f} points")

    s = pd.concat([pd.concat([x[x.ecr.notna()].sample(12, random_state=3), x[x.ecr.isna()].sample(4, random_state=3)]) for _, x in te[h].groupby("position")]); cv = lambda v: None if pd.isna(v) else float(v)
    # (Jan 1 2027) every rank in the file is made up: the real ones were FantasyPros', and this file is public. The model and its answers are the real ones
    rng = np.random.default_rng(128); k = s.ecr.notna(); s.loc[k, "ecr"] = np.round(rng.uniform(1, s.position.map(dict(QB=32, RB=60, WR=80, TE=32)).astype(float)[k]), 1); s.loc[k, "ecr_sd"] = np.round(rng.uniform(.8, 9, int(k.sum())), 2)
    s["ep"] = [mix.consensus_points(m, p, e) for p, e in zip(s.position, s.ecr)]; s["E"] = (s.inc + WE * (s.ep - s.inc)).fillna(s.inc); s["epgap"] = s.ep - s.sl
    nr, nm = s.assign(ep=np.nan, epgap=np.nan, ecr_sd=np.nan), s.assign(**{c: np.nan for c in TC.MATES})
    rows_ = [dict(position=a.position, ecr=cv(a.ecr), today=float(a.inc), mixed=float(a.E), x={c: cv(a[c]) for c in FH}, correction=float(c1), correction_no_ranks=float(c2), correction_no_rosters=float(c3)) for (_, a), c1, c2, c3 in zip(s.iterrows(), fit(s), fit(nr), fit(nm))]
    f = os.path.join(REPO, "tests/proj/fixtures/mix_team_cons_parity.json")
    json.dump(dict(what="64 player-games of 2026 Weeks 1-15 (no names; 12 ranked, by made-up ranks, and 4 unranked a position) with the correction scikit-learn's own fitted objects give: as is, with the ranks blank, and with the roster inputs blank (proj_dec28/export_cons.py)", rows=rows_), open(f, "w"), separators=(",", ":"))
    say(f"wrote tests/proj/fixtures/mix_team_cons_parity.json: {len(rows_)} rows")

    say("\n## As built: S4 in a week with ranks, today's number in a week with none (report only; 1 look on 2022-2025, which S4 has already used)")
    R = pd.concat([season(G, S, FN, FE0, FE1) for S in (2022, 2023, 2024, 2025)]).reset_index(drop=True); has = as_built(R); Y = Y.reset_index(drop=True); hy = as_built(Y)
    say(f"2022-2025: {len(R)} player-games; {int((~has).sum())} in the {R[~has].groupby(['season', 'week']).ngroups} season-weeks with no rank at all (" + ", ".join(f"{s} W{w}" for (s, w), _ in R[~has].groupby(["season", "week"])) + ")")
    say(f"2026 Weeks 1-15: {len(Y)} player-games; {int((~hy).sum())} in weeks with no rank")
    a = against(R, "built", "live", "As built against today's number, 2022-2025"); against(R, "S4", "live", "S4 as scored (every week on the new model) against today's number, 2022-2025: must repeat out/cons.txt")
    if (~has).any(): against(R, "built", "S4", "As built against S4 as scored (they differ only in the weeks with no rank)")
    v = against(Y, "built", "live", "As built against today's number, 2026 Weeks 1-15 (a used veto)")
    stop(a["d"] < 0, "as built is not worse than today's number on 2022-2025 (point difference below 0)"); stop(not (v["d"] > 0 and v["a"] < v["b"]), "2026 Weeks 1-15 do not veto it")

    say("\n## Old against new on 2026 Weeks 1-15, through the page's own code (CLAUDE.md rule 9; a used veto window, so a description)")
    Y["old"], Y["new"] = pl.values, pg.values; mv = (Y.new - Y.old).abs(); rk = Y.ecr.notna()
    say(f"old = mix.shown() with the team model on main and no ranks (what the page showed); new = mix.shown() with the new model and the ranks. {len(Y)} player-games.")
    say(f"   the shown number moves {mv.mean():.2f} points on average ({mv[rk].mean():.2f} with a rank, {mv[~rk].mean():.2f} without), {int((mv >= 1).sum())} by 1+ ({(mv >= 1).mean():.1%}), {int((mv >= 2).sum())} by 2+, largest {mv.max():.1f}; average change {float((Y.new - Y.old).mean()):+.3f}")
    for p in POS: q = Y.position == p; say(f"   {p}: {int(q.sum())} player-games, moves {mv[q].mean():.2f} on average, {int((mv[q] >= 1).sum())} by 1+, average change {float((Y.new - Y.old)[q].mean()):+.3f}")
    against(Y, "new", "old", "New against old, 2026 Weeks 1-15")

    say("\n## The tested rates the page states (2022-2026, each season by a model fit on earlier ones; 2026 through Week 15)")
    A = pd.concat([R, Y]).reset_index(drop=True)
    pairs(A, "live", "sl", "today's number against Sleeper (the page says 57.5% vs 56.4% today; dec24_day/out/wk_page.txt)"); pairs(A, "built", "sl", "as built against Sleeper"); pairs(A, "built", "live", "as built against today's number")
    dv = (A.built - A.ppr) ** 2 - (A.live - A.ppr) ** 2; lo, hi, _ = W25.rng_(dv, A); say(f"   as built against today's number, squared error, 2022-2026 pooled: {dv.mean():+.4f} [95% {lo:+.4f}, {hi:+.4f}] (point difference; range by bootstrap); 2026 is a used veto, so this is a description, not a test")
    open(OUT, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
