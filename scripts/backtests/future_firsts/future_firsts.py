#!/usr/bin/env python3
"""Whose future first? Plan and pass rules: PLAN.md, filed with this script before any scored run.
usage: python3 -I future_firsts.py REPO SLEEPER_RAW DP_CLONE PLAYERIDS_CSV
       python3 -I future_firsts.py REPO --selftest
The leagues, filters, January values and lineups are winter_types.py's own code, run from its file. Prints counts and averages only: no league, team or manager."""
import csv, datetime as dt, json, os, runpy, sys
import numpy as np, pandas as pd

ROOT = os.path.abspath(sys.argv[1]); keep = sys.argv; sys.argv = ["winter_types.py"]; W = runpy.run_path(os.path.join(ROOT, "scripts", "backtests", "winter_types", "winter_types.py"), run_name="lib"); sys.argv = keep
PRICE = np.array([5685., 4860., 4593.])   # KTC's superflex 2028 Early, Mid and Late 1st, Dec 23 2026 (ktc.json)
NB = 5000


def tier(k, n): return 0 if k <= n / 3 else 1 if k <= 2 * n / 3 else 2     # k: draft slot from 1


def flags(S, A):
    """the page's rules (renderPickGrid): the bottom quarter by lineup is thin, the oldest quarter is aging"""
    n = len(S); q = max(1, int(np.floor(n / 4 + .5))); thin = np.zeros(n, bool); old = np.zeros(n, bool); thin[np.argsort(S, kind="stable")[:q]] = True; ok = np.flatnonzero(np.isfinite(A)); old[ok[np.argsort(-A[ok], kind="stable")[:q]]] = True; return thin, old


def slots(w, pf): o = sorted(range(len(w)), key=lambda i: (w[i], pf[i])); s = np.empty(len(w), int); s[o] = np.arange(1, len(w) + 1); return s


def rows(raw, clone, idf, hop=1):
    """one row a team: January's lineup and age, and the tier its first lands in `hop` seasons on"""
    X, _ = W["pairs"](raw); C = W["scale"](ROOT); J, _ = W["january"](clone, C); fp, born = {}, {}
    for r in csv.DictReader(open(idf, encoding="utf-8")):
        s = r["sleeper_id"].split(".")[0]
        if s in ("", "NA"): continue
        if r["fantasypros_id"] not in ("", "NA"): fp[s] = r["fantasypros_id"].split(".")[0]
        if r["birthdate"] not in ("", "NA"): born[s] = dt.date.fromisoformat(r["birthdate"])
    nxt = {o["league_id"]: (n, B) for o, A, n, B, c in X}; out = []
    for o, A, n, B, c in X:
        y = int(o["season"]); L, R = n, B
        for _ in range(hop - 1): L, R = nxt.get(L["league_id"], (None, None))[0:2] if L is not None else (None, None)
        if R is None: continue
        sl = [s for s in o["roster_positions"] if s in W["SLOT"]]; sf = "SUPER_FLEX" in sl or sl.count("QB") > 1; val = J[(y, sf)]; day = dt.date(y + 1, 1, 10); S, G = [], []
        for r in A:
            v = [(val[fp[p]][0], val[fp[p]][1], born.get(p)) for p in map(str, r["players"]) if fp.get(p) in val]; S.append(W["lineup"]([(a, b) for a, b, _ in v], sl)); k = [(b, (day - d).days / 365.25) for _, b, d in v if d]; G.append(sum(a * b for a, b in k) / sum(a for a, _ in k) if k else np.nan)
        end = {r["roster_id"]: r["settings"] for r in R}; w = [W["share"](end[r["roster_id"]]) for r in A]; pf = [W["num"](end[r["roster_id"]], "fpts") for r in A]; k, t = slots(w, pf), len(A); thin, old = flags(np.array(S), np.array(G)); s3 = [tier(x, t) for x in slots([-x for x in S], [0] * t)]
        out += [dict(y=y, chain=c, thin=thin[i], old=old[i], third=2 - s3[i], tier=tier(k[i], t)) for i in range(t)]   # third: 0 = the weakest lineups
    return pd.DataFrame(out)


def boot(f, chain, seed=11):
    """90% range of f(weights) over whole chains"""
    u, inv = np.unique(chain, return_inverse=True); r = np.random.default_rng(seed); return np.percentile([f(np.bincount(r.integers(0, len(u), len(u)), minlength=len(u))[inv]) for _ in range(NB)], [5, 95])


def flag_look(D, col):
    e, m = (D.tier == 0).values.astype(float), D[col].values; gap = lambda w: (w * m * e).sum() / (w * m).sum() - (w * ~m * e).sum() / (w * ~m).sum(); one = np.ones(len(D)); lo, hi = boot(gap, D.chain.values)
    by = {int(s): e[m & (D.y == s).values].mean() - e[~m & (D.y == s).values].mean() for s in sorted(D.y.unique())}; return dict(on=e[m].mean(), off=e[~m].mean(), d=gap(one), lo=lo, hi=hi, by=by, n=int(m.sum()), ok=bool(lo > 0 and gap(one) > 0 and sum(v > 0 for v in by.values()) >= 4))


def table(D): return np.array([[((D.third == a) & (D.tier == b)).sum() for b in range(3)] for a in range(3)], float) / np.array([[max(1, (D.third == a).sum())] for a in range(3)])


