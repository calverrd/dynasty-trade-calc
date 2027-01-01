#!/usr/bin/env python3
"""J94: do "alpha" receivers have higher ceilings than the rest? (PLAN.md, filed with this file before its run.)
    python3 ceiling.py --check PICKS [1|2|3]     # made-up results only (one look)
    python3 ceiling.py --run OUT PICKS           # once
PICKS = nflverse's draft_picks.csv (season, pick, gsis_id). The three size lines are J92's (alpha.py), on exact heights where they matter (labels.py, labels.csv). Reads data/prospects-beta.json, data/predraft-wr.json, data/stats/. No download."""
import csv, json, os, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "alpha_filter"), os.path.join(HERE, "..", "..", "report")]
import alpha as A
ROOT = os.path.join(HERE, "..", "..", ".."); LAST_SEASON = 2025      # 2026 isn't over
GAMES, TOP = 8, 12           # a season counts from 8 games; a top season is one of the 12 best by PPR points a game (judgement, NUMBERS.md N301)
FIRST, LATER = 5, (4, 7)     # look 1: a top season in Years 1-5; look 2: in Years 4-7 (N301)
STARTS, BOOM, DUD = 8, 25, 8 # look 3: a season of 8+ a game (a man you'd start); a huge week is 25+, a dud under 8 (N301)
SIDE = .05 / 3 / 2           # three looks, 5% between them, two-sided
DRAWS = 10000
ppr = lambda r: (0.04 * r["py"] + 4 * r["ptd"] - 2 * r["int"] + 0.1 * (r["ry"] + r["cy"]) + 6 * (r["rtd"] + r["ctd"] + r["sttd"]) + r["rec"] + 2 * (r["p2"] + r["r2"] + r["c2"]) - 2 * r["fl"])      # scripts/report/build_ranges.py's


def seasons():
    """{(id, season): (points in each game, was it one of the 12 best)} for receivers"""
    out = {}
    for y in range(2011, LAST_SEASON + 1):
        d = json.load(open(os.path.join(ROOT, "data", "stats", f"{y}.json"))); assert d["final"], y; S = {}
        for i, p in d["players"].items():
            if p["pos"] == "WR" and p["rows"]: S[i] = np.array([ppr(dict(zip(d["cols"], r))) for r in p["rows"]])
        best = sorted((i for i in S if len(S[i]) >= GAMES), key=lambda i: -S[i].mean())[:TOP]
        for i, g in S.items(): out[i, y] = (g, i in best)
    return out


def men(picks, S):
    ids = {(int(r["season"]), int(r["pick"])): r["gsis_id"] for r in csv.DictReader(open(picks)) if r["season"].isdigit() and int(r["season"]) >= 2011}; L = []
    lab = {(int(r["yr"]), int(r["pk"])): r["alpha"] for r in csv.DictReader(open(os.path.join(HERE, "labels.csv")))}
    for r in A.rows():
        if lab[r["yr"], int(r["pk"])] == "": continue
        i = ids.get((r["yr"], int(r["pk"]))); top = [bool(S.get((i, r["yr"] + k), (0, False))[1]) for k in range(max(FIRST, LATER[1]))]      # Year 1 is k = 0
        L.append(dict(r, id=i, al=lab[r["yr"], int(r["pk"])] == "1", seen=min(FIRST, LAST_SEASON - r["yr"] + 1), top5=any(top[:FIRST]), later=any(top[LATER[0] - 1:LATER[1]]), seen2=min(LATER[1], LAST_SEASON - r["yr"] + 1) - LATER[0] + 1,
                      played=[(r["yr"] + k, *S[i, r["yr"] + k][:1]) for k in range(20) if (i, r["yr"] + k) in S and len(S[i, r["yr"] + k][0]) >= GAMES]))
    return L


