"""J105's self-test: made-up lists only, no later result of a real man is read or printed.  python check.py RAW PAGE   (PAGE: index.html)"""
import collections, datetime as dt, importlib.util, json, os, re, subprocess, sys, tempfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); s_ = importlib.util.spec_from_file_location("lab", os.path.join(HERE, "lab.py")); A = importlib.util.module_from_spec(s_); s_.loader.exec_module(A)
RAW, PAGE = sys.argv[1:3]; bad = 0; n = 0
def ok(name, yes, note=""):
    global bad, n
    n += 1; bad += not yes; print(("ok   " if yes else "FAIL ") + name + (f"  [{note}]" if note else ""))

page = open(PAGE).read()
t = {p: [float(x) for x in re.search(rf"AGE_2Y = \{{.*?{p}: \[(.*?)\]", page, re.S).group(1).split(",")] for p in A.POS}; ok("the 2-year age table is the page's", t == A.AGE)

g = np.random.default_rng(5); L, who, bio = A.read(RAW); first, play = A.games(RAW); M = A.moments(L, first); m = next(z for z in M if z[0] == 2021 and z[2] == "SF"); m1 = next(z for z in M if z[0] == 2024 and z[2] == "1QB")
P = A.points(RAW); real = {k: A.men(L, who, bio, play, P, k) for k in (m, m1)}

# the page's own functions on the same rosters: the same man goes first
def grab(name): i = page.index(f"function {name}("); j = page.index("\n    }\n", i); return page[i:j + 6]
rows = []
for k, D in real.items():
    q = np.random.default_rng(8); pos = D.pos.values
    for spots in A.SPOTS:
        for r in A.deal(D, k[2], q, spots): rows.append(dict(f=k[2], ids=[int(x) for x in r], P={int(x): dict(id=int(x), pos=pos[x], age=None if D.old[x] != D.old[x] else float(D.old[x]), rdv=float(D.red[x])) for x in r}, V={int(x): float(D.dyn[x]) for x in r}, k=k))
js = "let V = {}, P = {}, T = {}, activeLeague = {}; const HAS_RDV = () => true;\n" + page[page.index("const AGE_2Y = {"):page.index("function age2y(")] + "\n".join(map(grab, ("age2y", "solveLineup", "benchCutOrder"))) + """
const R = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));
console.log(JSON.stringify(R.map(r => { V = r.V; P = r.P; T = { me: { ids: r.ids } }; activeLeague = { slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'TE', 'FLEX'].concat(r.f === 'SF' ? ['SUPER_FLEX'] : []) }; return ['compete', 'rebuild'].map(x => benchCutOrder('me', r.ids, x)); })));"""
with tempfile.TemporaryDirectory() as d:
    open(f"{d}/p.js", "w").write(js); json.dump([{a: b for a, b in r.items() if a != "k"} for r in rows], open(f"{d}/r.json", "w")); o = subprocess.run(["node", f"{d}/p.js", f"{d}/r.json"], capture_output=True, text=True); got = json.loads(o.stdout) if o.stdout else sys.exit(o.stderr[:800])
same = tot = 0
for r, pg in zip(rows, got):
    D = real[r["k"]]
    for mode, full in zip(A.LATER, pg):
        on = A.lineup([(a, D.pos.values[a]) for a in r["ids"]], D.red.values if mode == "contender" else D.dyn.values, r["f"]); b = np.array([a for a in r["ids"] if a not in on]); mine = b[np.argsort(A.KEYS[mode](D)[b], kind="stable")]; tot += 1; same += list(mine) == [int(x) for x in full] or (sorted(mine) == sorted(int(x) for x in full) and mine[0] == int(full[0]))
ok("the page's own benchCutOrder names the same man on every roster", same == tot, f"{same} of {tot}")
ok("the two modes don't always name the same man", any(p[0][0] != p[1][0] for p in got), f"{sum(p[0][0] != p[1][0] for p in got)} of {len(got)} differ")

