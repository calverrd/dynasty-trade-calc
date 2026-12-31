"""After Fable's read (Dec 30 2026): the same look with the right labels. Not a second test: same lines, same classes, better sizes (exact heights where the whole inch decides, and the 47 men the Combine file has no size for; ../alpha_ceiling/labels.py).
~/draft_lab/venv/bin/python corrected.py > out/corrected.txt   (from this folder)"""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "."); import alpha as A, numpy as np, csv
lab = {(int(r["yr"]), int(r["pk"])): r["alpha"] == "1" for r in csv.DictReader(open("../alpha_ceiling/labels.csv")) if r["alpha"] != ""}
R = A.rows(); g = np.random.default_rng(94)
def one(name, L, a):
    y = np.array([r["hit"] for r in L], float); base = np.array([r["an"] / 100 for r in L]); yr = np.array([r["yr"] for r in L], float); a = np.array(a, float); b3 = np.array([r["b3"] for r in L]); pk = np.array([r["pk"] for r in L]); r = A.look(y, a, base, yr); out = []
    say = lambda q, w: f"{w} {int(y[q].sum())} of {int(q.sum())} (2.0 said {base[q].sum():.1f}; {b3[q].mean():.1f} a game)"
    print(f"{name}: odds x{np.exp(r['b']):.2f} [95% {np.exp(r['blo']):.2f}, {np.exp(r['bhi']):.2f}], log loss {r['d']:+.4f} [{r['lo']:+.4f}, {r['hi']:+.4f}], better in {r['better']} classes, walking forward {r['walk']:+.4f} -> {'passes' if r['ok'] else 'does not pass'}\n   " + say(a == 1, "alphas") + "; " + say(a == 0, "the rest"))
    for n, q in (("picks 1-32", pk <= 32), ("picks 33-105", (pk > 32) & (pk <= 105)), ("picks 106 on", pk > 105)): print(f"     {n}: " + say(q & (a == 1), "alphas") + "; " + say(q & (a == 0), "the rest"))
    band = (pk > 32).astype(int) + (pk > 105); off = A.lo(np.clip(base, .002, .998)); G = [np.flatnonzero((yr == c) & (band == k)) for c in np.unique(yr) for k in range(3)]; W = 4000; z = np.zeros(W); one_ = np.ones((1, len(y)))
    for i in range(W):
        s = a.copy()
        for q in G: s[q] = g.permutation(s[q])
        z[i] = A.fits(np.column_stack([np.ones(len(y)), s]), y, off, one_)[0, 1]
    print(f"   the label dealt out at random inside each class and part of the draft: as big a weight in {np.mean(z >= r['b']):.1%} of {W}")
    if name.startswith("Right"): print("   hits who aren't alphas:", ", ".join(f"{r['n']} ({r['yr']})" for r, k in zip(L, a) if r["hit"] and not k))
S = [r for r in R if r["ht"] and r["wt"]]; one("As run, whole inches, 367 men", S, [A.alpha(r["ht"], r["wt"]) for r in S]); one("Right labels, all with one", [r for r in R if (r["yr"], int(r["pk"])) in lab], [lab[r["yr"], int(r["pk"])] for r in R if (r["yr"], int(r["pk"])) in lab])
