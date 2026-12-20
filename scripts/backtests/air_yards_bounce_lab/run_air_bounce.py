"""WR air-yards bounce (Dec 19 2026, lab only, swarm/proj-lab): do WRs with lots of air yards but few points last week
beat their projection this week, and the reverse? A free stand-in for the prop market: Sleeper's archived projection
(no prop lines are archived). Also checked against our number and the page's blend.

Groups, among WRs Sleeper projects 5+ (hand-set: the prop-relevant WRs), by last week's game in the same season:
  high_air_low_pts  last-week air yards in the top fifth of these WRs that week AND last-week PPR in the bottom half
  low_air_high_pts  last-week air yards in the bottom half AND last-week PPR in the top fifth
  rest
Score: mean (actual - projection) this week, each group minus `rest`. Week-cluster bootstrap 3,000, 90%, Bonferroni k=2.
Window 2022-2025 (Sleeper's archive). Pass: range excludes 0 and the same sign in 3 of 4 seasons.
"""
import sys, glob, pickle, re, ast, numpy as np, pandas as pd
REPO, FR, IDS, OUT = sys.argv[1:5]
TOP, HALF, MINPROJ = 0.80, 0.50, 5.0   # hand-set: top fifth / bottom half / 5-point floor (this plan, no source)
NB, LEVEL, KB = 3000, 0.90, 2
BL = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(f"{REPO}/scripts/proj/build_proj.py").read(), re.M).group(1))
D = pd.read_pickle(f"{FR}/D.pkl"); pr, ph = pickle.load(open(f"{FR}/preds.pkl", "rb"))["base"]
D["ours"] = (0.5 * pr + 0.5 * ph).clip(lower=0)
W = D[(D.position == "WR") & D.season.between(2022, 2025)].sort_values(["player_id", "season", "week"]).copy()
gp = W.groupby(["player_id", "season"])
W["lw_air"], W["lw_ppr"], W["lw_week"] = gp.air_yards.shift(1), gp.ppr.shift(1), gp.week.shift(1)
ids = pd.read_csv(IDS, low_memory=False)[["gsis_id", "sleeper_id"]].dropna()
ids["sleeper_id"] = pd.to_numeric(ids.sleeper_id, errors="coerce"); ids = ids.dropna()
W["sid"] = W.player_id.map(dict(zip(ids.gsis_id, ids.sleeper_id.astype(int).astype(str))))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4]))
                for f in sorted(glob.glob(f"{REPO}/data/archive/sleeper-proj-*.csv.gz"))]).drop_duplicates(["season", "week", "sleeper_id"])
W = W.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"], how="left")
W = W[W.sl.ge(MINPROJ) & W.lw_air.notna() & W.ours.notna()].copy()
W["page"] = W.sl + BL["WR"] * (W.ours - W.sl)
g = W.groupby(["season", "week"])
air_hi = W.lw_air >= g.lw_air.transform(lambda s: s.quantile(TOP)); air_lo = W.lw_air <= g.lw_air.transform(lambda s: s.quantile(HALF))
pts_hi = W.lw_ppr >= g.lw_ppr.transform(lambda s: s.quantile(TOP)); pts_lo = W.lw_ppr <= g.lw_ppr.transform(lambda s: s.quantile(HALF))
W["grp"] = np.select([air_hi & pts_lo, air_lo & pts_hi], ["high_air_low_pts", "low_air_high_pts"], "rest")
lines = []; say = lambda t="": (print(t), lines.append(t))
say(f"population: WRs Sleeper projects {MINPROJ:g}+, 2022-2025 regular season, with a game last week in the same season: "
    f"{len(W)} WR-weeks, {W.player_id.nunique()} WRs, {W.groupby(['season','week']).ngroups} weeks; groups " +
    ", ".join(f"{k} {v}" for k, v in W.grp.value_counts().items()))
a = (1 - LEVEL) / KB / 2; rng = np.random.default_rng(23)
for proj in ["sl", "ours", "page"]:
    W["res"] = W.ppr - W[proj]
    say(f"\nagainst {dict(sl='Sleeper', ours='our number', page='the page blend')[proj]}: mean actual minus projection, rest {W[W.grp=='rest'].res.mean():+.2f}")
    for grp in ["high_air_low_pts", "low_air_high_pts"]:
        wk = W.groupby(["season", "week"]).apply(lambda G: pd.Series({"d": G[G.grp == grp].res.mean() - G[G.grp == "rest"].res.mean(), "n": (G.grp == grp).sum()}), include_groups=False).dropna()
        d, n = wk.d.values, wk.n.values
        est = np.average(d, weights=n); b = []
        for _ in range(NB):
            i = rng.integers(0, len(d), len(d)); b.append(np.average(d[i], weights=n[i]))
        lo, hi = np.quantile(b, [a, 1 - a]); sgn = np.sign(est)
        bys = wk.assign(dn=d * n).groupby(level=0).apply(lambda x: x.dn.sum() / x.n.sum())
        same = int((np.sign(bys) == sgn).sum())
        say(f"  {grp:17} {est:+.3f} pts vs rest [{lo:+.3f}, {hi:+.3f}]  by season " + " ".join(f"{s} {v:+.2f}" for s, v in bys.items()) +
            f"  -> {'LEAD' if (lo > 0 or hi < 0) and same >= 3 else 'no'}")
open(f"{OUT}/air_bounce_out.txt", "w").write("\n".join(lines) + "\n")
