"""January's rebuild of both 2.0 models (Dec 31 2026): the dates it goes by (scripts/predraft/seasons.py), what stops it (refit.py), and the results it fills in (prospects_v3/results.py).
Made-up data in a temporary folder; no network, no player's result printed, nothing in the repo written.
    python3 tests/proj/test_refit.py"""
import contextlib, datetime, io, os, re, subprocess, sys, tempfile, tokenize, types
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); P, V3, R2 = (os.path.join(ROOT, "scripts", *x) for x in (("predraft",), ("backtests", "prospects_v3"), ("backtests", "rookies_v2"))); sys.argv = sys.argv[:1]; sys.path[:0] = [P, V3]
bad = 0


def ok(t, c, x=""):
    global bad; print(("ok   " if c else "FAIL ") + t + ("" if c else f" :: {x}")); bad += not c


# ---- the dates
SRC = open(os.path.join(P, "seasons.py"), encoding="utf-8").read()
def at(now, done, shut, held):
    """seasons.py with these four in it; None if it refuses them"""
    s = SRC
    for k, v in dict(NOW=now, DONE=done, SHUT=shut, HELD=held).items(): s, n = re.subn(rf"(?m)^{k} = .*$", f"{k} = {v}", s); assert n == 1, k
    m = types.ModuleType("s"); m.__file__ = os.path.join(P, "seasons.py")
    try: exec(s, m.__dict__)
    except AssertionError: return None
    return m
def spans(m): return m and (m.THREE, m.FOUR, m.SIX)
ok("December 2026: Prospects 2.0 learns to 2023, Rookies 2.0 to 2022, the career number to 2020", spans(at(2026, 2025, 2024, (2024,))) == (2023, 2022, 2020), spans(at(2026, 2025, 2024, (2024,))))
ok("the season final and the class of 2024 opened: each moves by one", spans(at(2026, 2026, 2025, ())) == (2024, 2023, 2021), spans(at(2026, 2026, 2025, ())))
ok("the season final and the class still shut: 2024 stays out of both", spans(at(2026, 2026, 2024, (2024,))) == (2023, 2023, 2021), spans(at(2026, 2026, 2024, (2024,))))
ok("September 2027, NOW moved and nothing else: the fits stay where they were", spans(at(2027, 2026, 2025, ())) == (2024, 2023, 2021), spans(at(2027, 2026, 2025, ())))
for t, a in (("a finished season two behind", (2027, 2025, 2025, ())), ("one that hasn't been played", (2026, 2027, 2025, ())), ("a class shut that has no Year 2 yet", (2026, 2025, 2026, ())), ("a class held back that is open", (2026, 2026, 2025, (2024,))), ("the class opened and the finished season forgotten (it built December again and said done)", (2026, 2025, 2025, ())), ("a class opened too many", (2026, 2026, 2026, ())), ("every class shut", (2026, 2026, 2011, ()))): ok(f"refused: {t}", at(*a) is None)
d = datetime.date; m, j = at(2026, 2025, 2024, (2024,)), at(2026, 2026, 2025, ()); j.unread = lambda c: []; ok("the builders that go by the calendar: the year before last until March, last year from March, and at once when DONE says so", [m.last_finished(d(2027, 1, 20)), m.last_finished(d(2027, 3, 2)), j.last_finished(d(2027, 1, 20)), j.last_finished(d(2027, 9, 9))] == [2025, 2026, 2026, 2026])
def early(m, *when):
    try: m.last_finished(d(*when)); return False
    except ValueError: return True
ok("DONE set before the season is over: they stop, until the Monday after Week 18", early(j, 2026, 12, 31) and early(j, 2027, 1, 10) and not early(j, 2027, 1, 11) and not early(m, 2026, 12, 31) and not early(at(2027, 2026, 2025, ()), 2027, 9, 14))
for shut, held in ((2025, ()), (2024, (2024,))):      # both ways to say the season is over finish the class of 2024 in the old models
    u = at(2026, 2026, shut, held); u.unread = lambda c: [f"{c}.txt"]; z = at(2027, 2026, 2025, ()); z.unread = u.unread
    ok(f"DONE pushed in January with a one-time test unread: the live builders stop (SHUT {shut}); from March on the calendar does it anyway", early(u, 2027, 1, 20) and not early(u, 2027, 3, 2) and not early(z, 2027, 9, 14))
with tempfile.TemporaryDirectory() as t:
    f = m.READ[2024]; [(os.makedirs(os.path.dirname(os.path.join(t, x)), exist_ok=True), open(os.path.join(t, x), "w").close()) for x in f[1:]]; ok("a test is unread while its printout is missing, and no other class has any", m.unread(2024, t) == f[:1] and len(f) == 8 and m.unread(2023, t) == [] and m.unread(2024, os.path.join(t, "no")) == f); ok("a later class with no list of its own isn't read (Fable, Jan 1 2027)", m.unread(max(m.READ) + 1, t) == [f"no list for the class of {max(m.READ) + 1} in seasons.py READ"])
