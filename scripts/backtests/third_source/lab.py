#!/usr/bin/env python3
"""J24's first half (PLAN.md): ESPN's weekly projection as a third source in the live weekly number (S4: our model, Sleeper, the experts' consensus and team context).
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab ESPN_DIR=~/more_raw/espn python3 lab.py {--check | --selftest | --run | --hole | --practice | --jan}
--check: who has an ESPN number; no result is read. --selftest: made-up ESPN numbers only. --run: once, spent. None of these reads 2026.
--jan: the exam, once, when 2026 is final and ESPN's 2026 file is in ESPN_DIR (PLAN.md, "January's exam" and its amendment); --check --jan: who has an ESPN number in 2026, no result read. --practice: the exam's own steps on 2025, all seen before"""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.path[:0] = [os.path.join(HERE, "..", "proj_dec28"), os.path.join(HERE, "..")]; sys.argv = ["cons.py", "check"]
from stamp import stamp                     # noqa: E402
import numpy as np, pandas as pd            # noqa: E402,E401
import cons as C                            # noqa: E402
JAN = "--jan" in ARGS; LAST = 2026 if JAN else 2025; C.W26 = 18 if JAN else C.W26
HALF = .09                                  # the exam's first line: 2026's own gain is at least this, half of what 2022-2025 showed (0.18 with the hole mended). Filed Jan 1 2027 before any 2026 number with ESPN was scored (NUMBERS N325; power.py)
NEW = ["es", "esgap", "has_es"]; YEARS = (2022, 2023, 2024, 2025)
HOLE = .2                                   # a week where more than this share of the men Sleeper has at 4 or more stand at 0 with ESPN is a hole in the file, not a forecast. Hand-set after the run (Fable, Dec 31): 86% in 2023's Week 1, 1.7% at most in any other
LATE = (1., 4.)                             # a late scratch: ESPN at 1 or under where Sleeper still has 4 or more. The result has to hold without them: they are news, not a better forecast


def espn():
    E = pd.concat([pd.read_csv(f, dtype={"espn_id": str}, usecols=["season", "week", "espn_id", "pos", "proj"]) for f in sorted(glob.glob(os.path.join(os.path.expanduser(os.environ["ESPN_DIR"]), "espn_proj_20*.csv.gz")))]); E = E[E.pos.isin(C.POS) & E.season.between(2018, LAST)]
    I = pd.read_csv(os.path.join(os.path.expanduser(os.environ["RAW_DIR"]), "db_playerids.csv"), low_memory=False)[["gsis_id", "espn_id"]].dropna(); I["espn_id"] = pd.to_numeric(I.espn_id, errors="coerce"); I = I.dropna(); I["espn_id"] = I.espn_id.astype(int).astype(str); I = I.drop_duplicates("espn_id").drop_duplicates("gsis_id")
    E = E.merge(I, on="espn_id").rename(columns={"gsis_id": "player_id", "proj": "es_raw"}); E["player_id"] = E.player_id.astype(object); assert not E.duplicated(["season", "week", "player_id"]).any(); return E[["season", "week", "player_id", "es_raw"]]


def rows():
    G, F = C.rows(); G = G[G.season <= LAST].reset_index(drop=True); n = len(G); G = G.merge(espn(), on=["season", "week", "player_id"], how="left"); assert len(G) == n; return put(G), F
def holes(G): q = G[(G.sl >= LATE[1]) & G.es_raw.notna()]; z = (q.es_raw <= 0).groupby([q.season, q.week]).mean(); return z[z > HOLE]
def mended(G): h = set(holes(G).index); G = G.copy(); G.loc[[k in h for k in zip(G.season, G.week)], "es_raw"] = np.nan; return put(G)      # a hole is no number, as the form has it for any man without one
def put(G): G = G.copy(); G["has_es"] = G.es_raw.notna() * 1.0; G["es"] = G.es_raw.fillna(G.sl); G["esgap"] = G.es - G.sl; return G


def full(G, games, season, gone=()):
    """stops unless every game of the season is over, every team that played in a week has rows in it, and those rows hold the experts' ranks, the team context and ESPN's number: each falls back without a word where it is missing. gone: the weeks that are a hole in ESPN's file"""
    g = games[(games.season == season) & (games.game_type == "REG")]; N = G[G.season == season]; assert len(g) == 272 and g.home_score.notna().all(), f"{len(g)} games in the schedule file, {int(g.home_score.isna().sum())} without a score"; tm = "team" if "team" in N else "recent_team"
    for w in range(1, 19): miss = (set(g[g.week == w].home_team) | set(g[g.week == w].away_team)) - set(N[N.week == w][tm]); assert not miss, f"Week {w}: no rows for {sorted(miss)}"
    for nm, ok, least, to in (("an experts' rank", N.ecr.notna(), .7, range(2, 18)), ("team context", N[C.TC.NEW].notna().all(axis=1), .99, range(1, 19)), ("an ESPN number", N.has_es > 0, .9, range(1, 19))):
        s = ok.groupby(N.week).mean(); low = [w for w in to if s.get(w, 0) < least and not (nm == "an ESPN number" and (season, w) in gone)]; assert not low, f"Weeks {low}: too few men with {nm} ({', '.join(f'{s.get(w, 0):.0%}' for w in low)})"


