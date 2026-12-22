"""Prospects 2.0 Beta worked out again, sharing no code with what built it (Dec 22 2026: the confirmation pass, done by Claude because Gemini was out of usage; the owner's call).

    python3 prospects.py RAW_DIR [repo root]      # prints one line a check, exits 1 if any is off. RAW_DIR: the folder rookies_v2/refresh.py fills

Results and careers come from the raw weekly files. The odds are fit again on the live files' own inputs (data/predraft-*.json) with another solver, each finished class by a fit without it. The last part asks the live files what they count as a
hit, for the player card's "Before the draft" label. The 2024 class is never read.
"""
import csv, json, os, sys
import numpy as np
from common import *
RAW, ROOT = sys.argv[1], os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); R = Raw(RAW); D, P = table(os.path.join(ROOT, "data", "prospects-beta.json")); PJ = json.load(open(os.path.join(ROOT, "data", "predraft-b2s.json")))["pos"]
SPEC = {"WR": (14, 12, 16, "p14"), "RB": (14, 12, 16, "ph"), "TE": (12, 10, 14, "ph"), "QB": (20, 16, 24, "ph")}; f = lambda v: np.nan if v is None else float(v)

for pos, (H, S2, TOP, now) in SPEC.items():
    V, rows = P[pos]; page = {(r["yr"], r["n"]): r for r in rows}; live = json.load(open(os.path.join(ROOT, "data", f"predraft-{pos.lower()}.json"))); A = [r for r in (dict(zip(live["fields"], x)) for x in live["rows"]) if (r["pk"] or r["bd"]) and r["yr"] != HELD]; print(f"\n{pos}")
    say({(r["yr"], r["n"]) for r in A} == set(page), f"the same {len(A)} players as the live file, the 2024 class aside"); me = [page[(r["yr"], r["n"])] for r in A]; yr = np.array([r["yr"] for r in A]); done = yr <= DONE; pick = np.array([float(r["pk"] or r["bd"]) for r in A]); lp = np.log(pick)
    gid = [R.by[(pos, r["yr"], r["pk"])]["gsis_id"] if r["yr"] <= DONE else None for r in A]; B = np.array([R.result(pos, g, y)[0] if y <= DONE else np.nan for g, y in zip(gid, yr)]); C = [max(R.career(pos, g, y)) if y <= DONE else (np.nan, None) for g, y in zip(gid, yr)]; ANY = np.array([c[0] for c in C])
    bad = [r["n"] for r, b, c, ok in zip(me, B, C, done) if ok and (down(b, 100) != r["b2s"] or down(c[0], 100) != (r["bs"] or 0) or (c[0] > 0 and c[1] != r["bsy"]))]; say(not bad, f"results, best seasons and their years: {done.sum() - len(bad)} of {done.sum()} match" + (f", not {bad[:4]}" if bad else ""))
    bad = [r["n"] for r, a in zip(me, A) if r["now"] != a[now] or r["nt"] != a["tier"]]; say(not bad, "the live board's odds and tier beside it are the live file's" + (f", not {bad[:4]}" if bad else ""))
    if pos == "WR": X = np.column_stack([np.log(np.array([r["rk"] for r in A], float) + 2), [f(r["ed"]) for r in A], [f(r["eb"]) for r in A]])
    if pos == "TE": X = np.column_stack([lp, np.maximum(np.array([f(r["wt"]) for r in A]) - 258, 0), np.minimum([f(r["ms"]) for r in A], .22)])
    if pos == "QB": X = np.column_stack([lp, [f(r["cs"]) / 100 for r in A]])
    if pos == "RB": m = live["model"]; nf = np.array([f(r["nf"]) for r in A]); nf = np.where(np.isnan(nf), sig(m["nf"]["intercept"] + m["nf"]["coef"] * lp), nf); lo, hi = m["d3_ramp"]; X = np.column_stack([lp, [f(r["rs"]) / 100 for r in A], nf * np.where([r["st"] == "proj" for r in A], np.clip((pick - lo) / (hi - lo), 0, 1), pick > m["d3_from"])])

    def ridge(q, t, a=5): z = Scale(X[q]); Z = z(X[q]); mu = t.mean(); b = np.linalg.solve(Z.T @ Z + a * np.eye(Z.shape[1]), Z.T @ (t - mu)); return lambda w: mu + z(X[w]) @ b
    def fit(tr, te, label, k):
        y = label[tr] >= k - 1e-9
        if pos == "RB":      # a score first (ridge on log of 1 + B2S), then odds from held-out scores
            t = np.log1p(B); inner = np.zeros(len(A)); ys = np.unique(yr[tr])
            for c in ys: inner[tr & (yr == c)] = ridge(tr & (yr != c), t[tr & (yr != c)])(tr & (yr == c))
            b = newton(one(inner[tr][:, None]), y.astype(float), np.r_[0, 1.0]); return 100 * sig(one(ridge(tr, t[tr])(te)[:, None]) @ b)
        c = [0, 1] if pos == "TE" and k <= 12 else list(range(X.shape[1])); return 100 * logit(X[tr][:, c], y, .2 if pos == "WR" else .3)(X[te][:, c])
    def every(label, k):
        o = np.zeros(len(A))
        for c in np.unique(yr[done]): o[yr == c] = fit(done & (yr != c), yr == c, label, k)
        o[~done] = fit(done, ~done, label, k); return o
    O = np.minimum.accumulate(np.column_stack([every(B, k) for k in (S2, H, TOP)]), 1) if pos != "QB" else None; any_ = every(ANY, H) if pos in ("RB", "QB") else np.array([r["now"] for r in me])
    if pos == "QB": say(all(abs(r["h"] - a["ph"]) < .11 and r["tier"] == a["tier"] for r, a in zip(me, A)), "his odds and tier are the live file's (it already runs on his best season of Years 1-3)")
    else:
        for j, key, lab in ((1, "h", H), (0, "s", S2), (2, "t", TOP)): g = sorted(((abs(o - r[key]), r["n"], r["yr"]) for o, r in zip(O[:, j], me)), reverse=True); say(g[0][0] < .3, f"odds at {lab}+: {len(g)} fit again, typical gap {np.median([x[0] for x in g]):.2f} points, largest {g[0][0]:.2f} ({g[0][1]})")
        cut = lambda o: next(t["name"] for t in V["tiers"] if o >= t["min"]); bad = [(r["n"], r["yr"], round(float(o), 3), r["h"]) for o, r in zip(O[:, 1], me) if cut(o) != r["tier"]]; say(all(abs(o - min((t["min"] for t in V["tiers"]), key=lambda c: abs(c - o))) < .02 for _, _, o, _ in bad), f"the same tier for {len(A) - len(bad)} of {len(A)}" + (f"; {bad} sits on the line" if bad else ""))
    g = sorted(((abs(max(o, r["h"]) - r["any"]), r["n"]) for o, r in zip(any_, me)), reverse=True); say(g[0][0] < .3, f"any-year odds: largest gap {g[0][0]:.2f} ({g[0][1]})" + ("" if pos in ("RB", "QB") else "; at this mark they are the live odds"))
    if pos == "QB": t = np.zeros(len(A)); [t.__setitem__(yr == c, ridge(done & (yr != c), B[done & (yr != c)], 1)(yr == c)) for c in np.unique(yr[done])]; t[~done] = ridge(done, B[done], 1)(~done)
    else: b = {(y, n): v for n, y, v in PJ[pos]["rows"]}; t = np.array([b[(r["yr"], r["n"])] for r in A])
    g = max(abs(max(a, 0) - r["pb"]) for a, r in zip(t, me)); say(g < .11, f"projected points: largest gap {g:.2f}")
    past = [(r, b, a) for r, b, a, ok in zip(me, B, ANY, done) if ok]; bad = []
    for t in V["matrix"]: q = [x for x in past if x[0]["tier"] == t["tier"]]; got = dict(n=len(q), b2s=[sum(b >= k - 1e-9 for _, b, _ in q) for k in V["marks"]], any=[sum(a >= k - 1e-9 for _, _, a in q) for k in V["marks"]], now={str(y): sum(r["yr"] == y and r["tier"] == t["tier"] for r in rows) for y in (2025, 2026, 2027)}); bad += [(t["tier"], k) for k in got if got[k] != t[k]]
    say(not bad, f"the tier matrix, both halves and the newer counts, over {len(past)} players" + (f": off at {bad}" if bad else ""))
    order = [-(r["rk"] if pos == "WR" else r["pk"]) for r, _, _ in past]; y1, y2 = [b >= H - 1e-9 for _, b, _ in past], [b >= S2 - 1e-9 for _, b, _ in past]; G = V["grade"]["auc"]; got = dict(b2s=(auc(y1, [r["h"] for r, _, _ in past]), auc(y2, [r["s"] for r, _, _ in past])), now=(auc(y1, [r["now"] for r, _, _ in past]), auc(y2, [r["now"] for r, _, _ in past])), slot=(auc(y1, order), auc(y2, order)))
    say(all(abs(a - b) < .002 for k in G for a, b in zip(got[k], G[k])), f"AUC {H}+ / {S2}+: " + ", ".join(f"{dict(b2s='on B2S', now='live odds', slot='plain draft order')[k]} {v[0]:.3f} / {v[1]:.3f}" for k, v in got.items() if k in G))
    old = sorted((int(r["pick"]), R.result(pos, r["gsis_id"], y)[0]) for y in range(2005, 2011) for r in R.draft[(pos, y)]); o = V["grade"]["older"]; say(sum(b >= H - 1e-9 for _, b in old[:o["n"]]) == o["slot"], f"2005-2010: {o['slot']} of the first {o['n']} picks hit")
    key, mark = ("safe" if pos == "TE" else "up"), live["model"].get("mark") or {"WR": 14, "RB": 15, "TE": 12, "QB": 20}[pos]; q = [(bool(a[key]), max(s for s, _ in R.career(pos, g, y)) >= mark - 1e-9, max(R.season(pos, g, y + j, 18, 8) for j in range(3)) >= mark - 1e-9) for a, g, y in zip(A, gid, yr) if y <= DONE and a[key] is not None]; ever, early = sum(a == b for a, b, _ in q), sum(a == c for a, _, c in q)
    say(early == len(q) if pos == "QB" else ever > early and ever >= .98 * len(q), f"\"Before the draft\" on the player card: the live file's own {mark}+ flag matches a season in any year of his career for {ever} of {len(q)}, one in Years 1-3 for {early}. The label says {'any of Years 1-3' if pos == 'QB' else 'any season ever'}")
print(f"\nProspects 2.0 Beta, board of {D['board']}: {sum(results)} of {len(results)} checks agree"); sys.exit(0 if all(results) else 1)