import seasons as D
ok("the four as they are in the repo hold together", not D.wrong(), D.wrong())

# ---- nobody types a year in again
FILES = [os.path.join(R2, f"{x}.py") for x in "build season refresh nextup grade ladder career current make_beta_json ahead forms".split()] + [os.path.join(V3, f"{x}.py") for x in "results live_on_b2s order make_beta_json export_fit wr_build_inputs pos_build_inputs qb_build_inputs".split()] + [os.path.join(P, f"{x}.py") for x in "build wr_model rbte_model qb_model".split()]
def typed(src):
    """years from 2022 on written into the code as a number. A man's own class beside his name isn't one: ("Josh Palmer", 2021), {"Tony Diaz": 2024}"""
    T = [t for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type not in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT)]
    return [(t.start[0], t.string) for i, t in enumerate(T) if t.type == tokenize.NUMBER and re.fullmatch("20[2-9][0-9]", t.string) and int(t.string) > 2021 and not (i > 1 and T[i - 1].string in ",:" and T[i - 2].type == tokenize.STRING)]
ok("the search finds one", typed('x = d[d.yr <= 2023]; y = range(2011, 2025)  # 2026') == [(1, "2023"), (1, "2025")] and not typed('N = {("A B", 2024): 1, "C D": 2023}'))
found = {os.path.relpath(f, ROOT): t for f in FILES for t in [typed(open(f, encoding="utf-8").read())] if t}; ok(f"none of the {len(FILES)} files that build the two models has a year from 2022 on typed in", not found, found)

# ---- what stops the rebuild
import refit as F
from season_final import FILES as KNOWN
def folder(final=True, drop=None, cut=False, short=False):
    """a raw folder with one game a week in the last finished season"""
    raw = tempfile.mkdtemp(); g = pd.DataFrame([dict(season=F.D.DONE, week=w, game_type="REG", home_team="BUF", away_team="MIA", home_score=20.0, away_score=10.0) for w in range(1, 19) for _ in range(16)])      # one game a week, sixteen times over: 288 rows, the whole schedule and more
    if short: g = g[g.week < 17]

    if not final: g.loc[g.week == 18, "home_score"] = np.nan
    g.to_csv(os.path.join(raw, "games.csv"), index=False)
    for n, a in (("nfl_week", 1999), ("snaps", 2013), ("roster_week", 2002), ("injuries", 2009)):
        for y in range(a, F.D.NOW + 1):
            if drop != f"{n}_{y}": pd.DataFrame([dict(team=t, week=w) for w in range(1, 16 if cut and n == "snaps" and y == F.D.DONE else 19) for t in ("BUF", "MIA")]).to_csv(os.path.join(raw, f"{n}_{y}.csv"), index=False)
    return raw
def live(lcs):
    """a repo whose live prospect files were built with lcs as the last finished season"""
    r = tempfile.mkdtemp(); os.makedirs(os.path.join(r, "data")); [open(os.path.join(r, "data", f"predraft-{p}.json"), "w").write('{"lcs": %d}' % lcs) for p in F.LIVE]; return r
here_, F.ROOT = F.ROOT, live(2025)
keep = {k: getattr(F.D, k) for k in ("NOW", "DONE", "SHUT", "HELD")}; lab, F.LAB = F.LAB, tempfile.mkdtemp()
def dates(**k): [setattr(F.D, a, b) for a, b in k.items()]
dates(NOW=2026, DONE=2025, SHUT=2024, HELD=(2024,))      # December's, whatever the repo's are when this runs
ok("no class to open and whole files: nothing in the way", F.held_back(folder(), False) == [], F.held_back(folder(), False))
b = F.held_back(folder(final=False), False); ok("a season with a game unplayed: refused", len(b) == 1 and "isn't final" in b[0], b)
b = F.held_back(folder(drop=f"roster_week_{D.DONE - 3}"), False); ok("a season's file missing: refused, by name", b == [f"no roster_week_{D.DONE - 3}.csv in RAW"], b)
b = F.held_back(folder(short=True), False); ok("a schedule that leaves its last games out: refused", len(b) == 1 and "isn't final" in b[0], b)
b = F.held_back(folder(cut=True), False); ok("a file cut to Week 15: refused", len(b) == 1 and f"snaps_{D.DONE}.csv" in b[0] and "Week 16" in b[0], b)
dates(NOW=2026, DONE=2026, SHUT=2024, HELD=(2024,)); b = F.held_back(folder(), False); L = [x for x in b if "was built with 2025" in x]; ok("live prospect files built a season ago: refused, each named", len(L) == 4 and all(f"predraft-{p}.json" in x for p, x in zip(F.LIVE, L)), b); F.ROOT = live(2026)
b = F.held_back(folder(), False); ok("the season over and the class still shut: its eight tests come first all the same (the old models finish the class that day)", len(b) == 8 and all("class of 2024" in x for x in b), b)
dates(NOW=2026, DONE=2026, SHUT=2025, HELD=()); b = F.held_back(folder(), False); ok(f"opening the class of 2024 before its {len(F.READ[2024])} tests are read: refused, each named", len(b) == len(F.READ[2024]) == 8 and all("class of 2024" in x for x in b) and [f for f in F.READ[2024] if not any(f in x for x in b)] == [], b)
for i, f in enumerate(F.READ[2024]):
    os.makedirs(os.path.dirname(os.path.join(F.LAB, f)), exist_ok=True); open(os.path.join(F.LAB, f), "w").close(); b = F.held_back(folder(), False); ok(f"{i + 1} of 8 read: {f'{7 - i} left' if i < 7 else 'it may start'}", len(b) == 7 - i, b)
