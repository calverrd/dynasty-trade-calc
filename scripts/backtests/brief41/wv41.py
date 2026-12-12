"""Fable brief 41, part 2b: Scout -> Waivers "Role change", "Box-score fluke?" and "1-game spike", graded on the next four
weeks. The rule is index.html usageMap / usageBadges, applied to the site's own data/stats/<season>.json at every week 4-13
of 2016-2025. See PREREGISTERED.txt. Usage: python3 wv41.py REPO"""
import sys, json, numpy as np, pandas as pd
ROOT = sys.argv[1]; NB = 2000; rng = np.random.default_rng(41)
ROSTERED = {"QB": 30, "RB": 60, "WR": 72, "TE": 24}
def ppr(r): return (r["py"] * 0.04 + r["ptd"] * 4 - r["int"] * 2 + r["p2"] * 2 + r["ry"] * 0.1 + r["rtd"] * 6 + r["r2"] * 2 + r["rec"] + r["cy"] * 0.1 + r["ctd"] * 6 + r["c2"] * 2 - r["fl"] * 2 + r["sttd"] * 6)
def tdpts(r): return 6 * (r["rtd"] + r["ctd"]) + 4 * r["ptd"]
def agg(rs):
    g = len(rs)
    if not g: return None
    xr = [r for r in rs if r["xfp"] is not None]; sn = [r for r in rs if r["snpp"] > 0]
    ptsx = sum(r["fp"] for r in xr); tdx = sum(tdpts(r) for r in xr)
    return dict(g=g, xg=len(xr), pprall=sum(r["fp"] for r in rs) / g, pprpg=(ptsx / len(xr)) if xr else 0.0, td=(tdx / ptsx) if ptsx > 0 else 0.0,
                xfpg=(sum(r["xfp"] for r in xr) / len(xr)) if xr else 0.0, hasX=any((r["xfp"] or 0) > 0 for r in xr),
                snpp=(sum(r["snpp"] for r in sn) / len(sn)) if sn else None, tsh=100 * sum(r["tsh"] for r in rs) / g, carg=sum(r["car"] for r in rs) / g)
out = []
for season in range(2016, 2026):
    d = json.load(open(f"{ROOT}/data/stats/{season}.json")); C = d["cols"]; P = []
    for pid, p in d["players"].items():
        if p["pos"] not in ROSTERED: continue
        rows = []
        for a in p["rows"]:
            r = dict(zip(C, a)); x = r["xfp"]
            for k in C:
                if k not in ("tm", "opp", "xfp") and r[k] is None: r[k] = 0
            r["xfp"] = x; r["fp"] = ppr(r)
            if (r["snp"] or 0) > 0 or (r["car"] + r["tgt"] + r["att"]) > 0: rows.append(r)
        if rows: P.append((pid, p["n"], p["pos"], sorted(rows, key=lambda r: r["w"])))
    last_w = int(d["weeks"])
    for W in range(4, 14):
        if W + 4 > last_w: continue
        recs = []
        for pid, n, pos, rows in P:
            past = [r for r in rows if r["w"] <= W]; fut = [r for r in rows if W < r["w"] <= W + 4]
            if not past: continue
            L, R = agg(past[-3:]), agg(past[:-3]); lastW = past[-1]["w"]
            recs.append(dict(season=season, W=W, pid=pid, n=n, pos=pos, L=L, R=R, recent=lastW >= W - 3, tot=sum(r["fp"] for r in past), g=len(past),
                             nx_g=len(fut), nx_ppg=(sum(r["fp"] for r in fut) / len(fut)) if fut else np.nan, nx_xfp=np.nanmean([r["xfp"] if r["xfp"] is not None else np.nan for r in fut]) if fut else np.nan))
        df = pd.DataFrame(recs)
        df["rk"] = df.groupby("pos").tot.rank(ascending=False, method="first"); df["poolA"] = [r > ROSTERED[p] for r, p in zip(df.rk, df.pos)]
        for pool in ("A", "B"):
            sub = df[df.poolA] if pool == "A" else df
            thr = {}
            for pos in ROSTERED:
                xs = sorted(r.L["xfpg"] for r in sub[sub.pos == pos].itertuples() if r.recent and r.L["hasX"])
                thr[pos] = xs[int(np.floor(0.75 * (len(xs) - 1)))] if xs else np.inf
            for r in sub.itertuples():
                L, R = r.L, r.R; tag = "none"; top = up = False
                if r.recent and L["hasX"]:
                    top = L["xfpg"] >= thr[r.pos] and L["xfpg"] >= 5
                    if R and R["g"] >= 2:
                        up = ((L["snpp"] is not None and R["snpp"] is not None and L["snpp"] - R["snpp"] >= 10) or (L["tsh"] - R["tsh"] >= 5 and L["tsh"] >= 1.4 * max(R["tsh"], 0.1)) or (L["carg"] - R["carg"] >= 4 and L["carg"] >= 1.4 * max(R["carg"], 0.1)))
                    else: up = (L["snpp"] or 0) >= 50
                    if top and up: tag = "role"
                    elif L["pprpg"] >= L["xfpg"] + 5 and L["pprpg"] >= 1.5 * L["xfpg"] and L["td"] >= 0.4: tag = "fluke" if L["xg"] >= 2 else "spike"
                out.append((pool, season, r.W, r.pid, r.n, r.pos, tag, bool(top), bool(up), bool(r.recent and L["hasX"]), L["pprall"], L["pprpg"], L["xfpg"], r.g, r.nx_g, r.nx_ppg, r.nx_xfp, R["pprall"] if R else np.nan, R is None or R["g"] < 2))
