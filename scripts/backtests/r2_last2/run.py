#!/usr/bin/env python3
"""PLAN.md. usage (SL, REPO, RAW_DIR, LAB_DIR as in proj_dec28):  run.py ours r2|ls|both   our model with last-2 windows / last_snap / both, walk-forward -> ~/proj_lab/r2/<name>.pkl; scores nothing
                                                                 run.py check             parity checks and counts; scores nothing
                                                                 run.py score             the test
                                                                 run.py why               PLAN.md's addendum: last_snap with and without the ranks, same rows"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GO = sys.argv[1:]; sys.path.insert(0, os.path.join(HERE, "..", "proj_dec28")); sys.argv = [sys.argv[0], "check"]
from cons import *          # noqa: E402,F403  proj_dec28: rows with the ranks, Fit, curve, WE, CONS, LINE, TC, W25 (weekly_dec25/lab.py), ss, bmae
from plib import predict_ppr  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))   # cons.py brings its own: the one run on Dec 28 wrote proj_dec28/out/run.txt, moved here by hand, unchanged
OUTD = os.path.expanduser("~/proj_lab/r2"); COLS = ["snap", "ppr", "xfp"]; L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))


def windows(n):
    """The builder's rows T and every on-field row X, with last_snap and the three averages over his last n games this season as w_<input>. A row never sees its own game."""
    d, T, X = W25.last_snap(); D = d["df"]; D = D.loc[:, ~D.columns.duplicated()].copy(); D["player_id"] = D.player_id.astype(object); D = D.sort_values(["player_id", "season", "week"]).reset_index(drop=True); K = [D.player_id, D.season]
    for c in COLS: D["s_" + c] = D.groupby(["player_id", "season"], sort=False)[c].transform(lambda x: x.rolling(n, min_periods=1).mean()); D["w_" + c] = D["s_" + c].groupby(K).shift(1)
    T = T.merge(D[K3 + ["w_" + c for c in COLS]].drop_duplicates(K3), on=K3, how="left"); P = D.assign(t=D.season * 100 + D.week).sort_values("t")[["player_id", "season", "t"] + ["s_" + c for c in COLS]].rename(columns={"s_" + c: "w_" + c for c in COLS})
    A = pd.merge_asof(X[["player_id", "season", "t"]], P, on="t", by=["player_id", "season"], allow_exact_matches=False)
    for c in COLS: X["w_" + c] = A["w_" + c].values
    return d, T, X


swap = lambda Z: Z.assign(**{c + "_l3": Z["w_" + c] for c in COLS})


def ours(name):
    d, T, X = windows(2); d = dict(d, F=d["F"] + (["last_snap"] if name in ("ls", "both") else [])); out = []
    if name in ("r2", "both"): T, X = swap(T), swap(X)
    for S in OLD + NEW4: te = X[(X.season == S) & X.implied_team_total.notna()]; out.append(te[K3].assign(**{name: predict_ppr(T[T.season < S], te, d)})); print(name, S, len(te), flush=True)
    os.makedirs(OUTD, exist_ok=True); pd.concat(out).to_pickle(f"{OUTD}/{name}.pkl")


def forms():
    """G for each number: the three inputs, our number and what hangs off it (oursf, gap, inc) put in place"""
    G, F = cons_rows(); d, T, X = windows(2); G = G[G.season <= 2025].merge(X[K3 + ["last_snap"] + ["w_" + c for c in COLS]].drop_duplicates(K3), on=K3, how="left")
    for n in ("r2", "ls", "both"): G = G.merge(pd.read_pickle(f"{OUTD}/{n}.pkl"), on=K3, how="left")
    G = G.reset_index(drop=True); assert not G.duplicated(K3).any() and sorted(G.season.unique()) == OLD + NEW4 and not G.loc[G.inpool, ["r2", "ls", "both"]].isna().any().any(); out = {"live": G}
    for n in ("r2", "ls", "both"):
        H = G.copy(); H["oursf"] = np.where(H.inpool, H[n], H.sl); H["gap"] = H.oursf - H.sl; H["inc"] = H.sl + H.w * H.gap; out[n] = swap(H) if n != "ls" else H
    return out, F


cons_rows = rows            # cons.py's


