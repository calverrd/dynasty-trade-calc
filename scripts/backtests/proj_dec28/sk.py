#!/usr/bin/env python3
"""Weekly player projections, three ideas from the outside research (PLAN.md, part S), against the live form on the live form's own inputs.
S1  the week of the season among the correction's inputs (week, and a flag for Weeks 1-4)
S2  the correction fit with the rows inside FantasyPros' weekly pool counted twice
S3  QBs only: the correction's ridge penalty set to half the QB rows (Dec 25's form A, which gained only at QB), scored on 2026 Weeks 1-15, which form A never read
Rows, the live form, the measures and the ranges are stack_lab's, dec24_day's and weekly_dec25's, imported, not copied.
usage: SL=<stack_lab + role_v3 scripts> REPO=<an export of main> RAW_DIR=... LAB_DIR=... python3 sk.py {check|score}
check = rows and the live form against the Dec 25 printout only; no candidate is fit or scored. Never reads 2026 past Week 15."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[1]; sys.argv = sys.argv[:1]; sys.path[:0] = [os.path.join(HERE, "..", "dec24_day"), os.path.join(HERE, "..", "weekly_dec25"), os.path.join(HERE, "..")]
from wk_lib import *     # noqa: E402,F403  load, rep, ss, bmae, LINE, frame, POS, Fit, K3, LAB and the sklearn pieces
import lab as W25        # noqa: E402  weekly_dec25/lab.py: rng_ (the wider of the player and season-week cluster ranges, 3,000 draws)
sys.path.insert(0, os.path.join(os.environ["REPO"], "scripts/proj")); import team_context as TC   # noqa: E402
OLD, NEW4 = [2018, 2019, 2020, 2021], [2022, 2023, 2024, 2025]
EARLY = 4                                           # S1's flag: Weeks 1-4 (hand-set for the lab: the weeks with under four games of this season behind them)
WT = 2.0                                            # S2: a pool row counts twice (hand-set for the lab; one value, no grid)
POOL = {"QB": 20, "RB": 40, "WR": 50, "TE": 15}     # S2: FantasyPros' in-season accuracy pool sizes (its methodology page)
TIME = ["week_n", "wk_early"]; L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))


def rows():
    G = load(); G["player_id"] = G.player_id.astype(object); A = pd.read_pickle(LAB + "/tc_rows.pkl"); G = G.merge(A[K3 + TC.NEW], on=K3, how="left"); assert not G.duplicated(K3).any()
    from season_final import last_week; cap = last_week(os.environ.get("RAW_DIR"))      # (Dec 30, for J86) 15, as filed; 18 once the season is final and every file build_proj.py reads is whole in RAW_DIR
    assert not ((G.season == 2026) & (G.week > cap)).any(), f"a 2026 week past {cap} is in the rows"
    G["week_n"] = G.week.astype(float); G["wk_early"] = (G.week <= EARLY).astype(float)
    G["pool"] = (G.groupby(["season", "week", "position"]).sl.rank(ascending=False, method="first") <= G.position.map(POOL)).astype(float)   # by Sleeper's number, among the players who took the field
    return G.reset_index(drop=True), [c for c in frame()["F"]]


def _ridge(a): return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=a))


class FitW(Fit):
    """S2: the live form with pool rows counted WT times (weights scaled to average 1 within each fit, so the penalty means what it does unweighted)"""
    def __init__(s, tr, f):
        super().__init__(tr, f); y = tr.ppr - tr.inc; w = np.where(tr.pool.values > 0, WT, 1.0)
        for p in POS: m = (tr.position == p).values; t = tr[m]; ff = s.R[p][0]; s.R[p] = (ff, _ridge(3000.).fit(t[ff], y[m], ridge__sample_weight=w[m] / w[m].mean()))
        s.h = HistGradientBoostingRegressor(max_depth=3, learning_rate=.03, max_iter=150, min_samples_leaf=200, l2_regularization=50., random_state=42).fit(tr[f + ["isQB", "isRB", "isWR"]], y, sample_weight=w / w.mean())


class FitQ(Fit):
    """S3: the live form, the ridge penalty for QBs half the QB rows (weekly_dec25's FitN, QB only); every other position's fit is the live one"""
    def __init__(s, tr, f):
        super().__init__(tr, f); y = tr.ppr - tr.inc; m = tr.position == "QB"; t = tr[m]; ff = s.R["QB"][0]; s.pen = .5 * len(t); s.R["QB"] = (ff, _ridge(s.pen).fit(t[ff], y[m]))


def folds(G, FN, cands):
    out = []
    for S in OLD + NEW4:
        k = (G.season.isin(OLD) & (G.season != S)) if S in OLD else (G.season < S); te = G[G.season == S].copy(); h = te.has_ours > 0
        for c, make in cands.items(): te[c] = (te.inc + np.where(h, make(G[k])(te), 0)).clip(lower=0).values
        out.append(te); print(S, len(te), flush=True)
    return pd.concat(out).reset_index(drop=True)


def verdict(R, c, what, al):
    e = lambda x: (R[x] - R.ppr) ** 2; dv = e(c) - e("live"); s = dv.groupby(R.season).mean(); o, n = R.season.isin(OLD), R.season.isin(NEW4); lo, hi, _ = W25.rng_(dv, R, al); bad, txt = [], []
    moved = int((np.abs(R[c] - R.live) > 1e-9).sum()); assert moved > 0, f"{c} moves no row"
    for p in POS: m = R.position == p; l, u, _ = W25.rng_(dv[m], R[m]); bad.append(l > 0); txt.append(f"{p} {dv[m].mean():+.3f} [{l:+.3f}, {u:+.3f}]")
    z = [W25.rng_(dv[m], R[m]) for m in (o, n)]; a, b, k, _, _ = ss(R, c, "live"); bm = bmae(R, c) - bmae(R, "live"); a2, b2, _, _, _ = ss(R[n].reset_index(drop=True), c, "live")
    say(f"\n{c}. {what}\n   squared error against the live form (point differences; ranges by bootstrap): all eight {dv.mean():+.4f} [{100 * (1 - 2 * al):.1f}% {lo:+.4f}, {hi:+.4f}], {(s < 0).sum()} of 8 | 2018-2021 {dv[o].mean():+.4f} [95% {z[0][0]:+.4f}, {z[0][1]:+.4f}], {(s[OLD] < 0).sum()} of 4 | 2022-2025 {dv[n].mean():+.4f} [95% {z[1][0]:+.4f}, {z[1][1]:+.4f}], {(s[NEW4] < 0).sum()} of 4")
    say("   " + "  ".join(txt) + f"\n   rows moved {moved} of {len(R)}; bias-matched miss {bm:+.4f}; start/sit {100 * a:.2f}% vs {100 * b:.2f}% ({k} pairs; 2022-2025 {100 * a2:.2f}% vs {100 * b2:.2f}%); bias {(R[c] - R.ppr).mean():+.3f} (live {(R.live - R.ppr).mean():+.3f})")
    ok = [bool(hi < 0), bool(dv[o].mean() < 0 and (s[OLD] < 0).sum() >= 3), bool((s[NEW4] < 0).sum() >= 3 and not any(bad)), bool(bm <= 0 and a >= b)]; say(f"   conditions 1-4: {ok} " + ("PASS" if all(ok) else "NO PASS")); return all(ok)


def y26(G, FN, c, make, pos=None):
    """the form fit on 2018-2025, on 2026 Weeks 1-15 (pos: those positions' rows only)"""
    tr, te = G[G.season <= 2025], G[(G.season == 2026) & (G.week <= 15)].copy(); h = te.has_ours > 0
    for x, mk in (("live", lambda t: Fit(t, FN)), (c, make)): te[x] = (te.inc + np.where(h, mk(tr)(te), 0)).clip(lower=0).values
    if pos: assert (np.abs(te[c] - te.live)[~te.position.isin(pos)] < 1e-9).all(), "a position outside the test moved"; te = te[te.position.isin(pos)]
    te = te.reset_index(drop=True); dv = (te[c] - te.ppr) ** 2 - (te.live - te.ppr) ** 2; lo, hi, _ = W25.rng_(dv, te); a, b, k, _, _ = ss(te, c, "live"); moved = int((np.abs(te[c] - te.live) > 1e-9).sum()); assert moved > 0, f"{c} moves no 2026 row"
    say(f"   2026 Weeks 1-15{' (' + ', '.join(pos) + ')' if pos else ''}: {len(te)} player-games, rows moved {moved}; squared error {dv.mean():+.4f} [95% {lo:+.4f}, {hi:+.4f}]; start/sit {100 * a:.2f}% vs {100 * b:.2f}% ({k} pairs); bias-matched miss {bmae(te, c) - bmae(te, 'live'):+.4f}")
    return dv.mean(), lo, hi, a, b


def main():
    G, F = rows(); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; G8 = G[G.season <= 2025].reset_index(drop=True)
    say(f"# Weekly player projections, part S; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; {len(G8)} player-games Sleeper projected and who were on the field, 2018-2025 (8 seasons); live form = {len(FN)} inputs")
    if MODE == "check":
        R = folds(G8, FN, {"live": lambda t: Fit(t, FN)}); say(str(R.groupby("season").size().to_dict()))
        for lab, S in (("2018-2021, each season held out of the other three", OLD), ("2022-2025, walk-forward", NEW4)): print("\n# " + lab); rep(R[R.season.isin(S)].reset_index(drop=True), ["inc", "sl", "live"], base="live")
        say(f"pool rows (S2): {G8.pool.mean():.3f} of rows; early rows (S1): {G8.wk_early.mean():.3f}; 2026 Weeks 1-15 rows held for S3: {int(((G.season == 2026)).sum())} ({int(((G.season == 2026) & (G.position == 'QB')).sum())} QB)"); return
    R = folds(G8, FN, {"live": lambda t: Fit(t, FN), "S1": lambda t: Fit(t, FN + TIME), "S2": lambda t: FitW(t, FN), "S3_seen": lambda t: FitQ(t, FN)})
    for lab, S in (("2018-2021, each season held out of the other three", OLD), ("2022-2025, walk-forward", NEW4), ("all eight", OLD + NEW4)): print("\n# " + lab); rep(R[R.season.isin(S)].reset_index(drop=True), ["inc", "sl", "live", "S1", "S2", "S3_seen"], base="live")
    say("\n## S1 and S2 (2 candidates: condition 1 at 97.5%)")
    for c, what, mk in (("S1", "the week of the season in the correction", lambda t: Fit(t, FN + TIME)), ("S2", "pool rows counted twice in the correction's fit", lambda t: FitW(t, FN))):
        if verdict(R, c, what, .0125):
            m, lo, hi, a, b = y26(G, FN, c, mk); say("   => " + ("VETOED on 2026 Weeks 1-15: squared error higher and pairs lower" if m > 0 and a < b else "not vetoed on 2026 Weeks 1-15 (a veto only: those weeks were used before)"))
        else: say("   2026 is not read for a form that did not pass.")
    say("\n## S3, QBs only (1 candidate; the test is 2026 Weeks 1-15)")
    q = R[R.position == "QB"].reset_index(drop=True); d = (q.S3_seen - q.ppr) ** 2 - (q.live - q.ppr) ** 2; say(f"   2018-2025, seen before through form A, not a test: QB {d.mean():+.4f} on {len(q)} QB games; other positions moved {int((np.abs(R.S3_seen - R.live)[R.position != 'QB'] > 1e-9).sum())} rows (must be 0)")
    assert (np.abs(R.S3_seen - R.live)[R.position != "QB"] < 1e-9).all()
    m, lo, hi, a, b = y26(G, FN, "S3", lambda t: FitQ(t, FN), pos=["QB"]); say("   => " + ("A LEAD: lower with its range below 0, pairs not lower. January: one frozen run on 2026 Weeks 16-18 and 2027" if hi < 0 and a >= b else "NOT A LEAD: dropped"))
    open(os.path.join(HERE, "out", "sk.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
