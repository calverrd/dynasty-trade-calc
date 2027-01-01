#!/usr/bin/env python3
"""J136 (PLAN.md): kickers and D/ST, our number with ESPN's, Sleeper's and the experts' mixed in by weights learned on earlier seasons.
usage: RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab ESPN_DIR=~/more_raw/espn python3 lab.py {--check | --selftest [N] | --run}
--check: who has which number, no result read. --selftest: made-up results only. --run: once. Never reads 2026."""
import glob, os, sys
import numpy as np, pandas as pd
from scipy.optimize import nnls
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.path[:0] = [os.path.join(HERE, "..", "kdst_v2"), os.path.join(HERE, "..")]
from stamp import stamp                     # noqa: E402
from forms import LAB, KL, compare, line    # noqa: E402
SRC = ["es", "sl", "ec"]; OURS = dict(k="k2", d="live_d"); NAME = dict(k="Kickers", d="D/ST"); FIRST, YEARS = 2018, (2021, 2022, 2023, 2024, 2025)
ESPN_TEAM = {1: "ATL", 2: "BUF", 3: "CHI", 4: "CIN", 5: "CLE", 6: "DAL", 7: "DEN", 8: "DET", 9: "GB", 10: "TEN", 11: "IND", 12: "KC", 13: "LV", 14: "LA", 15: "MIA", 16: "MIN", 17: "NE", 18: "NO", 19: "NYG", 20: "NYJ", 21: "PHI", 22: "ARI", 23: "PIT", 24: "LAC", 25: "SF", 26: "SEA", 27: "TB", 28: "WAS", 29: "CAR", 30: "JAX", 33: "BAL", 34: "HOU"}


def espn():
    E = pd.concat([pd.read_csv(f, usecols=["season", "week", "pos", "team_id", "proj"]) for f in sorted(glob.glob(os.path.join(os.path.expanduser(os.environ["ESPN_DIR"]), "espn_proj_20*.csv.gz")))]); E = E[E.pos.isin(["K", "DST"]) & E.season.between(FIRST, 2025)]; E["tm"] = E.team_id.map(ESPN_TEAM).map(lambda t: KL.tk(t) if isinstance(t, str) else t); k = ["season", "week", "tm"]; E = E[E.tm.notna()]
    K = E[(E.pos == "K") & (E.proj > .5)].sort_values("proj").drop_duplicates(k, keep="last"); D = E[(E.pos == "DST") & (E.proj != 0)].drop_duplicates(k); return K[k + ["proj"]].rename(columns={"proj": "es_k"}).merge(D[k + ["proj"]].rename(columns={"proj": "es_d"}), on=k, how="outer")


def rows(p):
    T = pd.read_pickle(f"{LAB}/kd/mix.pkl"); T = T[T.season.between(FIRST, 2025) & (T.week <= 18)]; n = len(T); T = T.merge(espn(), on=["season", "week", "tm"], how="left"); assert len(T) == n
    T = T[T[p].notna() & T[OURS[p]].notna()].reset_index(drop=True); T["ours"] = T[OURS[p]]; T["y"] = T[p]; T["ec"] = -T[f"ec_{p}"]; T["es"] = T[f"es_{p}"]; T["sl"] = T[f"sl_{p}"]; return shape(T)


def shape(T):
    """each number as how far it is from the week's middle team, in the same size as ours; a team without one gets ours"""
    T = T.copy(); g = lambda c: T[c] - T.groupby(["season", "week"])[c].transform("mean"); T["o_"] = g("ours"); T["y_"] = g("y")
    for c in SRC: T[f"has_{c}"] = T[c].notna(); z = g(c); s = T.groupby("season").apply(lambda q: q.o_[q[c].notna()].std() / max(z[q.index][q[c].notna()].std(), 1e-9) if q[c].notna().sum() > 30 else 0.); T[f"{c}_"] = (z * T.season.map(s)).where(T[c].notna(), T.o_)
    return T