def number(G, S, F, extra, ranks=True):
    """The shown number for season S: with the ranks from 2022 (cons.season's S4), without them before. ranks=False: 2022 on without them too (the form weekly_dec25 scored)"""
    f = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW + extra; te = G[G.season == S].copy(); h = te.has_ours > 0
    if S in OLD: return (te.inc + np.where(h, Fit(G[G.season.isin(OLD) & (G.season != S)], f)(te), 0)).clip(lower=0).values
    if not ranks: return (te.inc + np.where(h, Fit(G[G.season < S], f)(te), 0)).clip(lower=0).values
    tr = G[G.season < S].copy(); tc = tr[tr.season >= 2020]
    for x in (tr, te): x["ep"] = curve(tc, x); x["E"] = (x.inc + WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl
    return (te.E + np.where(h, Fit(tr, f + CONS, base="E")(te), 0)).clip(lower=0).values


def check():
    d, T, X = windows(3)
    for lab, Z in (("the builder's rows", T), ("every on-field row", X)):
        Z = Z[Z.season.between(2014, 2025)]
        for c in COLS: a, b = Z[c + "_l3"].astype(float), Z["w_" + c].astype(float); assert (a.isna() == b.isna()).all() and (a - b).abs().max() < 1e-9, (lab, c)
        say(f"window 3 gives the builder's own snap_l3, ppr_l3 and xfp_l3 on {lab}: {len(Z)}")
    te = X[(X.season == 2018) & X.implied_team_total.notna()]; G, F = cons_rows(); g = G[(G.season == 2018) & G.inpool].merge(te[K3].assign(o=predict_ppr(T[T.season < 2018], te, d)), on=K3); say(f"our number refit for 2018 against the stored one: largest gap {(g.o - g.ours).abs().max():.1e} on {len(g)}"); assert (g.o - g.ours).abs().max() < 1e-6
    Z = G[G.season <= 2025]; n = number(Z, 2022, F, []); s = pd.read_pickle(os.path.expanduser("~/proj_lab/startsit/2022.pkl")).set_index(["season", "week", "sid"]).built; q = Z[Z.season == 2022]; e = np.abs(n - s.loc[list(zip(q.season, q.week, q.sid))].values); r = q.groupby("week").ecr.transform(lambda x: x.notna().any()).values
    say(f"the page's number for 2022 against export_cons.py's: largest gap {e[r].max():.1e} on {int(r.sum())} (weeks with ranks)"); assert e[r].max() < 1e-6
    d, T, X = windows(2); Z = X[X.season.between(2018, 2025) & X.onfield]
    for c in COLS: m = (Z[c + "_l3"] - Z["w_" + c]).abs() > 1e-9; say(f"last two against last three, {c}: differs on {m.mean():.0%} of {len(Z)} rows, by {(Z[c + '_l3'] - Z['w_' + c]).abs()[m].mean():.2f} on average"); assert m.mean() > .5


def against(R, c, b, lab):
    dv = (R[c] - R.ppr) ** 2 - (R[b] - R.ppr) ** 2; assert (np.abs(R[c] - R[b]) > 1e-9).mean() > .5, "moves too few rows"; s = dv.groupby(R.season).mean(); o = R.season.isin(OLD); g = [W25.rng_(dv[m], R[m]) for m in (o | True, o, ~o)]; bad, txt = [], []
    for p in POS: m = R.position == p; l, u, _ = W25.rng_(dv[m], R[m]); bad.append(l > 0); txt.append(f"{p} {dv[m].mean():+.3f} [{l:+.3f}, {u:+.3f}]")
    A, B, k, _, _ = ss(R, c, b); bm = bmae(R, c) - bmae(R, b); v = [dv.mean(), dv[o].mean(), dv[~o].mean()]
    say(f"\n{lab}: squared error (point differences; ranges by bootstrap)\n   all eight {v[0]:+.4f} [95% {g[0][0]:+.4f}, {g[0][1]:+.4f}], lower in {(s < 0).sum()} of 8 | 2018-2021 {v[1]:+.4f} [{g[1][0]:+.4f}, {g[1][1]:+.4f}], {(s[OLD] < 0).sum()} of 4 | 2022-2025 {v[2]:+.4f} [{g[2][0]:+.4f}, {g[2][1]:+.4f}], {(s[NEW4] < 0).sum()} of 4")
    say("   " + " ".join(f"{y} {x:+.3f}" for y, x in s.items()) + "\n   " + "  ".join(txt)); say(f"   average miss {np.abs(R[c] - R.ppr).mean() - np.abs(R[b] - R.ppr).mean():+.4f}, bias-matched {bm:+.4f}; start / sit {100 * A:.2f}% vs {100 * B:.2f}% ({k} pairs); the shown number moves {np.abs(R[c] - R[b]).mean():.2f} on average, 1+ for {(np.abs(R[c] - R[b]) >= 1).mean():.1%}")
    return dict(all=v[0], hi=g[0][1], old=v[1], up=int((s[OLD] < 0).sum()), bad=any(bad), bm=bm, ss=A >= B)


def score():
    A, F = forms(); G = A["live"]; out = []
    for S in OLD + NEW4: out.append(G[G.season == S].assign(**{n + "_n": number(A[n], S, F, ["last_snap"] if n in ("ls", "both") else []) for n in A})); print(S, flush=True)
    R = pd.concat(out).reset_index(drop=True); assert R.season.max() == 2025
    say(f"# R2, the last two games in place of three; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; {len(R)} player-games Sleeper projected and who were on the field, 2018-2025 (8 seasons), full PPR; 2026 not read")
    a = against(R, "r2_n", "live_n", "R2 against today's number"); against(R, "ls_n", "live_n", "Beside it, last_snap (J67) against today's number"); c = against(R, "both_n", "ls_n", "R2 on top of last_snap")
    ok = [a["old"] < 0 and a["up"] >= 3, a["all"] < 0 and a["hi"] < 0, c["old"] < 0 and c["all"] < 0, c["all"] <= -.02, not a["bad"] and a["bm"] <= 0 and a["ss"]]
    # -.02: rule 4's bar, hand-set: JANUARY_PROCESS section 14, yardstick 3 (a judgement, not tested)
    for t, o in zip(("1 the unseen seasons", "2 all eight", "3 on top of last_snap", "4 big enough", "5 nothing hurt"), ok): say(f"rule {t}: {'holds' if o else 'FAILS'}")
    say("=> " + ("R2 PASSES: into January's refit with J67" if all(ok) else "R2 is closed")); open(os.path.join(HERE, "out", "run.txt"), "w").write("\n".join(L) + "\n")


def why():
    A, F = forms(); G = A["live"]; out = []
    for S in NEW4: out.append(G[G.season == S].assign(**{f"{n}_{k}": number(A[n], S, F, ["last_snap"] if n == "ls" else [], k == "on") for n in ("live", "ls") for k in ("on", "off")})); print(S, flush=True)
    R = pd.concat(out).reset_index(drop=True); assert sorted(R.season.unique()) == NEW4; sq = lambda c: (R[c] - R.ppr) ** 2; assert (np.abs(R.live_on - R.live_off) > 1e-9).mean() > .5
    say(f"# last_snap with and without the ranks; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; {len(R)} player-games Sleeper projected and who were on the field, 2022-2025 (4 seasons, walk-forward), full PPR; 2026 not read; squared error, point differences, 95% bootstrap ranges")
    for t, dv in (("last_snap's gain without the ranks", sq("ls_off") - sq("live_off")), ("last_snap's gain with the ranks (the page's form)", sq("ls_on") - sq("live_on")), ("the second less the first: what the ranks take away", sq("ls_on") - sq("live_on") - sq("ls_off") + sq("live_off")), ("the ranks' own gain, no last_snap", sq("live_on") - sq("live_off"))):
        l, u, _ = W25.rng_(dv, R); s = dv.groupby(R.season).mean(); say(f"{t}: {dv.mean():+.4f} [{l:+.4f}, {u:+.4f}] | " + " ".join(f"{y} {x:+.3f}" for y, x in s.items()) + " | " + " ".join(f"{p} {dv[R.position == p].mean():+.3f}" for p in POS))
    open(os.path.join(HERE, "out", "why.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": ours(GO[1]) if GO[:1] == ["ours"] and GO[1] in ("r2", "ls", "both") else check() if GO == ["check"] else score() if GO == ["score"] else why() if GO == ["why"] else sys.exit(__doc__)