D = pd.DataFrame(out, columns=["pool", "season", "W", "pid", "n", "pos", "tag", "top", "up", "elig", "l3", "l3x", "xfpg", "g", "nx_g", "nx_ppg", "nx_xfp", "prior_ppg", "newcomer"])
D.to_pickle("wv_rows.pkl")
def matched(T, Cn, key, tol=1.5, k=5):
    """each tagged row against the k nearest untagged rows (same pool, season, week, position) on `key`, within tol"""
    res = []
    for (s, w, pos), t in T.groupby(["season", "W", "pos"]):
        c = Cn[(Cn.season == s) & (Cn.W == w) & (Cn.pos == pos)]
        if not len(c): continue
        cv, cy, cg, cl = c[key].values, c.nx_ppg.values, c.nx_g.values, c.l3.values
        for r in t.itertuples():
            dist = np.abs(cv - getattr(r, key)); idx = np.argsort(dist)[:k]; idx = idx[dist[idx] <= tol]
            if not len(idx): continue
            ok = idx[~np.isnan(cy[idx])]
            res.append((s, r.nx_ppg, np.mean(cy[ok]) if len(ok) else np.nan, r.nx_g == 0, np.mean(cg[idx] == 0), r.l3, np.mean(cl[idx]), r.pos))
    return pd.DataFrame(res, columns=["season", "y", "cy", "miss", "cmiss", "l3", "cl3", "pos"])
def report(M, want):
    m = M.dropna(subset=["y", "cy"]); per = m.groupby("season").apply(lambda x: (x.y - x.cy).mean()); ys = list(per.index)
    bs = [per.loc[rng.choice(ys, len(ys))].mean() for _ in range(NB)]; sign = int((per > 0).sum()) if want > 0 else int((per < 0).sum())
    return (f"{len(M)} tags, {len(m)} with a later game and a match | last 3: {m.l3.mean():.1f} PPG (matches {m.cl3.mean():.1f}) | next 4 weeks: {m.y.mean():.2f} PPG against {m.cy.mean():.2f} | difference {per.mean():+.2f} ({np.percentile(bs, 5):+.2f} to {np.percentile(bs, 95):+.2f}), "
            f"{'above' if want > 0 else 'below'} matches in {sign} of {len(ys)} seasons | no game in the 4 weeks: {100 * M.miss.mean():.0f}% against {100 * M.cmiss.mean():.0f}%"), per.mean(), np.percentile(bs, 5), np.percentile(bs, 95), sign
for pool, nm in (("A", "POOL A (main): players outside the top 30 QB / 60 RB / 72 WR / 24 TE by points to date"), ("B", "POOL B: everyone")):
    X = D[D.pool == pool]; print(f"\n{nm}\n  player-weeks {len(X)}; tags: role change {int((X.tag == 'role').sum())}, fluke {int((X.tag == 'fluke').sum())}, 1-game spike {int((X.tag == 'spike').sum())}; a week's list averages {(X.tag == 'role').sum() / X.groupby(['season', 'W']).ngroups:.1f} role changes, {(X.tag == 'fluke').sum() / X.groupby(['season', 'W']).ngroups:.1f} flukes, {(X.tag == 'spike').sum() / X.groupby(['season', 'W']).ngroups:.1f} spikes")
    U = X[X.tag == "none"]
    txt, *_ = report(matched(X[X.tag == "role"], U, "l3"), +1); print("  ROLE CHANGE against untagged players with the same last-3 PPG:\n    " + txt)
    for pos in ("QB", "RB", "WR", "TE"):
        m = matched(X[(X.tag == "role") & (X.pos == pos)], U, "l3"); 
        if len(m) > 20: print(f"      {pos}: " + report(m, +1)[0])
    txt, *_ = report(matched(X[X.tag == "role"], U[U.top & ~U.up], "xfpg"), +1); print("  ROLE CHANGE against untagged players who clear the same xFP bar but did not jump (matched on xFP/G):\n    " + txt)
    for sub, lab in ((X[(X.tag == "role") & ~X.newcomer], "jumped (2+ earlier games)"), (X[(X.tag == "role") & X.newcomer], "newcomer (under 2 earlier games, 50%+ snaps)")):
        m = matched(sub, U, "l3"); print(f"      {lab}: " + (report(m, +1)[0] if len(m) > 20 else f"{len(m)} tags, too few"))
    txt, *_ = report(matched(X[X.tag == "fluke"], U, "l3"), -1); print("  BOX-SCORE FLUKE? against untagged players with the same last-3 PPG:\n    " + txt)
    txt, *_ = report(matched(X[X.tag == "spike"], U, "l3"), -1); print("  1-GAME SPIKE against untagged players with the same last-3 PPG:\n    " + txt)
    for tag in ("role", "fluke", "spike"):
        t = X[(X.tag == tag) & X.nx_ppg.notna()]; print(f"    {tag}: own last-3 PPG {t.l3.mean():.1f} -> next-4 PPG {t.nx_ppg.mean():.1f} (kept {100 * t.nx_ppg.mean() / t.l3.mean():.0f}%); xFP/G {t.xfpg.mean():.1f} -> {t.nx_xfp.mean():.1f}")
    u = U[U.elig & U.nx_ppg.notna() & (U.l3 >= 8)]; print(f"    untagged with 8+ last-3 PPG: {u.l3.mean():.1f} -> {u.nx_ppg.mean():.1f} (kept {100 * u.nx_ppg.mean() / u.l3.mean():.0f}%)")
