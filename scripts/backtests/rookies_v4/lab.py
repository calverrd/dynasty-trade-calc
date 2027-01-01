#!/usr/bin/env python3
"""Rookies 2.0, one position at a time (PLAN.md, filed with this file before any score). Classes 2011-2023 only.
usage: rookies_v3/lab.py's environment (BASE, RAW_DIR, SLOTS, OMP_NUM_THREADS=1, VECLIB_MAXIMUM_THREADS=1); python3 lab.py {check|score}
  check   parity with what the tab shows, coverage of the inputs, and how big a made-up signal each position could prove. Scores no real input
  score   the four tests, once -> out/run.txt, out/odds.csv"""
import importlib.util, multiprocessing as mp, os, sys
import numpy as np, pandas as pd
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[1] if len(sys.argv) > 1 else ""; sys.argv = ["lab.py", ""]
_s = importlib.util.spec_from_file_location("v3lab", os.path.join(HERE, "..", "rookies_v3", "lab.py")); Z = importlib.util.module_from_spec(_s); _s.loader.exec_module(Z); F, RAW, FIN, POS = Z.F, Z.RAW, Z.F.FINAL, Z.POS
L = []; say = lambda s="": (print(s, flush=True), L.append(str(s))); CL = list(range(2011, 2024))
# each position's own inputs and the only direction each may push (+1 up, -1 down). Where each comes from: PLAN.md
OWN = {"WR": {"yprr": 1, "fdrr": 1, "slot": 1}, "RB": {"tgt": 1, "recyd": 1, "ryoe": 1, "slot": 1}, "TE": {"yprr": 1, "fdrr": 1, "age": -1, "slot": 1}, "QB": {"rush": 1, "sack": -1, "late": 1, "slot": 1}}
K_ROUTE, K_CARRY, K_DROP, K_GAME = 100, 50, 100, 4      # routes, carries, dropbacks, games of position average mixed into each rate. Hand-set (NUMBERS N243)
TAU = .3        # how far one standard deviation of an input is expected to move the log-odds; holds every push small. Hand-set on made-up signals only (N243)
SIZE, AL, DEALS = .005, .00625, 400     # the bar at the hit mark (rookies_v3's), 98.75% ranges for four tests, shuffles (N244)


def rates(p, R):
    """his rookie-year rates, from the games he has a stat line in; only his rookie season is read"""
    o = []; pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False, usecols=["gsis_id", "pfr_id"]).dropna().drop_duplicates("pfr_id").set_index("pfr_id").gsis_id
    for y in CL:
        s = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "week", "season_type", "team", "attempts", "sacks_suffered", "targets", "receiving_yards", "receiving_first_downs"]); s = s[s.season_type == "REG"].fillna(0); s["drop"] = s.attempts + s.sacks_suffered; s["tdrop"] = s.groupby(["week", "team"])["drop"].transform("sum"); s = s[s.player_id.isin(R.gsis[R.yr == y])].drop_duplicates(["player_id", "week"])
        e = pd.read_csv(f"{RAW}/ep_{y}.csv", low_memory=False, usecols=["player_id", "week", "rush_attempt", "rush_yards_gained", "rush_yards_gained_exp"]).dropna(subset=["player_id"]).drop_duplicates(["player_id", "week"]); s = s.merge(e, on=["player_id", "week"], how="left")
        if y >= 2013: n = pd.read_csv(f"{RAW}/snaps_{y}.csv", low_memory=False, usecols=["game_type", "week", "pfr_player_id", "offense_pct"]); n = n[n.game_type == "REG"].assign(player_id=lambda d: d.pfr_player_id.map(pl)).dropna(subset=["player_id"]).drop_duplicates(["player_id", "week"]); s = s.merge(n[["player_id", "week", "offense_pct"]], on=["player_id", "week"], how="left")
        else: s["offense_pct"] = np.nan        # snap counts start in 2013
        s["routes"] = s.tdrop * s.offense_pct; s["ryd_r"], s["fd_r"] = (s[c].where(s.routes.notna()) for c in ("receiving_yards", "receiving_first_downs")); s["ex"] = s.rush_yards_gained - s.rush_yards_gained_exp
        g = s.groupby("player_id"); t = g[["routes", "ryd_r", "fd_r", "targets", "receiving_yards", "rush_attempt", "ex", "drop", "sacks_suffered"]].sum(); t["g"] = g.size(); o.append(t.assign(yr=y))
    return R[["yr", "gsis"]].merge(pd.concat(o).reset_index().rename(columns={"player_id": "gsis"}), on=["yr", "gsis"], how="left").fillna(0)


