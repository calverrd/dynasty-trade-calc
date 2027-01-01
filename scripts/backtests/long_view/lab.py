#!/usr/bin/env python3
"""J137 (PLAN.md): the experts' rest-of-season rank as a word on how good a man is, in the weekly number with ESPN in it (J24's form).
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab ESPN_DIR=~/more_raw/espn python3 lab.py {--check | --selftest | --run}
--check: who has a rank; no result is read. --selftest: made-up ranks only. --run: once. Never reads 2026."""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.argv = ["lab.py", "--check"]
_s = importlib.util.spec_from_file_location("third", os.path.join(HERE, "..", "third_source", "lab.py")); T3 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T3)
import numpy as np, pandas as pd            # noqa: E402,E401
from stamp import stamp                     # noqa: E402
C = T3.C; RAW = os.path.expanduser(os.environ["RAW_DIR"]); NEW = ["lr", "lrgap", "has_lr"]; YEARS = T3.YEARS
OLD = 14                                    # a list older than two weeks at kickoff isn't used: the lists are weekly, two were missed in September 2024. Set before the run, not tried otherwise
TF = {"JAC": "JAX", "LAR": "LA", "OAK": "LV", "LVR": "LV", "SD": "LAC", "STL": "LA", "WSH": "WAS"}


def lists():
    """every list of the long view: the rest-of-season pages in season, the draft lists until the first of them. (d, player_id, position, rank among his position)"""
    F = pd.read_parquet(f"{RAW}/fpecr.parquet", columns=["fp_page", "page_type", "ecr_type", "id", "pos", "ecr", "scrape_date"]); F = F[(F.ecr_type == "rp") & F.page_type.isin([f"redraft-{p.lower()}" for p in C.POS] + ["redraft-offense"]) & F.pos.isin(C.POS)].copy(); F["d"] = pd.to_datetime(F.scrape_date.astype(str)); F["ros"] = F.fp_page.str.contains("/ros-")
    F["ecr"] = pd.to_numeric(F.ecr, errors="coerce"); I = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False); m = {str(int(a)): b for a, b in zip(pd.to_numeric(I.fantasypros_id, errors="coerce"), I.gsis_id) if pd.notna(a) and isinstance(b, str)}; F["player_id"] = F.id.astype(str).map(m); F = F.dropna(subset=["ecr", "player_id"])
    both = F.groupby("d").ros.transform("any"); F = F[F.ros | ~both]; F = F.sort_values("ecr").drop_duplicates(["d", "player_id"]); F["lrank"] = F.groupby(["d", "pos"]).ecr.rank(method="first"); return F[["d", "player_id", "pos", "lrank"]].sort_values("d")


def days():
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False); g = g[(g.game_type == "REG") & g.season.between(2018, 2025)]; g["gd"] = pd.to_datetime(g.gameday); t = pd.concat([g[["season", "week", "gd", f"{s}_team"]].set_axis(["season", "week", "gd", "tm"], axis=1) for s in ("home", "away")]); t["tm"] = t.tm.map(lambda x: TF.get(x, x)); return t


def rows():
    G, F = T3.rows(); n = len(G); c = next(c for c in ("team", "recent_team", "steam") if c in G); G["tm"] = G[c].map(lambda x: TF.get(str(x), str(x))); G = G.merge(days(), on=["season", "week", "tm"], how="left"); assert len(G) == n and G.gd.notna().mean() > .995, G.gd.notna().mean()
    G["ix"] = range(n); L = lists(); a = G[G.gd.notna()].sort_values("gd")[["ix", "gd", "player_id", "position"]]; a["player_id"] = a.player_id.astype(str); L["player_id"] = L.player_id.astype(str)      # the last list dated before his game's day
    M = pd.merge_asof(a, L.rename(columns={"d": "gd"}).assign(made=L.d.values), on="gd", by="player_id", allow_exact_matches=False, tolerance=pd.Timedelta(days=OLD)); M = M[M.pos == M.position]; assert (M.made < M.gd).all(); G["lrank"] = M.set_index("ix").lrank.reindex(G.ix).values; return G, F


