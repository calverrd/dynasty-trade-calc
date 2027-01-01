"""Rookies 2.0 at WR and RB: his draft-day odds averaged with prospects_v3's before his games are added. PLAN.md, filed with this file before its run.

    python3 lab.py trial      # Years 2-4 dealt out again inside each class: does it run, and what does luck look like. Nothing real is scored
    python3 lab.py            # the one scored run: lab.txt

Everything after the draft-day number is ahead.py's own code (blend, plain, the held-out rule). Rows: drafted WR and RB of 2011-2022, the classes with a finished Year 4; 2023 is in no score and no fit of Years 2-4, as on the page.
"""
import json, os, sys; TRIAL = "trial" in sys.argv; sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); RK = os.path.join(HERE, "..", "rookies_v2"); sys.path[:0] = [RK, os.path.join(HERE, "..", "prospects_v3")]
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
import ahead as H, forms as F, grade as G
import wr_model_v3 as W3, pos_model as PM
from nextup import LEARN, against, future, pairs
POS = ("WR", "RB"); A95 = .025      # 95% ranges (F.boot and against take one tail)
SPAN = {"draft day": [0], "games 1-3": [1, 2, 3], "games 4-15": list(range(4, 16)), "season end": [F.FINAL]}; out = []
def say(s=""): print(s, flush=True); out.append(s)
half = lambda a, b: F.sig((F.lgt(a) + F.lgt(b)) / 2)      # equal weights in log-odds: p2_average's, the only weight tried


def averaged(pos, R):
    """ahead.draft_day line for line, with v3's odds averaged in at the six marks: fit without the class it is for and without the class being scored"""
    LB, S = G.LB, G.LB.SIX[pos]; step = np.r_[S[0], np.diff(S)] / S[-1]; D, _ = LB.frame(pos); D = R[["yr", "pick"]].merge(D[["yr", "pick", "X", "best_two"] + (["nf"] if pos == "RB" else [])], on=["yr", "pick"], how="left", validate="1:1")
    V = R[["yr", "pick"]].merge(W3.on(W3.load(os.path.join(RK, "..", "prospects_v3", "wr_inputs.csv")), "two") if pos == "WR" else PM.on(PM.load(pos), "two"), on=["yr", "pick"], how="left", validate="1:1"); assert len(V) == len(D) and np.allclose(V.best, D.best_two) and V["rank"].notna().all()
    if pos == "RB": have = D.nf.notna().values; V.loc[have, "nf_d3"] = np.minimum(D.nf[have], V.no_forty[have]).astype(float) * (V.pick[have] > 105)      # he ran a Combine forty if either file has it (p2_average/after_run.py): v3's file has it wrong for eight backs
    every = W3.MARKS if pos == "WR" else PM.SPEC[pos]["marks"]; new = W3.v3 if pos == "WR" else PM.new(PM.SPEC[pos]); at = [every.index(k) for k in S]; yr = D.yr.values; ys = np.unique(yr); res = {}
    for c in list(ys) + [0]:
        o = np.zeros(len(D))
        for j in ys: tr, te = (yr != c) & (yr != j), yr == j; o[te] = F.lgt(half(LB.odds(pos, D[tr], D[te], "two", S), new(V[tr], V[te])[:, at]) @ step)
        res[c] = o
    return res


def build(job):
    pos, deal = job      # deal goes along with the job: a helper process starts fresh and never saw the command line. Leaving that out is how the first trial scored the real results (PLAN.md)
    R, W = G.load(pos); R = R[R.yr <= G.LAST].reset_index(drop=True); W = W[W.yr <= G.LAST]; S = F.SPEC[pos]; real, know = future(pos, R); yr = R.yr.values
    if deal: g = np.random.default_rng(3); o = np.arange(len(R)); [o.__setitem__(yr == c, g.permutation(o[yr == c])) for c in np.unique(yr)]; was = know; real, know = real[o], know[o]; assert (np.nan_to_num(was) != np.nan_to_num(know)).mean() > .3, "nothing was dealt out"
    base = dict(R=R, S=S, yr=yr, real=real, learn=know, D=H.season(R, W, S, H.KS), var=H.spread(W, R, S)); return pos, {f"{pos} now": dict(base, prior=H.draft_day(pos, R)), f"{pos} avg": dict(base, prior=averaged(pos, R))}


