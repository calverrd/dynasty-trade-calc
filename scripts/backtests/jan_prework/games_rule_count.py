"""What the games-played rule does to the hit labels (a count, no model scored). Owner's rule, Dec 21 2026: WR / RB / TE games = 1+ offensive snap (2011: a
stat line, no snap counts); QB = a pass attempt or a run. usage: python3 games_rule_count.py REPO Y2RAW_DIR IDS_CSV FRAMES_DIR"""
import sys, glob, numpy as np, pandas as pd
REPO, RAW, IDS, FR = sys.argv[1:5]; M = dict(WR=14, RB=15, TE=12); M2 = dict(WR=12, RB=12, TE=10)
st = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", usecols=["player_id", "season", "week", "season_type", "fantasy_points_ppr", "receptions"], low_memory=False) for y in range(2011, 2026)]); st = st[st.season_type == "REG"].fillna(0)
ids = pd.read_csv(IDS, low_memory=False).dropna(subset=["pfr_id", "gsis_id"]); m = dict(zip(ids.pfr_id, ids.gsis_id)); pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False).dropna(subset=["pfr_id", "gsis_id"]); m.update(dict(zip(pl.pfr_id, pl.gsis_id)))
sn = pd.concat([pd.read_csv(f"{RAW}/snaps_{y}.csv", usecols=["season", "week", "game_type", "pfr_player_id", "offense_snaps"], low_memory=False) for y in range(2012, 2026)]); sn = sn[(sn.game_type == "REG") & (sn.offense_snaps > 0)]; sn["player_id"] = sn.pfr_player_id.map(m); sn = sn.dropna(subset=["player_id"])
sg = {k: set(g) for k, g in sn.groupby(["player_id", "season"]).week}; A = {k: g for k, g in st.groupby(["player_id", "season"])}
def ppg(g, y, p, new):
    d = A.get((g, y)); W = set(d.week) if d is not None else set()
    if d is None: return 0, 0.
    pts = d.fantasy_points_ppr.sum() + (.5 * d.receptions.sum() if p == "TE" else 0); S = sg.get((g, y))
    n = len(S) if new and S else len(W); return n, pts / n if n else 0.
print("classes 2011-2023, hit = 8+ games at the mark; old = games with a stat line, new = games with an offensive snap")
for p in M:
    f = pd.read_pickle(f"{FR}/frame_{p}.pkl"); f = f[f.pick.notna() & f.yr.between(2011, 2023) & f.gsis.notna()]; R = []
    for n, g, y in zip(f.name, f.gsis, f.yr.astype(int)):
        r = dict(n=f"{n} {y}")
        for t in (0, 1):
            s = [ppg(g, y + i, p, t) for i in range(3)]; b = [v if k >= 8 else 0. for k, v in s]; r[f"b{t}"], r[f"l{t}"] = max(b), max(b[1:])
        R.append(r)
    R = pd.DataFrame(R)
    for lab, a in (("Years 1-3", "b"), ("Years 2-3", "l")):
        o, w = R[a + "0"] >= M[p] - 1e-9, R[a + "1"] >= M[p] - 1e-9; o2, w2 = R[a + "0"] >= M2[p] - 1e-9, R[a + "1"] >= M2[p] - 1e-9
        ch = R[o != w]; print(f"{p} {lab}: {M[p]}+ hits {o.sum()} -> {w.sum()}; {M2[p]}+ {o2.sum()} -> {w2.sum()} | " + "; ".join(f"{r.n} {r[a+'0']:.2f}->{r[a+'1']:.2f}" for _, r in ch.iterrows()))
