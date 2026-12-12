"""Situational work as a check on Weekly Report role risers (2016-2025 lists, ~/rptaudit/flags.csv; values 2020-2025).
High-leverage opportunities (HL): his carries + targets inside the 10, on third / fourth down, in the last two minutes of a half
and on long down-and-distance (2nd-4th and 7+), as a share of his team's, from nflverse play-by-play (~/us/pbpfeat.pkl).
Primary (set before looking): change in HL share, his 3-game window vs his earlier games; top third vs bottom third within
position. Secondary (exploratory): HL share minus his overall share of team carries + targets in the window ("more than his
share of the key plays"). Outcomes: share of his PPG jump kept over the next 2-3 games; trade value vs similar players at
6 weeks and 6 months (same as patch 60/61); both halves."""
import sys, statistics as st, numpy as np, pandas as pd
sys.argv = [sys.argv[0], "/home/claude/rbrepo"]
import os; os.chdir("/home/claude/rptaudit")
exec(open("regrade.py").read().split("R = dict(hot=[]")[0])
FL = pd.read_csv("flags.csv"); up = FL[FL.list == "up"]
M = pd.read_csv("market_rows_after.csv"); M = M[M.list == "up"]
PF = pd.read_pickle("/home/claude/us/pbpfeat.pkl")
HLC = ['ru_i10_n', 'ta_i10_n', 'ru_d34_n', 'ta_d34_n', 'ru_m2_n', 'ta_m2_n', 'ru_ldd_n', 'ta_ldd_n']
PF[HLC] = PF[HLC].fillna(0); PF['hl'] = PF[HLC].sum(axis=1)
TT = PF.groupby(['yr', 'w', 'tm']).hl.sum().rename('thl')
HL = PF.set_index(['yr', 'w', 'tm', 'pid']).hl
rows = []
for season in sorted(up.season.unique()):
    PL = load(season); byid = {p["id"]: p for p in PL}
    tco = {}
    for q in PL:
        for x in q["rows"]: tco[(x["w"], x["tm"])] = tco.get((x["w"], x["tm"]), 0) + x["car"] + x["tgt"]
    for r in up[up.season == season].itertuples():
        p = byid.get(r.id); W = r.W
        if not p: continue
        g = [x for x in p["rows"] if x["w"] <= W]; now = [x for x in g if W - 3 <= x["w"]][-3:]; before = [x for x in g if x["w"] < now[0]["w"]]
        nx = [x for x in p["rows"] if W < x["w"] <= W + 4][:3]
        if len(nx) < 2 or len(before) < 1: continue
        def share(gs):
            mine = sum(HL.get((season, x["w"], x["tm"], r.id), 0) for x in gs); team = sum(TT.get((season, x["w"], x["tm"]), 0) for x in gs)
            return mine / team if team else np.nan
        def opp(gs):
            t = sum(tco.get((x["w"], x["tm"]), 0) for x in gs); return sum(x["car"] + x["tgt"] for x in gs) / t if t else np.nan
        hn, hb = share(now), share(before)
        rows.append(dict(season=season, W=W, n=r.n, pos=p["pos"], dhl=hn - hb, edge=hn - opp(now), hn=hn, hb=hb,
                         nx=st.mean(x["pp"] for x in nx), now=st.mean(x["pp"] for x in now), was=st.mean(x["pp"] for x in before)))
D = pd.DataFrame(rows).dropna(subset=['dhl', 'edge'])
D = D.merge(M[M.h == "6w"][["season", "W", "n", "ex"]].rename(columns={"ex": "ex6w"}), on=["season", "W", "n"], how="left").merge(M[M.h == "6m"][["season", "W", "n", "ex"]].rename(columns={"ex": "ex6m"}), on=["season", "W", "n"], how="left")
for k in ('dhl', 'edge'): D[k + '_t'] = D.groupby('pos')[k].transform(lambda v: pd.qcut(v.rank(method='first'), 3, labels=['bottom', 'middle', 'top']))
print("risers with play-by-play:", len(D), D.groupby('pos').size().to_dict())
def show(lab, g):
    kept = (g.nx - g.was).sum() / (g.now - g.was).sum() if len(g) else float('nan')
    v6 = g.ex6w.dropna(); v6m = g.ex6m.dropna()
    f = lambda v: f"{np.expm1(v.median()) * 100:+4.0f}%" if len(v) else "  n/a"
    print(f"  {lab:34} n {len(g):4} kept {100 * kept:4.0f}% · value 6w {f(v6)} (n {len(v6):3}) 6m {f(v6m)} · beat peers 6w {100 * (v6 > 0).mean() if len(v6) else float('nan'):3.0f}%")
for k, lab in (('dhl', 'PRIMARY: change in high-leverage share'), ('edge', 'SECONDARY: high-leverage share minus overall share')):
    print(f"\n{lab} (thirds within position; median by third: {D.groupby(k + '_t')[k].median().round(3).to_dict()})")
    for t in ('top', 'middle', 'bottom'): show(t + ' third', D[D[k + '_t'] == t])
    for nm, lo, hi in (("2016-20", 2016, 2020), ("2021-25", 2021, 2025)):
        h = D[(D.season >= lo) & (D.season <= hi)]
        for t in ('top', 'bottom'): show(f"{nm} {t} third", h[h[k + '_t'] == t])
    for nm, lo, hi in (("2020-22", 2020, 2022), ("2023-25", 2023, 2025)):
        h = D[(D.season >= lo) & (D.season <= hi)]
        for t in ('top', 'bottom'): show(f"value {nm} {t} third", h[h[k + '_t'] == t])
    for pos in ('RB', 'WR', 'TE'):
        for t in ('top', 'bottom'): show(f"{pos} {t} third", D[(D.pos == pos) & (D[k + '_t'] == t)])
