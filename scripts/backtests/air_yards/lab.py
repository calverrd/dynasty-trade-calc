#!/usr/bin/env python3
"""Rookies 2.0 at WR: do a rookie's air yards say more about Years 2-4? (PLAN.md, filed with this file before any score.) Classes 2011-2023 only; 2026 is never read.
usage: BASE=<checkout of rookies-whats-next> RAW_DIR=<stats_YYYY.csv> OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 lab.py {check|score}. GUIDE_A=<csv: yr, pos, name, y2> adds the head to head (paid scores: totals only)
  check   coverage, parity with the branch's filed odds, made-up inputs. Scores no air yards
  score   the one test, once -> out/run.txt"""
import multiprocessing as mp, os, pickle, sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
MODE = sys.argv[1] if len(sys.argv) > 1 else ""; sys.argv = ["lab.py"]; HERE = os.path.dirname(os.path.abspath(__file__)); BASE, RAW = (os.path.expanduser(os.environ[k]) for k in ("BASE", "RAW_DIR"))
import numpy as np, pandas as pd
from scipy.optimize import minimize
sys.path.insert(0, os.path.join(BASE, "scripts/backtests/rookies_v2")); import ahead as A, forms as F, nextup as N   # noqa: E402  the new tab's own code
INS = {"ashare": 1, "aypg": 1}; ALSO = {"wopr": 1, "racr": 1, "adot": 1}      # the test; and, each alone, reported with no verdict
K_TEAM, K_GAME, K_OWN = 1000, 4, 300      # team air yards, games, own air yards of the average mixed in: about four games of each. Hand-set (NUMBERS N250)
TAU, SIZE, DEALS = .3, .01, 200      # rookies_v4's hold on a push (N243); one more pair in 100 right (N247); shuffles (N250)
CL = list(range(2011, 2024)); L = []; say = lambda s="": (print(s, flush=True), L.append(str(s)))


def air(R):
    """each receiver's rookie regular season, from the games he has a stat line in: his air yards, his team's, targets, yards, games"""
    o = []
    for y in CL:
        s = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "week", "season_type", "team", "targets", "receiving_yards", "receiving_air_yards"]); s = s[s.season_type == "REG"].drop_duplicates(["player_id", "week"]).fillna(0); g = s.groupby(["week", "team"]); s["ta"], s["tt"] = g.receiving_air_yards.transform("sum"), g.targets.transform("sum")
        q = s[s.player_id.isin(R.gsis[R.yr == y])].groupby("player_id"); o.append(q[["receiving_air_yards", "ta", "tt", "targets", "receiving_yards"]].sum().assign(g=q.size(), yr=y))
    return R[["yr", "gsis"]].merge(pd.concat(o).reset_index().rename(columns={"player_id": "gsis", "receiving_air_yards": "ay", "receiving_yards": "ry"}), on=["yr", "gsis"], how="left").fillna(0)


def column(c, V, tr):
    r = lambda a, b, k: np.where(V[b] > 0, (V[a] + k * V[a][tr].sum() / max(V[b][tr].sum(), 1e-9)) / (V[b] + k), np.nan)
    if c == "ashare": return r("ay", "ta", K_TEAM)
    if c == "aypg": return r("ay", "g", K_GAME)
    if c == "wopr": return 1.5 * r("targets", "tt", 130) + .7 * r("ay", "ta", K_TEAM)
    if c == "racr": return np.where(V.ay > 0, r("ry", "ay", K_OWN), np.nan)
    if c == "adot": return r("ay", "targets", 30)
    return V[c].values.astype(float)      # a made-up input


def beyond(X, B, tr, sign):
    """what an input says that draft-day odds and points a game don't, in the training rookies' standard deviations (rookies_v4's rule)"""
    B = np.column_stack([np.ones(len(B)), B]); o = np.zeros(X.shape)
    for j in range(X.shape[1]): x = X[:, j]; k = ~np.isnan(x); t = tr & k; e = x - B @ np.linalg.lstsq(B[t], x[t], rcond=None)[0]; o[:, j] = np.where(k, sign[j] * e / (e[t].std() + 1e-12), 0)
    return np.clip(o, -3, 3)


def fit(Q, G, Y):
    q = F.lgt(Q)
    def f(b): z = q + (G @ b)[:, None]; return (np.logaddexp(0, z) - Y * z).mean(1).sum() + (b ** 2).sum() / (2 * TAU ** 2), G.T @ (F.sig(z) - Y).mean(1) + b / TAU ** 2
    return minimize(f, np.zeros(G.shape[1]), jac=True, bounds=[(0, None)] * G.shape[1], method="L-BFGS-B").x


