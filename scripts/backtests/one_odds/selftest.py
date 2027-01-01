#!/usr/bin/env python3
"""odds.mjs on made-up leagues: no later score gets in, the chances add up, the lineups count. usage: REDRAFT= python3 selftest.py MEN.json"""
import copy, gzip, json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MEN = json.load(open(sys.argv[1])); r = np.random.default_rng(5); T = tempfile.mkdtemp(); bad = 0


def ok(x, why):
    global bad; bad += not x; print(("ok   " if x else "FAIL ") + why)


def league(y, n, p, weeks, median, flat=False):
    men = [i for i in MEN[f"{y}-4"]]; r.shuffle(men); best = sorted(men, key=lambda i: -MEN[f"{y}-4"][i][1]); sq = [best[t::n][:12] if not flat else best[t * 12:t * 12 + 12] for t in range(n)]; W = []      # flat: team 0 holds the best twelve, the next team the next twelve
    for w in range(weeks): o = r.permutation(n); W.append([[t, int(np.flatnonzero(o == t)[0]) // 2 + 1, round(float(110 if flat else r.normal(115, 20)), 2), sq[t]] for t in range(n)])
    return dict(season=y, n=n, p=p, median=median, slots=["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "FLEX", "SUPER_FLEX", "BN", "DEF"], rec=1, tep=.5, ptd=4, weeks=W)


def run(L, nm):
    a, o = f"{T}/{nm}.json.gz", f"{T}/{nm}.jsonl"; json.dump(L, gzip.open(a, "wt")); subprocess.run(["node", os.path.join(HERE, "odds.mjs"), a, sys.argv[1], o], check=True); return [json.loads(x) for x in open(o)]


L = [league(2023, 12, 6, 14, 0), league(2022, 10, 4, 13, 1), league(2025, 14, 7, 15, 0), league(2024, 12, 6, 14, 0, flat=True)]; A = run(L, "a"); C = ["D", "D0", "R", "N", "P"]
sys.path.insert(0, HERE); from played import played; Z = copy.deepcopy(L[0]); E, H, O = copy.deepcopy(Z), copy.deepcopy(Z), copy.deepcopy(Z); O["weeks"][3][0][2] = 0
for t in Z["weeks"][5]: t[2] = 0
for t in E["weeks"][2][:4]: t[3] = []
H["weeks"][1][0][2] = 401
ok(all(played(g) for g in L) and played(O), "leagues that played are kept, one team's zero too"); ok(not played(Z), "a league with a week of zeros is left out"); ok(not played(E), "and one where a third of the teams list nobody"); ok(not played(H), "and one with a score over 400")
M = copy.deepcopy(L)
for g in M:
    for w in g["weeks"][4:]:
        for t in w: t[2] = round(float(r.normal(115, 40)), 2)
B = run(M, "b"); four = lambda X: [[x[c] for c in C] for x in X if x["k"] == 4]; ok(four(A) == four(B), "other scores after Week 4 leave Week 4's chances as they were"); ok([x["N"] for x in A if x["k"] == 8] != [x["N"] for x in B if x["k"] == 8], "and change Week 8's")
ok([x["made"] for x in A] != [x["made"] for x in B], "and who made it")
for li, g in enumerate(L): s = {c: sum(x[c] for x in A if x["lg"] == li and x["k"] == 6) for c in C}; ok(all(abs(v - g["p"]) < .02 for v in s.values()) and sum(x["made"] for x in A if x["lg"] == li and x["k"] == 6) == g["p"], f"league {li}: every formula's chances add up to its {g['p']} spots")
ok({x["k"] for x in A if x["lg"] == 1} == {4, 6, 8, 10, 12} and all(x["left"] == 13 - x["k"] for x in A if x["lg"] == 1), "weeks left are counted to the league's own last one")
f = [x for x in A if x["lg"] == 3 and x["k"] == 4]; ok(f[0]["N"] > f[-1]["N"] + .2 and f[0]["D"] > f[-1]["D"] + .2 and abs(f[0]["P"] - f[-1]["P"]) < .35, "same scores so far: the better squad gets the better chance from both formulas that see lineups"); ok(f[0]["str"] > f[-1]["str"] + 20, "and the better lineup")
print("all passed" if not bad else f"{bad} failed"); sys.exit(bool(bad))