def weight(X, y, n, group, draws=DRAWS, seed=94):
    """The last column's weight in a logistic (y of n), and its range from redrawing groups."""
    G, at = np.unique(group, return_inverse=True); i = np.random.default_rng(seed).integers(0, len(G), (draws, len(G))); X = np.asarray(X, float); m, s = X.mean(0), X.std(0); keep = np.r_[0, np.ones(X.shape[1] - 1)].astype(bool); X = np.where(keep, (X - np.where(keep, m, 0)) / np.where(s > 0, s, 1), X)
    def f(W):
        b = np.zeros((len(W), X.shape[1])); eye = 1e-4 * np.eye(X.shape[1])
        for _ in range(60):
            p = A.sig(np.clip(b @ X.T, -30, 30)); H = np.einsum("dn,ni,nj->dij", W * n * p * (1 - p), X, X, optimize=True) + eye; d = np.linalg.solve(H, ((W * (y - n * p)) @ X - 1e-4 * b)[..., None])[..., 0]; b = b + np.clip(d, -1, 1)
            if abs(d).max() < 1e-7: break
        return b[:, -1] / s[-1]
    W = np.stack([np.bincount(k, minlength=len(G)) for k in i])[:, at].astype(float); B = np.concatenate([f(w) for w in np.array_split(W, max(1, draws // 500))]); q = np.quantile(B, [SIDE, .05, .95, 1 - SIDE])
    return dict(b=float(f(np.ones((1, len(y))))[0]), lo=q[0], hi=q[3], lo90=q[1], hi90=q[2], ok=bool(q[0] > 0))


odds = lambda r: A.lo(np.clip(r["an"] / 100, .002, .998))
def tables(L):
    """(X, y, n, group) of the three looks; alpha is the last column"""
    a = L; one = ([[1, odds(r), np.log(r["seen"]), r["al"]] for r in a], [r["top5"] for r in a], np.ones(len(a)), [r["yr"] * 1000 + int(r["pk"]) for r in a])
    b = [r for r in L if r["seen2"] >= 1]; two = ([[1, r["b3"], r["b3"] ** 2, np.log(r["seen2"]), r["al"]] for r in b], [r["later"] for r in b], np.ones(len(b)), [r["yr"] * 1000 + int(r["pk"]) for r in b])
    c = [(r, g) for r in L for _, g in r["played"] if g.mean() >= STARTS]; three = ([[1, g.mean(), g.mean() ** 2, r["al"]] for r, g in c], [(g >= BOOM).sum() for _, g in c], np.array([len(g) for _, g in c], float), [r["id"] for r, _ in c])
    return [tuple(np.asarray(v, float) if k < 3 else np.asarray(v) for k, v in enumerate(t)) for t in (one, two, three)], c


def check(picks, only="", worlds=200):
    L = men(picks, seasons()); T, c = tables(L); g = np.random.default_rng(5); print(f"made-up results on the real men; passes in {worlds} worlds each (range at {1 - 2 * SIDE:.1%})")
    assert len(L) == 414 and all(r["id"] for r in L if r["b3"] > 0), "a man missing, or one who played without an id"
    assert sum(r["top5"] for r in L) > 20 and all(r["seen"] == min(5, 2026 - r["yr"]) for r in L) and max(y for r in L for y, _ in r["played"]) == LAST_SEASON and max(r["yr"] for r in L) == A.LAST
    for name, (X, y, n, gr) in list(zip(("1 a top season, Years 1-5", "2 a top season, Years 4-7", "3 huge weeks"), T))[slice(*((int(only) - 1, int(only)) if only else (None,)))]:
        base = X[:, :-1]; al = X[:, -1]; f = np.log(max(y.sum(), 1) / n.sum() / (1 - y.sum() / n.sum())); x = (base[:, 1] - base[:, 1].mean()) / base[:, 1].std(); line = []
        for lift in ((1, 1.5, 2, 3) if n.max() == 1 else (1, 1.1, 1.2, 1.4)):
            k = 0
            for _ in range(worlds):
                p = A.sig(f - .5 + x + np.log(lift) * (al - al.mean()) + (0 if n.max() == 1 else g.normal(0, .3, len(np.unique(gr)))[np.unique(gr, return_inverse=True)[1]])); k += weight(X, g.binomial(n.astype(int), p).astype(float), n, gr, 600)["ok"]
            line.append(f"odds x{lift}: {k / worlds:.0%}")
        print(f"  {name}: {len(y)} rows, {len(np.unique(gr))} groups | " + ", ".join(line))


def run(picks):
    S = seasons(); L = men(picks, S); T, c = tables(L); al = np.array([r["al"] for r in L]); x = lambda r: f"odds x{np.exp(r['b']):.2f} [{np.exp(r['lo']):.2f}, {np.exp(r['hi']):.2f}] (90%: {np.exp(r['lo90']):.2f}, {np.exp(r['hi90']):.2f}) -> {'HIGHER' if r['ok'] else 'lower' if r['hi'] < 0 else 'can' + chr(39) + 't tell'}"
    print(f"Drafted receivers, classes {min(r['yr'] for r in L)}-{max(r['yr'] for r in L)}, with a size: {len(L)} ({al.sum()} alphas, {(~al).sum()} others). Seasons 2011-{LAST_SEASON}. Ranges {1 - 2 * SIDE:.1%} (three looks).")
    for name, key, t in (("1. A top-12 season in Years 1-5, beside 2.0's odds", "top5", T[0]), ("2. A top-12 season in Years 4-7, beside what he did in Years 1-3", "later", T[1])):
        q = L if key == "top5" else [r for r in L if r["seen2"] >= 1]; print(f"{name} ({len(q)} men, {sum(r[key] for r in q)} with one)\n   alphas {sum(r[key] for r in q if r['al'])} of {sum(r['al'] for r in q)}, others {sum(r[key] for r in q if not r['al'])} of {sum(not r['al'] for r in q)}. {x(weight(*t))}")
        for lab, lo, hi in (("picks 1-32", 0, 32), ("picks 33-105", 32, 105), ("picks 106 on", 105, 999)): z = [r for r in q if lo < r["pk"] <= hi]; print(f"     {lab}: alphas {sum(r[key] for r in z if r['al'])} of {sum(r['al'] for r in z)}, others {sum(r[key] for r in z if not r['al'])} of {sum(not r['al'] for r in z)}")
    X, y, n, gr = T[2]; m = X[:, -1] == 1; print(f"3. Huge weeks ({BOOM}+), beside his average that season ({len(y)} seasons of {STARTS}+ a game by {len(np.unique(gr))} men, {int(n.sum())} games)\n   alphas {int(y[m].sum())} in {int(n[m].sum())} games ({y[m].sum() / n[m].sum():.1%}; average {np.average(X[m, 1], weights=n[m]):.1f} a game), others {int(y[~m].sum())} in {int(n[~m].sum())} ({y[~m].sum() / n[~m].sum():.1%}; {np.average(X[~m, 1], weights=n[~m]):.1f}). {x(weight(X, y, n, gr))}")
    dud = np.array([(g < DUD).sum() for _, g in c], float); print(f"   report only, duds (under {DUD}): alphas {dud[m].sum() / n[m].sum():.1%}, others {dud[~m].sum() / n[~m].sum():.1%}. {x(weight(X, dud, n, gr))}")
    for lo, hi in ((8, 12), (12, 16), (16, 40)): q = (X[:, 1] >= lo) & (X[:, 1] < hi); print(f"     seasons of {lo}-{hi if hi < 40 else 'up'} a game: huge weeks, alphas {y[q & m].sum() / n[q & m].sum():.1%} ({int((q & m).sum())} seasons), others {y[q & ~m].sum() / n[q & ~m].sum():.1%} ({int((q & ~m).sum())})")
    b = [(max((g.mean() for _, g in r["played"][:FIRST]), default=0), r["al"]) for r in L if any(k < r["yr"] + FIRST for k, _ in r["played"])]
    for w, z in (("alphas", True), ("others", False)): v = np.array([p for p, k in b if k == z]); print(f"   report only, best season (8+ games, Years 1-5), {w}: middle man {np.median(v):.1f}, top quarter from {np.quantile(v, .75):.1f}, top tenth from {np.quantile(v, .9):.1f}, best {v.max():.1f} ({len(v)} men)")


if __name__ == "__main__":
    if "--check" in sys.argv: check(sys.argv[2], *sys.argv[3:4])
    elif "--run" in sys.argv:
        o, p = sys.argv[-2:]; assert not os.path.exists(o), "run once already"
        import contextlib, io; b = io.StringIO()
        with contextlib.redirect_stdout(b): run(p)
        open(o, "w").write(b.getvalue()); print(b.getvalue())
