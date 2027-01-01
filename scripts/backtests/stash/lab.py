"""J106. Scout's Rebuild list: do the free men it puts first become worth keeping, and does a learned order find more of them? PLAN.md has the rule, filed first. Lists, deals, prices and the fit are J105's (who_drop/lab.py).
  python lab.py RAW --counts                   the lists and who would be named; no later list is read
  python lab.py RAW --dry all|band N [FROM]    N trials with the later answers dealt to other free men: all = any of them, band = one of his position and nearly his price
  python lab.py RAW                            the real run, once: out/lab.txt and out/lab.json; stops if they are there or if the plan or this file isn't committed"""
import collections, datetime as dt, importlib.util, json, os, subprocess, sys, time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); s_ = importlib.util.spec_from_file_location("who_drop", os.path.join(HERE, "..", "who_drop", "lab.py")); W = importlib.util.module_from_spec(s_); s_.loader.exec_module(W)
TOP = 5                                   # N309: the first five of the list
OLD, CUT = dict(QB=31, RB=26, WR=28, TE=29), .4      # index.html TAKE_OLD_AGE and the list's x0.4 (NUMBERS N148)
WINTER = ((2, 1), (5, 15), (8, 10))       # N309: and three lists between seasons
SEASONS = W.SEASONS; YEAR, OFF = 364, 28; LOOKS = 2; WORTH = 2.; DEALS = 10; W.TAIL = 5 / LOOKS
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def moments(L, first):
    """in season as in J105, then the first list from Feb 1, May 15 and Aug 10 after it"""
    o = [(y, w, f, d, n) for y, w, f, d, n in W.moments(L, first)]
    for f, (dy, _) in W.LISTS.items():
        for y in SEASONS:
            for mo, da in WINTER:
                a = dt.date(y + 1, mo, da); c = [x for x in sorted(L[dy]) if a <= x <= a + dt.timedelta(days=20) and x in L["redraft-overall"] and len(L[dy][x]) >= W.TEAMS * max(W.SPOTS)]
                if c: o.append((y, 20 + mo, f, c[0], 19))
    return [m for m in o if W.near(sorted(L[W.LISTS[m[2]][0]]), m[3] + dt.timedelta(days=YEAR), OFF)]


def answer(L, D):
    """among the first 150 a year on; and, printed, at any list from six weeks on until then, and among the first 100"""
    y, w, f, day, _ = D.m.iloc[0]; Q = L[W.LISTS[f][0]]; l = Q[W.near(sorted(Q), day + dt.timedelta(days=YEAR), OFF)]; between = [Q[x] for x in Q if day + dt.timedelta(days=42) <= x <= day + dt.timedelta(days=YEAR)]
    D["hit"] = [float(l.get(i, 9999) <= W.KEEP) for i in D.i]; D["big"] = [float(l.get(i, 9999) <= 100) for i in D.i]; D["ever"] = [float(any(b.get(i, 9999) <= W.KEEP for b in between)) for i in D.i]; return D


def frees(D, f, seed):
    """the free men who may be named, for every league dealt"""
    g = np.random.default_rng(seed); o = []
    for k in range(DEALS * len(W.SPOTS)):
        spots = W.SPOTS[k % 2]; on = {a for t in W.deal(D, f, g, spots) for a in t}; b = np.array([a for a in range(len(D)) if a not in on and not D.shut.values[a]])
        if len(b) >= 2 * TOP: o.append((spots, b))
    return o


def page(D): return D.dyn.values * np.array([W.age2y(p, a) * (CUT if a == a and a >= OLD[p] else 1) for p, a in zip(D.pos, D.old)])
ALSO = ("points", "dynasty", "young")
def fit(q):
    q = q.assign(contender=q.hit); return W.fit(q, "contender")


