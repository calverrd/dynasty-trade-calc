"""January, once: the class of 2024's Years 1-3 opened for the three tests that were filed and locked for it, and for nothing else.

  python3 open_2024.py RAW            after Week 18: the three graders, once each. Refuses until every 2026 regular-season game in RAW/games.csv has a score. One that has been read isn't run again; if one stopped, the next start runs only that one
  python3 open_2024.py --check RAW    the same results worked out for the classes on file (2011-2023) and compared, no 2024 result printed. Safe before January
  python3 open_2024.py --practice RAW OUT   on made-up data only (RAW needs a PRACTICE.txt): the locked odds are dealt to other men first, so nothing about them is shown

RAW: weekly player stats as nfl_week_<year>.csv or stats_<year>.csv (nflverse stats_player_week), 2011-2026, and games.csv.
The graders read results from rookies_v2/<pos>_rookies.csv and prospects_v3/<pos>_inputs.csv. rookies_v2/build.py leaves the class blank on purpose and is locked by hash (PLAN.sha256), so this fills a scratch copy of the folder,
runs the graders there and brings back only what they print. The files in the repo stay as they are: the class stays shut for every other lab until the refit takes it in.
Written Dec 30 2026 after a January rehearsal found no way to open the class. It has no rule of its own: each test's rule is in its own PLAN.md."""
import hashlib, os, shutil, subprocess, sys, tempfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from season_final import require_final  # noqa: E402

CLASS, FIRST, LAST, POS = 2024, 2011, 2026, ("WR", "RB", "TE", "QB"); YS, LS = ["y1", "y2", "y3"], ["l1", "l2", "l3"]
RUNS = [("p2_average/january24.py", "--grade", "january24.txt", "locked24", "Prospects 2.0 averaged with v3, WR and RB (Years 1-3)"),      # in the order of JANUARY_PROCESS section 16
        ("year2_price/fresh.py", "--grade24", "fresh24.txt", "order24", "the August order for Year 2, our place averaged with the redraft price (Years 2-3)"),
        ("rookies_v2/january24.py", "--grade", "january24.txt", "locked24", "Rookies 2.0 averaged against picked, and tight ends' one move (Years 2-3)")]


def seasons(raw):
    """{position rule: {(player, season): points a game}}: the page's (7+ games in Weeks 1-17; QB 8+ in any week) and the live rookie page's (8+ in any week)"""
    W = []
    for y in range(FIRST, LAST + 1):
        f = next((p for p in (os.path.join(raw, n) for n in (f"nfl_week_{y}.csv", f"stats_{y}.csv")) if os.path.exists(p)), None)
        if f is None: sys.exit(f"no weekly stats for {y} in {raw}")
        W.append(pd.read_csv(f, low_memory=False, usecols=["player_id", "season", "week", "season_type", "receptions", "passing_tds", "fantasy_points_ppr"]))
    W = pd.concat(W); W = W[W.season_type == "REG"].fillna(0); o = {}
    for p in POS:
        w = W.assign(p=W.fantasy_points_ppr + (.5 * W.receptions if p == "TE" else 2 * W.passing_tds if p == "QB" else 0.)); r = lambda q, n: {k: a / g if g >= n else 0. for k, g, a in q.groupby(["player_id", "season"]).agg(g=("week", "nunique"), a=("p", "sum")).itertuples()}
        live = r(w, 8); o[p] = (live if p == "QB" else r(w[w.week <= 17], 7), live)
    return o


def results(R, pos, S):
    """Years 1-3 of every rookie in R, as rookies_v2/build.py works them out"""
    top, live = S[pos]; z = pd.DataFrame({n: [d.get((g, y + j), 0.) for g, y in zip(R.gsis, R.yr)] for d, ns in ((top, YS), (live, LS)) for j, n in enumerate(ns)}, index=R.index); q = np.sort(z[YS].values, 1); z["hit"] = q[:, 2] if pos == "QB" else q[:, 1:].mean(1); return z.round(4)


def compare(S, root):
    """every settled class worked out here against what is on file, so the class of 2024 is worked out the same way. Stops on a gap"""
    for p in POS:
        R = pd.read_csv(f"{root}/rookies_v2/{p.lower()}_rookies.csv"); R = R[R.yr.between(FIRST, CLASS - 1)]; z = results(R, p, S); I = pd.read_csv(f"{root}/prospects_v3/{p.lower()}_inputs.csv"); I = R[["yr", "pick"]].assign(hit=z.hit.values).merge(I[["yr", "pick", "best_two"]], on=["yr", "pick"])
        d = (z - R[z.columns]).abs(); off = int((d > .05).any(axis=1).sum()); g = (I.hit - I.best_two).abs(); print(f"{p}: {len(R)} rookies of {FIRST}-{CLASS - 1}, largest gap to the rookie file {d.max().max():.4f}, to the prospect file {g.max():.4f}")
        if off > max(1, .01 * len(R)) or (g > .05).sum() > max(1, .01 * len(R)): sys.exit(f"{p}: {off} rookies differ from the file by more than 0.05 a game: RAW isn't the data the odds were built on, or a rule has changed")


