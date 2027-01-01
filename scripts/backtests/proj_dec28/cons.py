#!/usr/bin/env python3
"""PLAN.md, Amendment 1: the experts' consensus and team context together (S4), and how today's number stands against the consensus by itself.
The consensus is OFF on the page by the owner's Dec 18 ruling. Today's switch (build_proj.CONSENSUS_ON) would turn team context off as it turns the consensus on;
the two have never been scored together. This prints the number that decision needs. Nothing ships from it.
Rows and the live form: sk.py's (weekly_dec25's). Consensus as points: stack_lab's curve and E form (0.35), as frozen Dec 22.
usage: SL=... REPO=<an export of main> RAW_DIR=... LAB_DIR=... python3 cons.py {check|score|placebo}     check = rows and counts only; placebo = ranks shuffled (added after the verdict). Never reads 2026 past Week 15."""
import os, sys
RUN = sys.argv[1]; sys.argv = [sys.argv[0], "check"]   # sk.py reads its own mode on import; RUN is this script's; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sk                                   # noqa: E402  rows, y26's pieces, say; wk_lib's Fit, ss, bmae, rep; W25.rng_
from sk import *                            # noqa: E402,F403
from mixlib import curve                    # noqa: E402  stack_lab: consensus rank -> points, by position
WE = 0.35                                   # stack_lab's frozen E weight on the consensus points (NUMBERS N176 on main)
CONS = ["ep", "epgap", "ecr_sd"]; L = sk.L; say = sk.say


def rows():
    G, F = sk.rows(); E = pd.read_pickle(LAB + "/ecr.pkl"); E = E.dropna(subset=["player_id"])[["season", "week", "player_id", "pos", "ecr", "sd"]].rename(columns={"sd": "ecr_sd", "pos": "epos"}); E["player_id"] = E.player_id.astype(object)
    G = G.merge(E.drop_duplicates(K3), on=K3, how="left"); G.loc[G.epos != G.position, ["ecr", "ecr_sd"]] = np.nan; assert not G.duplicated(K3).any(); G = G.reset_index(drop=True)   # stack_lab/dev2.py's join
    if RUN == "placebo":   # after the verdict: the ranks handed to other ranked players of the same position and week. It must not help.
        r = np.random.default_rng(28); m = G.ecr.notna(); G.loc[m, ["ecr", "ecr_sd"]] = G[m].groupby(["season", "week", "position"])[["ecr", "ecr_sd"]].transform(lambda x: r.permutation(x.values)).values
    return G, F


W26 = 15      # 2026 is read to here. Only middle_weekly/jan_rows.py moves it, in January (J134's exam); Weeks 16-18 are shut until then


def season(G, S, FN, FE0, FE1):
    tr, te = G[(G.season < S)].copy(), G[(G.season == S) & ((G.season < 2026) | (G.week <= W26))].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0
    for x in (tr, te): x["ep"] = curve(tc, x); x["E"] = (x.inc + WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl
    assert (te.E[te.ecr.isna()] == te.inc[te.ecr.isna()]).all(), "a player with no rank did not fall back to the blend"
    put = lambda base, fit: (te[base] + np.where(h, fit(te), 0)).clip(lower=0).values
    te["live"] = put("inc", Fit(tr, FN)); te["switch"] = put("E", Fit(tr, FE0, base="E")); te["S4"] = put("E", Fit(tr, FE1, base="E")); print(S, len(te), flush=True); return te


def against(R, c, b, lab):
    dv = (R[c] - R.ppr) ** 2 - (R[b] - R.ppr) ** 2; lo, hi, _ = W25.rng_(dv, R); s = dv.groupby(R.season).mean(); bad, txt = [], []
    for p in POS: m = R.position == p; l, u, _ = W25.rng_(dv[m], R[m]); bad.append(l > 0); txt.append(f"{p} {dv[m].mean():+.3f} [{l:+.3f}, {u:+.3f}]")
    a, bb, k, _, _ = ss(R, c, b); bm = bmae(R, c) - bmae(R, b); moved = int((np.abs(R[c] - R[b]) > 1e-9).sum()); assert moved > 0, f"{c} moves no row against {b}"
    say(f"\n{lab}: squared error {dv.mean():+.4f} [95% {lo:+.4f}, {hi:+.4f}] (point difference; range by bootstrap), lower in {(s < 0).sum()} of {len(s)} seasons | " + " ".join(f"{y} {v:+.3f}" for y, v in s.items()))
    say("   " + "  ".join(txt) + f"\n   rows moved {moved} of {len(R)}; bias-matched miss {bm:+.4f}; start/sit {100 * a:.2f}% vs {100 * bb:.2f}% ({k} pairs)")
    return dict(d=dv.mean(), lo=lo, hi=hi, up=int((s < 0).sum()), bad=any(bad), bm=bm, a=a, b=bb)


def main():
    G, F = rows(); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; FE0 = ["sl", "oursf", "gap", "has_ours"] + LINE + F + CONS; FE1 = FN + CONS; q = G[G.season.between(2022, 2025)]
    say(f"# The consensus and team context together; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; 2022-2025 walk-forward (the consensus archive starts in 2020), {len(q)} player-games, {q.ecr.notna().mean():.0%} with a consensus rank")
    say("share with a rank by position: " + ", ".join(f"{p} {q.ecr[q.position == p].notna().mean():.0%}" for p in POS))
    if RUN == "check": return
    R = pd.concat([season(G, S, FN, FE0, FE1) for S in (2022, 2023, 2024, 2025)]).reset_index(drop=True); print(); rep(R, ["inc", "sl", "live", "switch", "S4"], base="live")
    r = against(R, "S4", "live", "S4 (consensus + team context) against today's number (team context, no consensus)"); r2 = against(R, "S4", "switch", "S4 against today's switch (consensus, no team context)")
    against(R, "switch", "live", "Beside them, not a candidate: today's switch against today's number")
    ok = [bool(r["hi"] < 0), r["up"] >= 3, not r["bad"], bool(r["bm"] <= 0 and r["a"] >= r["b"]), bool(r2["d"] < 0)]; say(f"\nS4 conditions 1-5 (range below 0; 3 of 4 seasons; no position clearly worse; bias-matched miss and pairs not worse; lower than the switch too): {ok} " + ("PASS" if all(ok) else "NO PASS"))
    if all(ok) and RUN == "score":
        Y = season(G, 2026, FN, FE0, FE1).reset_index(drop=True); say(f"\n## 2026 Weeks 1-15, a veto only (used before): {len(Y)} player-games, {Y.ecr.notna().mean():.0%} with a rank"); v = against(Y, "S4", "live", "S4 against today's number, 2026")
        say("=> " + ("VETOED: squared error higher and pairs lower" if v["d"] > 0 and v["a"] < v["b"] else "not vetoed"))
    else: say("2026 is not read: " + ("this is the placebo." if RUN == "placebo" else "S4 did not pass."))
    K = R[R.ecr.notna()].reset_index(drop=True); say(f"\n## How today's number stands against the consensus by itself (report only; the {len(K)} ranked player-games; consensus rank turned into points by position)")
    for c, lab in (("live", "today's number"), ("sl", "Sleeper alone"), ("S4", "S4")): against(K, c, "ep", f"{lab} against the consensus alone")
    open(os.path.join(HERE, "out", "cons_placebo.txt" if RUN == "placebo" else "cons.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