def price_look(D):
    truth = PRICE[D.tier.values]; pred, flat = np.empty(len(D)), np.empty(len(D))
    for s in D.y.unique(): m = (D.y == s).values; T = table(D[~m]); pred[m] = (T @ PRICE)[D.third.values[m]]; flat[m] = truth[~m].mean()
    out = {}
    for nm, b in (("Mid for everyone", np.full(len(D), PRICE[1])), ("one average", flat)):
        d = (pred - truth) ** 2 - (b - truth) ** 2; lo, hi = boot(lambda w: (w * d).sum() / w.sum(), D.chain.values); by = {int(s): d[(D.y == s).values].mean() for s in sorted(D.y.unique())}
        out[nm] = dict(base=float(np.sqrt(((b - truth) ** 2).mean())), mine=float(np.sqrt(((pred - truth) ** 2).mean())), d=float(d.mean()), lo=lo, hi=hi, by=by, ok=bool(d.mean() < 0 and hi < 0 and sum(v < 0 for v in by.values()) >= 4))
    return out


def show(D, looks=True):
    for col, nm in (("thin", "thin lineup"), ("old", "aging roster")):
        r = flag_look(D, col); print(f"  {nm}: {100 * r['on']:.0f}% of {r['n']} flagged firsts landed early, {100 * r['off']:.0f}% of the rest; {100 * r['d']:+.0f} points [{100 * r['lo']:+.0f}, {100 * r['hi']:+.0f}]; " + ", ".join(f"{s} {100 * v:+.0f}" for s, v in r["by"].items()) + (f" -> {'HOLDS' if r['ok'] else 'no'}" if looks else ""))
    e = (D.tier == 0); print("  both flags " + f"{100 * e[D.thin & D.old].mean():.0f}% ({int((D.thin & D.old).sum())}), thin only {100 * e[D.thin & ~D.old].mean():.0f}% ({int((D.thin & ~D.old).sum())}), aging only {100 * e[~D.thin & D.old].mean():.0f}% ({int((~D.thin & D.old).sum())}), neither {100 * e[~D.thin & ~D.old].mean():.0f}% ({int((~D.thin & ~D.old).sum())})")
    T = table(D); print("  by lineup third (weakest, middle, best): lands early / mid / late " + "; ".join(" / ".join(f"{100 * x:.0f}%" for x in t) for t in T) + "; price " + ", ".join(f"{x:,.0f}" for x in T @ PRICE) + f" (Mid {PRICE[1]:,.0f})")


def selftest():
    ok = []
    def t(n, c, note=""): ok.append(bool(c)); print(("ok   " if c else "FAIL ") + n + (f"  ({note})" if note else ""))
    t("draft slots: worst share of wins first, fewer points first on a tie", list(slots([.5, .2, .5, .9], [100, 90, 80, 70])) == [3, 1, 2, 4]); t("tiers of 12 and of 10", [tier(k, 12) for k in (1, 4, 5, 8, 9, 12)] == [0, 0, 1, 1, 2, 2] and [tier(k, 10) for k in (3, 4, 6, 7)] == [0, 1, 1, 2])
    a, b = flags(np.arange(12.), np.array([np.nan] + list(range(20, 31)), float)); t("the page's flags: 3 of 12 thin, 3 oldest, no age is never old", list(np.flatnonzero(a)) == [0, 1, 2] and list(np.flatnonzero(b)) == [9, 10, 11])
    r = np.random.default_rng(3)
    def world(k, n=200):
        o = []
        for i in range(n):
            s = r.normal(size=12); g = r.normal(size=12); w = k * s + r.normal(size=12); thin, old = flags(s, g); th = [2 - tier(x, 12) for x in slots(-s, np.zeros(12))]; sl = slots(w, np.zeros(12)); o += [dict(y=2020 + i % 5, chain=i // 2, thin=thin[j], old=old[j], third=th[j], tier=tier(sl[j], 12)) for j in range(12)]
        return pd.DataFrame(o)
    D = world(.6); t("a lineup that matters: thin holds, and the price by team beats both", flag_look(D, "thin")["ok"] and all(x["ok"] for x in price_look(D).values()), f"thin {100 * flag_look(D, 'thin')['d']:+.0f}")
    k = sum(flag_look(world(.6, 80), "old")["ok"] for _ in range(20)); t("an age that doesn't matter seldom holds", k <= 3, f"{k} of 20")
    t("the weakest third lands early most", table(D)[0, 0] > table(D)[1, 0] > table(D)[2, 0]); D = world(0.); t("a lineup that doesn't: nothing passes", not flag_look(D, "thin")["ok"] and not price_look(D)["one average"]["ok"])
    print(f"{sum(ok)} of {len(ok)} passed"); sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    D = rows(*sys.argv[2:5]); print(f"WHOSE FUTURE FIRST? January's teams and where next season put their first: {len(D)} teams, {D.chain.nunique()} league chains, base seasons {D.y.min()}-{D.y.max()}\nLOOKS 1 and 2. The page's two flags"); show(D)
    print("LOOK 3. A price by the team it comes from, against one price for all (root mean squared error, KTC points; the difference is in squared points)")
    for nm, x in price_look(D).items(): print(f"  against {nm}: {x['base']:.0f} -> {x['mine']:.0f}; {x['d']:+,.0f} [{x['lo']:+,.0f}, {x['hi']:+,.0f}]; " + ", ".join(f"{s} {v:+,.0f}" for s, v in x["by"].items()) + f" -> {'ok' if x['ok'] else 'no'}")
    E = rows(*sys.argv[2:5], hop=2); print(f"REPORTED. Two seasons on ({len(E)} teams, base {E.y.min()}-{E.y.max()})"); show(E, False)