def inner(job):
    """the new tab's season-end odds for class j by fits without j or c (c == j: just without it)"""
    c, j = job; Z = A.SET["WR"]; D = Z["D"]; f, _, _ = A.learn(D, Z["prior"][c], Z["var"], Z["learn"], Z["yr"], Z["S"], tuple({c, j})); q = (Z["yr"][D.i.values] == j) & (D.k.values == F.FINAL); return c, j, f(D[q], Z["prior"][c])


def setup():
    F.SPEC = {"WR": F.SPEC["WR"]}; A.setup(); Z = A.SET["WR"]; n = len(Z["yr"]); path = os.path.join(os.environ.get("TMPDIR", "/tmp"), "air_inner.pkl")      # only the slow part is kept between runs, and only on this machine
    if os.path.exists(path): I = pickle.load(open(path, "rb"))
    else:
        with mp.get_context("fork").Pool(6) as o: r = o.map(inner, [(c, j) for c in CL for j in CL], chunksize=4)
        I = {c: np.full((n, 6), np.nan) for c in CL}; [I[c].__setitem__(Z["yr"] == j, q) for c, j, q in r]; pickle.dump(I, open(path, "wb"))
    D = Z["D"]; E = D[D.k == F.FINAL].sort_values("i"); assert (E.i.values == np.arange(n)).all(); T = np.vstack([I[c][Z["yr"] == c] for c in CL]); assert (np.diff(Z["yr"]) >= 0).all()
    R = Z["R"]; v = Z["learn"]; return dict(R=R, yr=Z["yr"], In=I, T=T, prior=Z["prior"], ppg=E.pts.values / np.maximum(E.n.values, 1), n=E.n.values, V=air(R), v=v, Y=(np.nan_to_num(v)[:, None] >= np.array(Z["S"]["rungs"]) - 1e-9) * 1.0, real=Z["real"], use=E.n.values >= 2, rungs=Z["S"]["rungs"])


def new(U, ins, deal=None):
    P, bs = U["T"].copy(), []
    for c in CL:
        te = U["yr"] == c; tr = ~te & U["use"] & ~np.isnan(U["v"]); G = beyond(np.column_stack([column(s, U["V"], tr) for s in ins]), np.column_stack([U["prior"][c], U["ppg"]]), tr, list(ins.values()))
        if deal is not None: i = np.flatnonzero(U["use"]); G[i] = G[i][deal]
        b = fit(U["In"][c][tr], G[tr], U["Y"][tr]); bs.append(b); P[te] = F.sig(F.lgt(U["T"][te]) + (G[te] @ b)[:, None])
    return P, np.array(bs)


pts = lambda U, P: P @ np.r_[U["rungs"][0], np.diff(U["rungs"])]      # the points the six marks add up to, as ahead.py orders
def read(U, P, al=.025):
    a, b = (N.pairs(pts(U, q), U["real"], U["yr"], U["use"]) for q in (P, U["T"])); c = sorted(a); d = np.array([a[k][0] - b[k][0] for k in c]); w = np.array([a[k][1] for k in c]); i = np.random.default_rng(11).integers(0, len(c), (20000, len(c))); g = d[i].sum(1) / w[i].sum(1)
    k = U["use"] & ~np.isnan(U["v"]); e = (F.ll(U["Y"], P) - F.ll(U["Y"], U["T"]))[k]; lo, hi = F.boot(e.mean(1), U["yr"][k]); h = U["rungs"].index(14); return dict(was=sum(b[x][0] for x in c) / w.sum(), now=sum(a[x][0] for x in c) / w.sum(), d=d.sum() / w.sum(), lo=np.quantile(g, al), hi=np.quantile(g, 1 - al), up=int((d > 1e-12).sum()), e=e.mean(), elo=lo, ehi=hi, h=e[:, h].mean())
rules = lambda z: {"1 at least 1 more pair in 100 right": z["d"] >= SIZE, "2 the 95% range is above 0": z["lo"] > 0, "3 better in at least 7 of 13 classes": z["up"] >= 7, "4 the odds' error over six marks is no higher": z["e"] <= 0}
line = lambda z: f"pairs right {z['was']:.1%} -> {z['now']:.1%}, {z['d']:+.2%} [95% {z['lo']:+.2%}, {z['hi']:+.2%}], better in {z['up']} of 13; error over six marks {z['e']:+.4f} [90% {z['elo']:+.4f}, {z['ehi']:+.4f}], at 14+ {z['h']:+.4f}"


def planted(job):
    w, sd = job; U = dict(UU); r = np.random.default_rng(500 + sd); U["V"] = U["V"].assign(fake=U["real"] * (w > 0) + r.normal(size=len(U["real"])) * (w or 1)); z = read(U, new(U, {"fake": 1})[0]); return z["d"], all(rules(z).values())
