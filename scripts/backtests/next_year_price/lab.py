"""J113 (PLAN.md): the page's next-year odds with the market's place added. Usage: python lab.py RAW PRICES.csv DP_DIR REPO
RAW: stats_<y>.csv, players.csv, db_playerids.csv. PRICES.csv: trade_outlook/prices.py. DP_DIR: DynastyProcess's values by day. SELFTEST=1: shuffled places must fail, the answer must pass."""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
RAW, PR, DP, REPO = sys.argv[1:5]; sys.path[:0] = [f"{REPO}/scripts/age", f"{REPO}/scripts/backtests/trade_outlook"]
import nextyear_lib as NL, build_sell_table as ST, prices
POS, FIRST, LAST, NOT_ON, SHUT, B_ = ("RB", "WR", "TE"), 2011, 2024, 320, 2024, 4000
lg = lambda p: np.log(np.clip(p, .01, .99) / (1 - np.clip(p, .01, .99)))
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(1 - np.clip(p, 1e-4, 1 - 1e-4)))
P = pd.read_csv(f"{RAW}/players.csv", low_memory=False); TAB = json.load(open(f"{REPO}/data/age-curves.json"))["sell"]["table"]

def base():
    wk = pd.concat([pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=lambda c: c in NL.WEEK_COLS) for y in range(FIRST - 1, LAST + 2)]); assert wk.season.max() == 2025
    r = P.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id").rookie_season; out = []
    for p in POS: b = ST.base(NL.season_table(wk, P, p), p, FIRST, LAST); out.append(b.assign(pos=p))
    d = pd.concat(out, ignore_index=True); return d[d.player_id.map(r) < SHUT].reset_index(drop=True)

def page(tr, te, pos):
    """today's odds for `te`, learned on `tr` (one position)"""
    if pos == "WR": return NL.predict(NL.fit(tr), te)
    t, _, _ = ST.build(tr, TAB[pos]); i = [sum(a >= x for x in t["ages"]) for a in te.age]
    return np.array([(lambda c: c[0] / c[1])((t["top"] if q >= t["med"] else t["bot"])[k]) for q, k in zip(te.ppg, i)])

def dp(lo, hi):
    """DynastyProcess's list of the last day in the window: {gsis id: place among QB, RB, WR, TE}. Its files of early 2020 carry names, later ones ids; one of 2021 lists every man twice."""
    f = sorted(x for x in os.listdir(DP) if lo <= x[:10] <= hi)[-1]; d = pd.read_csv(f"{DP}/{f}", encoding="utf-8-sig"); d = d[d.pos.isin(["QB", *POS])]; got = {}
    if "mergename" in d:
        by, y = prices.people(RAW)[1], int(hi[:4]) - 1; k = [prices.find(by, n, q, y) for n, q in zip(*d.sort_values("dynoECR")[["mergename", "pos"]].values.T)]
    else:
        ids = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False); g = {str(a).split(".")[0]: b for a, b in zip(ids.fantasypros_id, ids.gsis_id) if a == a and isinstance(b, str)}
        k = [g.get(x, x) for x in d.sort_values("value_1qb", ascending=False).fp_id.astype(str).str.split(".").str[0].drop_duplicates()]
    for i, x in enumerate(k): got.setdefault(x, i + 1)
    assert sum(str(x).startswith("00-") for x in k[:150]) >= 145, f"{f}: names not found"
    return f[:10], got

def places(look):
    out, src = {}, []
    if look == 2: q = pd.read_csv(PR); q = q[q.yr >= 2015]; [out.update({(i, int(y) - 1): float(v)}) for i, y, v in zip(q.id, q.yr, q.p1)]; src.append("2015-2023 startup drafts")
    for s in (range(2019, 2025) if look == 1 else (2023, 2024)):
        day, k = dp(f"{s}-12-20", f"{s + 1}-02-10") if look == 1 else dp(f"{s + 1}-08-10", f"{s + 1}-09-04"); src.append(f"{s}: {day}"); out.update({(i, s): float(v) for i, v in k.items()})
    return out, src

def odds(D, seasons, cols):
    """for each scored season: today's page and the new line, both without it"""
    a, b = pd.Series(np.nan, D.index), pd.Series(np.nan, D.index)
    X = lambda q, p0: np.column_stack([lg(p0) if "page" in cols else np.zeros(len(q)), np.log(q.place)] + [(q.pos == p).astype(float) for p in POS[1:]])
    for s in seasons:
        R, T = D[D.season != s], D[D.season == s]; p0 = pd.Series(np.nan, R.index); t0 = pd.Series(np.nan, T.index)
        for pos in POS:
            r, t = R[R.pos == pos], T[T.pos == pos]; t0[t.index] = page(r, t, pos)
            for q in seasons:
                if q != s: v = r[r.season == q]; p0[v.index] = page(r[r.season != q], v, pos)
        L = R[R.season.isin(seasons)]; x = X(L, p0[L.index].values); mu, sd = x.mean(0), x.std(0) + 1e-9
        m = LogisticRegression(C=1.0, max_iter=4000).fit((x - mu) / sd, L.y); a[T.index] = t0; b[T.index] = m.predict_proba((X(T, t0.values) - mu) / sd)[:, 1]
    return a, b

