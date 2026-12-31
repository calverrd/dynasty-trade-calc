"""J106's self-test: made-up answers only.  python check.py RAW PAGE   (PAGE: index.html)"""
import datetime as dt, importlib.util, os, re, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); s_ = importlib.util.spec_from_file_location("stash", os.path.join(HERE, "lab.py")); A = importlib.util.module_from_spec(s_); s_.loader.exec_module(A); W = A.W
RAW, PAGE = sys.argv[1:3]; n = bad = 0
def ok(name, yes, note=""):
    global n, bad
    n += 1; bad += not yes; print(("ok   " if yes else "FAIL ") + name + (f"  [{note}]" if note else ""))
page = open(PAGE).read(); t = dict(re.findall(r"(\w+): (\d+)", re.search(r"TAKE_OLD_AGE = \{(.*?)\}", page).group(1)))
ok("the ages and the x0.4 are the page's", {k: int(v) for k, v in t.items()} == A.OLD and "if (old) { sc *= 0.4;" in page and "sc = age ? v * age2y(p.pos, age) : v;" in page and A.CUT == .4)
L, who, bio = W.read(RAW); first, play = W.games(RAW); P = W.points(RAW); M = A.moments(L, first); T = {m: W.men(L, who, bio, play, P, m) for m in M[:3] + [m for m in M if m[0] == 2024][:2] + [m for m in M if m[1] > 20][:3]}
ok("no answer is asked for past the last list there is", all(W.near(sorted(L[W.LISTS[m[2]][0]]), m[3] + dt.timedelta(days=364), 28) for m in M) and not any(m[0] == 2025 and m[1] > 20 for m in M), f"last asked {max(m[3] for m in M)}")
ok("every kind of moment is there", {m[1] for m in M} == {4, 8, 12, 22, 25, 28})
F = {m: A.frees(D, m[2], 3) for m, D in T.items()}; ok("free men only, nobody drafted in 2024 or later", all(not T[m].shut.values[b].any() and len(b) <= len(T[m]) - 12 * k for m in F for k, b in F[m])); w = next(m for m in T if m[1] > 20); ok("between seasons his last four games are last season's", (T[w].pts > 0).sum() > 100 and (T[w].left == 0).all() | (w[4] == 19))
x = next(iter(T.values())); i = x.index[(x.pos == "RB") & (x.old >= 26)][0]; j = x.index[(x.pos == "RB") & (x.old < 26)][0]; v = A.page(x); ok("a back of 26 is cut to 0.4, a younger one isn't", abs(v[i] - x.dyn[i] * W.age2y("RB", x.old[i]) * .4) < 1e-12 and abs(v[j] - x.dyn[j] * W.age2y("RB", x.old[j])) < 1e-12)

# the answers, on a made-up list
ids = [f"m{k}" for k in range(400)]; d0 = dt.date(2021, 10, 5); k0 = "dynasty-overall"; up = {i: k + 1 for k, i in enumerate(ids)}
LL = {k0: {d0: up, d0 + dt.timedelta(days=20): {"m390": 5}, d0 + dt.timedelta(days=100): {"m380": 90}, d0 + dt.timedelta(days=360): {i: 400 - k for k, i in enumerate(ids) if i != "m399"}, d0 + dt.timedelta(days=500): {"m200": 1}}}
D = pd.DataFrame(dict(i=ids, m=[(2021, 4, "1QB", d0, 5)] * 400)); D = A.answer(LL, D).set_index("i"); ok("a year on: the first 150, the first 100, off the list is a no", D.hit["m260"] == 1 and D.hit["m249"] == 0 and D.big["m290"] == 0 and D.big["m310"] == 1 and D.hit["m399"] == 0)
LL[k0][d0 + dt.timedelta(days=100)] = {"m20": 90}; D = A.answer(LL, pd.DataFrame(dict(i=ids, m=[(2021, 4, "1QB", d0, 5)] * 400))).set_index("i"); ok("'at any list' counts from six weeks on until a year", D.ever["m20"] == 1 and D.hit["m20"] == 0 and D.ever["m200"] == 0)

def world(seed, odds):
    g = np.random.default_rng(seed); tabs = {}
    for y in A.SEASONS:
        N = 420; k = np.arange(N); d = dt.date(y, 10, 5); D = pd.DataFrame(dict(i=[f"{y}_{x}" for x in k], pos=np.array(W.POS)[g.integers(0, 4, N)], place=k + 1, dyn=np.exp(W.B * (k + 1)), red=np.exp(W.B * (g.permutation(N) + 1)), old=g.uniform(21, 25, N), shut=False, exp=3., ovr=100., pts=g.uniform(0, 12, N), opp=g.uniform(0, 12, N))); D["m"] = [(y, 4, "1QB", d, 5)] * N
        D["hit"] = (g.random(N) < odds(D)).astype(float); D["big"] = D["ever"] = D.hit; tabs[D.m[0]] = D
    f = {m: A.frees(D, "1QB", 4) for m, D in tabs.items()}; return tabs, f, A.hits(A.picks(tabs, f), tabs)
tb, f, T1 = world(1, lambda D: np.where(D.opp > 8, .4, .05)); a, b = A.against(T1, "form", "page"), A.against(T1, "page", "points"); ok("only touches matter: the learned order finds it", W.verdict(a, 2), f"+{a['lead']:.0f}"); ok("and the page's order knows nothing there", not W.verdict(b))
ok("the lead is the plain difference, every list counting once", abs(a["lead"] - 100 * np.mean([z.form.mean() - z.page.mean() for _, z in T1.groupby(["y", "f", "w"])])) < 1e-9)
m, D = next(iter(tb.items()))
for how in ("all", "band"): z = A.shuffle(D, f[m], how, 2); free = sorted({q for _, h in f[m] for q in h}); ok(f"the {how} deal moves the free men's answers and keeps their number", (z.hit.values[free] != D.hit.values[free]).sum() > 10 and z.hit.values[free].sum() == D.hit.values[free].sum())
E1 = A.picks(tb, f, True); ok("learned on earlier seasons only starts in 2022", E1.y.min() == 2022)
print(f"\n{n - bad} of {n} pass"); sys.exit(bad > 0)