def main():
    SET = {}
    with ProcessPoolExecutor(2) as ex: [SET.update(s) for _, s in ex.map(build, [(p, TRIAL) for p in POS])]
    P = {n: {} for n in SET}; H.SET.update(SET)
    with ProcessPoolExecutor(3, initializer=H.take, initargs=(SET,)) as ex:
        for n, c, q, m, d, *_ in ex.map(H.one, [(n, c, "mean") for n in SET for c in range(2011, LEARN + 1)]): z = P[n]; [z.setdefault(k, np.full((len(q), 6), np.nan)).__setitem__(q, x) for k, x in (("m", m), ("d", d))]
    say(f"rookies_v3_prior/lab.py{' TRIAL, Years 2-4 dealt out again inside each class' if TRIAL else ''}. Rookies 2.0 with v3 averaged into his draft-day odds, against the page. Classes 2011-{LEARN}, each by fits that never saw it; best two of Years 2-4 averaged; error: log loss over the six marks; brackets 95%, classes redrawn"); ALL = {s: [] for s in list(SPAN) + ["whole"]}; O = {s: ([], []) for s in SPAN}; worse = []; W_ = []
    for pos in POS:
        a, b = P[f"{pos} avg"], P[f"{pos} now"]; Z = SET[f"{pos} now"]; D, S, yr = Z["D"], Z["S"], Z["yr"]; k = D.k.values; ok = ~np.isnan(Z["learn"]); v, y = Z["learn"][ok], yr[ok]; Y = (v[:, None] >= np.array(S["rungs"]) - 1e-9) * 1; o = np.r_[S["rungs"][0], np.diff(S["rungs"])]; get = lambda z, g: z["d" if g == 0 else "m"][k == g][ok]; hit = S["rungs"].index(S["head"])
        if not TRIAL:
            C = pd.read_csv(os.path.join(RK, f"{pos.lower()}_ahead.csv")); gap = max(np.abs(100 * b["m"][k == g][ok] - C.loc[ok, [f"{'e' if g == F.FINAL else g}_{r}" for r in S["rungs"]]].values).max() for g in (1, 8, F.FINAL)); assert gap < .01, gap
        say(f"\n==== {pos}: {ok.sum()} drafted, {int(Y[:, hit].sum())} at {S['head']}+ ====" + ("" if TRIAL else f"\n  the page's odds here against its own file: largest gap {gap:.4f} points")); moved = np.abs(get(a, F.FINAL) - get(b, F.FINAL))[:, hit]; md = np.abs(get(a, 0) - get(b, 0))[:, hit]; assert (md > 1e-4).any(); say(f"  main odds moved a point or more: draft day {(md >= .01).sum()}, season end {(moved >= .01).sum()} of {ok.sum()}")
        L = {g: (F.ll(Y, get(a, g)) - F.ll(Y, get(b, g))).mean(1) for K in SPAN.values() for g in K}
        for s, K in SPAN.items():
            d = np.mean([L[g] for g in K], 0); lo, hi = F.boot(d, y, A95); l9, h9 = F.boot(d, y); q = [[pairs(get(x, g) @ o, v, y, np.ones(len(y), bool)) for g in K] for x in (a, b)]; O[s][0].extend(q[0]); O[s][1].extend(q[1]); x = against(*q, A95); ALL[s].append((d, y)); c = np.array([d[y == t].mean() for t in np.unique(y)])
            say(f"  {s:10s} error {np.mean([F.ll(Y, get(b, g)).mean() for g in K]):.4f}, change {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}], lower in {(c < 0).sum()} of {len(c)}; order {x['was']:.1%} to {x['now']:.1%} ({100 * (x['now'] - x['was']):+.2f} [{100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}], better in {x['better']})")
            if l9 > 0: worse.append(f"{pos}, {s}")
        ALL["whole"].append((np.mean([L[g] for g in L], 0), y))
    say("\nWR and RB together"); R_ = {}
    for s in ALL:
        d, y = (np.concatenate([z[j] for z in ALL[s]]) for j in (0, 1)); lo, hi = F.boot(d, y, A95); c = np.array([d[y == t].mean() for t in np.unique(y)]); x = against(*O[s], A95) if s in O else None; R_[s] = (d.mean(), lo, hi, (c < 0).sum(), len(c), x); say(f"  {'draft day to the end, every point in time once' if s == 'whole' else s:10s} error {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}], lower in {(c < 0).sum()} of {len(c)}" + (f"; order {100 * (x['now'] - x['was']):+.2f} [{100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}]" if x else ""))
    w = R_["whole"]; g = lambda s: R_[s][5]["now"] - R_[s][5]["was"]; T = {f"1 together, draft day to the season's end: error lower, its 95% range wholly below 0 ({w[0]:+.4f} [{w[1]:+.4f}, {w[2]:+.4f}])": w[2] < 0, f"2 neither position shown worse in any span, 90% ({', '.join(worse) or 'none is'})": not worse, f"3 order together no lower on draft day ({100 * g('draft day'):+.2f}) and at the season's end ({100 * g('season end'):+.2f})": g("draft day") >= 0 and g("season end") >= 0, f"4 lower error in at least 8 of 12 classes ({w[3]} of {w[4]})": w[3] >= 8}
    say("\nTHE RULE"); [say(f"  {n}: {'holds' if x else 'FAILS'}") for n, x in T.items()]; say("  " + ("PASSES: to Fable, then the owner" if all(T.values()) else "DOESN'T PASS: the page's draft-day odds stay")); open(os.path.join(HERE, "trial.txt" if TRIAL else "lab.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__": main()
