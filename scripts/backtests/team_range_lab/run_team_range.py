"""Team weekly ranges for Matchups (Dec 19 2026, lab only, swarm/dec-updates). Pre-registered in this docstring, before any run.

Question (owner, Dec 19): show each fantasy team's floor / median / ceiling for the week on League -> Matchups. Summing
player floors and ceilings is wrong (teammates' weeks move together and a sum of floors is far below a team's real
floor), so: simulate each starter's week and add them, with and without the correlation between players in the same
NFL game, and check the team totals the way the player ranges were checked.

Data: page projection = Sleeper's archived PPR number blended with ours (BLEND weights from build_proj.py), actual =
nflverse PPR, regular-season weeks 2022-2025 (Sleeper's archive). Player marginal, two forms:
  emp       actual = proj + sqrt(proj + 1) * z, z drawn from the training seasons' z distribution at that position
  twopiece  a two-piece normal through the player's P20 / P50 / P80 from the same z (what the page can do with the
            three numbers it already shows; median P50, left / right spread from P20 / P80)
Correlation: Gaussian copula. Normal scores of z (rank within position, training seasons), correlated by pair type:
same NFL team (QB-RB, QB-WR, QB-TE, RB-RB, RB-WR, RB-TE, WR-WR, WR-TE, TE-TE) and opposing teams in the same game
(same list), estimated on training seasons; 0 for players in different games. `indep` sets every correlation to 0.
Walk-forward: 2023 trained on 2022, 2024 on 2022-23, 2025 on 2022-24.
Lineups: each week, 12 made-up teams draft the week's players by projection plus noise (sd 2 points, hand-set) in a snake
order, starting QB, RB, RB, WR, WR, WR, TE, FLEX (RB / WR / TE) (hand-set: a common 12-team start). A stacked set adds
the same draft with each team's QB swapped for the QB of its best WR's team when available (stacks are where
correlation matters most).
Sims: 10,000 per team-week (hand-set). Score: share of team-weeks below the team P20 and above the team P80.
Pass (a method is usable): both within 3 points of 20% overall (Stage 3's tolerance) and within 5 points in every
season, on the random lineups and on the stacked lineups.
"""
import sys, re, ast, glob, pickle, numpy as np, pandas as pd
from scipy.stats import norm
REPO, FR, IDS, OUT = sys.argv[1:5]
NSIM, NTEAM, DRAFT_SD, TOL, TOL_S = 10000, 12, 2.0, 0.03, 0.05
SLOTS = ["QB", "RB", "RB", "WR", "WR", "WR", "TE", "FLEX"]
rng = np.random.default_rng(1219)
BL = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(f"{REPO}/scripts/proj/build_proj.py").read(), re.M).group(1))
D = pd.read_pickle(f"{FR}/D.pkl"); pr, ph = pickle.load(open(f"{FR}/preds.pkl", "rb"))["base"]
D["ours"] = (0.5 * pr + 0.5 * ph).clip(lower=0)
D = D[D.season.between(2022, 2025) & D.position.isin(["QB", "RB", "WR", "TE"])][["player_id", "season", "week", "position", "team", "opponent_team", "ppr", "ours"]]
ids = pd.read_csv(IDS, low_memory=False)[["gsis_id", "sleeper_id"]].dropna(); ids["sleeper_id"] = pd.to_numeric(ids.sleeper_id, errors="coerce"); ids = ids.dropna()
D["sid"] = D.player_id.map(dict(zip(ids.gsis_id, ids.sleeper_id.astype(int).astype(str))))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4])) for f in sorted(glob.glob(f"{REPO}/data/archive/sleeper-proj-*.csv.gz"))]).drop_duplicates(["season", "week", "sleeper_id"])
D = D.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"])
D = D[D.sl.notna()].copy()
D["proj"] = np.where(D.ours.notna(), D.sl + D.position.map(BL) * (D.ours - D.sl), D.sl)
D = D[D.proj >= 1.0].reset_index(drop=True)   # hand-set: players projected under 1 point are never started
D["sc"] = np.sqrt(D.proj + 1); D["z"] = (D.ppr - D.proj) / D.sc
D["game"] = D.season.astype(str) + "-" + D.week.astype(str) + "-" + np.minimum(D.team, D.opponent_team) + np.maximum(D.team, D.opponent_team)
POS = ["QB", "RB", "WR", "TE"]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
say(f"population: {len(D)} player-weeks 2022-2025 (page projection 1+), {D.player_id.nunique()} players")

def fit(tr):
    zq = {p: np.sort(tr[tr.position == p].z.values) for p in POS}
    tr = tr.copy(); tr["n"] = 0.0
    for p in POS:
        m = tr.position == p; tr.loc[m, "n"] = norm.ppf((tr.loc[m, "z"].rank(method="average") - 0.5) / m.sum())
    C = {}
    for side in ["same", "opp"]:
        for i, a in enumerate(POS):
            for b in POS[i:]:
                xs, ys = [], []
                for g, G in tr.groupby("game"):
                    A = G[G.position == a]; B = G[G.position == b]
                    for _, r1 in A.iterrows():
                        Bs = B[(B.team == r1.team) if side == "same" else (B.team != r1.team)]
                        if a == b and side == "same": Bs = Bs[Bs.player_id > r1.player_id]
                        xs += [r1.n] * len(Bs); ys += list(Bs.n)
                C[(side, a, b)] = C[(side, b, a)] = float(np.corrcoef(xs, ys)[0, 1]) if len(xs) > 30 else 0.0
    return zq, C

