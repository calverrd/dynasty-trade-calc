"""J160, after Fable's check 41 (a description, not a test): two quarterbacks with the same average in their OTHER starts of the season, one who runs and one who doesn't: how often a bad week, how often a big one.
The run itself asked at the same EXPECTED points, which takes the runner's extra point a start away first. usage: python same_avg.py; out/same_avg.txt"""
import os, sys; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, numpy as np
S0, K = lab.weeks_read(); S, _ = lab.others(S0); q = S.groupby("season").pts; S["bad"], S["big"] = S.pts <= q.transform(lambda x: x.quantile(.25)), S.pts >= q.transform(lambda x: x.quantile(.75)); out = []
S["vbad"] = S.pts <= q.transform(lambda x: x.quantile(.1)); lo, hi = S.groupby("id").runs.mean().quantile([.1, .9]) if False else (1.4, 6.2)      # the run's own passer and runner
B = lambda a, r: np.column_stack([np.ones(len(a)), a, a ** 2, a ** 3, r]); m = S.avg.mean(); a = (S.avg.values - m) / 5; r = S.runs.values; ids, ix = np.unique(S.id, return_inverse=True); g = np.random.default_rng(41)
def fit(y, w): X = B(a, r); return np.linalg.solve((X * w[:, None]).T @ X, X.T @ (w * y))
for nm, c, k in (("bad week (bottom quarter)", "bad", 100), ("very bad (bottom tenth)", "vbad", 100), ("big week (top quarter)", "big", 100), ("points", "pts", 1)):
    y = S[c].values * 1.; b = fit(y, np.ones(len(y))); D = [(hi - lo) * k * fit(y, np.bincount(g.integers(0, len(ids), len(ids)), minlength=len(ids))[ix].astype(float))[-1] for _ in range(1000)]
    at = [k * (B(np.zeros(1), np.full(1, v)) @ b)[0] for v in (lo, hi)]; out.append(f"  {nm:28s} passer {at[0]:5.1f}, runner {at[1]:5.1f}: {at[1] - at[0]:+.1f} [90% {np.percentile(D, 5):+.1f}, {np.percentile(D, 95):+.1f}; 99% {np.percentile(D, .5):+.1f}, {np.percentile(D, 99.5):+.1f}]")
out.insert(0, f"{len(S)} starts by {len(ids)} quarterbacks, regular seasons {lab.FIRST}-{lab.SEEN}; passer {lo} runs a start, runner {hi}; the same average ({m:.1f}) in his other starts"); print("\n".join(out)); open(os.path.join(lab.HERE, "out", "same_avg.txt"), "w").write("\n".join(out) + "\n")
