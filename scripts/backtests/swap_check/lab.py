#!/usr/bin/env python3
"""J85: Rookies 2.0 and Prospects 2.0 beside the pages they replace, on the numbers the pages show (PLAN.md, filed with this file before its first run). Nothing is fit and nothing is chosen.

    python3 lab.py --run OUT.txt        # today: the classes that have finished (Prospects 2011-2023, Rookies 2011-2022). In January, after the refit: the same command, one class more on each page

Reads data/prospects-beta.json, data/rookies-beta.json, data/rookie-y2.json, data/predraft-*.json and, for the weekly odds before they are rounded, scripts/backtests/rookies_v2/<pos>_ahead.csv (checked against the page row by row). No raw stats, no download."""
import json, math, os, sys
import numpy as np, pandas as pd
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); POS = ("WR", "RB", "TE", "QB")
# NUMBERS.md N285, all six set before the first run
DRAWS = 20000      # classes redrawn for a range, men redrawn for a band
END = .025      # what each end of a printed range leaves out: 95%. For reading only: with 12 or 13 classes such ranges run narrow, and a rule cut on them would fire by luck in about half of all tries (made-up pages, Dec 30)
STOP = .005      # stops 1 and 2: how rarely luck may put 2.0 this far behind, in one comparison, when each class's lead could as well have gone the other way (every pattern of signs counted)
TOP = 70      # "the highest odds": the owner's own bar for a call (Dec 28: "When it says 80%, I expect that the player has an 80% chance")
WEEKS = range(4, 16)      # team games 4 to 15, where both rookie pages have odds; every game counts the same
BANDS = ((0, 10), (10, 25), (25, 50), (50, 70), (70, 101))
load = lambda f, root=ROOT: json.load(open(os.path.join(root, "data", f))); down = lambda x, p: math.floor(float(x) * 10 ** p + 1e-6) / 10 ** p


def rookies(root=ROOT, data=None):
    """{position: one row a rookie both pages have, his class finished}: a (2.0) and o (the original) {game or 'end': odds at each page's own mark}, tn (2.0's target: Years 2-4), to (the original's: best season of Years 2-3)"""
    N, O = data or (load("rookies-beta.json", root), load("rookie-y2.json", root)); out, gone = {}, []
    for p in POS:
        v = N["pos"][p]; R = [dict(zip(v["fields"], r)) for r in v["rows"]]; by = {(r["yr"], r["pk"]): r for r in R}; h = v["head"]; assert len(by) == len(R), (p, "two rookies on one pick"); A = pd.read_csv(os.path.join(root, "scripts/backtests/rookies_v2", f"{p.lower()}_ahead.csv")).set_index(["yr", "pick"]); rows = []
        for q in O["pos"][p]["players"]:
            k = (q["yr"], q["pk"]); r = by.get(k)
            if r is None: gone.append((p, q["yr"], q["n"])); continue
            if r["b"] is None or not q.get("settled") or q["now"] is None: continue
            w = A.loc[k]; a = {g: w[f"d_{h}"] if g < v["start"] else w[f"{g}_{h}"] for g in WEEKS} | {"end": w[f"e_{h}"]}; bad = [g for g in WEEKS if abs(min(down(a[g], 0), 99.9) - r["v"][g - 1]) > 1e-9] + (["end"] if abs(min(down(a["end"], 1), 99.9) - r["h"]) > 1e-9 else []); assert not bad, (p, q["n"], bad, "the lab's odds aren't the page's")
            rows.append(dict(yr=q["yr"], pk=q["pk"], n=q["n"], a=a, o={g: q["v"][g - 4] for g in WEEKS} | {"end": q["now"]}, tn=r["b"], to=q["best"]))
        out[p] = dict(rows=rows, hn=h, ho=O["pos"][p]["mark"], one=p == "QB")
    return out, gone, N.get("held", [])


