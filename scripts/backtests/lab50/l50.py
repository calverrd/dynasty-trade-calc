"""Lab 50: veteran next-year odds, RB / TE / QB, and missed-season veterans. Plan and pass rule filed before any run
(lab50_plan_veteran_next_year.txt + amendment 1; README). Usage: python3 l50.py RAW_DIR"""
import sys
import numpy as np, pandas as pd
import l50_common as L

RNG = np.random.default_rng(5001)
B5 = 5000
ss = L.seasons(sys.argv[1])
SEAS = list(range(2011, 2025)); WALK = list(range(2016, 2025))
ll = lambda p, y: -(y * np.log(np.clip(p, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(1 - np.clip(p, 1e-4, 1 - 1e-4)))
br = lambda p, y: (p - y) ** 2
car = ss.groupby(["player_id", "season"])[["car", "rec"]].sum().sum(axis=1).rename("tch").reset_index().sort_values("season")
car["before"] = car.groupby("player_id").tch.cumsum() - car.tch
CAR = {(p, s): v for p, s, v in zip(car.player_id, car.season, car.before)}


def frame(pos):
    d = ss[ss.position == pos].copy()
    tep = 0.5 if pos == "TE" else 0.0
    d["ppg"] = (d.pts + tep * d.rec + (2 * d.ptd if pos == "QB" else 0)) / d.gp
    d["ppg_notd"] = (0.1 * d.ryd + 1.5 * d.rec + 0.1 * d.rush) / d.gp
    mark = 16 if pos == "QB" else 12
    ok = d[d.gp >= 8]
    P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
    PN = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg_notd)}
    B = ok[(ok.ppg >= mark) & ok.season.between(2011, 2024) & ok.age.notna()].copy().reset_index(drop=True)
    B["nxt"] = [P.get((p, s + 1), 0) for p, s in zip(B.player_id, B.season)]
    B["y"] = (B.nxt >= mark).astype(int)
    B["y20"] = (B.nxt >= 20).astype(int)
    B["prev"] = [P.get((p, s - 1), np.nan) for p, s in zip(B.player_id, B.season)]
    B["prev_notd"] = [PN.get((p, s - 1), np.nan) for p, s in zip(B.player_id, B.season)]
    B["noprev"] = B.prev.isna().astype(float)
    B["recsh"] = ((B.rec + 0.1 * B.ryd + 6 * B.rtd) / B.pts.where(B.pts > 0)).clip(0, 1)
    B["career"] = [CAR.get((p, s), 0.0) for p, s in zip(B.player_id, B.season)]
    B["epa_db"] = B.pepa / (B.att + B.sk).where(B.att + B.sk > 0)
    B["rush_ppg"] = (0.1 * B.rush + 6 * B.rutd) / B.gp
    B["rush_age"] = B.rush_ppg * B.age
    return B


def predict(B, spec, tr, te, pos):
    if spec == "table":
        keys = [L.cell_key(pos, a, p) for a, p in zip(B.age, B.ppg)]
        B = B.assign(key=keys)
        T = B[tr]
        rate = {k: (g.y.sum(), len(g)) for k, g in T.groupby("key")}
        base = T.y.mean()
        return np.array([rate[k][0] / rate[k][1] if k in rate and rate[k][1] else base for k in B.key[te]])
    if spec == "base":
        return np.full(int(te.sum()), B.y[tr].mean())
    X = B[spec].astype(float).copy()
    for c in spec:
        X[c] = X[c].fillna(X[c][tr].mean())      # prev: the training mean (as the WR formula); others rarely missing
    f = L.logit_fit(X.values[tr], B.y.values[tr])
    return f(X.values[te])


def held(B, spec, pos, walk=False):
    p = np.full(len(B), np.nan)
    for s in (WALK if walk else SEAS):
        te = (B.season == s).values
        tr = (B.season < s).values if walk else (B.season != s).values
        if te.any():
            p[te] = predict(B, spec, tr, te, pos)
    return p


