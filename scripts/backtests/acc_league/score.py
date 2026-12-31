"""J98, tests 1 and 3, step 3: did the chances come true? PLAN.md has the rules.
  python score.py LEAGUES.json SIM.json --shuffle SEED   outcomes dealt among each league's teams: nothing should pass
  python score.py LEAGUES.json SIM.json --plant SEED     outcomes drawn from the page's own chances: it should look right (test 3: the stand-in's order made true)
  python score.py LEAGUES.json SIM.json --real           the one real run: writes out/chances.txt"""
import json, os, subprocess, sys
import numpy as np, pandas as pd
from scipy.stats import rankdata, t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); K = 8; LINE = .06; NEED = 7; out_ = []      # K: range looks that share the 5% (all of J98); LINE: how far a band may miss, league_live's rule; NEED: seasons of 9 (three quarters)
def say(s=""): print(s); out_.append(s)
COL = "id c v i w pf mpf po last lastmx po0 last0 lastmx0 nW cW nL cL nA cA nW0 cW0 nL0 cL0 nA0 cA0".split()


def truth(L):
    """what happened: final order (wins, then points), who made the top 6, who had the lowest Max PF among the rest, each week's winners"""
    p, b, r = np.array(L["pts"]), np.array(L["best"]), L["reg"]; won = np.zeros((12, r))
    for k, g in enumerate(L["sched"]):
        for a, z in g: won[a if p[a, k] > p[z, k] else z, k] = 1
    o = np.lexsort((-p[:, :r].sum(1), -won.sum(1))); place = np.empty(12, int); place[o] = np.arange(1, 13); mx = b[:, :r].sum(1); mx = np.where(place <= 6, np.inf, mx); return dict(place=place, po=place <= 6, last=place == 12, lastmx=np.arange(12) == np.argmin(mx), won=won)


def frame(LG, sim, mode, seed):
    g = np.random.default_rng(seed); X = pd.DataFrame(sim, columns=COL); by = {L["id"]: L for L in LG}; T = {}
    for L in LG: t = truth(L); q = g.permutation(12) if mode == "shuffle" else np.arange(12); T[L["id"]] = {k: v[q] for k, v in t.items()}
    X["y"] = [by[i]["y"] for i in X.id]; pick = lambda k: np.array([T[a][k][b] for a, b in zip(X.id, X.i)])
    X["final"] = pick("place"); X["Ypo"], X["Ylast"], X["Ylastmx"] = pick("po").astype(float), pick("last").astype(float), pick("lastmx").astype(float); X["Ywin"] = [T[a]["won"][b, c] for a, b, c in zip(X.id, X.i, X.c)]; X["Yout"] = [float(T[a]["won"][b, c:].all()) for a, b, c in zip(X.id, X.i, X.c)]
    X["place"] = X.assign(z=X.w * 1e5 + X.pf).groupby(["id", "c", "v"]).z.rank(ascending=False).astype(int); X["placemx"] = X.groupby(["id", "c", "v"]).mpf.rank(ascending=True).astype(int); X["left"] = [by[i]["reg"] - c for i, c in zip(X.id, X.c)]
    if mode == "plant":      # one world a league and cutoff, the same for both versions' rows only by chance: each version is graded on its own draws
        X["Ywin"] = (g.random(len(X)) < X.nW / 2000).astype(float); X["Yout"] = ((g.random(len(X)) < X.nA / X.nW.clip(1)) & (X.Ywin == 1)).astype(float)
        X["Ypo"] = (g.random(len(X)) < np.where(X.Yout == 1, X.cA / X.nA.clip(1), np.where(X.Ywin == 1, (X.cW - X.cA) / (X.nW - X.nA).clip(1), X.cL / X.nL.clip(1)))).astype(float); X["final"] = 0
        for y, p in (("Ylast", "last"), ("Ylastmx", "lastmx")): X[y] = 0.; j = [g.choice(q.index, p=q[p] / q[p].sum()) for _, q in X.groupby(["id", "c", "v"])]; X.loc[j, y] = 1.
    return X


def others(X, keys, y):
    """the simple read: how often a team in that spot ended there, from the other eight seasons (two rows of the average added)"""
    a = X.groupby([*keys, "y"])[y].agg(["sum", "size"]); t = a.groupby(level=list(range(len(keys)))).sum(); r = X[[*keys, "y"]].merge(a.reset_index(), on=[*keys, "y"], how="left").merge(t.reset_index(), on=keys, suffixes=("", "_t")); m = X[y].mean(); return ((r["sum_t"] - r["sum"] + 2 * m) / (r["size_t"] - r["size"] + 2)).values


def bands(p, y, cuts=(0, .05, .2, .4, .6, .8, 1.0001)):
    o = [(p[z].mean(), y[z].mean(), int(z.sum())) for a, b in zip(cuts, cuts[1:]) for z in [(p >= a) & (p < b)] if z.sum()]; return o, all(abs(a - b) <= LINE for a, b, n in o if n >= 100)