def walk(T):
    """each season by weights from the ones before it. `own`: ours with its own size learned the same way, so the mix isn't paid for being shrunk"""
    out = []
    for S in YEARS:
        tr, te = T[T.season < S], T[T.season == S].copy(); X = ["o_"] + [f"{c}_" for c in SRC]; w, _ = nnls(tr[X].values, tr.y_.values); b, _ = nnls(tr[["o_"]].values, tr.y_.values); m = te.ours - te.o_; te["new"] = m + te[X].values @ w; te["own"] = m + te.o_ * b[0]; te.attrs = {}; out.append(te); WTS[S] = (w, b[0])
    return pd.concat(out).reset_index(drop=True)
WTS = {}


def verdict(R, p, say=print):
    r = compare(R, "new", "own", "y"); say(line(f"{NAME[p]}", r)); ok = dict(closer=r["qhi"] < 0, seasons=r["qup"] >= 4, order=r["dp"] > 0); say("   weights (ours, ESPN, Sleeper, experts): " + "; ".join(f"{S} " + " ".join(f"{x:.2f}" for x in w) for S, (w, _) in WTS.items()) + "; ours by itself " + " ".join(f"{b:.2f}" for _, b in WTS.values()))
    say("   " + ", ".join(f"{a} {'yes' if b else 'NO'}" for a, b in ok.items())); return all(ok.values()), r


def world(T, r, extra):
    """made-up results: our number is right on average (its own size .8) and games scatter as they did in shape; ESPN's gap from ours carries `extra` of the truth"""
    H = T.copy(); sd = H.y_.std(); z = .8 * H.o_ + extra * (H.es_ - H.o_) + r.normal(0, sd, len(H)); H["y"] = H.ours - H.o_ + z; H["y_"] = H.y - H.groupby(["season", "week"]).y.transform("mean"); return H


if __name__ == "__main__":
    print(stamp(__file__)); D = {p: rows(p) for p in "kd"}
    if ARGS[0] == "--check":
        for p, T in D.items(): print(NAME[p], len(T), "team-weeks, Weeks 3 on; share with each number by season (no result is read here)"); print((100 * T.groupby("season")[[f"has_{c}" for c in SRC]].mean()).round(1).to_string()); u = T[T.has_es & T.has_sl]; print(f"   how alike within a week: ESPN and ours {u.es_.corr(u.o_):.2f}, Sleeper and ours {u.sl_.corr(u.o_):.2f}, ESPN and Sleeper {u.es_.corr(u.sl_):.2f}; experts and ours {T[T.has_ec].ec_.corr(T[T.has_ec].o_):.2f}")
        sys.exit()
    if ARGS[0] == "--selftest":
        N = int(ARGS[1]) if len(ARGS) > 1 else 40
        for p, T in D.items():
            for e in (0., .3, .6):
                r = np.random.default_rng(136); res = [verdict(walk(world(T, r, e)), p, say=lambda *_: None) for _ in range(N)]; print(f"{NAME[p]}, ESPN's gap from ours carries {e:.1f} of the truth: passes {sum(a for a, _ in res)} of {N}; middle squared error change {np.median([x['dq'] for _, x in res]):+.3f}, pairs {np.median([x['dp'] for _, x in res]):+.2f}", flush=True)
        sys.exit()
    assert ARGS[0] == "--run"; print("2021-2025, each season by weights from 2018 up to it; Weeks 3 on; standard scoring; against our own number with its size learned the same way\n")
    for p, T in D.items():
        R = walk(T); assert (R.new - R.own).abs().max() > 1e-6; ok, _ = verdict(R, p); print(f"   {NAME[p].upper()}: {'PASS' if ok else 'no pass'}\n")
    print("Report only: each number by itself against ours, same team-weeks, ranges 95%")
    for p, T in D.items():
        for c, n in zip(SRC, ("ESPN", "Sleeper", "the experts")): u = T[T.season.isin(YEARS) & T[f"has_{c}"]].copy(); u["their"] = u.ours - u.o_ + u[f"{c}_"]; print(line(f"{NAME[p]}, ours v {n}", compare(u, "ours", "their", "y")))
