"""J71: the numbers the page needs from the four looks (PLAN.md, "What the four looks say, for the page") -> ../../drafts/draft_night_fit.json, and cases for the page's own maths to match -> tests/site/fixtures/draft_night_cases.json.
  python build.py RAW DRAFTS.json FPECR.parquet
  python build.py --cases RAW                     # the cases alone, after the odds or data/draft-list.json were built again: the same men at the same prices, their odds and values worked out anew
Fitted on where men were taken, classes 2021-2026: no result of any class is read for the fit. The cases use the class of 2023 (its odds and worths, as ../draft_list --cases)."""
import json, os, sys

import numpy as np
import pandas as pd

import look3 as M
N, J, K, CLS = M.N, M.J, M.K, M.CLS
ROOT = J.ROOT; FIT = os.path.join(ROOT, "scripts", "drafts", "draft_night_fit.json"); CASES = os.path.join(ROOT, "tests", "site", "fixtures", "draft_night_cases.json")
band = lambda q: 0 if q["tep"] == 0 else 1 if .5 <= q["tep"] < 1 else 2 if q["tep"] >= 1 else None


def premium4(L, DR, FR):
    """P4 with a TE shift for no premium and for a full one, superflex, bands with 5+ drafts; the check of look 1 (rule: closer on average and in 4 of 6) said again for P4"""
    B = {}
    for y in CLS:
        for b in (0, 1, 2):
            r, n = N.real(L, [q for q in DR if q["season"] == y and q["sf"] and N.usable(q) and band(q) == b], y)
            if n >= 5: B[(y, b)] = r
    def X(f, b, te): return np.column_stack([K.X4(f)] + ([(f.pos == "TE").values * (b == k) for k in (0, 2)] if te else []))
    def fit(skip, te): k = [(y, b) for y, b in B if y != skip]; return np.linalg.lstsq(np.vstack([X(FR[y].loc[list(B[(y, b)])], b, te) for y, b in k]), np.concatenate([np.log([v[0] for v in B[(y, b)].values()]) for y, b in k]), rcond=None)[0]
    g = []
    for y in CLS:
        c = [fit(y, 0), fit(y, 1)]; e = [[], []]
        for (z, b), r in B.items():
            if z != y: continue
            for j in (0, 1): p = N.place(pd.Series(X(FR[y], b, j) @ c[j], FR[y].index)); e[j].append(np.mean([abs(p[i] - v[0]) for i, v in r.items() if v[0] <= N.TOP]))
        g.append(np.mean(e[0]) - np.mean(e[1]))
    c = fit(None, 1); print("P4 with the TE shift: closer by", np.round(g, 2), "mean", round(float(np.mean(g)), 3), "; none x%.2f, full x%.2f" % tuple(np.exp(c[7:]))); return c, np.mean(g) > 0 and sum(v > 0 for v in g) >= 4


