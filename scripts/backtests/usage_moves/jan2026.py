"""J84 (PLAN9.md, filed with this file): Usage 2.0's two lists on the season nobody has graded, 2026. Rows, forecasts and lists are lab.py's, lab2.py's, lab8.py's and lab3.py's own code; only the last season moves.
  python3 -W ignore jan2026.py REPO --practice SEASON   a season already graded (2016-2025) in 2026's place: shows the step works
  python3 -W ignore jan2026.py REPO --power             how often each verdict would come up, from the ten seasons on file
  python3 -W ignore jan2026.py REPO --real GAMES.csv    once, when every 2026 regular-season game has a score, from committed code; writes out/jan2026.txt"""
import builtins, contextlib, io, os, re, subprocess, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out", "jan2026.txt"); USED = ["PLAN9.md", "jan2026.py", "lab.py", "lab2.py", "lab3.py", "lab8.py", "../season_final.py", "../stamp.py", "../../report/build_report.py"]
HALF = .5       # NUMBERS N283: a season holds up when its lead is at least half of the ten seasons' average
WEEKS = 8       # recap weeks 6 to 13 (lab.py's 5 to 13; nobody has enough games behind him in Week 5)
ONFILE = dict(moves=.68, qbs=.76)   # README's looks 13 less the Movers list's +1.04, and look 7: what the ten seasons should still say
words = {"holds": "HOLDS UP", "unclear": "NOT CLEAR", "no": "DOESN'T HOLD UP"}

def verdict(d, base, real):
    """d: the season's lead over the list it would replace, in expected points a game; base: the ten seasons' average lead; real: the same lead in points scored"""
    return "no" if d <= 0 else "holds" if d >= HALF * base and real >= 0 else "unclear"

def run(repo, last):
    """both lists for every season through `last`, as frames of season means: (lead, lead in real points, the new list's own gain)"""
    src = open(os.path.join(HERE, "lab.py")).read(); a = "FIRST, SCORE, LAST, WK = 2013, 2016, 2025, range(5, 14)"; assert src.count(a) == 1
    code = lambda f: open(os.path.join(HERE, f)).read(); keep, real_open = sys.argv, open
    def moved(p, *k, **kw):   # lab2, lab3 and lab8 read lab.py's text: they get it with the last season moved, and nothing else changed
        return io.StringIO(src.replace(a, a.replace("2025", str(last)))) if os.path.basename(str(p)) == "lab.py" and not k else real_open(p, *k, **kw)
    res = {}
    try:
        builtins.open = moved
        sys.argv = ["lab8.py", repo, "none"]; g = {"__name__": "lab8", "__file__": os.path.join(HERE, "lab8.py")}
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(code("lab8.py"), "lab8.py", "exec"), g)
        assert g["LAST"] == last; D, new = g["D"], g["L"]["N"]
        A = pd.concat([w[w.floorA & (w.d * sg >= 8)].assign(k=lambda t: t.d * sg).nlargest(15, "k").assign(sg=sg) for _, w in D[D.y >= g["SCORE"]].groupby(["y", "W"]) for sg in (1, -1)])
        res["moves"] = (g["gain"], A, new)
        sys.argv = ["lab3.py", repo, "none", "none", "--qb"]; q = {"__name__": "lab3", "__file__": os.path.join(HERE, "lab3.py")}
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(code("lab3.py"), "lab3.py", "exec"), q)
        assert q["LAST"] == last; res["qbs"] = (q["gain"], q["A"], q["C"])
    finally: builtins.open = real_open; sys.argv = keep
    o = {}
    for k, (gain, old, new) in res.items():
        y = lambda l, c: gain(l, c).groupby(level="y").mean()
        o[k] = pd.DataFrame(dict(lead=y(new, "bx") - y(old, "bx"), real=y(new, "bp") - y(old, "bp"), own=y(new, "bx"), was=y(old, "bx"), weeks=gain(new, "bx").groupby(level="y").size(), men=new.groupby("y").size(), later=new.groupby("y").nx.apply(lambda s: s.notna().mean())))
        wk = gain(new, "bx") - gain(old, "bx"); o[k].attrs["up"] = (wk > 0).groupby(level="y").sum()
    return o

NAME = dict(moves="Backs, receivers and tight ends: Usage 2.0 against the Movers list", qbs="Quarterbacks: the forecast list against last 3 games")
def report(o, season, say):
    for k, f in o.items():
        past, r = f[(f.index < 2026) & (f.index != season)], f.loc[season]; base = past.lead.mean(); assert r.weeks == WEEKS and 0 < r.men, (k, r.weeks)
        v = verdict(r.lead, base, r.real); al = f[f.index <= max(season, 2025)].lead
        say(f"{NAME[k]}\n  {season}: {r.own:+.2f} expected points a game the list's way against {r.was:+.2f}: lead {r.lead:+.2f} (better in {f.attrs['up'][season]} of {WEEKS} weeks); in points scored {r.real:+.2f}; {r.men:.0f} places, {r.later:.0%} with 2+ later games"
            f"\n  the other {len(past)} seasons: lead {base:+.2f} on average, {past.lead.min():+.2f} to {past.lead.max():+.2f}, above 0 in {(past.lead > 0).sum()}; with {season} in, {al.mean():+.2f}, above 0 in {(al > 0).sum()} of {len(al)}\n  the ten seasons on file said {ONFILE[k]:+.2f}; they say {f[f.index <= 2025].lead.mean():+.2f} now\n  {words[v]} (needs {HALF * base:+.2f} and points scored not lower)")

def ready():
    git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True); s = git("status", "--porcelain", "--", *USED)
    return "" if s.returncode == 0 and not s.stdout.strip() and all(git("ls-files", "--error-unmatch", "--", x).returncode == 0 for x in USED) else "commit the plan and the code first"

def power(o, say, n=20000):
    rng = np.random.default_rng(84)
    for k, f in o.items():
        f = f[f.index <= 2025]; assert len(f) == 10; say(NAME[k] + ": lead by season " + " ".join(f"{y}:{v:+.2f}" for y, v in f.lead.items()))
        for nm, off in (("as good as before", 0), ("half as good", .5), ("no better than the list it would replace", 1)):
            c = {v: 0 for v in words}
            for _ in range(n):
                i, j = rng.integers(0, 10), rng.integers(0, 10, 9)   # nine seasons on file and a new one that spreads as they do
                c[verdict(f.lead.iloc[i] - off * f.lead.mean(), f.lead.iloc[j].mean(), f.real.iloc[i] - off * f.real.mean())] += 1
            say(f"  if it is {nm}: " + ", ".join(f"{words[v].lower()} {c[v] / n:.0%}" for v in words))

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    repo, mode, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    if mode == "--power" and not rest: power(run(repo, 2025), print)
    elif mode == "--practice" and len(rest) == 1 and re.fullmatch(r"20(1[6-9]|2[0-5])", rest[0]): report(run(repo, 2025), int(rest[0]), print)
    elif mode == "--real" and len(rest) == 1:
        sys.path.insert(0, os.path.join(HERE, "..")); from season_final import require_final; from stamp import stamp
        if os.path.exists(OUT): sys.exit("out/jan2026.txt is there already: this runs once")
        require_final(rest[0], (), repo=repo); (ready() and sys.exit(ready())); L = []; say = lambda s: (print(s), L.append(s)); say(stamp(os.path.join(HERE, "jan2026.py"), "PLAN9.md")); report(run(repo, 2026), 2026, say); open(OUT, "w").write("\n".join(L) + "\n")
    else: sys.exit(__doc__)

if __name__ == "__main__": main()