def change(B, b, n, y, f=ll, rows=None):
    k = ~np.isnan(b) & ~np.isnan(n) & (rows if rows is not None else True)
    d = pd.DataFrame({"s": B.season.values[k], "b": f(b[k], y[k]), "n": f(n[k], y[k])})
    per, cnt = d.groupby("s")[["b", "n"]].sum(), d.groupby("s").size(); cl = per.index.values
    dr = np.array([(per.loc[x, "n"].sum() - per.loc[x, "b"].sum()) / cnt.loc[x].sum() for x in (RNG.choice(cl, len(cl)) for _ in range(B5))])
    return (per.n.sum() - per.b.sum()) / cnt.sum(), dr, int((per.n < per.b - 1e-12).sum()), len(cl), per.b.sum() / cnt.sum()


def top_band(p, y):
    hi = p >= 0.8
    if hi.sum() >= 20:
        return "80%+", hi
    for lo in np.arange(0.7, -0.01, -0.1):
        k = (p >= lo) & (p < lo + 0.1)
        if k.sum() >= 20:
            return f"{int(round(100 * lo))}-{int(round(100 * lo)) + 10}%", k
    return "none", np.zeros(len(p), bool)


def auc(p, y):
    pos, neg = p[y == 1], p[y == 0]
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


F1 = ["ppg", "age", "prev", "noprev"]
PARTS = {"RB": ("table", {"A1 formula": F1, "A2 + receiving share": F1 + ["recsh"], "A3 + career touches": F1 + ["career"]}),
         "TE": ("table", {"B1 formula": F1, "B2 formula, PPG without TDs": ["ppg_notd", "age", "prev_notd", "noprev"]}),
         "QB": ("base", {"C1 formula": F1, "C2 + passing EPA per dropback": F1 + ["epa_db"], "C3 + rushing PPG and x age": F1 + ["rush_ppg", "rush_age"]})}
for pos, (base, ch) in PARTS.items():
    B = frame(pos); y = B.y.values
    k = len(ch); pct = 100 - 5 / k
    b, bw = held(B, base, pos), held(B, base, pos, True)
    print(f"\n=== {pos}: {len(B)} seasons at {16 if pos == 'QB' else 12}+ (8+ games), base seasons 2011-2024, {int(y.sum())} repeated ({y.mean():.0%}) ===")
    print(f"   baseline ({'the sell table, recounted without the held-out season' if base == 'table' else 'the base rate'}): log loss {np.mean(ll(b, y)):.4f}, AUC {auc(b, y):.3f}")
    for name, spec in ch.items():
        n, nw = held(B, spec, pos), held(B, spec, pos, True)
        a, w = change(B, b, n, y), change(B, bw, nw, y)
        hi = np.percentile(a[1], pct)
        lab, kb = top_band(n, y)
        gap = 100 * (n[kb].mean() - y[kb].mean()) if kb.any() else np.nan
        ok = hi < 0 and w[0] < 0 and abs(gap) <= 5
        print(f"   {name}: {a[4]:.4f} -> {a[4] + a[0]:.4f} ({a[0]:+.4f}; 90% {np.percentile(a[1], 5):+.4f} to {np.percentile(a[1], 95):+.4f}; "
              f"{pct:.2f}th {hi:+.4f}), {a[2]} of {a[3]} seasons | walk-forward {w[0]:+.4f}, {w[2]} of {w[3]} | AUC {auc(n, y):.3f} | "
              f"top band {lab} (n {int(kb.sum())}) said {100 * n[kb].mean():.0f}% did {100 * y[kb].mean():.0f}%  -> {'PASS' if ok else 'no'}")
        bands = []
        for lo in range(0, 100, 20):
            m = (n >= lo / 100) & (n < (lo + 20) / 100)
            if m.sum():
                bands.append(f"{lo}-{lo + 20}%: n {m.sum()} said {100 * n[m].mean():.0f} did {100 * y[m].mean():.0f}")
        print(f"      said vs did: " + "; ".join(bands))
    if pos == "QB":
        y20 = B.y20.values
        n20 = held(B.assign(y=B.y20), F1, pos); b20 = held(B.assign(y=B.y20), "base", pos)
        a20 = change(B, b20, n20, y20)
        print(f"   reported, 20+ next season (C1 form vs base rate): {a20[0]:+.4f} (90% {np.percentile(a20[1], 5):+.4f} to {np.percentile(a20[1], 95):+.4f}), {a20[2]} of {a20[3]} seasons")