show = lambda o: "; ".join(f"said {a:.0%} got {b:.0%} ({n})" for a, b, n in o)


def lead(d, y):
    """a mean lead by season: mean, low end (one-sided, 5% over K), the plain 90% range, seasons ahead"""
    s = pd.Series(np.asarray(d, float)).groupby(np.asarray(y)).mean(); n, m, se = len(s), s.mean(), s.std(ddof=1) / len(s) ** .5; return dict(m=m, lo=m - T_.ppf(1 - .05 / K, n - 1) * se, a=m - T_.ppf(.95, n - 1) * se, b=m + T_.ppf(.95, n - 1) * se, up=int((s > 0).sum()), n=n, by=s)


def look(nm, p, y, simple, yr):
    """one number: bands, and squared error against each simple read"""
    o, cal = bands(p, y); say(f"  {nm}: {len(y):,} rows, happened {y.mean():.1%}; {show(o)}; bands {'within 6 points' if cal else 'OFF by more than 6 points'}"); ok = cal
    for s, q in simple.items(): L = lead((q - y) ** 2 - (p - y) ** 2, yr); w = L["lo"] > 0 and L["up"] >= NEED; ok &= w; say(f"    error {np.mean((p - y) ** 2):.4f} against {np.mean((q - y) ** 2):.4f} for {s}: better by {100 * L['m'] / np.mean((q - y) ** 2):+.1f}% ({L['m']:+.4f} [90% {L['a']:+.4f}, {L['b']:+.4f}], strict low end {L['lo']:+.4f}), {L['up']} of {L['n']} seasons{'' if w else '  <- not shown'}")
    return ok, cal


def chances(X):
    R = {}
    for v, vn in (("W", "with the Win Now stand-in"), ("N", "without Win Now")):
        Q = X[X.v == v].reset_index(drop=True); y = Q.y.values; say(f"\n{vn}: {Q.id.nunique()} leagues, {Q.y.nunique()} seasons, after Weeks {', '.join(map(str, sorted(Q.c.unique())))}")
        R[("worst record", v)] = look("Worst record %", Q["last"].values / 100, Q.Ylast.values, {"the standings and points so far, every team equal from here": Q.last0.values / 100, "his place today (other seasons' rate)": others(Q, ["c", "place"], "Ylast")}, y)
        R[("lowest Max PF", v)] = look("Lowest Max PF %", Q.lastmx.values / 100, Q.Ylastmx.values, {"Max PF and standings so far, every team equal from here": Q.lastmx0.values / 100, "his place by Max PF today (other seasons' rate)": others(Q, ["c", "placemx"], "Ylastmx")}, y)
        on = Q[(Q.po.round() >= 5) & (Q.po.round() <= 95)].reset_index(drop=True); win = on.Ywin.values == 1; p = np.where(win, on.cW / on.nW.clip(1), on.cL / on.nL.clip(1)); p0 = np.where(win, on.cW0 / on.nW0.clip(1), on.cL0 / on.nL0.clip(1)); keep = np.where(win, on.nW, on.nL) >= 20; Z = on.assign(p=p, p0=p0, pt=others(on, ["c", "place", "Ywin"], "Ypo"))[keep].reset_index(drop=True)
        R[("win / loss", v)] = look("Win Wk -> / loss -> (the one that happened)", Z.p.values, Z.Ypo.values, {"the same split with every team equal": Z.p0.values, "his place today and the result (other seasons' rate)": Z.pt.values, "his playoff % as it stood, no split": Z.po.values / 100}, Z.y.values)
        A = on[(on.Yout == 1) & (on.nA >= 20) & (on.left > 1)].reset_index(drop=True); say(f"  win out: {len(A)} team-weeks really won out ({A.groupby(['id', 'i']).ngroups} teams); said {(A.cA / A.nA).mean():.1%}, made it {A.Ypo.mean():.1%}; {show(bands((A.cA / A.nA).values, A.Ypo.values)[0])}")
        z = bool(bands((A.cA / A.nA).values, A.Ypo.values)[1] and abs((A.cA / A.nA).mean() - A.Ypo.mean()) <= LINE); R[("win out", v)] = (z, z)
        Z["sw"] = Z.cW / Z.nW.clip(1) - Z.cL / Z.nL.clip(1); ok = True; tx = []
        for a, b in ((0, .1), (.1, .25), (.25, 1.01)):
            z = Z[(Z.sw >= a) & (Z.sw < b)]; w = z.Ywin == 1; said, got = z.p[w].mean() - z.p[~w].mean(), z.Ypo[w].mean() - z.Ypo[~w].mean(); tx.append(f"{a:.0%} to {min(b, 1):.0%} ({len(z):,}): winners less losers said {said:+.1%}, got {got:+.1%}"); ok &= len(z) < 100 or abs(said - got) <= LINE
        say(f"  Playoff swing by size: {'; '.join(tx)}; {'within 6 points' if ok else 'OFF by more than 6 points'}"); R[("swing", v)] = (ok, ok)
        if Q.final.max() == 0: continue      # planted outcomes have no final table
        bub = Q[Q.po.between(25, 75)]; Q["third"] = (Q.final - 1) // 4; say(f"  the Bubble flag (25-75%): {len(bub) / len(Q):.0%} of team-weeks; by where the team finished: top four {Q[Q.third == 0].po.between(25, 75).mean():.0%}, middle four {Q[Q.third == 1].po.between(25, 75).mean():.0%}, bottom four {Q[Q.third == 2].po.between(25, 75).mean():.0%} (what test 2 leans on)")
    return R