def dealt(s): i = int(UU["use"].sum()); return read(UU, new(UU, INS, np.random.default_rng(s).permutation(i))[0])["d"]


def main():
    global UU; UU = U = setup(); u = U["use"]; say(f"# Rookies 2.0, WR, air yards; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; {MODE}; classes 2011-2023 (13), each held out; {int(u.sum())} receivers with 2+ games of {len(u)} drafted; season end; order graded on the best two of Years 2-4 (2023: Years 2-3), odds on classes to 2022")
    if MODE == "check":
        f = pd.read_csv(os.path.join(BASE, "scripts/backtests/rookies_v2/wr_ahead.csv")); g = np.abs(f[[f"e_{r}" for r in U["rungs"]]].values - 100 * U["T"]).max(); say(f"today's odds against the branch's filed file: largest gap {g:.4f} points"); assert g < 1e-3
        for s in {**INS, **ALSO}: x = column(s, U["V"], u); k = u & ~np.isnan(x); i = np.argsort(-np.where(k, x, -9))[:4]; say(f"  {s}: known {k.sum() / u.sum():.0%}, average {x[k].mean():.3f}, sd {x[k].std():.3f}, with his points {np.corrcoef(U['ppg'][k], x[k])[0, 1]:+.2f}, with draft-day odds {np.corrcoef(U['prior'][2023][k], x[k])[0, 1]:+.2f}; top: " + ", ".join(f"{U['R']['name'].values[q]} {x[q]:.2f}" for q in i))
        z = read(U, U["T"]); assert z["d"] == 0 and z["e"] == 0; J = [(w, s) for w in (0, 4, 8, 16) for s in range(20)]
        with mp.get_context("fork").Pool(6) as o: O = dict(zip(J, o.map(planted, J)))
        for w in (0, 4, 8, 16): say(f"  made-up input, {'noise only' if not w else f'his real future + noise {w}'}: {np.mean([O[(w, s)][0] for s in range(20)]):+.2%} pairs on average, passes {sum(O[(w, s)][1] for s in range(20))} of 20")
        open(os.path.join(HERE, "out", "check.txt"), "w").write("\n".join(L) + "\n"); return
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "it has been run: one run only"
    P, b = new(U, INS); z = read(U, P)
    with mp.get_context("fork").Pool(6) as o: g = np.array(o.map(dealt, range(DEALS)))
    luck = (1 + (g >= z["d"]).sum()) / (1 + DEALS); v = {**rules(z), "5 beats dealt-out air yards (5% or less)": luck <= .05}; say("\nTHE TEST, share of team air yards and air yards a game together: " + line(z)); say(f"  push a standard deviation, log-odds, average of 13 fits: " + ", ".join(f"{s} {x:.2f}" for s, x in zip(INS, b.mean(0))) + f"; dealt-out air yards do as well {luck:.0%} of the time"); [say(f"  rule {n}: {'holds' if o else 'FAILS'}") for n, o in v.items()]; say("  => " + ("PASSES" if all(v.values()) else "DOES NOT PASS"))
    say("\nEach alone, no verdict"); [say(f"  {s}: " + line(read(U, new(U, {s: 1})[0]))) for s in {**INS, **ALSO}]; say("  adot, pushing the other way: " + line(read(U, new(U, {"adot": -1})[0])))
    if os.environ.get("GUIDE_A"):
        key = lambda s: s.str.lower().str.replace(r"[^a-z ]", "", regex=True).str.replace(r" (jr|sr|ii|iii|iv)$", "", regex=True).str.strip(); h = pd.read_csv(os.path.expanduser(os.environ["GUIDE_A"])); h = h[(h.pos == "WR") & h.yr.isin([2022, 2023])]; d = pd.DataFrame(dict(yr=U["yr"], k=key(U["R"]["name"]), tab=pts(U, U["T"]), new=pts(U, P), ppg=U["ppg"], real=U["real"]))[u]; x = h.assign(k=key(h["name"])).merge(d, on=["yr", "k"]); s = lambda c: (lambda o: sum(a for a, _ in o.values()) / sum(b for _, b in o.values()))(N.pairs(x[c].values, x.real.values, x.yr.values, np.ones(len(x), bool))); say(f"\nBeside guide A's Year 2 model, {len(x)} receivers of 2022 and 2023 he scored, no verdict: his {s('y2'):.1%} of pairs, the tab {s('tab'):.1%}, with air yards {s('new'):.1%}, points a game alone {s('ppg'):.1%}")
    open(out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "score") else sys.exit(__doc__)