def picks(tabs, F, ahead=False):
    """one row a league: how many of the five each way names became worth keeping. The fit never saw the season asked about (ahead: only earlier seasons)"""
    every = pd.concat(tabs.values(), ignore_index=True); yr = np.array([m[0] for m in every.m]); R = []; ys = sorted(set(yr)); odds = {y: fit(every[yr < y if ahead else yr != y]) for y in ys if not ahead or y >= ys[0] + 2}
    for m, D in tabs.items():
        if m[0] not in odds: continue
        d = D.dyn.values; val = dict(page=page(D), points=D.pts.values + 1e-6 * d, dynasty=d, young=-D.old.fillna(99).values + 1e-6 * d, form=odds[m[0]](D)); i, hit, big, ever = D.i.values, D.hit.values, D.big.values, D.ever.values
        for spots, b in F[m]:
            r = dict(y=m[0], w=m[1], f=m[2], spots=spots, free=hit[b].mean())
            for k, v in val.items(): j = b[np.argsort(-v[b], kind="stable")[:TOP]]; r[k], r[k + "_i"], r[k + "_big"], r[k + "_ever"] = hit[j].mean(), tuple(i[j]), big[j].mean(), ever[j].mean()
            R.append(r)
    return pd.DataFrame(R)


def against(T, a, b, seed=1):
    """how many more of a hundred named by a than by b became worth keeping; whole men drawn again, every list counting once"""
    g = np.random.default_rng(seed); u = 1 / T.groupby(["y", "f", "w"]).page.transform("size").values / TOP; names = {n: k for k, n in enumerate({x for c in (a, b) for t in T[c + "_i"] for x in t})}; res = {}
    for c in (a, b):
        n, h = np.zeros(len(names)), np.zeros(len(names))
        for t, v, ht in zip(T[c + "_i"], u, T[c + "_h"]):
            for x, z in zip(t, ht): n[names[x]] += v; h[names[x]] += v * z
        res[c] = (h, n)
    Z = g.poisson(1, (W.DRAWS, len(names))); s = {c: (Z @ h) / np.maximum(Z @ n, 1e-9) for c, (h, n) in res.items()}; d = (s[a] - s[b]) * 100
    per = {int(y): float(100 * (lambda q: q[a] - q[b])(z.groupby(["f", "w"])[[a, b]].mean().mean())) for y, z in T.groupby("y")}
    return dict(lead=float(100 * (res[a][0].sum() / res[a][1].sum() - res[b][0].sum() / res[b][1].sum())), low=float(np.percentile(d, W.TAIL)), high=float(np.percentile(d, 100 - W.TAIL)), per=per, men={c: int((res[c][1] > 0).sum()) for c in (a, b)}, hits={c: int((res[c][0] > 0).sum()) for c in (a, b)})


def hits(T, tabs):
    """beside each named man, whether he became worth keeping"""
    at = {m[:3]: dict(zip(D.i, D.hit)) for m, D in tabs.items()}
    for c in ("page", "form", *ALSO): T[c + "_h"] = [tuple(at[(y, w, f)][x] for x in t) for y, w, f, t in zip(T.y, T.w, T.f, T[c + "_i"])]
    return T


def shuffle(D, F, how, seed):
    """the answers dealt to other men who are free in some league that day"""
    D = D.copy(); g = np.random.default_rng([seed, D.m.iloc[0][3].toordinal(), len(D.m.iloc[0][2])]); free = np.array(sorted({x for _, b in F for x in b})); v = D[["hit", "big", "ever"]].values.copy()
    band = np.zeros(len(D)) if how == "all" else D.pos.map({p: k for k, p in enumerate(W.POS)}).values * 1000 + D.groupby("pos").place.rank().sub(1).values // 12
    rest = np.setdiff1d(np.arange(len(D)), free)
    for part in (free, rest):
        for z in np.unique(band[part]): h = part[(band[part] == z) & ~D.shut.values[part]]; v[h] = v[g.permutation(h)]
    D[["hit", "big", "ever"]] = v; return D