def column(c, A, V, tr):
    """one input for every rookie; the position average mixed in is the training rookies' own. nan = not known, no push"""
    r = lambda a, b, k: np.where(V[b] > 0, (V[a] + k * V[a][tr].sum() / max(V[b][tr].sum(), 1e-9)) / (V[b] + k), np.nan)
    return {"yprr": lambda: r("ryd_r", "routes", K_ROUTE), "fdrr": lambda: r("fd_r", "routes", K_ROUTE), "tgt": lambda: r("targets", "g", K_GAME), "recyd": lambda: r("receiving_yards", "g", K_GAME), "ryoe": lambda: r("ex", "rush_attempt", K_CARRY), "rush": lambda: r("rush_attempt", "g", K_GAME), "sack": lambda: r("sacks_suffered", "drop", K_DROP),
            "slot": lambda: -np.log(A.pick.values.astype(float)), "age": lambda: A.age.values.astype(float), "late": lambda: A.late.values.astype(float), "fake": lambda: A.fake.values.astype(float)}[c]()


def beyond(X, B, tr, sign):
    """what each input says that draft-day odds and his points don't: the part left over from a straight line on them, in the training rookies' standard deviations, pointed the way it may push"""
    B = np.column_stack([np.ones(len(B)), B]); o = np.zeros(X.shape)
    for j in range(X.shape[1]): x = X[:, j]; k = ~np.isnan(x); t = tr & k; e = x - B @ np.linalg.lstsq(B[t], x[t], rcond=None)[0]; o[:, j] = np.where(k, sign[j] * e / (e[t].std() + 1e-12), 0)
    return np.clip(o, -3, 3)


def fit(Q, G, Y, tau=TAU):
    """the pushes: one number an input, never below 0, the same at every mark. Q today's odds, G the inputs, Y which marks he reached; a mark already settled (odds 0 or 1) is left alone"""
    ok = (Q > 0) & (Q < 1); q = F.lgt(Q); m = ok.sum(1).clip(1)[:, None]
    def f(b): z = q + (G @ b)[:, None]; e = F.sig(z) - Y; l = np.where(ok, np.logaddexp(0, z) - Y * z, 0); return (l / m).sum() + (b ** 2).sum() / (2 * tau ** 2), G.T @ (np.where(ok, e, 0) / m).sum(1) + b / tau ** 2
    return minimize(f, np.zeros(G.shape[1]), jac=True, bounds=[(0, None)] * G.shape[1], method="L-BFGS-B").x


push = lambda Q, G, b: np.where((Q > 0) & (Q < 1), F.sig(F.lgt(Q) + (G @ b)[:, None]), Q)


def shown_today(p, A, prior, yrs):
    """what the tab shows for each class in yrs, by fits on the other classes in yrs only. prior: one set of draft-day odds a class"""
    S = F.SPEC[p]; m = A[FIN].yr.isin(yrs).values; B = {k: v[v.yr.isin(yrs).values].reset_index(drop=True) for k, v in A.items()}; pr = {c: prior[c][m] for c in yrs}; out = np.full((len(m), 6), np.nan)
    if p in ("WR", "TE"): out[m] = Z.held(B[FIN], pr, lambda ex: F.paths(S), {})
    else:
        q = F.pooled(B, S, "hit", pr)[FIN]
        if p == "QB": q = np.where(B[FIN].y1.values[:, None] >= np.array(S["rungs"]) - 1e-9, np.where(np.isnan(q), np.nan, 1.0), q)
        out[m] = q
    return out


def setup(p):
    """today's odds for every rookie (each class held out), and for each graded class c, today's odds of the other twelve worked out without c"""
    R, W, prior = D0[p]; A = {k: Z.state(R, W, k, F.SPEC[p]) for k in (Z.KS if p in ("RB", "QB") else [FIN])}; a = A[FIN]; T = shown_today(p, A, prior, CL); In = {c: shown_today(p, A, {j: prior[c] for j in CL}, [j for j in CL if j != c]) for c in CL}
    base = {}
    for c in CL: B = a.assign(prior=prior[c]); m = (a.yr != c).values; x, y = F.shown(B[m], B, F.SPEC[p]); base[c] = np.column_stack([prior[c], y])
    return dict(a=a, T=T, In=In, base=base, V=rates(p, R), Y=(a.hit.values[:, None] >= np.array(F.SPEC[p]["rungs"]) - 1e-9) * 1.0, yr=a.yr.values, use=(a.gP >= 2).values & ~np.isnan(T[:, 0]))