def prospects(root=ROOT, data=None):
    """{position: one row a drafted prospect of a class that has finished Years 1-3}: a (2.0's sort, its odds at six marks added up in points), an (its odds at the mark), o (the original's odds). b3: best two of Years 1-3 (QB: best one); b4: Years 2-4, where finished; any: best season so far, what the original's odds are about at WR, RB and TE"""
    P, N = data or (load("prospects-beta.json", root), load("rookies-beta.json", root)); out, gone = {}, []
    for p in POS:
        v = P["pos"][p]; R = [dict(zip(v["fields"], r)) for r in v["rows"]]; by = {(r["yr"], r["n"]) for r in R}; f = load(f"predraft-{p.lower()}.json", root); gone += [(p, r["yr"], r["n"]) for r in (dict(zip(f["fields"], x)) for x in f["rows"]) if (r["yr"], r["n"]) not in by and r["p14" if p == "WR" else "ph"] is not None]; w = N["pos"][p]; b4 = {(r["yr"], r["pk"]): r["b"] for r in (dict(zip(w["fields"], x)) for x in w["rows"])}
        out[p] = dict(rows=[dict(yr=r["yr"], pk=r["pk"], n=r["n"], a=r["x"], an=r["h"], o=r["now"], b3=r["b2s"], b4=b4.get((r["yr"], r["pk"])), any=r["bs"]) for r in R if r["yr"] <= P["done"] and r["b2s"] is not None], hn=v["head"])
    return out, gone, P.get("held", [])


def pairs(s, f, yr):
    """{class: (right, all)}: of two men in one class and position, is the one who did better rated higher? A pair counts by the points between them, a tie is half right (the measure of rookies_v2/nextup.py and prospect_rank/lab.py)"""
    s, f, yr = np.asarray(s, float), np.asarray(f, float), np.asarray(yr); o = {}
    for c in np.unique(yr): i = yr == c; a, b = np.triu_indices(i.sum(), 1); w = np.abs(f[i][a] - f[i][b]); o[int(c)] = (float((w * (.5 + .5 * np.sign(s[i][a] - s[i][b]) * np.sign(f[i][a] - f[i][b]))).sum()), float(w.sum()))
    return o


def add(L): return {c: tuple(sum(o[c][j] for o in L if c in o) for j in (0, 1)) for c in sorted({c for o in L for c in o})}
def share(o): return sum(a for a, _ in o.values()) / sum(b for _, b in o.values())
def gap(a, b, flip=None):
    """a minus b in the share of pairs right, its range by redrawing classes, and in how many classes a is ahead"""
    c = sorted(a); d = np.array([a[k][0] - b[k][0] for k in c]) * (1 if flip is None else flip); w = np.array([a[k][1] for k in c]); i = np.random.default_rng(11).integers(0, len(c), (DRAWS if flip is None else 2000, len(c))); g = d[i].sum(1) / w[i].sum(1); return dict(d=float(d.sum() / w.sum()), lo=float(np.quantile(g, END)), hi=float(np.quantile(g, 1 - END)), better=int((d > 1e-9).sum()), of=len(c), p=luck(d))
def luck(d): n = len(d); S = 1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1); return float((S @ d <= d.sum() + 1e-9).mean())      # how often signs dealt at random do as badly


def behind(x, y):
    """stops 1 and 2: behind on both targets, and on at least one of them by more than luck does once in 1 / STOP tries"""
    return x["d"] < 0 and y["d"] < 0 and min(x["p"], y["p"]) < STOP


def band(p, y):
    """odds (0-100) said and what happened: the chance of a count this far out, if every man's own odds were right (both sides)"""
    p, y = np.asarray(p, float) / 100, np.asarray(y, float); n = (np.random.default_rng(5).random((DRAWS, len(p))) < p).sum(1); did = y.sum(); return dict(n=len(p), said=float(p.mean()), did=int(did), odd=float(min(1, 2 * min((n <= did).mean(), (n >= did).mean()))))


def skill(p, y): p, y = np.clip(np.asarray(p, float) / 100, .001, .999), np.asarray(y, float); b = np.clip(y.mean(), .001, .999); l = lambda q: -(y * np.log(q) + (1 - y) * np.log(1 - q)).mean(); return 1 - l(p) / l(b)


