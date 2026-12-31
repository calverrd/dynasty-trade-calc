#!/usr/bin/env python3
"""Rookies 2.0, WR and RB again with the inputs guide A's Year 2 model leans on (PLAN2.md, filed with this file before any score). Same way of testing as lab.py, classes 2011-2023 only.
usage: lab.py's environment; python3 lab2.py {check|score}. GUIDE_A=<yr, pos, name, his score before the draft, his score before Year 2, his expected best season> adds the head to head; that file is from paid guides and stays off the repo"""
import os, sys; MODE = sys.argv[1] if len(sys.argv) > 1 else ""; sys.argv = ["lab.py", ""]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, lab as M   # noqa: E402
F, RAW, FIN, HERE, say = M.F, M.RAW, M.FIN, M.HERE, M.say; POS = ["WR", "RB"]
OWN = {"WR": {"tshare": 1, "tprr": 1}, "RB": {"tshare": 1, "rshare": 1, "ytpp": 1, "fade": -1}}
K_TT, K_BC, K_TP = 130, 90, 250     # team targets, team running back carries, team plays of position average mixed in: about four games of each, as lab.py's K_GAME. Hand-set (NUMBERS N245)
LATE = 100      # a late pick, for `fade`: the line his 2026 guide uses (N245)
AL, LUCK = .05 / 6 / 2, .05 / 6     # six tests now, lab.py's four and these two (N245)
_rates, _column = M.rates, M.column


def rates(p, R):
    o = []
    for y in M.CL:
        s = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "position", "week", "season_type", "team", "attempts", "sacks_suffered", "carries", "targets", "receiving_yards", "rushing_yards"]); s = s[s.season_type == "REG"].drop_duplicates(["player_id", "week"]); n = s.columns.drop(["player_id", "position", "week", "season_type", "team"]); s[n] = s[n].fillna(0); g = s.groupby(["week", "team"])
        s["tt"] = g.targets.transform("sum"); s["bc"] = s.assign(c=s.carries.where(s.position.isin(["RB", "FB"]), 0)).groupby(["week", "team"]).c.transform("sum"); s["tp"] = g.attempts.transform("sum") + g.sacks_suffered.transform("sum") + g.carries.transform("sum"); s["yds"] = s.receiving_yards + s.rushing_yards
        o.append(s[s.player_id.isin(R.gsis[R.yr == y])].groupby("player_id")[["tt", "bc", "tp", "yds", "carries"]].sum().assign(yr=y))
    a = _rates(p, R); b = R[["yr", "gsis"]].merge(pd.concat(o).reset_index().rename(columns={"player_id": "gsis"}), on=["yr", "gsis"], how="left").fillna(0); assert (a.gsis.values == b.gsis.values).all(); return pd.concat([a, b.drop(columns=["yr", "gsis"])], axis=1)


def column(c, A, V, tr):
    r = lambda a, b, k: np.where(V[b] > 0, (V[a] + k * V[a][tr].sum() / max(V[b][tr].sum(), 1e-9)) / (V[b] + k), np.nan)
    if c == "tshare": return r("targets", "tt", K_TT)
    if c == "rshare": return r("carries", "bc", K_BC)
    if c == "ytpp": return r("yds", "tp", K_TP)
    if c == "tprr": v = V.assign(t_r=V.targets.where(V.routes > 0, 0)); return np.where(V.routes > 0, (v.t_r + M.K_ROUTE * v.t_r[tr].sum() / max(V.routes[tr].sum(), 1e-9)) / (V.routes + M.K_ROUTE), np.nan)
    if c == "fade": return np.where(A.pick.values > LATE, A.ppg.values, 0.0)      # a late pick's points count for less than an early pick's: beside his points, only the difference is left
    return _column(c, A, V, tr)


M.rates, M.column, M.AL = rates, column, AL


def test(p):
    U = M.UU[p]; P, b = M.new(p, U, OWN[p]); g = M.deals(p, U, OWN[p]); z = M.read(p, U, P); return P, b, z, (1 + (g <= z["r"]).sum()) / (1 + len(g)), {s: M.read(p, U, M.new(p, U, {s: OWN[p][s]})[0]) for s in OWN[p]}