def exam(G, F, S, say=print):
    """the exam's lines on season S by itself, fitted on the seasons before it. G: the hole already read as no number"""
    R = season(G, S, F).reset_index(drop=True); d, lo, hi, _, _ = gap(R, "new", "now"); a, b, k = pairs(R, "new", "now"); g = lambda q: q.assign(wk=q.week); bad = []
    say(f"{S}, Weeks {R.week.min()}-{R.week.max()}, {len(R)} games: squared error {((R.now - R.ppr) ** 2).mean():.2f} to {((R.new - R.ppr) ** 2).mean():.2f}, {d:+.3f} [95% {lo:+.3f}, {hi:+.3f}]; close calls right {b:.2f} to {a:.2f} in 100 ({k})")
    W = np.array([(lambda z: (z[0] * z[2], z[1] * z[2], z[2]))(pairs(q.reset_index(drop=True), "new", "now")) for _, q in R.groupby("week")]); i = np.random.default_rng(24).integers(0, len(W), (2000, len(W))); c = (W[i, 0] - W[i, 1]).sum(1) / W[i, 2].sum(1); cl, ch = np.quantile(c, [.025, .975])
    for p in C.POS: q = R[R.position == p].reset_index(drop=True); e, l, u, _, _ = gap(q, "new", "now"); x, y, _ = pairs(q, "new", "now"); bad.append(l > 0); say(f"  {p} ({len(q)}): {e:+.3f} [{l:+.3f}, {u:+.3f}]; close calls {y:.2f} to {x:.2f}")
    late = (R.es_raw <= LATE[0]) & (R.sl >= LATE[1]); e, l, u, _, _ = gap(R[~late].reset_index(drop=True), "new", "now"); say(f"  without {int(late.sum())} late scratches: {e:+.3f} [{l:+.3f}, {u:+.3f}]")
    r = {f"its gain is {HALF} or more": d <= -HALF, f"close calls not shown worse ({a - b:+.2f} [{cl:+.2f}, {ch:+.2f}])": ch >= 0, "no position shown worse": not any(bad), "a gain without the late scratches": e < 0}; say("  " + "; ".join(f"{x}: {'yes' if y else 'NO'}" for x, y in r.items())); return all(r.values())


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
    if JAN and ARGS[0] == "--jan":
        import contextlib, subprocess; from season_final import BUILD, once, require_final; raw = os.path.expanduser(os.environ["RAW_DIR"]); games = require_final(os.path.join(raw, "games.csv"), BUILD); files = ["PLAN.md", "lab.py"]; assert not subprocess.run(["git", "-C", HERE, "status", "--porcelain", "--", *files], capture_output=True, text=True).stdout.strip(), "commit the plan and the code first"
        with once(os.path.join(HERE, "out", "jan.txt"), raw): print(stamp(__file__)); G, F = rows(); gone = set(holes(G).index); G = mended(G); full(G, games, 2026, gone); print("THE EXAM: " + ("PASS" if exam(G, F, 2026) else "no pass"))
        sys.exit()
    print(stamp(__file__)); G, F = rows()
    if ARGS[0] == "--practice":
        games = pd.read_csv(os.path.join(os.path.expanduser(os.environ["RAW_DIR"]), "games.csv"), low_memory=False); H = mended(G); full(H, games, 2025); print("PRACTICE on 2025, all seen before: no verdict"); exam(H, F, 2025)
        at = lambda *w: (H.season == 2025) & H.week.isin(w)
        for what, bad, g in (("a game not over", H, games.assign(home_score=games.home_score.where(~((games.season == 2025) & (games.week == 18))))), ("the rows cut at Week 15", H[~at(16, 17, 18)], games), ("old experts' ranks", H.assign(ecr=H.ecr.where(~at(17))), games), ("old team context", H.assign(**{C.TC.NEW[0]: H[C.TC.NEW[0]].where(~at(18))}), games), ("no ESPN file for two weeks", put(H.assign(es_raw=H.es_raw.where(~at(17, 18)))), games)):
            try: full(bad, g, 2025)
            except AssertionError as e: print(f"{what}: stops ({str(e)[:70]})")
            else: raise SystemExit(f"{what} got through")
        sys.exit()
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
