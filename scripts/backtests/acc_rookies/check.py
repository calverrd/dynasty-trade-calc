"""J99's self-test, on made-up results only: finds a planted effect, finds nothing in shuffled ones, sees no later class, and shuts the shut classes out.
python3 -W ignore check.py WORK DEALS [section ...]      sections 0-6; prints how big an effect each test can find"""
import sys, time
import lab
from lab import *
lab.WORK = sys.argv[1]; N = int(sys.argv[2]); want = sys.argv[3:] or list("0123456"); bad = 0; lab.P = lambda *a: None


def ok(name, x):
    global bad; bad += not x; print(("ok   " if x else "FAIL ") + name, flush=True)


def power(what, plants, f, strong):
    """plants: [(size, words)]; the first is nothing planted. strong: which of them must be found in eight deals of ten"""
    for k, (b, t) in enumerate(plants):
        r = 100 * np.mean([f(b, i) for i in range(N)]); print(f"     {what}, {t}: passes {r:.0f}% of {N} made-up deals", flush=True)
        if k == 0: ok(f"{what}, nothing planted: passes in one deal in ten at most", r <= 10)
        if k == strong: ok(f"{what}, {t}: passes in eight of ten", r >= 80)


t0 = time.time()
if "0" in want:
    M = models(); ok("no class after 2023 in the prospect files", max(r["yr"] for p in POS for r in M[p]) == 2023); ok("nor in the weekly odds", frame().yr.max() == 2023); ok("nor in the 2.0 odds", moves("2.0").yr.max() == 2022 and oh_draft().yr.max() == 2023)
    Y = hits2(); ok("the 2.0 hits are the 2.0 lab's: 44 receivers, 32 backs", [sum(v for k, v in Y.items() if k[0] == p) for p in ("WR", "RB")] == [44, 32])      # added after the run, with the mend
    Z = oh_draft(); U = {(r["yr"], r["pk"]): r["up"] for r in M["QB"]}; ok("and on draft day 39, 36, 14 and 30", [sum(hit2(p, r.best_two, U.get((r.yr, int(r.pick)))) for r in Z[Z.pos == p].itertuples()) for p in POS] == [39, 36, 14, 30])
    import subprocess; r = subprocess.run([sys.executable, "-W", "ignore", f"{HERE}/lab.py", lab.WORK, "--nonsense"], capture_output=True, text=True); ok("a mistyped word runs nothing", r.returncode != 0 and not r.stdout)
if "1" in want:
    D = part1("power"); D = D[D.how == "before"].reset_index(drop=True); z = ((D.b2 - D.b2.mean()) / D.b2.std()).values; base = -2.2 + 1.0 * (D.lo - D.lo.mean()).values
    print(f"     the comps' best two seasons and his odds run together at {np.corrcoef(D.lo, D.b2)[0, 1]:.2f}")
    power("1", [(1, "nothing planted")] + [(b, f"one step of comps multiplies his chance by {b}") for b in (1.5, 2, 2.5)], lambda b, i: adds(D.assign(y=fake(sig(base + math.log(b) * z), i)), ["lo"], "b2", 5 / LOOKS["1"])["ok"], 2)
if "2" in want:
    for m, w_ in (("power", True), ("chalk", False)): v, w, _ = part2(m, 5); ok(f"2. rooms that draft {'as the odds say' if w_ else 'straight down the list'}: the page is {'' if w_ else 'not '}closer, runout and waiting", v["tier"] == w_ and v["top"] == w_ and w == w_)
if "3" in want:
    for m, w_ in (("power", True), ("fake", False)): ok(f"3. prices that follow {'the estimate' if w_ else 'the slot alone'}: {'closer' if w_ else 'not closer'}, three deals", all(part3(m, i) == w_ for i in range(3)))
if "4" in want:
    lead = {}
    def f(b, i):
        lab.planted = b; Q = cheap("power", i)[1]; d, lo, _, _ = tagged(Q, 5 / LOOKS["4"], 200); lead.setdefault(b, []).append(d); return lo > 0
    power("4", [(0, "nothing planted")] + [(b, f"a step of odds adds {100 * (math.exp(b) - 1):.0f}% to his price over a year") for b in (.2, .4, .6)], f, 3); print("     4. those are leads of " + ", ".join(f"{100 * np.mean(v):+.0f}" for v in lead.values()) + " points for the tagged man")
if "5" in want:
    for src in ("live", "2.0"):
        D = moves(src); D["dn"] = D.next - D.p; D["d0"] = D.p - D["last"]; D = D[D.dn.notna()]
        def f(b, i): n = RNG(i).permutation(D.dn.values) + b * D.d0.values; _, a, _ = by_class(n * D.d0.values, np.ones(len(D)), D.yr.values); _, m, _ = by_class(D.d0.values ** 2, np.ones(len(D)), D.yr.values); return rng_of(a, m, 5 / LOOKS["5"])[0] > 0
        power(f"5 {src}", [(0, "nothing planted")] + [(b, f"a move of 10 points is followed by {10 * b:.1f} more") for b in (.05, .1)], f, 2)
if "6" in want:
    def f(b, i): lab.planted = math.log(b); return part6("power", i)
    power("6", [(1, "nothing planted")] + [(b, f"Konami multiplies his chance by {b} over Pocket") for b in (4, 10)], f, 2)
print(("all right" if not bad else f"{bad} FAILED") + f", {time.time() - t0:.0f} s")
