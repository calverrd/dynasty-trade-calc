"""J111 (PLAN.md): xFP/G against points a game, for the weeks ahead. Usage: python lab.py RAW   (RAW: stats_<y>.csv, ep_<y>.csv)
SELFTEST=1: shuffled xFP must not pass look 2, and the rows' own answer must win look 1."""
import os, sys
import numpy as np, pandas as pd
RAW, POS, YEARS, CUTS = sys.argv[1], ["QB", "RB", "WR", "TE"], range(2011, 2026), (4, 8, 12)
FIRST, FLOOR, MIN, NEED, B = 2014, 5.0, 3, 8, 2000

def rows():
    out = []
    for y in YEARS:
        s = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False)
        s = s[(s.season_type == "REG") & s.position.isin(POS) & (s.week <= 17)][["player_id", "position", "week", "fantasy_points_ppr"]]
        e = pd.read_csv(f"{RAW}/ep_{y}.csv", low_memory=False)[["player_id", "week", "total_fantasy_points_exp"]].groupby(["player_id", "week"], as_index=False).sum()
        d = s.merge(e, on=["player_id", "week"], how="left").rename(columns={"fantasy_points_ppr": "p", "total_fantasy_points_exp": "x"})
        d["x"] = d.x.fillna(0.0)
        for k in CUTS:
            a, b = (q.groupby(["player_id", "position"]).agg(n=("week", "size"), p=("p", "mean"), x=("x", "mean")) for q in (d[d.week <= k], d[d.week > k]))
            j = a.join(b, rsuffix="_y", how="inner")
            j = j[(j.n >= MIN) & (j.n_y >= MIN) & (j[["p", "x"]].max(axis=1) >= FLOOR)].reset_index()
            out.append(j.assign(season=y, k=k))
    return pd.concat(out, ignore_index=True)

def fitted(R, cols):
    m = pd.Series(np.nan, index=R.index)
    for y in range(FIRST, max(YEARS) + 1):
        for pos in POS:
            tr, te = R[(R.season < y) & (R.position == pos)], R[(R.season == y) & (R.position == pos)]
            A = lambda q: np.column_stack([np.ones(len(q))] + [q[c] for c in cols])
            w = np.linalg.lstsq(A(tr), tr.p_y, rcond=None)[0]
            m[te.index] = np.abs(A(te) @ w - te.p_y)
    return m

def look(R, name, cols):
    G = R[R.season >= FIRST].copy(); G["a"], G["b"] = fitted(R, ["p"])[G.index], fitted(R, cols)[G.index]; G["d"] = G.b - G.a
    assert (G.d.abs() > 1e-9).mean() > .5, "the two hardly differ"
    g = G.groupby("player_id").d.agg(["sum", "size"]).values; r = np.random.default_rng(111)
    bs = [(lambda q: q[:, 0].sum() / q[:, 1].sum())(g[r.integers(0, len(g), len(g))]) for _ in range(B)]
    lo, hi = np.quantile(bs, [.0125, .9875]); s = G.groupby("season").d.mean(); won = int((s < 0).sum()); ok = G.d.mean() < 0 and hi < 0 and won >= NEED
    print(f"{name}: miss {G.a.mean():.3f} -> {G.b.mean():.3f}, {G.d.mean():+.3f} [97.5% {lo:+.3f}, {hi:+.3f}], better in {won} of {len(s)} seasons: {'PASSES' if ok else 'no'}")
    for c in ("position", "k"):
        print("   " + "; ".join(f"{'after Week ' if c == 'k' else ''}{i} {q.a.mean():.2f} -> {q.b.mean():.2f} ({len(q)} rows, {int((q.groupby('season').d.mean() < 0).sum())} of {q.season.nunique()})" for i, q in G.groupby(c)))
    return ok

if __name__ == "__main__":
    R = rows()
    if os.environ.get("SELFTEST"):
        r = np.random.default_rng(1); S = R.copy(); S["x"] = r.permutation(S.x.values); assert not look(S, "shuffled", ["p", "x"]); S["x"] = S.p_y + r.normal(0, 1, len(S)); assert look(S, "the answer", ["x"]); print("self-test ok"); sys.exit()
    print(f"Seasons {min(YEARS)}-{max(YEARS)} ({len(YEARS)}), graded {FIRST}-{max(YEARS)}; {len(R)} rows, {len(R[R.season >= FIRST])} graded, {R[R.season >= FIRST].player_id.nunique()} players; full PPR; after Weeks {CUTS}; rows without any xFP {int((R.x == 0).sum())}")
    G = R[R.season >= FIRST]; print("linked with the weeks ahead (1 = perfectly): " + "; ".join(f"{p} points {q.p.corr(q.p_y):.3f}, xFP {q.x.corr(q.p_y):.3f}" for p, q in G.groupby("position")))
    look(R, "1. xFP/G alone against points a game", ["x"]); look(R, "2. both against points a game", ["p", "x"])
