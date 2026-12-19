#!/usr/bin/env python3
"""J13 (staged Dec 18 2026): the Weekly Report's RB 5-week starter odds with points over xFP (lab 52 W3).

Lab 52 (Dec 12, scripts/backtests/lab52/) passed W3 for RBs: the shipped inputs (x1 = expected PPG - the RB24 line,
x2 = PPG so far - the line) plus td = PPG - xFP per game. +0.7 skill points, the bound cleared zero by 0.00001, 1 pass
in 9 tries, so low odds. January rule (NOTES J13): refit on 2016-2025, then confirm once on 2026 recap weeks 5-13
after the season is final: ship if the gain (Brier, shipped minus candidate) is above 0.
  default    builds the rows exactly as lab 52 (bt_odds.py's movers), checks that the shipped RB constants reproduce
             (write_column.py ODDS), fits the candidate on 2016-2025 and freezes it in j13_candidate.json
  --confirm  needs data/stats/2026.json final; scores the shipped and the frozen candidate on 2026 weeks 5-13 once
usage: python3 -I j13.py REPO OUT_FILE [--confirm]
"""
import argparse, collections, json, math, os, sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
H = 5; K = {"RB": 24, "WR": 24, "TE": 12}; SEASONS = range(2016, 2026)
CAND = os.path.join(HERE, "j13_candidate.json")


def rows_for(root, seasons):
    sys.path.insert(0, os.path.join(root, "scripts", "report")); import build_report as br  # noqa: E402
    cut = lambda vals, k: (sorted(vals, reverse=True)[k - 1] if len(vals) >= k else None)
    out = []
    for season in seasons:
        d, P = br.load_stats(root, season); SK = [p for p in P.values() if p["pos"] in K]; tcar = br.team_carries(P); by = collections.defaultdict(list)
        for p in SK: by[(p["n"], p["pos"])].append(p)
        for W in range(5, 14):
            mg = max(3, math.ceil(W / 2)); now, fut = {}, {}
            for pos, k in K.items():
                a, b = [], []
                for p in SK:
                    if p["pos"] != pos: continue
                    g = [r for r in p["rows"] if r["w"] <= W]; f = [r for r in p["rows"] if W < r["w"] <= W + H]
                    if len(g) >= mg: a.append(sum(r["fp"] for r in g) / len(g))
                    if len(f) >= 2: b.append(sum(r["fp"] for r in f) / len(f))
                now[pos], fut[pos] = cut(a, k), cut(b, k)
            for m in br.movers(SK, W, tcar):
                if abs(m["d"]) < 8 or now[m["pos"]] is None or fut[m["pos"]] is None: continue
                cand = [p for p in by[(m["n"], m["pos"])] if any(r["w"] <= W and r["tm"] == m["tm"] for r in p["rows"])]
                if len(cand) != 1: continue
                p = cand[0]; f = [r for r in p["rows"] if W < r["w"] <= W + H]
                if len(f) < 2: continue
                g = [r for r in p["rows"] if r["w"] <= W]; c = now[m["pos"]]
                ppg, xpg = sum(r["fp"] for r in g) / len(g), sum(r["xfp"] for r in g) / len(g)
                out.append(dict(s=season, w=W, pos=m["pos"], x1=m["exp"] - c, x2=ppg - c, td=ppg - xpg,
                                y=int(sum(r["fp"] for r in f) / len(f) >= fut[m["pos"]])))
    return pd.DataFrame(out)


def shipped(root):
    src = open(os.path.join(root, "scripts", "report", "write_column.py")).read()
    line = next(l for l in src.splitlines() if l.startswith("ODDS = "))
    return json.loads(line.split("=", 1)[1].split("#")[0].strip())


def prob(b0, w, X):
    return 1 / (1 + np.exp(-(b0 + X @ np.array(w))))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("repo"); ap.add_argument("out"); ap.add_argument("--confirm", action="store_true")
    a = ap.parse_args()
    L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))
    S = shipped(a.repo)["RB"]
    if a.confirm:
        if not json.load(open(os.path.join(a.repo, "data", "stats", "2026.json"))).get("final"):
            sys.exit("--confirm waits for data/stats/2026.json to be final (2026 weeks 5-13 + 5 weeks after)")
        C = json.load(open(CAND)); R = rows_for(a.repo, [2026]); D = R[R.pos == "RB"]
        ps = prob(S["b0"], S["w"], D[["x1", "x2"]].values); pc = prob(C["b0"], C["w"], D[["x1", "x2", "td"]].values)
        bs, bc = np.mean((ps - D.y) ** 2), np.mean((pc - D.y) ** 2); nb = np.mean((D.y.mean() - D.y) ** 2)
        say(f"# J13 confirmation, 2026 weeks 5-13 (seen once): {len(D)} RB rows; Brier shipped {bs:.5f}, candidate {bc:.5f}; "
            f"gain {bs - bc:+.5f} ({100 * (bs - bc) / nb:+.1f} skill points) -> {'SHIP the candidate' if bs - bc > 0 else 'keep the shipped odds'}")
        open(a.out, "w").write("\n".join(L) + "\n"); return
    R = rows_for(a.repo, SEASONS); D = R[R.pos == "RB"]
    say(f"# J13: RB starter odds, rows 2016-2025 recap weeks 5-13 (lab 52's): RB {len(D)}, WR {int((R.pos == 'WR').sum())}, TE {int((R.pos == 'TE').sum())}")
    m0 = LogisticRegression(C=1.0).fit(D[["x1", "x2"]], D.y)
    got = dict(b0=round(float(m0.intercept_[0]), 4), w=[round(float(v), 4) for v in m0.coef_[0]], n=len(D))
    ok = got == {k: S[k] for k in ("b0", "w", "n")}
    say(f"step 0: the shipped RB odds refit on these rows: {got} vs write_column.py {dict((k, S[k]) for k in ('b0', 'w', 'n'))} -> {'MATCH' if ok else 'MISMATCH'}")
    if not ok:
        sys.exit("step 0 failed: the rows don't reproduce the shipped odds")
    m = LogisticRegression(C=1.0).fit(D[["x1", "x2", "td"]], D.y)
    C = dict(k=24, b0=round(float(m.intercept_[0]), 4), w=[round(float(v), 4) for v in m.coef_[0]], n=len(D), cols=["x1", "x2", "td"],
             fit="2016-2025, recap weeks 5-13, lab 52 rows, L2 C 1", frozen="2026-12-18")
    json.dump(C, open(CAND, "w"), indent=1)
    say(f"candidate (frozen in j13_candidate.json): b0 {C['b0']}, w {C['w']} (x1, x2, td = PPG - xFP per game); td weight {'positive' if C['w'][2] > 0 else 'not positive'} (lab 52: +0.25)")
    say("January: python3 -I j13.py REPO OUT --confirm (once 2026 is final): ship if the 2026 gain is above 0, else keep the shipped odds.")
    open(a.out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
