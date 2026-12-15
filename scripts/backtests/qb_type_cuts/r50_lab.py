"""R50: the QB type cuts (Pocket / Scramble / Konami on college rushing-yard share), decided by NOTES F13's plan.

Plan filed before any run: NOTES F13, committed in 4ea5cf1 (2026-12-14 08:04 CT), scoring rewritten in e6b7541 (08:17 CT)
from Gemini's v4 review. This run: the evening of Dec 14 (Gemini ran the same protocol first; this reproduces it on the
repo's own file and code). It writes nothing but its printout.

1. Data: every drafted QB class with a rushing share, scored where settled: data/predraft-qb.json rows with st 'oof'
   (held-out odds), up set (the 20+ outcome in Years 1-3 is final) and cs set. Classes 2011-2023 today (rule 5: the
   2024 class joins when its Year 3 finishes).
2. Candidates: lower cut 8-16%, upper 18-32%, each by 1 point; every group 15+ QBs; a pair must label at least one QB
   differently from 12 / 25 (rule 4).
3. Score: hit (20+) on logit(held-out odds) as a fixed offset plus a shift for each type (Pocket, Scramble, Konami:
   three group intercepts, the same as an intercept and two type indicators), each class held out; the held-out log loss
   of that fit minus the odds' own log loss (Brier alongside). Gain = odds' loss minus the fit's (positive = the type
   helps). 90% range from resampling QBs (3,000 draws of the per-QB differences).
4. Noise floor: outcomes drawn from the odds themselves (no type effect), 2,000 draws, the best pair of the grid each
   draw; a pair counts only if its gain beats the 95th percentile of that best-of-grid gain. Keep 12 / 25 unless a pair
   counts and beats it by more than its own 90% range.
5. If no pair counts: the labels are description only; set them on the drafted-QB distribution and say so.
Unpenalized fits (the plan names none; Gemini's L2 variants gave the same answer). Seed 50, as the plan's spread check.
usage: python3 scripts/backtests/qb_type_cuts/r50_lab.py [repo root]
"""
import json, os, subprocess, sys
import numpy as np

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
d = json.load(open(os.path.join(ROOT, "data", "predraft-qb.json")))
F = d["fields"]
rows = [dict(zip(F, r)) for r in d["rows"]]
head = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%h %cI"], capture_output=True, text=True).stdout.strip()
print(f"SNAPSHOT data/predraft-qb.json at {head} ({d.get('version')})")

H = sorted([r for r in rows if r["st"] == "oof" and r["up"] is not None and r["cs"] is not None], key=lambda r: (r["yr"], r["pk"]))
N = len(H)
yrs = np.array([r["yr"] for r in H])
classes = sorted(set(yrs.tolist()))
cs = np.array([r["cs"] for r in H], float)
p = np.clip(np.array([r["ph"] for r in H], float) / 100, 1e-4, 1 - 1e-4)
eta = np.log(p / (1 - p))
y = np.array([r["up"] for r in H], float)
noshare = sum(1 for r in rows if r["st"] == "oof" and r["up"] is not None and r["cs"] is None)
print(f"POPULATION settled drafted QBs with a rushing share (st 'oof', up set, cs set): {N} QBs, classes {classes[0]}-{classes[-1]} "
      f"({len(classes)} classes); {noshare} settled QBs without a share left out")
print(f"TARGET a 20+ PPG season in Years 1-3 (8+ games, 6-pt passing TDs; the file's 'up'): {int(y.sum())} of {N}")

def label(lo, hi):
    return (cs >= lo).astype(int) + (cs >= hi).astype(int)

base = label(12, 25)
pairs = []
for lo in range(8, 17):
    for hi in range(18, 33):
        g = label(lo, hi)
        if min((g == k).sum() for k in range(3)) >= 15 and ((lo, hi) == (12, 25) or (g != base).any()):
            pairs.append((lo, hi))
print(f"CANDIDATES lower 8-16, upper 18-32 by 1: {9 * 15} pairs; {len(pairs)} with 15+ QBs in every group "
      f"(12 / 25 among them: {(12, 25) in pairs}); every other one labels at least one QB differently from 12 / 25")

def held_out(Y, mask):
    """(M, N) outcomes -> held-out probabilities for the QBs in mask: logit = eta + a, a fit on the group's other classes."""
    M = Y.shape[0]
    out = np.zeros((M, N))
    for c in classes:
        te = np.where(mask & (yrs == c))[0]
        if not len(te):
            continue
        tr = np.where(mask & (yrs != c))[0]
        a = np.zeros(M)
        s = Y[:, tr].sum(1)
        for _ in range(30):   # Newton on the one free shift; a is held to +-8 (a group with no hits in training)
            q = 1 / (1 + np.exp(-np.clip(eta[tr][None, :] + a[:, None], -30, 30)))
            f = q.sum(1) - s
            df = (q * (1 - q)).sum(1)
            a = np.clip(a - np.where(df > 1e-12, f / df, 0), -8, 8)
        out[:, te] = 1 / (1 + np.exp(-np.clip(eta[te][None, :] + a[:, None], -30, 30)))
    return out