def grade_rookies(D, say, noise=0, seed=0, flip=False):
    """every comparison on the rookie pages; returns the stops that fired"""
    stops = []; r = np.random.default_rng(seed); shake = lambda x: x if not noise else 100 / (1 + np.exp(-(np.log(np.clip(x, .1, 99.9) / (100 - np.clip(x, .1, 99.9))) + r.normal(size=len(x)) * noise))); pct = lambda g: f"{g['d']:+.1%} [{g['lo']:+.1%}, {g['hi']:+.1%}], better in {g['better']} of {g['of']}" + (f", as far behind by luck {g['p']:.3f}" if g['d'] < 0 else ""); loss = []
    for p in POS:
        L = D[p]["rows"]; yr = np.array([x["yr"] for x in L]); pk = -np.array([x["pk"] for x in L], float); sgn = r.choice([-1, 1], len(np.unique(yr))) if flip else None
        for lab, K in (("Games 4 to 15", list(WEEKS)), ("the season's end", ["end"])):
            res = {}
            for t, name in (("tn", "2.0's target, Years 2-4"), ("to", "the original's, best season of Years 2-3")):
                s = {"a": [], "o": [], "d": []}
                for k in K:
                    i = np.array([x["o"][k] is not None for x in L]); f = np.array([x[t] for x in L], float)[i]; S = {"a": shake(np.array([x["a"][k] for x in L], float)[i]), "o": np.array([x["o"][k] if x["o"][k] is not None else 0 for x in L], float)[i], "d": pk[i]}; [s[z].append(pairs(S[z], f, yr[i])) for z in s]
                s = {z: add(q) for z, q in s.items()}; res[t] = (gap(s["a"], s["o"], sgn), gap(s["a"], s["d"], sgn)); say(f"  {p}, {lab}, {name}: 2.0 {share(s['a']):.1%}, original {share(s['o']):.1%}, draft order {share(s['d']):.1%}. 2.0 minus original {pct(res[t][0])}; minus draft order {pct(res[t][1])}")
            if lab != "Games 4 to 15": loss.append(res["tn"][0]["d"])
            if behind(res["tn"][0], res["to"][0]): stops.append(f"1. {p}, {lab}: Rookies 2.0's order is behind the original's")
            if behind(res["tn"][1], res["to"][1]): stops.append(f"2. {p}, {lab}: Rookies 2.0's order is behind draft order")
    return stops, float(np.mean(loss))


def honest(D, say):
    """what each rookie page said at the end of the rookie year, and what happened, each on the label it claims"""
    stops = []; every = {"a": [[], []], "o": [[], []]}
    for p in POS:
        L = D[p]["rows"]
        for z, t, h, name in (("a", "tn", D[p]["hn"], "2.0"), ("o", "to", D[p]["ho"], "original")): q = np.array([x[z]["end"] for x in L], float); y = np.array([x[t] >= h - 1e-9 for x in L]) * 1.0; every[z][0].append(q); every[z][1].append(y); say(f"  {p}, {name}, {h}+ on its own label: {len(L)} rookies, said {q.sum() / 100:.1f}, did {int(y.sum())}; takes {skill(q, y):.0%} off the error of knowing only how often it happens")
    for z, name in (("a", "2.0"), ("o", "original")):
        q, y = (np.concatenate(x) for x in every[z]); say(f"  all four, {name}: " + "; ".join(f"{a}-{min(b, 100)}% said {x['said']:.0%} did {x['did'] / x['n']:.0%} ({x['did']} of {x['n']}, luck {x['odd']:.2f})" for a, b in BANDS for i in [(q >= a) & (q < b)] if i.any() for x in [band(q[i], y[i])])); i = q >= TOP
        if z == "a" and i.any() and band(q[i], y[i])["odd"] < 2 * END: stops.append(f"3. Rookies 2.0's odds of {TOP}% and more don't come in as said")
    return stops


