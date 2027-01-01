"""J83 (PLAN.md, filed with this file): the Cheat Sheet's rest-of-season model, learning from 2011 against learning from 2016 as it does today.
  python3 -W ignore lab.py RAW OUT --trial     2 boosted fits in place of 20 and every man's results dealt among the others: shows that it runs. OUT/trial.txt
  python3 -W ignore lab.py RAW OUT --real      once, when every 2026 regular-season game has a score, from committed code: out/run.txt here
RAW: stats_<y>.csv and ep_<y>.csv 2010-2026, games.csv. OUT: a folder for the working files. Two processes; set OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1."""
import os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "proj"), os.path.join(HERE, "..")]
import ros_model as M  # noqa: E402
USED = ["PLAN.md", "lab.py", "../season_final.py", "../stamp.py", "../../proj/ros_model.py"]; TXT = os.path.join(HERE, "out", "run.txt")
ARMS = {"2016": (2016, 2018), "2011": (2011, 2013)}     # the first season that trains; the first predicted (two seasons to learn from), which gives later seasons their step 2 weights
GRADED, LATE = range(2019, 2027), range(2023, 2027)     # today's arm can't have step 2 weights before 2019; the last four are nearest to what the live model will learn from
POOL = {"QB": 30, "RB": 60, "WR": 72, "TE": 30}         # ros_tags/lab.py's
WORSE = .02                                             # NUMBERS N284: points a team game; half a percent of today's average miss


def season(a):
    """step 1 of the model for one arm and season, by fits on that arm's earlier seasons only"""
    raw, arm, S, trial = a; floor = ARMS[arm][0]; df, tg = M.load(raw, range(floor - 1, S + 1)); F = {(s, k): M.cutoff_frame(df, tg, s, k) for s in range(floor, S + 1) for k in M.CUTOFFS}
    if trial: M.FITS = 2; F = {k: dealt(f, k) for k, f in F.items()}
    train = pd.concat([F[(s, k)] for s in range(floor, S) for k in M.CUTOFFS]); assert train.season.max() < S and train.season.min() == floor; models, o = M.fit_models(train), []
    for k in M.CUTOFFS: f = F[(S, k)]; f = f[f.games >= M.MEAN_GAMES].copy(); f["k0"] = k; o.append(M.predict(models, f))
    return arm, S, pd.concat(o, ignore_index=True)


def dealt(f, key):
    """the trial: what each man then did goes to another man of his position, the same way in both arms"""
    f = f.copy(); c = [x for x in f.columns if x.startswith("y_")] + ["ros_games", "ros_pts", "ros_team_games"]; r = np.random.default_rng([83, *key])
    for p in M.POS: ix = f.index[f.position == p]; f.loc[ix, c] = f.loc[r.permutation(ix), c].values
    return f


def finish(B):
    """steps 2 and 3's points line, a season at a time, by weights from that arm's own earlier seasons. {season: rows} -> the graded seasons' rows with miss and chance"""
    seen, R = None, []
    for S in sorted(B):
        b = B[S].copy()
        for p in M.POS:
            m = (b.position == p).values
            if seen is None: b.loc[m, "av"] = b.p_avail[m]; b.loc[m, "raw"] = M.score({s: b[f"c_{s}"].values[m] for s in M.PPR}); b.loc[m, "k_"] = 1.; continue
            h = seen[seen.position == p]; av, st = M.apply_stack(M.fit_stack(h), b[m]); b.loc[m, "av"], b.loc[m, "raw"] = av, M.score({s: st[s] for s in M.PPR}); t = h[h.ros_games > 0]
            b.loc[m, "k_"] = M.pg_scale(M.lstsq(t[["raw"]].values, t.ros_pts / t.ros_games, t.ros_games), b.raw.values[m])
        seen = b if seen is None else pd.concat([seen, b], ignore_index=True); R.append(b)
    r = pd.concat(R, ignore_index=True); r["said"], r["y"], r["sh"] = r.raw * r.k_ * r.av, r.ros_pts / r.ros_team_games, r.ros_games / r.ros_team_games
    return r


def pool(r):
    """the men graded: the best by points a game so far at each cutoff, the same in both arms since it is what they had done"""
    r = r[r.season.isin(GRADED)]; return pd.concat([x.sort_values(["std_pts", "pid"], ascending=[False, True]).head(POOL[p]) for (_, _, p), x in r.groupby(["season", "k0", "position"])], ignore_index=True)


def verdict(all8, last4):
    """each: (difference in average miss, 2011 less 2016; the low end of its 90% range). 2016 stays only if learning from 2011 is shown worse"""
    return not any(d > 0 and (lo > 0 or d > WORSE) for d, lo in (all8, last4))