def main():
    raw, a = sys.argv[1], sys.argv[2:]; t0 = time.time()
    if not a:
        for f in ("lab.py", "PLAN.md"):
            if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
        if os.path.exists(f"{HERE}/out/lab.json"): sys.exit("this has been run: out/lab.json is there")
    L, who, bio = W.read(raw); first, play = W.games(raw); P = W.points(raw); M = moments(L, first); tabs = {m: W.men(L, who, bio, play, P, m) for m in M}; F = {m: frees(D, m[2], [106, m[3].toordinal(), len(m[2])]) for m, D in tabs.items()}
    M = [m for m in M if F[m]]; tabs = {m: tabs[m] for m in M}
    say(f"J106, the Rebuild list. {len(M)} expert lists of {SEASONS[0]}-{SEASONS[-1]} ({sum(m[2] == 'SF' for m in M)} superflex, {sum(m[1] > 20 for m in M)} between seasons), {DEALS} deals each of {W.TEAMS} teams of {W.SPOTS[0]} and of {W.SPOTS[1]}: {sum(map(len, F.values())):,} leagues. Nobody drafted in {W.SHUT} or later is named or scored.")
    if a and a[0] == "--counts":
        for m, D in tabs.items():
            v = page(D); n = collections.Counter(x for _, b in F[m] for x in b[np.argsort(-v[b])[:TOP]]); say(f"  {m[0]} {m[1]:>2} {m[2]:>3} {m[3]}: {len(D)} listed, free {np.mean([len(b) for _, b in F[m]]):.0f}, named {len(n)} men, middle place {int(np.median([D.place.values[x] for x in n.elements()]))}, " + " ".join(f"{p} {sum(c for x, c in n.items() if D.pos.values[x] == p) / sum(n.values()) * 100:.0f}%" for p in W.POS))
        return
    for D in tabs.values(): answer(L, D)
    if a:
        how, n, frm = a[1], int(a[2]), int(a[3]) if len(a) > 3 else 0; hit = collections.Counter(); lead = collections.defaultdict(list)
        for s in range(frm, frm + n):
            t = {m: shuffle(D, F[m], how, s) for m, D in tabs.items()}; T = hits(picks(t, F), t)
            for x, y, least in (("page", "points", 0), ("form", "page", WORTH)): v = against(T, x, y, s); hit[(x, y)] += W.verdict(v, least); lead[(x, y)].append(v["lead"])
        for k in lead: say(f"  {how}: {k[0]} over {k[1]}: passes {hit[k]} of {n}, average lead {np.mean(lead[k]):+.2f}, spread {np.std(lead[k]):.2f}")
        say(f"  {time.time() - t0:.0f} s"); return
    T = hits(picks(tabs, F), tabs); res = {}; cols = ["free", "page", "form", *ALSO]; line = lambda z, c="": " | ".join(f"{k} {100 * v:.1f}" for k, v in z.groupby(["y", "f", "w"])[[k + c for k in cols if k != "free" or not c]].mean().mean().rename(lambda k: k.replace(c, "") if c else k).items())
    say(f"\nOf 100 named, among the first {W.KEEP} on the dynasty list a year on (free = any free man on the list): " + line(T)); say("  at any list from six weeks on: " + line(T, "_ever")); say("  among the first 100 a year on: " + line(T, "_big"))
    for x, y, least in (("page", "points", 0), ("form", "page", WORTH), ("page", "dynasty", None), ("page", "young", None), ("form", "points", None)):
        v = against(T, x, y); v["passes"] = None if least is None else bool(W.verdict(v, least)); res[f"{x} over {y}"] = v
        say(f"  {x} over {y}: {v['lead']:+.1f} [{v['low']:+.1f}, {v['high']:+.1f}], {sum(z > 0 for z in v['per'].values())} of {len(v['per'])} seasons ({' '.join(f'{k}: {z:+.1f}' for k, z in v['per'].items())}); men named {v['men'][x]} and {v['men'][y]}, of them worth keeping {v['hits'][x]} and {v['hits'][y]}" + ("  (no rule)" if least is None else f"  -> {'PASSES' if v['passes'] else 'FAILS'}"))
    for c, ks in (("f", ("1QB", "SF")), ("spots", W.SPOTS)):
        for k in ks: say(f"    {k}{' men a team' if c == 'spots' else ''}: " + line(T[T[c] == k]))
    say("    in season: " + line(T[T.w < 20])); say("    between seasons: " + line(T[T.w > 20]))
    Z = hits(picks(tabs, F, True), tabs); say("    learned on earlier seasons only, " + f"{Z.y.min()}-{Z.y.max()}: " + line(Z))
    e = pd.concat(tabs.values()); q = e[~e.shut & (e.place > 60)]; X = W.inputs(q); mu, sd = X.mean(0), X.std(0) + 1e-9; c = W.LogisticRegression(C=W.PULL, max_iter=2000).fit((X - mu) / sd, q.hit); say("    what it learned (per usual step): " + ", ".join(f"{k} {b:+.2f}" for k, b in sorted(zip(W.INPUTS, c.coef_[0]), key=lambda z: -abs(z[1]))))
    json.dump(res, open(f"{HERE}/out/lab.json", "w"), indent=1); say(f"\n{time.time() - t0:.0f} s"); open(f"{HERE}/out/lab.txt", "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
