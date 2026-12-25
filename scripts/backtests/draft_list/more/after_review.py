"""After Gemini's read of Fable's read (Dec 24 2026): t2d's trade-value numbers class by class, with a range, and what the bottom of the price list does to them.
Classes 2019-2023 only; no result of a later class is computed or read. RAW and DP as fable/README.md says. python3 -I after_review.py > out/after_review.txt"""
import contextlib, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/fable")
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(HERE + "/fable/t2d.py").read(), HERE + "/fable/t2d.py", "exec"))
T5 = 2.132
def rng5(v, s=1, u=""): v = np.array(v, float) * s; h = T5 * v.std(ddof=1) / 5 ** .5; return f"{v.mean():.2f}{u} [{v.mean() - h:.2f}, {v.mean() + h:.2f}]  by class {np.round(v, 2)}"
print("classes 2019-2023 (5), the 14 even trades giving 1.01 or 1.02; expert ranks at today's KTC one-QB values; ranges are 90% t, 5 classes")
at = np.mean([(vC[i] + vC[j]) / vC[k] for k, i, j, *_ in E]); print(f"at the trade: the two over the one, raw value, x{at:.2f}")
for nm_, V in (("a year on", V1), ("two years on", V2)):
    r = [np.sum([V[c, i - 1] + V[c, j - 1] for k, i, j, *_ in E]) / np.sum([V[c, k - 1] for k, *_ in E]) for c in range(5)]
    w = [np.mean([(lambda a, b: a > b)(*evalv([max(V[c, k - 1], 1)], [max(V[c, i - 1], 1), max(V[c, j - 1], 1)])[:2]) for k, i, j, *_ in E]) for c in range(5)]
    print(f"{nm_}: the two over the one x{rng5(r)}\n   the one the better side, by the calculator: {rng5(w, 100, '%')}")
s0 = kv(np.array([150., 182., 250., 350., 430.])); print("one-QB value read at expert rank 150, 182, 250, 350, 430:", np.round(s0).astype(int))
for lo, hi in ((13, 18), (19, 24)):
    m = lambda V: V[:, lo - 1:hi]; both = (m(V0) > 0) & (m(V1) > 0); print(f"slots {nm(lo)}-{nm(hi)}: {both.sum()} of {both.size} men on both lists; value kept a year on, those men, x{m(V1)[both].sum() / m(V0)[both].sum():.2f}; off the June list {int((m(V0) == 0).sum())}, off the next February's {int((m(V1) == 0).sum())}")
