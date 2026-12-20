#!/usr/bin/env python3
"""J24 Step 1(a) (PLAN.md): the page's blend (ours + Sleeper) vs a three-way blend with ESPN, QB / RB / WR / TE,
2022-2025 (Sleeper's archive). Ours = the 2013-start live recipe's walk-forward prediction (frame D.pkl + preds.pkl).
ESPN weight w_e: shown = page + w_e x (ESPN - page) where ESPN has a projection, page otherwise; w_e picked on a 0-1
grid (0.05 steps) to minimize MAE, (i) walk-forward (fit on earlier archive seasons; 2023-2025 scored) and (ii) each
season held out (all four scored). Season-week bootstrap 3,000, 90%, Bonferroni k = 2; pass: range below 0, better in
3 of 4 seasons (2 of 3 for walk-forward), rank not worse.
usage: python3 j24_step1.py REPO FRAME_DIR IDS_CSV ESPN_DIR OUT_TXT
"""
import ast, glob, os, pickle, re, sys, numpy as np, pandas as pd
REPO, FD, IDS, ED, OUT = sys.argv[1:6]; rng = np.random.default_rng(24); lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
BL = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(f"{REPO}/scripts/proj/build_proj.py").read(), re.M).group(1))
D = pd.read_pickle(f"{FD}/D.pkl"); pr, ph = pickle.load(open(f"{FD}/preds.pkl", "rb"))["base"]
D["ours"] = (0.5 * pr + 0.5 * ph).clip(lower=0); D = D[D.ours.notna() & D.season.between(2022, 2025)][["player_id", "season", "week", "position", "ppr", "ours"]]
ids = pd.read_csv(IDS, low_memory=False)
def m(col):
    x = ids[["gsis_id", col]].dropna(); x[col] = pd.to_numeric(x[col], errors="coerce"); x = x.dropna(); return dict(zip(x.gsis_id, x[col].astype(int).astype(str)))
g2s, g2e = m("sleeper_id"), m("espn_id")
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4])) for f in sorted(glob.glob(f"{REPO}/data/archive/sleeper-proj-*.csv.gz"))])
SA = SA[SA.pos.isin(["QB", "RB", "WR", "TE"])].drop_duplicates(["season", "week", "sleeper_id"])[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"})
E = pd.concat([pd.read_csv(f, dtype={"espn_id": str}) for f in sorted(glob.glob(f"{ED}/espn_proj_20*.csv.gz"))])
E = E[E.pos.isin(["QB", "RB", "WR", "TE"])].drop_duplicates(["season", "week", "espn_id"])[["season", "week", "espn_id", "proj"]].rename(columns={"espn_id": "eid", "proj": "es"})
D["sid"], D["eid"] = D.player_id.map(g2s), D.player_id.map(g2e)
D = D.merge(SA, on=["season", "week", "sid"], how="left").merge(E, on=["season", "week", "eid"], how="left")
if "--with-sleeper" in sys.argv: D = D[D.sl.notna()].reset_index(drop=True)   # (Dec 19) rows Sleeper projected: players the page actually blends
D["w"] = D.position.map(BL); D["page"] = np.where(D.sl.notna(), D.sl + D.w * (D.ours - D.sl), D.ours)
say(f"# J24 Step 1(a): {len(D)} player-weeks 2022-2025; with Sleeper {D.sl.notna().mean():.1%}, with ESPN {D.es.notna().mean():.1%} (ESPN id matched for {D.eid.notna().mean():.1%})")
say("MAE on rows all three have: " + ", ".join(f"{k} {np.abs(D.ppr - D[k])[D.sl.notna() & D.es.notna()].mean():.3f}" for k in ("ours", "sl", "es", "page")))
GRID = np.round(np.arange(0, 1.0001, 0.05), 2)
def shown(x, we): return np.where(x.es.notna(), x.page + we * (x.es - x.page), x.page)
def fitw(x): return GRID[np.argmin([np.abs(x.ppr - shown(x, g)).mean() for g in GRID])]
def spear(p, y, wk): return pd.DataFrame(dict(w=wk, p=p, y=y)).groupby("w").apply(lambda g: g.p.rank().corr(g.y.rank())).mean()
for mode in ("walk-forward", "season held out"):
    say(f"\n## {mode}")
    for pos in ["QB", "RB", "WR", "TE", "ALL"]:
        X = D if pos == "ALL" else D[D.position == pos]; parts, ws = [], []
        for S in (2022, 2023, 2024, 2025):
            tr = X[X.season < S] if mode == "walk-forward" else X[X.season != S]
            if not len(tr): continue
            if pos == "ALL":   # each position's own weight
                te = X[X.season == S].copy(); te["new"] = np.nan
                for p in ["QB", "RB", "WR", "TE"]:
                    we = fitw(tr[tr.position == p]); mm = te.position == p; te.loc[mm, "new"] = shown(te[mm], we)
            else:
                we = fitw(tr); te = X[X.season == S].copy(); te["new"] = shown(te, we); ws.append(f"{S} {we:.2f}")
            parts.append(te)
        T = pd.concat(parts); d = np.abs(T.ppr - T.new) - np.abs(T.ppr - T.page); wk = (T.season * 100 + T.week).values
        g = pd.DataFrame(dict(w=wk, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = g["sum"].values, g["count"].values
        ix = rng.integers(0, len(s), (3000, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); lo, hi = np.percentile(bs, [2.5, 97.5])
        won = int((pd.Series(d.values).groupby(T.season.values).mean() < 0).sum()); ns = T.season.nunique()
        rk = spear(T.new.values, T.ppr.values, wk) - spear(T.page.values, T.ppr.values, wk)
        need = 3 if ns == 4 else 2
        say(f"  {pos:4} page MAE {np.abs(T.ppr - T.page).mean():.3f} -> {np.abs(T.ppr - T.new).mean():.3f}  Δ{d.mean():+.4f} [{lo:+.4f},{hi:+.4f}] better {won}/{ns}  rank {rk:+.4f}"
            + (f"  ESPN weight by season: {', '.join(ws)}" if ws else "") + f" -> {'PASS' if hi < 0 and won >= need and rk >= 0 else 'no'}")
open(OUT, "w").write("\n".join(lines) + "\n")
