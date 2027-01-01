"""Both 2.0 models, and the draft list that reads them, built again from the start, in one go and in the right order (JANUARY_PLAN step 5; built ahead Dec 31 2026).

    python3 scripts/predraft/refit.py RAW              # about two minutes. RAW is refresh.py's folder: nfl_week_<year>.csv from 1999, snaps_ from 2013, roster_week_ from 2002, injuries_ from 2009, games.csv, players.csv, draft_picks.csv
    python3 scripts/predraft/refit.py RAW --dry        # what the dates are, what they would open, and which results would move. Writes nothing
    python3 scripts/predraft/refit.py RAW --practice   # on made-up data only (RAW needs a PRACTICE.txt), in a throwaway copy of the repo

First set the dates in seasons.py; nothing else has a date in it. It stops before anything is written when
  - RAW's schedule has a game of the last finished season without a score, or one of its files is short (season_final.py)
  - a class would be opened whose one-time tests haven't been read (READ below: eight for 2024), or that has no list there: opened first, they can never be unseen
  - the live prospect files were built before the last finished season was in (their "lcs"): this takes them as they are, so they come first
It fetches nothing. The live prospect files (data/predraft-*.json) and the class on the boards are taken as they are; wr-model.yml keeps those. When a step fails the steps before it have written: `git checkout` the two lab folders and data/."""
import glob, json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..")); LAB = os.path.join(ROOT, "scripts", "backtests"); sys.path[:0] = [HERE, LAB, os.path.join(LAB, "rookies_v2")]; import seasons as D
READ = {2024: ["p2_average/january24.txt", "year2_price/fresh24.txt", "rookies_v2/january24.txt", "draft_list/out/jan.txt", "draft_list_v2/out/jan_oneqb.txt", "rookie_prices/out/class2024.txt", "short_career/out/january.txt", "alpha_filter/out/january.txt"]}      # the printouts of the one-time tests waiting for a class (JANUARY_PLAN step 3, a to d2). A class with none gets an empty list; one with no entry stops it
LIVE = ("wr", "rb", "te", "qb")
STEPS = [("prospects_v3/results.py", "RAW"), ("prospects_v3/live_on_b2s.py",), ("prospects_v3/order.py",), ("prospects_v3/make_beta_json.py",), ("prospects_v3/export_fit.py",),
         ("rookies_v2/build.py", "RAW"), ("rookies_v2/season.py", "RAW"), ("rookies_v2/nextup.py", "--years", "RAW"), ("rookies_v2/grade.py",), ("rookies_v2/ladder.py",), ("rookies_v2/ahead.py",), ("rookies_v2/current.py",), "stamp", ("rookies_v2/make_beta_json.py",),
         ("draft_list/lab.py", "--history", "RAW"), ("draft_list/lab.py", "--build", "RAW", "LIST"), ("draft_list/lab.py", "--cases", "RAW", "LIST"), ("draft_list_v2/record.py", "RAW"), ("draft_night/build.py", "--cases", "RAW")]      # the draft list last: it reads the new odds


def held_back(raw, made):
    """why it can't start, or []"""
    import pandas as pd; from season_final import holes, is_final; bad = list(D.wrong()); g = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False)
    if not is_final(g, D.DONE): bad.append(f"the {D.DONE} season isn't final in RAW's schedule")
    bad += [f"the class of {c} would be opened and READ in refit.py has no list for it: name its one-time tests, or [] if it has none" for c in range(min(READ), D.SHUT) if c not in READ]
    for c in range(min(READ), D.SHUT): bad += [f"the class of {c} would be opened, and its test hasn't been read: {f} is missing (JANUARY_PLAN step 3)" for f in READ.get(c, []) if not made and not os.path.exists(os.path.join(LAB, f))]
    bad += [] if made else [f"data/predraft-{p}.json was built with {n} as the last finished season, not {D.DONE}: run the live builders first (scripts/predraft/build.py and the three models; wr-model.yml)" for p in LIVE for n in [json.load(open(os.path.join(ROOT, "data", f"predraft-{p}.json"))).get("lcs")] if n != D.DONE]
    names = ["nfl_week", "snaps", "roster_week", "injuries"]; bad += [f"no {n}_{y}.csv in RAW" for n, a in zip(names, (1999, 2013, 2002, 2009)) for y in range(a, D.NOW + 1) if not os.path.exists(os.path.join(raw, f"{n}_{y}.csv"))]
    return bad if bad or made else holes(raw, g, names, D.DONE)


def run(*a):
    t = time.time(); p = subprocess.run([sys.executable, "-W", "ignore", os.path.join(LAB, a[0]), *a[1:]], capture_output=True, text=True); print(f"  {a[0]} {' '.join(x for x in a[1:] if x.startswith('-'))} {time.time() - t:.0f}s", flush=True)
    if p.returncode: print(p.stdout[-1500:] + p.stderr[-2500:]); sys.exit(f"STOPPED at {a[0]}. Everything before it has written its files")
    return p.stdout


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; dry, practice = "--dry" in sys.argv, "--practice" in sys.argv
    if len(a) != 1: sys.exit(__doc__)
    raw = os.path.abspath(a[0]); made = os.path.exists(os.path.join(raw, "PRACTICE.txt"))
    if made != practice: sys.exit("made-up data goes with --practice, and only that" if made else f"--practice needs made-up data (no PRACTICE.txt in {raw})")
    if practice and os.path.isdir(os.path.join(ROOT, ".git")) or practice and os.path.isfile(os.path.join(ROOT, ".git")): sys.exit("--practice only in a throwaway copy without .git: it writes made-up results over the real ones")
    print(f"NOW {D.NOW}, last finished season {D.DONE}, shut from the class of {D.SHUT}, left off the pages {list(D.HELD) or 'none'}\nProspects 2.0 learns from {D.FLOOR}-{D.THREE}, Rookies 2.0 from {D.FLOOR}-{D.FOUR}, the career number from {D.FLOOR}-{D.SIX}")
    bad = held_back(raw, made)
    if bad: sys.exit("NOT STARTED:\n  " + "\n  ".join(bad))
    if dry: print(run("prospects_v3/results.py", raw, "--dry")); return
    import refresh as R
    for s in STEPS:
        if s != "stamp": out = run(*[dict(RAW=raw, LIST=os.path.join(ROOT, "data", "draft-list.json")).get(x, x) for x in s]); print("    " + "\n    ".join(out.strip().splitlines()[:4 if "results" in s[0] or "build" in s[0] else 0])) if "results" in s[0] or "build" in s[0] else None; continue
        n, week, miss, part = R.gaps(raw, D.NOW)
        if part or miss and not made: sys.exit("STOPPED: " + R.lacking(miss, part))
        R.stamp(D.NOW, week, n)
        if made: live = os.path.join(ROOT, "data", "rookie-y2.json"); real = open(live).read(); open(live, "w").write(json.dumps({**json.loads(real), "season": None}))      # make_beta_json.py holds its games against the live rookie file's, which are real
    if made: open(live, "w").write(real)
    J = {n: json.load(open(os.path.join(ROOT, "data", f"{n}.json"))) for n in ("prospects-beta", "rookies-beta")}
    print("done. Prospects 2.0: " + ", ".join(f"{p} {len(v['rows'])} rows, graded on {v['grade']['classes'][0]}-{v['grade']['classes'][1]}" for p, v in J["prospects-beta"]["pos"].items()) + "\nRookies 2.0: " + ", ".join(f"{p} {len(v['rows'])} rows, graded on {v['span'][0]}-{v['span'][1]}" for p, v in J["rookies-beta"]["pos"].items()))


if __name__ == "__main__": main()
