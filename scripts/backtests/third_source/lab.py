#!/usr/bin/env python3
"""J24's first half (PLAN.md): ESPN's weekly projection as a third source in the live weekly number (S4: our model, Sleeper, the experts' consensus and team context).
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab ESPN_DIR=~/more_raw/espn python3 lab.py {--check | --selftest | --run | --hole}
--check: who has an ESPN number; no result is read. --selftest: made-up ESPN numbers only. --run: once. Never reads 2026."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.path[:0] = [os.path.join(HERE, "..", "proj_dec28"), os.path.join(HERE, "..")]; sys.argv = ["cons.py", "check"]
from stamp import stamp                     # noqa: E402
import numpy as np, pandas as pd            # noqa: E402,E401
import cons as C                            # noqa: E402
NEW = ["es", "esgap", "has_es"]; YEARS = (2022, 2023, 2024, 2025)
HOLE = .2                                   # a week where more than this share of the men Sleeper has at 4 or more stand at 0 with ESPN is a hole in the file, not a forecast. Hand-set after the run (Fable, Dec 31): 86% in 2023's Week 1, 1.7% at most in any other
LATE = (1., 4.)                             # a late scratch: ESPN at 1 or under where Sleeper still has 4 or more. The result has to hold without them: they are news, not a better forecast


def espn():
    E = pd.concat([pd.read_csv(f, dtype={"espn_id": str}, usecols=["season", "week", "espn_id", "pos", "proj"]) for f in sorted(glob.glob(os.path.join(os.path.expanduser(os.environ["ESPN_DIR"]), "espn_proj_20*.csv.gz")))]); E = E[E.pos.isin(C.POS) & E.season.between(2018, 2025)]
    I = pd.read_csv(os.path.join(os.path.expanduser(os.environ["RAW_DIR"]), "db_playerids.csv"), low_memory=False)[["gsis_id", "espn_id"]].dropna(); I["espn_id"] = pd.to_numeric(I.espn_id, errors="coerce"); I = I.dropna(); I["espn_id"] = I.espn_id.astype(int).astype(str); I = I.drop_duplicates("espn_id").drop_duplicates("gsis_id")
    E = E.merge(I, on="espn_id").rename(columns={"gsis_id": "player_id", "proj": "es_raw"}); E["player_id"] = E.player_id.astype(object); assert not E.duplicated(["season", "week", "player_id"]).any(); return E[["season", "week", "player_id", "es_raw"]]


def rows():
    G, F = C.rows(); G = G[G.season <= 2025].reset_index(drop=True); n = len(G); G = G.merge(espn(), on=["season", "week", "player_id"], how="left"); assert len(G) == n; return put(G), F
def holes(G): q = G[(G.sl >= LATE[1]) & G.es_raw.notna()]; z = (q.es_raw <= 0).groupby([q.season, q.week]).mean(); return z[z > HOLE]
def mended(G): h = set(holes(G).index); G = G.copy(); G.loc[[k in h for k in zip(G.season, G.week)], "es_raw"] = np.nan; return put(G)      # a hole is no number, as the form has it for any man without one
def put(G): G = G.copy(); G["has_es"] = G.es_raw.notna() * 1.0; G["es"] = G.es_raw.fillna(G.sl); G["esgap"] = G.es - G.sl; return G


def season(G, S, F):
    """C.season's number and the same with ESPN's three columns beside the others; the base both correct is the same"""
    FE = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW + C.CONS; tr, te = G[G.season < S].copy(), G[G.season == S].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0
    for x in (tr, te): x["ep"] = C.curve(tc, x); x["E"] = (x.inc + C.WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl
    for c, f in (("now", FE), ("new", FE + NEW)): te[c] = (te.E + np.where(h, C.Fit(tr, f, base="E")(te), 0)).clip(lower=0).values
    return te
def graded(G, F): return pd.concat([season(G, S, F) for S in YEARS]).reset_index(drop=True)


def gap(R, a, b, al=.025): d = (R[a] - R.ppr) ** 2 - (R[b] - R.ppr) ** 2; lo, hi, _ = C.W25.rng_(d, R, al) if al != .025 else C.W25.rng_(d, R); s = d.groupby(R.season).mean(); return d.mean(), lo, hi, int((s < 0).sum()), len(s)
def pairs(R, a, b): x, y, k, _, _ = C.ss(R, a, b); return 100 * x, 100 * y, k
def verdict(R, say=print):
    d, lo, hi, up, n = gap(R, "new", "now"); pa, pb, k = pairs(R, "new", "now"); bad = []
    say(f"all four ({len(R)} games): squared error {((R.now - R.ppr) ** 2).mean():.2f} to {((R.new - R.ppr) ** 2).mean():.2f}, {d:+.3f} [95% {lo:+.3f}, {hi:+.3f}], lower in {up} of {n} seasons; close calls right {pb:.2f} to {pa:.2f} in 100 ({k})")
    for p in C.POS: q = R[R.position == p].reset_index(drop=True); e, l, u, s, m = gap(q, "new", "now"); a, b, _ = pairs(q, "new", "now"); bad.append(l > 0); say(f"  {p} ({len(q)}): {e:+.3f} [{l:+.3f}, {u:+.3f}], {s} of {m}; close calls {b:.2f} to {a:.2f}; points off {(q.now - q.ppr).abs().mean():.3f} to {(q.new - q.ppr).abs().mean():.3f}")
    late = (R.es_raw <= LATE[0]) & (R.sl >= LATE[1]); q = R[~late].reset_index(drop=True); e, l, u, s, m = gap(q, "new", "now"); say(f"  without {int(late.sum())} late scratches (ESPN at {LATE[0]:g} or under, Sleeper at {LATE[1]:g} or over): {e:+.3f} [{l:+.3f}, {u:+.3f}], {s} of {m}")
    r = dict(closer=hi < 0, seasons=up >= 3, calls=pa >= pb, position=not any(bad), late=e < 0); say("  " + ", ".join(f"{a} {'yes' if b else 'NO'}" for a, b in r.items())); return all(r.values())


if __name__ == "__main__":
    print(stamp(__file__)); G, F = rows()
    if ARGS[0] == "--check":
        print("games with a Sleeper number, and how many have an ESPN number (no result is read here)"); g = G.groupby(["season", "position"]).has_es.agg(["size", "mean"]).unstack(); print((g["mean"] * 100).round(1).to_string()); print(g["size"].to_string())
        x = G[G.has_es > 0]; print(f"ESPN and Sleeper: correlation {x.es.corr(x.sl):.3f}, {(x.es - x.sl).abs().mean():.2f} points apart on average; late scratches {int(((x.es_raw <= LATE[0]) & (x.sl >= LATE[1])).sum())}"); z = holes(G); print("weeks ESPN's file has no numbers for (0 for men Sleeper has at 4 or more): " + (", ".join(f"{y} Week {w} ({v:.0%})" for (y, w), v in z.items()) or "none")); sys.exit()
    if ARGS[0] == "--hole":      # after the result, a control and not a new form: the same fit with the hole read as no number
        R = graded(mended(G), F); print("CONTROL: the hole in ESPN's file read as no number\n"); verdict(R); q = R[R.has_es > 0].reset_index(drop=True); print(f"  ESPN's number by itself: squared error {((q.es - q.ppr) ** 2).mean():.2f}, Sleeper's {((q.sl - q.ppr) ** 2).mean():.2f}, ours {((q.now - q.ppr) ** 2).mean():.2f}, with ESPN {((q.new - q.ppr) ** 2).mean():.2f} ({len(q)} games)"); sys.exit()
    if ARGS[0] == "--selftest":
        r = np.random.default_rng(24)
        for nm in ("no news", "a little news"):      # the made-up third number: Sleeper's with noise; or 4% of the way from there to what happened, with the same noise
            H = G.copy(); z = H.sl + (.04 * (H.ppr - H.sl) if nm != "no news" else 0) + r.normal(0, 2, len(H)); H["es_raw"] = z.clip(lower=0).where(G.es_raw.notna()); R = graded(put(H), F); print(f"-- made-up third source, {nm}"); ok = verdict(R); assert ok == (nm != "no news"), nm
        R0 = pd.read_pickle(os.path.expanduser("~/proj_lab/where/R.pkl")); k = ["season", "week", "player_id"]; a, b = R.sort_values(k), R0.sort_values(k); assert len(a) == len(b) and np.abs(a.now.values - b.S4.values).max() < 1e-9; print("the number without ESPN is the live form's, to the digit"); sys.exit()
    assert ARGS[0] == "--run"; R = graded(G, F); assert (np.abs(R.new - R.now) > 1e-9).any(); print("2022-2025, each season by fits on the ones before it (2018 on); games a man played with a Sleeper number\n"); ok = verdict(R); print("\nTHE RULE: " + ("PASS" if ok else "no pass")); print("\nReport only")
    q = R[R.ecr.notna()].reset_index(drop=True); print("  close calls against the experts' own ranks (ranked games): " + ", ".join(f"{n} {pairs(q, c, 'ep')[0]:.2f} v {pairs(q, c, 'ep')[1]:.2f}" for n, c in (("now", "now"), ("with ESPN", "new")))); q = R[R.has_es > 0].reset_index(drop=True); print(f"  ESPN's number by itself: squared error {((q.es - q.ppr) ** 2).mean():.2f}, Sleeper's {((q.sl - q.ppr) ** 2).mean():.2f}, ours {((q.now - q.ppr) ** 2).mean():.2f}, with ESPN {((q.new - q.ppr) ** 2).mean():.2f} ({len(q)} games)")
    R[["season", "week", "player_id", "position", "ppr", "now", "new", "es_raw", "sl", "S" if "S" in R else "E"]].to_pickle(os.path.expanduser("~/proj_lab/where/third.pkl"))