def season(G, S, F):
    FE = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW + C.CONS + T3.NEW; tr, te = G[G.season < S].copy(), G[G.season == S].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0
    for x in (tr, te): x["ep"] = C.curve(tc, x); x["E"] = (x.inc + C.WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl; x["has_lr"] = x.lrank.notna() * 1.; x["lr"] = C.curve(tc, x, "lrank").fillna(x.sl); x["lrgap"] = x.lr - x.sl
    for c, f in (("now", FE), ("new", FE + NEW)): te[c] = (te.E + np.where(h, C.Fit(tr, f, base="E")(te), 0)).clip(lower=0).values
    return te
def graded(G, F): return pd.concat([season(G, S, F) for S in YEARS]).reset_index(drop=True)


def verdict(R, say=print):
    """J24's lines, its late-scratch one aside, at 97.5% for the whole"""
    d, lo, hi, up, n = T3.gap(R, "new", "now", .0125); pa, pb, k = T3.pairs(R, "new", "now"); bad = []
    say(f"all four ({len(R)} games): squared error {((R.now - R.ppr) ** 2).mean():.2f} to {((R.new - R.ppr) ** 2).mean():.2f}, {d:+.3f} [97.5% {lo:+.3f}, {hi:+.3f}], lower in {up} of {n} seasons; close calls right {pb:.2f} to {pa:.2f} in 100 ({k})")
    for p in C.POS: q = R[R.position == p].reset_index(drop=True); e, l, u, s, m = T3.gap(q, "new", "now"); a, b, _ = T3.pairs(q, "new", "now"); bad.append(l > 0); say(f"  {p} ({len(q)}): {e:+.3f} [95% {l:+.3f}, {u:+.3f}], {s} of {m}; close calls {b:.2f} to {a:.2f}")
    r = dict(closer=hi < 0, seasons=up >= 3, calls=pa >= pb, position=not any(bad)); say("  " + ", ".join(f"{a} {'yes' if b else 'NO'}" for a, b in r.items())); return all(r.values())


if __name__ == "__main__":
    print(stamp(__file__)); G, F = rows()
    if ARGS[0] == "--check":
        print("games, and the share with a long-view rank (no result is read here)"); print((100 * G.groupby(["season", "position"]).lrank.apply(lambda s: s.notna().mean())).unstack().round(1).to_string()); x = G[G.lrank.notna() & G.ecr.notna()]; print("how alike are this week's rank and the long one, by position:", x.groupby("position").apply(lambda q: round(q.lrank.corr(q.ecr, method="spearman"), 2)).to_dict())
        y = G[G.season >= 2022]; print(f"2022-2025: games with no weekly rank {y.ecr.isna().mean():.0%}; of those with a long one {y[y.ecr.isna()].lrank.notna().mean():.0%}"); sys.exit()
    if ARGS[0] == "--selftest":
        r = np.random.default_rng(137)
        for nm, k in (("no news", 0.), ("a little news", .05)):
            H = G.copy(); z = H.sl + k * (H.ppr - H.sl) + r.normal(0, 2, len(H)); H["lrank"] = (-z).where(H.lrank.notna()).groupby([H.season, H.week, H.position]).rank(method="first"); print(f"-- made-up long view, {nm}"); ok = verdict(graded(H, F)); assert ok == (k > 0), nm
        sys.exit()
    assert ARGS[0] == "--run"; R = graded(G, F); R3 = pd.read_pickle(os.path.expanduser("~/proj_lab/where/third.pkl")); k = ["season", "week", "player_id"]; assert np.abs(R.sort_values(k).now.values - R3.sort_values(k).new.values).max() < 1e-9; print("against J24's number (the live form with ESPN in), to the digit; 2022-2025, each season by fits on the ones before it\n"); ok = verdict(R); print("\nTHE RULE: " + ("PASS" if ok else "no pass"))
    q = R[R.ecr.notna()].reset_index(drop=True); print("\nReport only: close calls on ranked games, ours with it / ours without / the experts: " + " / ".join(f"{T3.pairs(q, c, 'ep')[0]:.2f}" for c in ("new", "now")) + f" / {T3.pairs(q, 'new', 'ep')[1]:.2f}"); q = R[R.ecr.isna()].reset_index(drop=True); print(f"  games with no weekly rank ({len(q)}): {T3.gap(q, 'new', 'now')[0]:+.3f}"); R[["season", "week", "player_id", "position", "ppr", "now", "new", "lrank"]].to_pickle(os.path.expanduser("~/proj_lab/where/long.pkl"))