def draft(W, stacked):
    W = W.assign(key=W.proj + rng.normal(0, DRAFT_SD, len(W))).sort_values("key", ascending=False)
    teams = [[] for _ in range(NTEAM)]; need = [list(SLOTS) for _ in range(NTEAM)]
    order = [t for r in range(len(SLOTS)) for t in (range(NTEAM) if r % 2 == 0 else range(NTEAM - 1, -1, -1))]
    pool = list(W.index); k = 0
    for t in order:
        for j in pool:
            p = W.at[j, "position"]
            slot = p if p in need[t] else ("FLEX" if p != "QB" and "FLEX" in need[t] else None)
            if slot: need[t].remove(slot); teams[t].append(j); pool.remove(j); break
    if stacked:
        qbs = W[W.position == "QB"]
        for t in range(NTEAM):
            wr = [j for j in teams[t] if W.at[j, "position"] == "WR"]
            if not wr: continue
            tm = W.at[max(wr, key=lambda j: W.at[j, "proj"]), "team"]
            alt = qbs[(qbs.team == tm) & qbs.index.isin(pool)]
            if len(alt):
                old = [j for j in teams[t] if W.at[j, "position"] == "QB"][0]; teams[t].remove(old); pool.append(old)
                teams[t].append(alt.index[0]); pool.remove(alt.index[0])
    return teams

def sim(L, zq, C, method, corr):
    n = len(L); R = np.eye(n)
    if corr:
        for i in range(n):
            for j in range(i + 1, n):
                a, b = L.iloc[i], L.iloc[j]
                if a.game == b.game: R[i, j] = R[j, i] = C[("same" if a.team == b.team else "opp", a.position, b.position)]
        w, V = np.linalg.eigh(R); R = V @ np.diag(np.clip(w, 1e-6, None)) @ V.T; d = np.sqrt(np.diag(R)); R = R / d[:, None] / d[None, :]
    Zn = rng.standard_normal((NSIM, n)) @ np.linalg.cholesky(R).T
    U = norm.cdf(Zn); pts = np.empty_like(U)
    for i in range(n):
        r = L.iloc[i]; q = zq[r.position]
        if method == "emp": z = np.quantile(q, U[:, i])
        else:
            z20, z50, z80 = np.quantile(q, [0.2, 0.5, 0.8]); k = norm.ppf(0.8)
            z = np.where(Zn[:, i] < 0, z50 + Zn[:, i] * (z50 - z20) / k, z50 + Zn[:, i] * (z80 - z50) / k)
        pts[:, i] = r.proj + r.sc * z
    tot = pts.sum(1); return np.quantile(tot, [0.2, 0.5, 0.8])

res = []
for S in [2023, 2024, 2025]:
    zq, C = fit(D[D.season < S])
    if S == 2025: say("pair correlations (normal scores, trained 2022-2024): " + ", ".join(f"{k[0]} {k[1]}-{k[2]} {v:+.2f}" for k, v in C.items() if k[1] <= k[2] or k[1] == k[2]))
    for wk in sorted(D[D.season == S].week.unique()):
        W = D[(D.season == S) & (D.week == wk)]
        for stacked in [False, True]:
            for t, team in enumerate(draft(W, stacked)):
                if len(team) < len(SLOTS): continue
                L = W.loc[team]; act = L.ppr.sum(); nst = 0
                for method in ["emp", "twopiece"]:
                    for corr in [False, True]:
                        q = sim(L, zq, C, method, corr)
                        res.append(dict(season=S, week=wk, team=t, stacked=stacked, method=method, corr=corr, act=act, p20=q[0], p50=q[1], p80=q[2]))
R = pd.DataFrame(res); R.to_csv(f"{OUT}/team_range_rows.csv.gz", index=False)
R["lo"], R["hi"] = R.act < R.p20, R.act > R.p80
say(f"\nteam-weeks: {len(R[(~R.stacked) & (R.method == 'emp') & (~R['corr'])])} per lineup set (12 teams x weeks, 2023-2025)")
for stacked in [False, True]:
    say(f"\n## {'stacked' if stacked else 'random'} lineups: share below P20 / above P80 (by season) -> pass?")
    for method in ["emp", "twopiece"]:
        for corr in [False, True]:
            X = R[(R.stacked == stacked) & (R.method == method) & (R["corr"] == corr)]   # R["corr"]: R.corr is a DataFrame method
            lo, hi = X.lo.mean(), X.hi.mean(); bys = X.groupby("season")[["lo", "hi"]].mean()
            ok = abs(lo - .2) <= TOL and abs(hi - .2) <= TOL and ((bys - .2).abs() <= TOL_S).all().all()
            say(f"  {method:8} {'correlated ' if corr else 'independent'}  {lo:.1%} / {hi:.1%}   " + "  ".join(f"{s} {r.lo:.0%}/{r.hi:.0%}" for s, r in bys.iterrows()) +
                f"   width P80-P20 {(X.p80 - X.p20).median():.1f}  -> {'PASS' if ok else 'no'}")
open(f"{OUT}/team_range_out.txt", "w").write("\n".join(lines) + "\n")