def rho(a, b): return float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])
def winnow(LG, X, mode, seed):
    """test 3: which order of the teams goes with the points they score from the next week through Week 17"""
    g = np.random.default_rng(seed + 1); F = {"points so far": lambda L, c: np.array(L["pts"])[:, :c].sum(1), "Win Now stand-in": lambda L, c: np.array(L["wn"][str(c)]), "Max PF so far": lambda L, c: np.array(L["best"])[:, :c].sum(1), "record so far": lambda L, c: (lambda w: w * 1e5 + np.array(L["pts"])[:, :c].sum(1))(np.array([[1. if t == (a if L["pts"][a][k] > L["pts"][b][k] else b) else 0. for t in range(12)] for k in range(c) for a, b in L["sched"][k]]).sum(0))}; r = []
    for L in LG:
        q = g.permutation(12) if mode == "shuffle" else np.arange(12)
        for c in (4, 6, 8, 10, 12): fut = np.array(L["pts"])[:, c:].sum(1)[q] if mode != "plant" else F["Win Now stand-in"](L, c) + g.normal(0, np.std(F["Win Now stand-in"](L, c)), 12); r.append(dict(y=L["y"], c=c, **{n: rho(f(L, c), fut) for n, f in F.items()}))
    r = pd.DataFrame(r); say(f"\nTEST 3. Rank match with points scored from the next week through Week 17, {len(LG)} leagues, 5 cutoffs: " + ", ".join(f"{n} {r.groupby('y')[n].mean().mean():.3f}" for n in F)); say("  by cutoff (points so far / stand-in): " + "; ".join(f"Week {c} {q['points so far'].mean():.2f} / {q['Win Now stand-in'].mean():.2f}" for c, q in r.groupby("c")))
    L = lead(r["Win Now stand-in"] - r["points so far"], r.y); ok = L["lo"] > 0 and L["up"] >= NEED; say(f"  stand-in over points so far: {L['m']:+.3f} [90% {L['a']:+.3f}, {L['b']:+.3f}], strict low end {L['lo']:+.3f}, {L['up']} of {L['n']} seasons ({', '.join(f'{y} {x:+.2f}' for y, x in L['by'].items())}) => {'PASSES' if ok else 'not shown'}"); return ok


def main():
    a = sys.argv[1:]; mode = a[2][2:]; seed = int(a[3]) if len(a) > 3 else 0; assert mode in ("shuffle", "plant", "real"); f = os.path.join(HERE, "out", "chances.txt"); git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True).stdout.strip()
    if mode == "real" and (os.path.exists(f) or git("status", "--porcelain", "--", ".")): sys.exit("the real run is made once, from committed code")
    LG = json.load(open(a[0])); X = frame(LG, json.load(open(a[1])), mode, seed); assert max(L["y"] for L in LG) <= 2023
    say(f"J98 tests 1 and 3, commit {git('log', '-1', '--format=%h')}; {dict(shuffle='OUTCOMES DEALT AMONG THE TEAMS', plant='OUTCOMES DRAWN FROM THE PAGE\'S OWN CHANCES', real='real outcomes')[mode]}; made-up 12-team leagues, real players' points, seasons 2015-2023"); R = chances(X); w = winnow(LG, X, mode, seed); say("\nAS FILED (decided with the stand-in, as the page has Win Now; without it the bands still have to hold):")
    for n in ("worst record", "lowest Max PF", "win / loss", "win out", "swing"): say(f"  {n}: {'PASSES' if R[(n, 'W')][0] and R[(n, 'N')][1] else 'DOES NOT PASS'} (with the stand-in: {'passes' if R[(n, 'W')][0] else 'fails'}; bands without it: {'hold' if R[(n, 'N')][1] else 'off'})")
    say(f"  Win Now's rank over points so far: {'PASSES' if w else 'NOT SHOWN'}")
    if mode == "real": open(f, "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