# ---- Part D: missed-season veterans
rows = []
G = ss.groupby(["player_id", "season"]).gp.sum().to_dict()
for pos in ("RB", "WR", "TE"):
    d = ss[ss.position == pos].copy(); tep = 0.5 if pos == "TE" else 0.0
    d["ppg"] = (d.pts + tep * d.rec) / d.gp
    ok = d[d.gp >= 8]
    P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
    AG = {(p, s): a for p, s, a in zip(ss.player_id, ss.season, ss.age)}
    for r in ok[(ok.ppg >= 12) & ok.season.between(2010, 2023) & ok.age.notna()].itertuples():
        s = int(r.season) + 1
        rows.append(dict(player_id=r.player_id, name=r.name, pos=pos, season=s, prior=r.ppg, age=r.age + 1, gp_s=G.get((r.player_id, s), 0),
                         y=int(P.get((r.player_id, s + 1), 0) >= 12)))
D = pd.DataFrame(rows)
zero = D[D.gp_s == 0]
D = D[D.gp_s >= 1].reset_index(drop=True)
D["missed"] = (D.gp_s <= 7).astype(float); D["isRB"] = (D.pos == "RB").astype(float); D["isTE"] = (D.pos == "TE").astype(float)
M = D.missed.values == 1
y = D.y.values
print(f"\n=== Missed-season veterans: 12+ (8+ games) in s-1, then 1-7 games in s; base seasons s 2011-2024 ===")
print(f"   graded rows {int(M.sum())} ({int(y[M].sum())} posted 12+ in s+1, {y[M].mean():.0%}); fitted on all {len(D)} veteran rows; "
      f"{len(zero)} more had no games at all in s (not graded; {zero.y.mean():.0%} posted 12+ in s+1)")
spec = ["prior", "age", "gp_s", "missed", "isRB", "isTE"]


def heldD(walk=False):
    p = np.full(len(D), np.nan); bse = np.full(len(D), np.nan)
    for s in (WALK if walk else SEAS):
        te = (D.season == s).values
        tr = (D.season < s).values if walk else (D.season != s).values
        if not te.any():
            continue
        X = D[spec].astype(float).values
        f = L.logit_fit(X[tr], y[tr])
        p[te] = f(X[te])
        bse[te] = y[tr & M].mean()
    return p, bse


p, bse = heldD(); pw, bsew = heldD(True)
a, w = change(D, bse, p, y.astype(float), br, M), change(D, bsew, pw, y.astype(float), br, M)
bins = []; worst = 0
for lo in range(0, 100, 10):
    m = M & (p >= lo / 100) & (p < (lo + 10) / 100)
    if m.sum():
        g = 100 * (p[m].mean() - y[m].mean()); worst = max(worst, abs(g))
        bins.append(f"{lo}-{lo + 10}%: n {m.sum()} said {100 * p[m].mean():.0f} did {100 * y[m].mean():.0f}")
skill = 1 - np.mean(br(p[M], y[M])) / np.mean(br(bse[M], y[M]))
ok = np.percentile(a[1], 95) < 0 and w[0] < 0 and worst <= 5
print(f"   D1: Brier {a[4]:.4f} -> {a[4] + a[0]:.4f} ({a[0]:+.4f}; 90% {np.percentile(a[1], 5):+.4f} to {np.percentile(a[1], 95):+.4f}), skill {skill:+.3f}, "
      f"{a[2]} of {a[3]} seasons | walk-forward {w[0]:+.4f} | worst 10-point bin off by {worst:.0f}  -> {'PASS' if ok else 'no'}")
print("      " + "; ".join(bins))