EPS = 1e-6
def ll(Y, P):
    P = np.clip(P, EPS, 1 - EPS)
    return -(Y * np.log(P) + (1 - Y) * np.log(1 - P))

def score(Y):
    """(M, N) outcomes -> per-pair per-QB loss differences (fit minus odds), log loss and Brier: (M, pairs, N) each."""
    M = Y.shape[0]
    base_ll, base_bs = ll(Y, p[None, :]), (Y - p[None, :]) ** 2
    cache, dll, dbs = {}, np.zeros((M, len(pairs), N)), np.zeros((M, len(pairs), N))
    for j, (lo, hi) in enumerate(pairs):
        P = np.zeros((M, N))
        for k, mask in enumerate((cs < lo, (cs >= lo) & (cs < hi), cs >= hi)):
            key = mask.tobytes()
            if key not in cache:
                cache[key] = held_out(Y, mask)
            P[:, mask] = cache[key][:, mask]
        dll[:, j] = ll(Y, P) - base_ll
        dbs[:, j] = (Y - P) ** 2 - base_bs
    return dll, dbs

rng = np.random.default_rng(50)
dll, dbs = score(y[None, :])
dll, dbs = dll[0], dbs[0]
gain = -dll.mean(1)                     # full sample: odds' log loss minus the fit's (positive = the type helps)
bgain = -dbs.mean(1)
j12 = pairs.index((12, 25))
best = int(np.argmax(gain))
boot = rng.integers(0, N, size=(3000, N))
rng90 = lambda v: (np.percentile(v, 5), np.percentile(v, 95))
b_best, b_12 = -dll[best][boot].mean(1), -dll[j12][boot].mean(1)
print(f"\nODDS ALONE held-out log loss {ll(y, p).mean():.4f}, Brier {((y - p) ** 2).mean():.4f}")
print("SCORE log-loss gain = odds' loss minus the type fit's (full-sample point difference; 90% range = QB resamples, 3,000)")
order = np.argsort(-gain)
for j in list(order[:6]) + ([j12] if j12 not in order[:6] else []):
    lo, hi = pairs[j]; g = label(lo, hi); b = -dll[j][boot].mean(1); r = rng90(b)
    print(f"   {lo:2d} / {hi:2d}  groups {(g == 0).sum():3d} / {(g == 1).sum():3d} / {(g == 2).sum():3d}  log-loss gain {gain[j]:+.4f} "
          f"(90% {r[0]:+.4f} to {r[1]:+.4f})  Brier gain {bgain[j]:+.4f}{'   <- in use' if j == j12 else ''}")
print(f"   pairs with a positive log-loss gain: {int((gain > 0).sum())} of {len(pairs)}; with a positive Brier gain: {int((bgain > 0).sum())}")
d_b = b_best - b_12
print(f"   best {pairs[best][0]} / {pairs[best][1]} minus 12 / 25: {gain[best] - gain[j12]:+.4f} (90% {rng90(d_b)[0]:+.4f} to {rng90(d_b)[1]:+.4f})")

NULL = 2000
Yn = (rng.random((NULL, N)) < p[None, :]).astype(float)
nll, _ = score(Yn)
nbest = (-nll.mean(2)).max(1)
p95 = float(np.percentile(nbest, 95))
print(f"\nNOISE FLOOR outcomes drawn from the odds (no type effect), {NULL:,} draws, best pair of the grid each draw: "
      f"median {np.median(nbest):+.4f}, 95th percentile {p95:+.4f}; {100 * (nbest >= gain[best]).mean():.1f}% of draws beat the real best")
counts = [pairs[j] for j in range(len(pairs)) if gain[j] > p95]
print(f"   pairs that count (gain above the 95th percentile): {len(counts)} {counts[:5]}")

drafted = np.array(sorted(r["cs"] for r in rows if r.get("pk") is not None and r.get("cs") is not None), float)
yr_d = sorted({r["yr"] for r in rows if r.get("pk") is not None and r.get("cs") is not None})
print(f"\nDISTRIBUTION every drafted QB with a rushing share, classes {yr_d[0]}-{yr_d[-1]}: {len(drafted)} QBs")
print(f"   median {np.median(drafted):.1f}%; 80th percentile {np.percentile(drafted, 80):.1f}%")
for lbl, m in [("Pocket under 12%", drafted < 12), ("Scramble 12-25%", (drafted >= 12) & (drafted < 25)), ("Konami 25%+", drafted >= 25)]:
    print(f"   {lbl:17s} {int(m.sum()):3d} ({100 * m.mean():.1f}%)")

ok = bool(counts) and any(gain[pairs.index(c)] - gain[j12] > rng90(-dll[pairs.index(c)][boot].mean(1) - b_12)[1] for c in counts)
print("\nREADING (NOTES F13): " + ("a pair counts and beats 12 / 25 by more than its range: change the cuts" if ok else
      "no pair counts (step 4), so the types are description only (step 5): keep 12 / 25 on the drafted-QB distribution "
      "(Pocket the lower half, Konami about the top fifth) and say so on the page"))
