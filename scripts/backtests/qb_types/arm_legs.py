"""J160, the owner's question after the result (Jan 1 2027; a description, not a test: nothing is picked from it): "pocket QBs have a harder time reaching high upside ... Konami ... too dependent on their legs. Scramble can sometimes
be the sweet spot", running enough for a floor and throwing better. Where each tag's points come from in the starts of Years 1 to 5, how well each throws, and who got to what. usage: python arm_legs.py; out/arm_legs.txt"""
import os, sys; sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab, numpy as np, pandas as pd
out = []
def say(s): print(s); out.append(s)
D, _ = lab.L.frame("QB"); A, lp, sh, y, yr = lab.men(D); t = lab.tag(sh); S, K = lab.weeks_read(); g = np.random.default_rng(160)
C = ["attempts", "passing_yards", "passing_tds", "passing_interceptions", "sacks_suffered", "passing_epa", "carries"]
R = pd.concat([pd.read_csv(f"{lab.RAW}/stats_{s}.csv", low_memory=False, usecols=["player_id", "season", "week", "season_type"] + C) for s in range(lab.FIRST, lab.SEEN + 1)]); R = R[R.season_type == "REG"].fillna(0).rename(columns={"player_id": "id", "carries": "runs"})
S = S.merge(R.drop(columns="season_type"), on=["id", "season", "week"], how="left").fillna(0); M = pd.DataFrame(dict(id=A.gsis, yr=A.yr, t=t, best=y, name=A.n)); S = S.merge(M, on="id"); S = S[S.season - S.yr < 5]; S["arm"] = S.pts - S.run
def men(x):
    q = x.groupby("id").agg(n=("pts", "size"), pts=("pts", "mean"), arm=("arm", "mean"), run=("run", "mean"), att=("attempts", "sum"), yds=("passing_yards", "sum"), td=("passing_tds", "sum"), pick=("passing_interceptions", "sum"), sk=("sacks_suffered", "sum"), epa=("passing_epa", "sum"))
    return q.assign(ya=(q.yds + 20 * q.td - 45 * q.pick) / q.att, ep=q.epa / (q.att + q.sk))
def show(nm, x):
    q = men(x); q = q[q.n >= lab.GAMES]; w = lambda c: f"{q[c].mean():.1f}" if c not in ("ep",) else f"{100 * q[c].mean():+.1f}"
    b = lambda c, k=1: np.percentile([k * q[c].values[i].mean() for i in g.integers(0, len(q), (2000, len(q)))], [5, 95]) if len(q) > 3 else [np.nan] * 2
    say(f"  {nm:34s} {len(q):3d} men, {int(q.n.sum()):4d} starts | {w('pts')} a start = {w('arm')} throwing [90% {b('arm')[0]:.1f}, {b('arm')[1]:.1f}] + {w('run')} running | adjusted yards a throw {w('ya')} [{b('ya')[0]:.1f}, {b('ya')[1]:.1f}] | worth of 100 dropbacks {w('ep')} points [{b('ep', 100)[0]:+.1f}, {b('ep', 100)[1]:+.1f}]")
say(f"{lab.stamp(lab.__file__) if hasattr(lab, 'stamp') else ''}\nClasses 2011-2023, 6-point passing touchdowns. Starts of Years 1 to 5, each man with {lab.GAMES}+ starts counted once")
for k in ("Konami", "Scramble", "Pocket"): show(k, S[S.t == k])
say("The same, by what he became (best season of Years 1-3)")
for k in ("Konami", "Scramble", "Pocket"):
    for nm, lo, hi in (("20+ men", 20, 99), ("16 to 20", 16, 20), ("under 16", 0, 16)): show(f"{k}, {nm}", S[(S.t == k) & (S.best >= lo) & (S.best < hi)])
P, _ = lab.graded(A, lab.forms(lp, sh)["today"]); j = lab.MARKS.index(20)
say("Who got there, men, by where he went (best season of Years 1-3); page = how many our odds said, each class held out")
for nm, lo, hi in (("picks 1-32", 1, 32), ("33-100", 33, 100), ("101 on", 101, 999), ("all", 1, 999)):
    for k in ("Konami", "Scramble", "Pocket"):
        m = (t == k) & (A.pick.values >= lo) & (A.pick.values <= hi); say(f"  {nm:11s} {k:9s} {int(m.sum()):3d} men | 16+ {int((y[m] >= 16).sum())} | 20+ {int((y[m] >= 20).sum())}, page {P[m, j].sum():.1f} | 24+ {int((y[m] >= 24).sum())}")
for k in ("Konami", "Scramble", "Pocket"): say(f"  {k} at 20+: " + ", ".join(f"{n} {b:.1f}" for n, b in sorted(zip(A.n[(t == k) & (y >= 20)], y[(t == k) & (y >= 20)]), key=lambda z: -z[1])))
open(os.path.join(lab.HERE, "out", "arm_legs.txt"), "w").write("\n".join(out) + "\n")