auc = lambda p, y: (lambda r, n: (r[y == 1].sum() - n * (n + 1) / 2) / (n * (y == 0).sum()))(pd.Series(p).rank().values, (y == 1).sum())
def look(D, name, seasons, need, quiet=False):
    a, b = odds(D, seasons, {"page"}); G = D[D.season.isin(seasons)].copy(); G["a"], G["b"] = a[G.index], b[G.index]; G["d"] = ll(G.b, G.y) - ll(G.a, G.y); assert (G.d.abs() > 1e-6).mean() > .9
    g = G.groupby("player_id").d.agg(["sum", "size"]).values; r = np.random.default_rng(113); bs = [(lambda q: q[:, 0].sum() / q[:, 1].sum())(g[r.integers(0, len(g), len(g))]) for _ in range(B_)]; lo, hi = np.quantile(bs, [.0125, .9875])
    s = G.groupby("season").d.mean(); won = int((s < 0).sum()); byp = G.groupby("pos").d.mean(); top = G[G.b >= G.b.quantile(.8)]; said, did = top.b.mean(), top.y.mean(); se = 1.645 * np.sqrt(did * (1 - did) / len(top))
    ok = dict(lower=G.d.mean() < 0, clear=hi < 0, seasons=won >= need, positions=byp.max() <= .01, top=abs(said - did) <= .05 or abs(said - did) <= se)
    if quiet: return all(ok.values())
    c = odds(D, seasons, set())[1][G.index]
    print(f"\n{name}: {len(G)} men-seasons, {G.player_id.nunique()} players, base {min(seasons)}-{max(seasons)}, {100 * G.y.mean():.0f}% repeated; no place for {int((G.place >= NOT_ON).sum())}")
    print(f"  log loss {ll(G.a, G.y).mean():.4f} -> {ll(G.b, G.y).mean():.4f}, {G.d.mean():+.4f} [97.5% {lo:+.4f}, {hi:+.4f}], better in {won} of {len(s)} seasons ({', '.join(f'{y} {v:+.3f}' for y, v in s.items())})")
    for p, q in G.groupby("pos"): print(f"  {p} ({len(q)}): log loss {ll(q.a, q.y).mean():.4f} -> {ll(q.b, q.y).mean():.4f}; right order {100 * auc(q.a.values, q.y.values):.1f} -> {100 * auc(q.b.values, q.y.values):.1f} pairs in 100; price alone {ll(c[q.index], q.y).mean():.4f}, {100 * auc(c[q.index].values, q.y.values):.1f}")
    print(f"  price alone, all: {ll(c, G.y).mean():.4f}")
    for nm, k in (("today", "a"), ("new", "b")): z = pd.qcut(G[k].rank(method="first"), 5, labels=False); print(f"  said / happened by fifths, {nm}: " + ", ".join(f"{100 * q[k].mean():.0f} / {100 * q.y.mean():.0f}" for _, q in G.groupby(z)))
    print(f"  {'PASSES' if all(ok.values()) else 'no'}: " + ", ".join(f"{k} {'yes' if v else 'NO'}" for k, v in ok.items())); return all(ok.values())

if __name__ == "__main__":
    D = base(); S1, S2 = range(2019, 2025), range(2014, 2025); test = os.environ.get("SELFTEST")
    if not test: print(f"RB, WR, TE at 12+ points a game in 8+ games, base seasons {FIRST}-{LAST}, no one who entered in {SHUT} or later: {len(D)} rows ({', '.join(f'{p} {n}' for p, n in D.pos.value_counts().items())})")
    for i, S, need in ((1, S1, 5), (2, S2, 8)):
        pl, src = places(i); D["place"] = [min(pl.get((a, s), NOT_ON), NOT_ON) for a, s in zip(D.player_id, D.season)]
        if test:
            q = D.copy(); r = np.random.default_rng(1); q["place"] = r.permutation(q.place.values); assert not look(q, "", S, need, True); q["place"] = np.where(q.y == 1, 20, 100) * r.uniform(.5, 2, len(q)); assert look(q, "", S, need, True); print("self-test ok", i, src); continue
        look(D, f"Look {i}, {'January' if i == 1 else 'late August'} ({'; '.join(src)})", S, need)