dates(SHUT=2024, HELD=(2024,)); ok("with all eight read it may start with the class still left off the pages too", F.held_back(folder(), False) == [], F.held_back(folder(), False)); dates(SHUT=2025, HELD=())
dates(SHUT=2026); b = F.held_back(folder(), False); ok("a class opened that has no list of tests: refused", len(b) == 2 and "no list for it" in b[1] and "class of 2025" in b[1], b)
F.LAB, F.ROOT = lab, here_; dates(**keep); src = {f: "".join(open(os.path.join(ROOT, "scripts", "backtests", x), encoding="utf-8").read() for x in xs) for f, xs in {"p2_average/january24.txt": ["open_2024.py"], "year2_price/fresh24.txt": ["open_2024.py"], "rookies_v2/january24.txt": ["open_2024.py"], "draft_list/out/jan.txt": ["draft_list/lab.py"], "draft_list_v2/out/jan_oneqb.txt": ["draft_list_v2/jan_oneqb.py"], "rookie_prices/out/class2024.txt": ["rookie_prices/class2024.py"], "short_career/out/january.txt": ["short_career/january.py"], "alpha_filter/out/january.txt": ["alpha_filter/january.py"]}.items()}; gone = [f for f in F.READ[2024] if os.path.basename(f) not in src.get(f, "")]
ok("each file it waits for is one its test writes", not gone, gone)
run = lambda *a: subprocess.run([sys.executable, "-W", "ignore", os.path.join(P, "refit.py"), *a], capture_output=True, text=True); a = folder(); r = run(a, "--practice"); ok("--practice on real files: refused", r.returncode and "PRACTICE.txt" in r.stderr, r.stderr[-200:])
open(os.path.join(a, "PRACTICE.txt"), "w").close(); r = run(a); ok("made-up files without --practice: refused", r.returncode and "made-up" in r.stderr, r.stderr[-200:]); r = run(a, "--practice"); ok("--practice inside the repo: refused" if os.path.exists(os.path.join(ROOT, ".git")) else "(no .git here: --practice may run)", not os.path.exists(os.path.join(ROOT, ".git")) or r.returncode and "throwaway" in r.stderr, r.stderr[-200:])

# ---- the results it fills in: two men, one season each on file, by the builders' own rules
import results as S
W = pd.DataFrame([dict(yr=2011, gsis="A", status="finished"), dict(yr=D.THREE, gsis="B", status="finished"), dict(yr=D.THREE + 1, gsis="C", status="drafted")]).assign(best_two=[9., 9., np.nan], best_any=[9., 9., np.nan], best_any_year=[2012., float(D.THREE), np.nan], best_one=[9., 9., np.nan])
tmp = tempfile.mkdtemp(); W.to_csv(os.path.join(tmp, "wr_inputs.csv"), index=False); here, S.HERE = S.HERE, tmp; old = S.B.season_ppg; pts = {("A", 2011): 10.0, ("A", 2012): 14.0, ("A", 2015): 20.0, ("B", D.THREE): 12.0, ("C", D.THREE + 1): 25.0}; S.B.season_ppg = lambda *a, **k: pts
I, N = S.fill("WR", None); S.HERE, S.B.season_ppg = here, old; A, B_, C = N.to_dict("records")
ok("best two of Years 1-3 averaged, best season ever and its year", (A["best_two"], A["best_any"], A["best_any_year"], A["best_one"]) == (12.0, 20.0, 2015, 14.0), A); ok("one season on file counts as half of two", B_["best_two"] == 6.0 and B_["best_any"] == 12.0, B_)
ok("a class that isn't open stays blank though its season is on file", C["status"] == "drafted" and all(pd.isna(C[k]) for k in ("best_two", "best_any", "best_any_year", "best_one")), C)
r = subprocess.run([sys.executable, "-W", "ignore", os.path.join(P, "check_mended.py")], capture_output=True, text=True); ok("the mended inputs hold (check_mended.py)", r.returncode == 0, r.stdout[-400:])
print(f"\n{bad} failed" if bad else "\nall passed"); sys.exit(bool(bad))