def new(p, U, ins, deal=None, tau=TAU):
    """the new odds, each class by pushes fit without it. deal: a random order; the inputs' own part (beyond) is dealt to other rookies"""
    P, bs = U["T"].copy(), []
    for c in CL:
        te = U["yr"] == c; tr = ~te & U["use"]; X = np.column_stack([column(s, U["a"], U["V"], tr) for s in ins]); G = beyond(X, U["base"][c], tr, list(ins.values()))
        if deal is not None: i = np.flatnonzero(U["use"]); G = G.copy(); G[i] = G[i][deal]
        b = fit(U["In"][c][tr], G[tr], U["Y"][tr], tau); bs.append(b); P[te] = push(U["T"][te], G[te], b)
    return P, np.array(bs)


def loss(p, U, P):
    """per rookie with 2+ games: error at the hit mark, error averaged over the six marks"""
    j = F.SPEC[p]["rungs"].index(F.SPEC[p]["head"]); e = F.ll(U["Y"], P)[U["use"]]; return e[:, j], e.mean(1)


def read(p, U, P, B=None):
    B = U["T"] if B is None else B; (h1, l1), (h0, l0) = loss(p, U, P), loss(p, U, B); yr = U["yr"][U["use"]]; d, r = h1 - h0, l1 - l0; lo, hi = F.boot(d, yr, AL); rl, rh = F.boot(r, yr, AL); return dict(was=h0.mean(), now=h1.mean(), d=d.mean(), lo=lo, hi=hi, r=r.mean(), rl=rl, rh=rh, up=int((pd.Series(d).groupby(yr).sum() < 0).sum()), best=d[yr != pd.Series(d).groupby(yr).sum().idxmin()].mean())


def passes(z, luck): return {f"1 at least {SIZE} lower at the hit mark": z["d"] <= -SIZE, "2 the six marks together lower, range below 0": z["rh"] < 0, "3 better in more than half the classes": z["up"] > 6.5, "4 beats dealt-out inputs (p at most .0125)": luck <= .0125}


def deals(p, U, ins, n=DEALS, tau=TAU):
    r = np.random.default_rng(17); m = int(U["use"].sum()); return np.array([loss(p, U, new(p, U, ins, r.permutation(m), tau)[0])[1].mean() for _ in range(n)]) - loss(p, U, U["T"])[1].mean()


def planted(job):
    """a made-up input at one position: his Years 2-3 average plus noise. (what it takes off the hit mark, the six marks, whether rules 1-3 hold)"""
    p, w, sd, tau = job; U = dict(UU[p]); r = np.random.default_rng(900 + sd); a = U["a"]; v = a[["y2", "y3"]].max(axis=1) if F.SPEC[p]["kind"] == "one" else a.nx; U["a"] = a.assign(fake=(v + r.normal(size=len(a)) * w) if w else r.normal(size=len(a))); z = read(p, U, new(p, U, {"fake": 1}, tau=tau)[0]); return z["d"], z["r"], all(list(passes(z, 0).values()))


def test(p):
    U = UU[p]; P, b = new(p, U, OWN[p]); g = deals(p, U, OWN[p]); z = read(p, U, P); luck = (1 + (g <= z["r"]).sum()) / (1 + len(g)); return P, b, z, luck, {s: read(p, U, new(p, U, {s: OWN[p][s]})[0]) for s in OWN[p]}


def go(f, jobs, n=4):
    with mp.get_context("fork").Pool(n) as o: return o.map(f, jobs, chunksize=1)