B = {k: A.benches(D, k[2], 1) for k, D in real.items()}; ok("nobody drafted in 2024 or later is named or scored", real[m1].shut.sum() > 50 and not any(real[m1].shut.values[x] for _, b, _ in B[m1] for x in b), f"{int(real[m1].shut.sum())} on the list")
ros = A.deal(real[m], "SF", np.random.default_rng(3), 26); ok("a deal: 12 teams, nobody twice, no team past a cap", len(ros) == 12 and len({x for r in ros for x in r}) == sum(map(len, ros)) == 312 and all(collections.Counter(real[m].pos.values[r])[p] <= A.CAPS["SF"][p] for r in ros for p in A.POS))
ok("both depths are dealt", {z for _, _, z in B[m]} == set(A.SPOTS))

al = [(k, A.men(L, who, bio, play, P, k)) for k in M]; ok("every team on every list is known, 32 of them, and every man has games left", all(set(D.team) - set(A.NONE) <= {t for (y, t) in play if y == k[0]} and len(set(D.team) - set(A.NONE)) == 32 and (D.left > 0).all() for k, D in al), f"{len(al)} lists")
try: A.club("XYZ", 2021, play); bad_club = False
except SystemExit: bad_club = True
ok("an unknown team stops it", bad_club and A.club("KCC", 2021, play) == "KC" and A.club(np.nan, 2021, play) == "")
tot = pd.concat([D[(D.place <= 120)] for _, D in al]); ok("usage is there for the men everybody plays", (tot.pts > 0).mean() > .85 and tot[~tot.team.isin(A.NONE)].groupby("team").pts.apply(lambda z: (z > 0).mean()).min() > .5, f"{(tot.pts > 0).mean() * 100:.0f}% of the first 120 scored in the last four games")

# what happened later, on made-up lists: a year on, two years on, no list, off the list, and points
ids = [f"m{i}" for i in range(400)]; d0 = dt.date(2021, 10, 5); mk = ("dynasty-overall", "redraft-overall")
def world(last=True):
    LL = {mk[0]: {d0: {i: k + 1 for k, i in enumerate(ids)}, d0 + dt.timedelta(days=360): {i: 400 - k for k, i in enumerate(ids) if i != "m399"}}, mk[1]: {d0: {i: k + 1 for k, i in enumerate(ids[:300])}}}
    if last: LL[mk[0]][d0 + dt.timedelta(days=730)] = {i: k + 1 for k, i in enumerate(ids)}
    w = {(d0, i): (A.POS[k % 4], "KC", i) for k, i in enumerate(ids)}; b = {i: (f"g{i}", "1998-01-01", 2020., 50. + k % 200) for k, i in enumerate(ids)}; return LL, w, b
Lm, wm, bm = world(); mm = (2021, 4, "1QB", d0, 5); PP = {(2021, "gm201", w): (22., 12.) for w in range(5, 18) if w != 12}; PP |= {(2021, "gm202", w): (9.9, 12.) for w in range(5, 18) if w != 12}; PP |= {(2021, "gm300", w): (30., 9.) for w in range(1, 5)}
D = A.later(Lm, PP, A.men(Lm, wm, bm, play, PP, mm)).set_index("i")
ok("points a team game, the bye left out", D.left["m201"] == 12 and D.helped["m201"] and not D.helped["m202"], f"{D.left['m201']} games left")
ok("points before the list came out are usage, not a result", D.pts["m300"] == 30 and not D.helped["m300"])
ok("a year on: among the first 150 or not, and off the list is not", D.contender["m260"] == 1 and D.contender["m20"] == 0 and D.contender["m399"] == 0)
ok("a man who helped this season counts as missed for a contender", D.contender["m201"] == 1 and Lm[mk[0]][d0 + dt.timedelta(days=360)]["m201"] > 150)
ok("a rebuilder's answer comes from two years on", D.rebuilder["m20"] == 1 and D.rebuilder["m260"] == 0)
Ln, wn, bn = world(False); D2 = A.later(Ln, PP, A.men(Ln, wn, bn, play, PP, mm)); ok("no list two years on: not scored, not counted as a no", D2.rebuilder.isna().all() and D2.contender.notna().all())
bn["m7"] = (None, None, np.nan, np.nan); D3 = A.men(Ln, wn, bn, play, PP, mm).set_index("i"); ok("a man without an id is shut if he is priced and never crashes it", bool(D3.shut["m7"]) and D3.pts["m7"] == 0)