def fill(S, root):
    for p in POS:
        f = f"{root}/rookies_v2/{p.lower()}_rookies.csv"; R = pd.read_csv(f); m = R.yr == CLASS; assert m.any() and R.loc[m, ["y2", "y3"]].isna().all().all(), f"{p}: the class of {CLASS} isn't blank on file"; z = results(R[m], p, S); keep = R.copy(); R.loc[m, z.columns] = z
        assert R[~m].equals(keep[~m]) and R.loc[m, z.columns].notna().all().all(); R.to_csv(f, index=False); g = f"{root}/prospects_v3/{p.lower()}_inputs.csv"; I = pd.read_csv(g, low_memory=False); n = I.yr == CLASS; hit = dict(zip(R[m].pick.astype(float), z.hit)); assert I.loc[n, "best_two"].isna().all()
        miss = [k for k in I[n].pick.astype(float) if k not in hit]; assert not miss, f"{p}: picks {miss} of {CLASS} aren't in the rookie file"; I.loc[n, "best_two"] = [hit[k] for k in I[n].pick.astype(float)]; I.to_csv(g, index=False)


def copy(t):
    """the scratch tree the graders run in, and where its labs are. Beside the lab and builder folders it needs the files the live builders read from outside those folders: every script that sits in scripts/ itself (model_facts.py) and the sheet it reads. Without them all three graders stopped before they started (Fable, Dec 31)"""
    top = os.path.join(HERE, "..", ".."); root = os.path.join(t, "scripts", "backtests"); shutil.copytree(HERE, root, ignore=shutil.ignore_patterns("__pycache__")); [shutil.copytree(os.path.join(HERE, "..", d), os.path.join(t, "scripts", d), ignore=shutil.ignore_patterns("__pycache__")) for d in ("predraft", "refresh")]
    [shutil.copy(os.path.join(top, "scripts", f), os.path.join(t, "scripts", f)) for f in sorted(os.listdir(os.path.join(top, "scripts"))) if f.endswith(".py")]; shutil.copy(os.path.join(top, "model-facts.js"), t); os.symlink(os.path.abspath(os.path.join(top, "data")), os.path.join(t, "data")); return root


def deal(root):
    """practice: every locked figure goes to another man of his position, and the lock is written again"""
    for f, _, _, lock, _ in RUNS:
        p = f"{root}/{os.path.dirname(f)}/{lock}"; T = pd.read_csv(p + ".csv", dtype={"k": str} if lock == "locked24" and "rookies_v2" in p else None); g = np.random.default_rng(24)
        for q in T.pos.unique():
            who = T[T.pos == q].pick.unique(); to = dict(zip(who, g.permutation(who))); T.loc[T.pos == q, "pick"] = T[T.pos == q].pick.map(to)
        T.to_csv(p + ".csv", index=False); open(p + ".sha256", "w").write(f"{hashlib.sha256(open(p + '.csv', 'rb').read()).hexdigest()}  {lock}.csv\n")


def main():
    a = sys.argv[1:]; mode = a.pop(0) if a and a[0] in ("--check", "--practice") else ""
    if len(a) != (2 if mode == "--practice" else 1) or a[0].startswith("-"): sys.exit(__doc__)
    raw = a[0]; made = os.path.exists(os.path.join(raw, "PRACTICE.txt"))
    if made != (mode == "--practice"): sys.exit("made-up data goes with --practice, and only that" if made else f"--practice needs made-up data (no PRACTICE.txt in {raw})")
    if mode != "--check":
        require_final(os.path.join(raw, "games.csv"), ("nfl_week|stats",))
    done = [] if mode else [f for f, _, o, _, _ in RUNS if os.path.exists(os.path.join(HERE, os.path.dirname(f), o))]; runs = [r for r in RUNS if r[0] not in done]
    if not runs: sys.exit(f"read already: {', '.join(done)}. The class of {CLASS} is read once")
    if done: print(f"read already, not run again: {', '.join(done)}")      # one of the three stopped last time (Fable, Dec 31): only what has no printout runs
    S = seasons(raw)
    if mode != "--practice": compare(S, HERE)      # made-up seasons don't match the file
    if mode == "--check": return print(f"checked; nothing of the class of {CLASS} was printed or written")
    with tempfile.TemporaryDirectory() as t:
        root = copy(t); fill(S, root); bad = []
        if mode == "--practice": deal(root)
        for f, how, o, _, what in runs:
            d = os.path.join(root, os.path.dirname(f)); old = os.path.join(d, o); os.path.exists(old) and os.remove(old)      # the scratch copy's, never the repo's
            r = subprocess.run([sys.executable, "-W", "ignore", os.path.basename(f), how], cwd=d, capture_output=True, text=True, env={**os.environ, "OPEN_2024": "1"}); left = os.path.exists(os.path.join(d, o)); to = os.path.join(a[1], f.replace("/", "_") + ".txt") if mode == "--practice" else os.path.join(HERE, os.path.dirname(f), o); os.makedirs(os.path.dirname(to), exist_ok=True)
            if left and not r.returncode: shutil.copy(os.path.join(d, o), to)      # on file first, on the screen after; what a stopped one left behind stays in the scratch copy, or the next start would call it read (Fable, Jan 1 2027)
            print(f"\n== {f} {how}: {what}\n" + (r.stdout if not r.returncode else f"stopped. What it had printed ({len(r.stdout)} characters) is kept back: nobody mends a test with half its answer in view"))
            if r.returncode: bad.append(f); print(r.stderr[-1500:])
            elif not left: bad.append(f + " (left no file)")
        if bad: sys.exit(f"stopped: {', '.join(bad)}")


if __name__ == "__main__": main()