def main():
    global D0, UU; D0 = Z.load(); UU = dict(zip(POS, go(setup, POS)))
    if MODE == "check":
        for p, want in zip(POS, (.1653, .2885, .2275, .3686)): g = loss(p, UU[p], UU[p]["T"])[0].mean(); say(f"{p}: today's tab {g:.4f} (rookies_v3 {want}), {int(UU[p]['use'].sum())} rookies with 2+ games"); assert abs(g - want) < 6e-5
        for p in POS:
            U = UU[p]; u = U["use"]; X = np.column_stack([column(s, U["a"], U["V"], u) for s in OWN[p]]); G = beyond(X, U["base"][2023], u, list(OWN[p].values())); say(f"{p}: " + "; ".join(f"{s} known {np.mean(~np.isnan(X[u, j])):.0%}, average {np.nanmean(X[u, j]):.3f}, sd {np.nanstd(X[u, j]):.3f}, with his points {np.corrcoef(U['base'][2023][u & ~np.isnan(X[:, j]), 1], X[u & ~np.isnan(X[:, j]), j])[0, 1]:+.2f}" for j, s in enumerate(OWN[p])))
            for s in ("yprr", "ryoe", "rush"):
                if s in OWN[p]: i = np.argsort(-np.nan_to_num(X[:, list(OWN[p]).index(s)] * u, nan=-9))[:5]; say(f"   top {s}: " + ", ".join(f"{U['a'].name.values[k]} {X[k, list(OWN[p]).index(s)]:.2f}" for k in i))
            P0 = push(U["T"], np.ones((len(u), 1)), np.zeros(1)); assert np.nanmax(np.abs(np.clip(P0, .001, .999) - np.clip(U["T"], .001, .999))) < 1e-9
        say("\nMade-up inputs, 12 tries each: what they take off the hit mark / the six marks, and how often rules 1-3 hold"); J = [(p, w, sd, t) for t in (.15, .3, .6) for p in POS for w in (0, 4, 8, 16) for sd in range(12)]; O = dict(zip(J, go(planted, J)))
        for t in (.15, .3, .6): say(f" push held to {t}"); [say(f"  {p}: " + "; ".join(("noise only" if not w else f"noise {w}") + f" {np.mean([O[(p, w, s, t)][0] for s in range(12)]):+.4f} / {np.mean([O[(p, w, s, t)][1] for s in range(12)]):+.4f}, {sum(O[(p, w, s, t)][2] for s in range(12))} of 12" for w in (0, 4, 8, 16))) for p in POS]
        open(os.path.join(HERE, "out", "check.txt"), "w").write("\n".join(L) + "\n"); return
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "it has been run: one run only"
    say(f"# Rookies 2.0, one position at a time; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; classes 2011-2023 (13), each held out; rookies with 2+ games; season end; log loss, lower is better; point differences; 98.75% ranges by redrawing classes; against what the tab shows today"); rows = []
    for p, (P, b, z, luck, one) in zip(POS, go(test, POS)):
        U = UU[p]; u = U["use"]; j = F.SPEC[p]["rungs"].index(F.SPEC[p]["head"]); v = passes(z, luck); say(f"\n## {p}: {int(u.sum())} rookies, {int(U['Y'][u, j].sum())} hits\n  all its inputs: hit mark {z['was']:.4f} -> {z['now']:.4f}, {z['d']:+.4f} [{z['lo']:+.4f}, {z['hi']:+.4f}], better in {z['up']} of 13 classes, without its best class {z['best']:+.4f}; six marks {z['r']:+.4f} [{z['rl']:+.4f}, {z['rh']:+.4f}]; dealt-out inputs do as well {luck:.1%} of the time")
        [say(f"  rule {n}: {'holds' if o else 'FAILS'}") for n, o in v.items()]; say("  => " + ("PASSES" if all(v.values()) else "DOES NOT PASS")); say("  push a standard deviation, log-odds, average of 13 fits: " + ", ".join(f"{s} {x:.2f}" for s, x in zip(OWN[p], b.mean(0)))); say("  each by itself, no verdict (hit mark / six marks / classes): " + "; ".join(f"{s} {q['d']:+.4f} / {q['r']:+.4f} / {q['up']}" for s, q in one.items()))
        rows.append(pd.DataFrame(dict(pos=p, name=U["a"].name.values, yr=U["yr"], games=U["a"].gP.values, hit=U["a"].hit.values, today=U["T"][:, j], new=P[:, j]))[u])
    pd.concat(rows).round(4).to_csv(os.path.join(HERE, "out", "odds.csv"), index=False); open(out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "score") else sys.exit(__doc__)