def recase(raw):
    L = J.Lab(raw, J.LAST); D = L.D; at = {(p, k): i for i, y, p, k in zip(D.index, D.yr, D.pos, D.pick) if y == 2023}; C, d, f = (json.load(open(x)) for x in (CASES, os.path.join(ROOT, "data", "draft-list.json"), FIT))
    for c in C:
        fm = f["forms"][c["kind"]]; row = d["rows"]["|".join(f"{v:g}" for v in c["row"])]; w, b = np.array(row[:16], float).reshape(4, 4), np.array(row[16:19], float); i = np.array([at[(m["pos"], m["pick"])] for m in c["men"]]); assert [D.name[j] for j in i] == [m["n"] for m in c["men"]]
        s = np.log(np.arange(1, len(i) + 1)); s = M.slid(s, c["made"], fm["slide"]) if fm["slide"] else s; own = np.array([max(1., float(L.P[j] @ w[J.POS.index(D.pos[j])])) for j in i]); v = J.F(b, np.exp(s)) ** fm["w"] * own ** (1 - fm["w"])
        for m, j, z in zip(c["men"], i, v): m.update(odds=[float(D.t[j]), float(D.h[j]), float(D.s[j])], value=round(float(z), 3))
    json.dump(C, open(CASES, "w")); print(len(C), "cases,", os.path.getsize(CASES), "bytes")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--cases"] and len(sys.argv) == 3: recase(sys.argv[2]); sys.exit()
    if len(sys.argv) != 4: sys.exit(__doc__)
    import contextlib, io
    raw, dj, fp = sys.argv[1:]; L = J.Lab(raw, J.LAST); J.load_ids(L, raw); DR = json.load(open(dj))["drafts"]; E = N.experts(L, fp, raw)
    with contextlib.redirect_stdout(io.StringIO()):
        R, FR, order, _ = N.part1(L, DR, E, "sf", 3, True); R1, FR1, ord1, _ = N.part1(L, DR, E, "1qb", 200, False); _, e, _ = K.partA(R, FR, order, "sf"); _, f, _ = K.partA(R1, FR1, ord1, "1qb")
    n = [int((L.D.yr == y).sum()) for y in M.C13]; sd = {"sf": K.spread_for(e, n), "oneqb": K.spread_for(f, n)}; premium4(L, DR, FR)      # printed for the record: it does not pass on top of P4 (Dec 29), so the page has no TE shift
    tgt = lambda R, FR, y: (FR[y].loc[list(R[y][0])], np.array([R[y][0][i][0] for i in R[y][0]], float)); b0, b1 = K.fit4([tgt(R, FR, y) for y in CLS]), K.fit4([tgt(R1, FR1, y) for y in CLS]); names = ("one", "pick", "ex", "QB", "RB", "TE", "qbpick"); r5 = lambda v: round(float(v), 5)
    room = M.ROOM[1] * np.pi / 3 ** .5; out = dict(built="J71, classes %d-%d" % (CLS[0], CLS[-1]), fit=dict(sf={k: r5(v) for k, v in zip(names, b0)}, oneqb={k: r5(v) for k, v in zip(names, b1)}), miss=dict(sf=round(e, 1), oneqb=round(f, 1)),
        forms=dict(superflex=dict(w=.5, slide=0), oneqb=dict(w=.5, slide=round((sd["oneqb"] ** 2 + room ** 2) ** .5, 3))), record=json.load(open(FIT))["record"], days=3)      # the record is ../draft_list_v2/record.py's (J72, step 3); J71's own (+4.0, +18.8) had random price errors and is withdrawn
    json.dump(out, open(FIT, "w"), indent=1); print(open(FIT).read())
    # cases: the class of 2023 valued here on the night's price, four leagues, before pick 1 and after 12
    cases = []; DLF = json.load(open(os.path.join(ROOT, "data", "draft-list.json"))); D = L.D
    for k, (l, fmt, _) in J.LEAGUES.items():
        key = "sf" if fmt == "sf" else "oneqb"; F = FR if fmt == "sf" else FR1; x = F[2023]; q = out["fit"][key]; g = DLF["grid"]; near = lambda a, v: min(g[a], key=lambda z: abs(z - v)); T = near("teams", l["teams"]); row = DLF["rows"]["|".join(str(v if v % 1 else int(v)) for v in (T, 0 if T == 24 else l["sf"], near("tep", l["tep"]), near("rec", l["rec"]), l["RB"], l["WR"], l["fx"]))]
        lp = q["one"] + q["pick"] * x.lp + q["ex"] * x.lx + sum(q[p] * (x.pos == p) for p in ("QB", "RB", "TE")) + q["qbpick"] * (x.pos == "QB") * x.lp; o = np.array(lp.sort_values(kind="stable").index); fm = out["forms"]["superflex" if fmt == "sf" else "oneqb"]
        w = np.array(row[:16], float).reshape(4, 4); b = np.array(row[16:19], float); own = np.array([max(1., float(L.P[i] @ w[J.POS.index(D.pos[i])])) for i in o])
        for c0 in (0, 12):
            pl = np.log(np.arange(1, len(o) + 1)); s = M.slid(pl, c0, fm["slide"]) if fm["slide"] else pl; v = J.F(b, np.exp(s)) ** fm["w"] * own ** (1 - fm["w"])
            cases.append(dict(league=k, fmt=key, kind="superflex" if fmt == "sf" else "oneqb", row=[T, 0 if T == 24 else l["sf"], near("tep", l["tep"]), near("rec", l["rec"]), l["RB"], l["WR"], l["fx"]], made=c0, tep=l["tep"], men=[dict(n=D.name[i], pos=D.pos[i], pick=int(D.pick[i]), ex=int(x.ex[i]), odds=[float(D.t[i]), float(D.h[i]), float(D.s[i])], price=n + 1, value=round(float(z), 3)) for n, (i, z) in enumerate(zip(o, v))][:40]))
    json.dump(cases, open(CASES, "w")); print(len(cases), "cases,", os.path.getsize(CASES), "bytes")
