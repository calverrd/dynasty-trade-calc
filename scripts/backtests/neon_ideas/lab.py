#!/usr/bin/env python3
"""Three ideas from Gemini Neon on the Prospects 2.0 model (PLAN.md, filed with this file before any is scored). Classes 2011-2023, each held out; no 2024+ result is read. The analysts' lab does the fitting and grading.
usage: WORK=<folder with draft_picks.csv> OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 lab.py {check|score}      check: scrambled results and a planted input; score: once -> out/run.txt, out/odds_{WR,RB}.csv"""
import importlib.util, os, sys; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[1] if len(sys.argv) > 1 else ""; sys.argv = ["lab.py"]
s = importlib.util.spec_from_file_location("an_lab", os.path.join(HERE, "..", "analysts", "lab.py")); A = importlib.util.module_from_spec(s); sys.modules["an_lab"] = A; s.loader.exec_module(A)
import numpy as np, pandas as pd; say, P2 = A.say, A.P2
REC = {"WR": dict(august=["price", "listed"], trade_up=["up1"], punt=["punt"]), "RB": dict(august=["price", "listed"])}


def setup(pos, scramble=None):
    base = A.P2.Pos(pos, A.LV, A.ROOT, A.DP); J = base.D[["yr", "pick"]].merge(pd.read_csv(os.path.join(HERE, "out", f"inputs_{pos}.csv")).drop(columns="name"), on=["yr", "pick"], how="left", validate="1:1"); base.E = {c: J[c].values.astype(float) for c in J if c not in ("yr", "pick")}; assert J.loc[base.new, "price"].notna().all()
    if scramble is not None:
        r = np.random.default_rng(scramble); p = np.arange(base.n); [p.__setitem__(np.where(base.yr == c)[0], r.permutation(np.where(base.yr == c)[0])) for c in np.unique(base.yr)]; base.best = base.best[p]; base.D["best_two"] = base.best
    return base


def held(s, E, forward=False):
    O = {n: np.full((s.n, len(s.ALL)), np.nan) for n in ["tab"] + list(REC[s.pos])}
    for c in (range(P2.FORWARD, 2024) if forward else A.CL):
        te = s.yr == c; tr = s.new & ((s.yr < c) if forward else ~te); O["tab"][te] = s.fit(("add", []), tr, te, s.ALL)
        for n, cols in REC[s.pos].items(): O[n][te] = np.minimum.accumulate(s.fit(("add", cols), tr, te, s.ALL, E), 1)
    return O


A.held, A.new_names = held, lambda p: list(REC[p])      # the grader, the deals and the seven rules are the analysts' lab's


def side(s, O):
    """no verdict: the August price without 2011 (its list runs a day into the season) and 2012 (a thin list), and by whether he was on the list"""
    B, N = A.loss(s, O["tab"]).mean(1), A.loss(s, O["august"]).mean(1); d = N - B; m = s.new; f = lambda k: f"{d[k].mean():+.4f} ({int(k.sum())})"; on = s.E["listed"] == 1
    say(f"  {s.pos}, August price, no verdict: without 2011 and 2012 {f(m & (s.yr > 2012))}; on the list {f(m & on)}; Rounds 1-2 and not on it {f(m & ~on & (s.D.rd.values <= 2))}; later and not on it {f(m & ~on & (s.D.rd.values > 2))}")


def main():
    say(f"# Neon's ideas on the Prospects 2.0 model; {MODE}; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; drafted players of 2011-2023 (13 classes), each class held out; best two of Years 1-3 averaged. Error: average log loss over the position's marks, new minus the tab's, below 0 is better")
    if MODE == "check":
        for p in REC:
            s = setup(p); say(f"\n{p}: the tab's own fit rebuilt, gap {s.gap:.0e}. RESULTS SCRAMBLED FROM HERE"); s = setup(p, 7); _, o = A.grade(s, 30); k = sum(v["ok"] for v in o.values()); s.E["price"] = s.best + np.random.default_rng(3).normal(0, 3, s.n); say("  with a planted input (the scrambled result + noise 3) in place of the August price:"); _, o = A.grade(s, 30); assert o["august"]["ok"], "the planted input didn't pass"; say(f"  scrambled results: {k} of {len(o)} pass; the planted input passes")
        open(os.path.join(HERE, "out", "check.txt"), "w").write("\n".join(A.L) + "\n"); return
    f = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(f), "it has been run: one run only"; assert not P2.git("-C", HERE, "status", "--porcelain", "--", "PLAN.md", "lab.py", "inputs.py", "out/inputs_WR.csv", "out/inputs_RB.csv", "../analysts/lab.py"), "commit PLAN.md, the code and the inputs first"; won = []
    for p in REC:
        s = setup(p); O, o = A.grade(s, 200); side(s, O); won += [f"{p} {n}" for n, v in o.items() if v["ok"]]; T = s.D[["yr", "pick", "name", "best_two"]].copy()
        for n in O: T[n], T[n + "_pts"] = 100 * O[n][:, s.ALL.index(s.head)], A.pts(s, O[n])
        T[s.new].round(3).to_csv(os.path.join(HERE, "out", f"odds_{p}.csv"), index=False)
    say("\npasses: " + (", ".join(won) or "none")); open(f, "w").write("\n".join(A.L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "score") else sys.exit(__doc__)