def compare(A, B, say):
    k = ["pid", "season", "k0", "position"]; G = pool(A).merge(pool(B)[k + ["said", "av", "y", "sh"]], on=k, suffixes=("", "_n"), validate="1:1"); assert len(G) == len(pool(A)) == len(pool(B)) and np.allclose(G.y, G.y_n), "the two arms grade different men"
    G["dm"], G["dc"] = (G.said_n - G.y).abs() - (G.said - G.y).abs(), (G.av_n - G.sh) ** 2 - (G.av - G.sh) ** 2; assert all((g.dm != 0).mean() > .9 for _, g in G.groupby("position")), "a position didn't change"; o = {}
    for nm, ys in ((f"{GRADED[0]}-{GRADED[-1]}", GRADED), (f"the last {len(LATE)}, {LATE[0]}-{LATE[-1]}", LATE)):
        g = G[G.season.isin(ys)]; W = g.assign(n=1.).groupby("pid")[["dm", "dc", "n"]].sum().values; v = W[np.random.default_rng(83).integers(0, len(W), (3000, len(W)))].sum(1); r = [np.percentile(v[:, i] / v[:, 2], [5, 95]) for i in (0, 1)]; by = g.groupby("season").dm.mean(); o[nm] = (g.dm.mean(), r[0][0])
        say(f"{nm}: {len(g)} player-cutoffs, {g.pid.nunique()} players, {len(by)} seasons\n  miss, PPR points a team game: from 2016 {(g.said - g.y).abs().mean():.4f}, from 2011 {(g.said_n - g.y).abs().mean():.4f}, difference {g.dm.mean():+.4f} [90% {r[0][0]:+.4f}, {r[0][1]:+.4f}] (point difference; range by players redrawn), lower in {(by < 0).sum()} of {len(by)}"
            f"\n  chance to play, mean squared gap: {((g.av - g.sh) ** 2).mean():.4f} and {((g.av_n - g.sh) ** 2).mean():.4f}, {g.dc.mean():+.5f} [90% {r[1][0]:+.5f}, {r[1][1]:+.5f}]")
    say("  by season " + " ".join(f"{s}:{x:+.4f}" for s, x in G.groupby("season").dm.mean().items()) + " | by position " + " ".join(f"{p} {x:+.4f}" for p, x in G.groupby("position").dm.mean().items())); a, b = o.values(); ok = verdict(a, b)
    say(f"-> {'LEARN FROM 2011: not shown worse' if ok else 'STAY AT 2016: learning from 2011 is worse'}"); return ok


def ready():
    git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True); s = git("status", "--porcelain", "--", *USED)
    return "" if s.returncode == 0 and not s.stdout.strip() and all(git("ls-files", "--error-unmatch", "--", x).returncode == 0 for x in USED) else "commit the plan and the code first"


def main():
    if len(sys.argv) != 4 or sys.argv[3] not in ("--trial", "--real"): sys.exit(__doc__)
    raw, out, trial = sys.argv[1], sys.argv[2], sys.argv[3] == "--trial"; t0 = time.time(); L = []; say = lambda s: (L.append(s), trial and print(s, flush=True)); last = 2025 if trial else 2026; os.makedirs(out, exist_ok=True)     # it is written to after a quarter of an hour of fits
    if not trial:
        from season_final import require_final, tell; from stamp import stamp
        if os.path.exists(TXT): sys.exit("out/run.txt is there already: this runs once")
        require_final(f"{raw}/games.csv", ("stats", "ep"))      # every game has its score, and stats_2026.csv and ep_2026.csv have both teams of every one of them
        (ready() and sys.exit(ready())); say(stamp(os.path.join(HERE, "lab.py")))
    else: say("TRIAL: 2 fits, results dealt among the men, 2026 left out. The numbers mean nothing")
    global GRADED, LATE
    if trial: GRADED, LATE = range(2019, 2026), range(2022, 2026)
    J = [(raw, a, S, trial) for a, (_, f) in ARMS.items() for S in range(f, last + 1)]; B = {a: {} for a in ARMS}
    with ProcessPoolExecutor(2) as ex:
        for a, S, b in ex.map(season, sorted(J, key=lambda j: -j[2])): B[a][S] = b; print(f"  {a} {S}: {len(b)} rows", flush=True)
    R = {a: finish(b) for a, b in B.items()}
    compare(R["2016"], R["2011"], say); say(f"({time.time() - t0:.0f} seconds)"); f = os.path.join(out, "trial.txt") if trial else TXT; (open(f, "w").write("\n".join(L) + "\n") if trial else tell(f, L))
    for a in R: R[a].to_pickle(os.path.join(out, f"{'trial' if trial else 'real'}_{a}.pkl"))      # after the printout: before it, a run that stopped left its answer here with no mark that it had been read


if __name__ == "__main__": main()