def head(path, P):
    """his score before Year 2 against the tab's odds, on the players he scored: classes 2022 and 2023, whose Years 2-3 came after his guides. Totals only"""
    h = pd.read_csv(os.path.expanduser(path)); h = h[h.yr.isin([2022, 2023])]; key = lambda s: s.str.lower().str.replace(r"[^a-z ]", "", regex=True).str.replace(r" (jr|sr|ii|iii|iv)$", "", regex=True).str.strip(); say("\n## Head to head with guide A's Year 2 model, classes 2022 and 2023, his players only, no verdict")
    for p in POS:
        U = M.UU[p]; j = F.SPEC[p]["rungs"].index(F.SPEC[p]["head"]); a = U["a"]; d = pd.DataFrame(dict(yr=a.yr, k=key(a.name if isinstance(a.name, pd.Series) else a["name"]), tab=U["T"][:, j], new=P[p][:, j], y=U["Y"][:, j], best=a[["y2", "y3"]].max(axis=1), ppg=a.ppg, use=U["use"])); x = h[h.pos == p].assign(k=lambda d: key(d["name"])).merge(d[d.use], on=["yr", "k"], how="left"); say(f"  {p}: he scored {len(x)}, matched {int(x.tab.notna().sum())}; not matched: {', '.join(x['name'][x.tab.isna()]) or 'none'}"); x = x.dropna(subset=["tab"]); c = lambda v: np.corrcoef(x[v].rank(), x.best.rank())[0, 1]; u = lambda v: F.auc(x.y.values.astype(int), x[v].values)
        say(f"    {len(x)} players, {int(x.y.sum())} hits. Order of the best season in Years 2-3 (rank correlation): his {c('y2'):.2f}, the tab {c('tab'):.2f}, rookie points a game {c('ppg'):.2f}, his before the draft {c('pre'):.2f}. Telling hits apart (AUC): his {u('y2'):.2f}, the tab {u('tab'):.2f}, rookie points {u('ppg'):.2f}")
        r = np.random.default_rng(3); q = [np.subtract(*(np.corrcoef(z[v].rank(), z.best.rank())[0, 1] for v in ("y2", "tab"))) for z in (x.iloc[r.integers(0, len(x), len(x))] for _ in range(2000))]; say(f"    his minus the tab, rank correlation: 90% range by redrawing players [{np.quantile(q, .05):+.2f}, {np.quantile(q, .95):+.2f}]")


def main():
    M.D0 = M.Z.load(); M.UU = dict(zip(POS, M.go(M.setup, POS, 2)))
    if MODE == "check":
        for p, want in zip(POS, (.1653, .2885)): g = M.loss(p, M.UU[p], M.UU[p]["T"])[0].mean(); say(f"{p}: today's tab {g:.4f}"); assert abs(g - want) < 6e-5
        for p in POS:
            U = M.UU[p]; u = U["use"]
            for s in OWN[p]: x = column(s, U["a"], U["V"], u); k = u & ~np.isnan(x); i = np.argsort(-np.where(k, x, -9))[:4]; say(f"{p} {s}: known {k.sum() / u.sum():.0%}, average {x[k].mean():.3f}, sd {x[k].std():.3f}, with his points {np.corrcoef(U['base'][2023][k, 1], x[k])[0, 1]:+.2f}; top: " + ", ".join(f"{U['a']['name'].values[q]} {x[q]:.2f}" for q in i))
        a = M.UU["RB"]["a"]; u = M.UU["RB"]["use"]; say(f"RB picked after {LATE} with 10+ points a game: {int((u & (a.pick > LATE) & (a.ppg >= 10)).sum())}"); open(os.path.join(HERE, "out", "check2.txt"), "w").write("\n".join(M.L) + "\n"); return
    out = os.path.join(HERE, "out", "run2.txt"); assert not os.path.exists(out), "it has been run: one run only"; PP = {}
    say(f"# Rookies 2.0, WR and RB with guide A's Year 2 model's inputs; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; classes 2011-2023 (13), each held out; rookies with 2+ games; season end; log loss, lower is better; point differences; {100 - 200 * AL:.2f}% ranges by redrawing classes; against what the tab shows today")
    for p, (P, b, z, luck, one) in zip(POS, M.go(test, POS, 2)):
        U = M.UU[p]; u = U["use"]; j = F.SPEC[p]["rungs"].index(F.SPEC[p]["head"]); PP[p] = P; v = M.passes(z, 0); v.pop(list(v)[-1]); v[f"4 beats dealt-out inputs (p at most {LUCK:.4f})"] = luck <= LUCK
        say(f"\n## {p}: {int(u.sum())} rookies, {int(U['Y'][u, j].sum())} hits\n  all its inputs: hit mark {z['was']:.4f} -> {z['now']:.4f}, {z['d']:+.4f} [{z['lo']:+.4f}, {z['hi']:+.4f}], better in {z['up']} of 13 classes, without its best class {z['best']:+.4f}; six marks {z['r']:+.4f} [{z['rl']:+.4f}, {z['rh']:+.4f}]; dealt-out inputs do as well {luck:.1%} of the time"); [say(f"  rule {n}: {'holds' if o else 'FAILS'}") for n, o in v.items()]; say("  => " + ("PASSES" if all(v.values()) else "DOES NOT PASS"))
        say("  push a standard deviation, log-odds, average of 13 fits: " + ", ".join(f"{s} {x:.2f}" for s, x in zip(OWN[p], b.mean(0)))); say("  each by itself, no verdict (hit mark / six marks / classes): " + "; ".join(f"{s} {q['d']:+.4f} / {q['r']:+.4f} / {q['up']}" for s, q in one.items()))
    if os.environ.get("GUIDE_A"): head(os.environ["GUIDE_A"], PP)
    open(out, "w").write("\n".join(M.L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "score") else sys.exit(__doc__)
