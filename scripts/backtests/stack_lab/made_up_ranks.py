#!/usr/bin/env python3
"""tests/proj/fixtures/mix_parity.json with made-up expert ranks (Jan 1 2027, the owner: no expert's rank in the public repo). The file's 70 rows held the real ranks, without names, beside each man's own stats.
Its answers came from scikit-learn's fitted objects (make_fixture.py), and that fit can't be made again exactly: the lab's tables have been joined again since. So: a calculator of its own, one row and one tree at a
time, that shares nothing with scripts/proj/mix.py; it must first give scikit-learn's own 140 saved answers back (to 1e-5); then it answers for the same rows with other ranks.
usage: python3 made_up_ranks.py REPO      (on a file whose ranks are made up already it does the same again: the check holds for any such file)"""
import json, math, os, random, sys
REPO = sys.argv[1]; F = os.path.join(REPO, "tests/proj/fixtures/mix_parity.json"); M = json.load(open(os.path.join(REPO, "scripts/proj/mix_model.json"))); D = json.load(open(F)); LAST = dict(QB=32, RB=60, WR=80, TE=32)


def answer(pos, x, strict=False):
    r = M["ridge"][pos]; lin = r["b0"]
    for name, med, mu, sd, b in zip(r["f"], r["med"], r["mu"], r["sd"], r["b"]): lin += b * ((med if x[name] is None else x[name]) - mu) / sd
    tot = M["trees_base"]
    for f, cut, missing_left, left, right, value in M["trees"]:
        at = 0
        while f[at] >= 0:
            v = x[M["features"][f[at]]]; at = left[at] if (bool(missing_left[at]) if v is None else (v < cut[at] if strict else v <= cut[at])) else right[at]
        tot += value[at]
    return (lin + tot) / 2


no = lambda x: {**x, "ep": None, "epgap": None, "ecr_sd": None}
worst = max(max(abs(answer(r["position"], r["x"]) - r["correction"]), abs(answer(r["position"], no(r["x"])) - r["correction_no_ranks"])) for r in D["rows"])
print(f"against the {2 * len(D['rows'])} saved answers: largest gap {worst:.2e}"); assert worst < 1e-5
rng = random.Random(127); ties = 0
for r in D["rows"]:
    x = r["x"]
    if r["ecr"] is not None:
        e = round(rng.uniform(1, LAST[r["position"]]), 1); a, b, c, d = M["curve"][r["position"]]; x["ep"] = a + b * math.log(e) + c * e + d * math.sqrt(e); x["epgap"] = x["ep"] - x["sl"]
        x["ecr_sd"] = round(rng.uniform(.8, 9), 2); r["ecr"] = e; r["mixed"] = r["today"] + M["we"] * (x["ep"] - r["today"])
    r["correction"] = answer(r["position"], x); r["correction_no_ranks"] = answer(r["position"], no(x)); ties += abs(answer(r["position"], x, True) - r["correction"]) > 1e-6
D["what"] = "70 player-games of 2026 (no names; some sit exactly on a cut point of a tree) with the model's correction, with the consensus ranks in and with every rank missing. The ranks are made up (Jan 1 2027); the answers are those of a calculator that gives scikit-learn's own 140 back (stack_lab/made_up_ranks.py), not mix.py's"
print(f"{sum(r['ecr'] is not None for r in D['rows'])} ranks made up; {ties} rows sit on a cut point"); assert ties >= 3
json.dump(D, open(F, "w"), separators=(",", ":"))