# a planted world: the form finds it, a shuffled one doesn't move the verdict, and seasons without an answer drop out
def planted(seed, odds):
    g = np.random.default_rng(seed); tabs = {}
    for y in A.SEASONS:
        d = dt.date(y, 10, 5); N = 420; k = np.arange(N); D = pd.DataFrame(dict(i=[f"{y}_{x}" for x in k], g=[f"g{x}" for x in k], name="", pos=np.array(A.POS)[g.integers(0, 4, N)], team="KC", place=k + 1, dyn=np.exp(A.B * (k + 1)), red=np.exp(A.B * (g.permutation(N) + 1)), old=g.uniform(21, 33, N), shut=False, exp=3., ovr=100., pts=g.uniform(0, 12, N), opp=g.uniform(0, 12, N), left=12, helped=False)); mo = (y, 4, "1QB", d, 5); D["m"] = [mo] * N
        for c in A.LATER: D[c] = (g.random(N) < odds(D)).astype(float)
        if y == 2025: D["rebuilder"] = np.nan
        tabs[mo] = D
    return tabs, {k: A.benches(D, "1QB", 2) for k, D in tabs.items()}
tb, BB = planted(1, lambda D: np.where(D.old < 25, .45, .05)); T = A.picks(tb, BB, A.SEASONS); v = {r: A.against(T, "contender", r) for r in ("points", "form")}
ok("only the young pop: the form learns it", A.verdict(v["form"]) and v["form"]["rival"] < v["form"]["page"], f"page's man missed {v['form']['page']:.0f}, the form's {v['form']['rival']:.0f}"); ok("and recent points know nothing there", not A.verdict(v["points"]))
ok("a season without an answer drops out", sorted(T[T["mode"] == "rebuilder"].y.unique()) == list(range(2020, 2025)))
tb, BB = planted(2, lambda D: np.clip(.6 - D.place / 500, .02, 1)); T = A.picks(tb, BB, A.SEASONS); v = A.against(T, "rebuilder", "points"); ok("where only the price knows, the page beats the fewest points", A.verdict(v), f"{v['page']:.0f} against {v['rival']:.0f}")
u = A.against(T, "contender", "dynasty"); q = T[T["mode"] == "contender"]; hand = 100 * np.mean([z.dynasty.mean() - z.page.mean() for _, z in q.groupby(["y", "f", "w"])]); ok("the lead is the plain difference, every list counting once", abs(u["lead"] - hand) < 1e-9)
one = next(iter(tb.values())); one["m"] = [(2020, 4, "1QB", dt.date(2020, 10, 5), 5)] * len(one)
for how in ("all", "band"): z = A.shuffle(one, how, 3); ok(f"the {how} deal moves results and keeps their number", (z.contender != one.contender).sum() > 20 and z.contender.sum() == one.contender.sum() and z.contender[:60].sum() == one.contender[:60].sum() if how == "all" else (z.contender != one.contender).sum() > 20 and z.contender.sum() == one.contender.sum())
ok("a verdict needs the low end and all seasons but one", A.verdict(dict(low=.1, lead=1, per={1: 1, 2: 1, 3: -1})) and not A.verdict(dict(low=-.1, lead=1, per={1: 1})) and not A.verdict(dict(low=.1, lead=1, per={1: 1, 2: -1, 3: -1})) and not A.verdict(dict(low=.1, lead=1.9, per={1: 1}), 2) and A.verdict(dict(low=.1, lead=2.1, per={1: 1}), 2))
print(f"\n{n - bad} of {n} pass"); sys.exit(bad > 0)