def grade_prospects(D, say, flip=False, seed=0):
    stops = []; r = np.random.default_rng(seed); pct = lambda g: f"{g['d']:+.1%} [{g['lo']:+.1%}, {g['hi']:+.1%}], better in {g['better']} of {g['of']}" + (f", as far behind by luck {g['p']:.3f}" if g['d'] < 0 else ""); q, y = [], []
    for p in POS:
        res = {}; sgn = None
        for t, name in (("b3", "Years 1-3, 2.0's target"), ("any", "best season so far, the original's"), ("b4", "Years 2-4, Rookies 2.0's target")):
            L = [x for x in D[p]["rows"] if x[t] is not None or t == "any"]; yr = [x["yr"] for x in L]; f = [x[t] or 0 for x in L]; s = {z: pairs([x[z] if z != "pk" else -x["pk"] for x in L], f, yr) for z in ("a", "o", "pk")}
            if flip: sgn = r.choice([-1, 1], len(s["a"])) if sgn is None else sgn[:len(s["a"])]
            res[t] = (gap(s["a"], s["o"], sgn), gap(s["a"], s["pk"], sgn)); say(f"  {p} ({len(L)}), {name}: 2.0 {share(s['a']):.1%}, original {share(s['o']):.1%}, draft order {share(s['pk']):.1%}. 2.0 minus original {pct(res[t][0])}; minus draft order {pct(res[t][1])}")
        if behind(res["b3"][0], res["any"][0]): stops.append(f"1. {p}: Prospects 2.0's order is behind the original's")
        if behind(res["b3"][1], res["any"][1]): stops.append(f"2. {p}: Prospects 2.0's order is behind draft order")
        q += [x["an"] for x in D[p]["rows"]]; y += [x["b3"] >= D[p]["hn"] - 1e-9 for x in D[p]["rows"]]
    q, y = np.array(q, float), np.array(y) * 1.0; say("  all four, 2.0's odds at the mark: " + "; ".join(f"{a}-{min(b, 100)}% said {x['said']:.0%} did {x['did'] / x['n']:.0%} ({x['did']} of {x['n']}, luck {x['odd']:.2f})" for a, b in BANDS for i in [(q >= a) & (q < b)] if i.any() for x in [band(q[i], y[i])])); i = q >= TOP
    if i.any() and band(q[i], y[i])["odd"] < 2 * END: stops.append(f"3. Prospects 2.0's odds of {TOP}% and more don't come in as said")
    return stops


def kept_back(out, held, page): return [f"4. {page}: 2.0 still holds back {', '.join(map(str, held))}"] if held and os.path.basename(out).startswith("january") else []      # the January run is after the refit: nobody may be missing, a class held back least of all (Fable, Dec 30)


def missing(gone, held, page): return [f"4. {page}: on the original, not on 2.0: {n} ({p}, {y})" for p, y, n in gone if y not in held]


def main(out):
    L = []; say = lambda s="": (print(s, flush=True), L.append(str(s))); mute = lambda *_: None; assert not os.path.exists(out), "OUT is there already"; R, g1, held = rookies(); P, g2, held2 = prospects(); cl = lambda D: sorted({x["yr"] for p in POS for x in D[p]["rows"]}); a, b = cl(R), cl(P)
    say(f"# J85, the 2.0 pages beside the originals. Rookies: classes {a[0]}-{a[-1]} ({len(a)}), " + ", ".join(f"{p} {len(R[p]['rows'])}" for p in POS) + f", men both pages have odds for. Prospects: classes {b[0]}-{b[-1]} ({len(b)}), " + ", ".join(f"{p} {len(P[p]['rows'])}" for p in POS) + ". Every class held out by both pages. 95% ranges by redrawing classes, for reading; the stops go by the luck number\n\n## Rookies: the order (odds at each page's own mark)")
    stops, _ = grade_rookies(R, say); say("\n## Rookies: do the odds come in as said"); stops += honest(R, say); say("\n## Prospects: the order (2.0 by the sort the page opens on, the original by its odds)"); stops += grade_prospects(P, say); stops += missing(g1, held, "Rookies") + missing(g2, held2, "Prospects") + kept_back(out, held, "Rookies") + kept_back(out, held2, "Prospects")
    say(f"\n## The stops: " + ("; ".join(stops) if stops else "none fired")); say(f"Held back on purpose for now: Rookies 2.0 classes {held}, {sum(y in held for _, y, _ in g1)} men; Prospects 2.0 classes {held2}, {sum(y in held2 for _, y, _ in g2)} men. In January nobody may be")
    f = [bool(grade_rookies(R, mute, seed=s, flip=True)[0] + [x for x in grade_prospects(P, mute, flip=True, seed=s) if x[0] in "12"]) for s in range(200)]; say(f"\n## What this check can see\nIf neither page were better (each class's leads turned round at random, 200 times), stops 1 and 2 would still fire somewhere in {np.mean(f):.0%} of tries")
    for w in (.5, 1, 1.5, 2): z = [grade_rookies(R, mute, noise=w, seed=s) for s in range(20)]; say(f"Rookies 2.0 made worse on purpose (noise of {w} on its log-odds): order at the season's end {np.mean([q[1] for q in z]):+.1%} against the original's, averaged over positions; stops 1 or 2 fire in {sum(bool(q[0]) for q in z)} of 20")
    open(out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main(sys.argv[2]) if len(sys.argv) == 3 and sys.argv[1] == "--run" else sys.exit(__doc__)
