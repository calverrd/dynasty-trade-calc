#!/usr/bin/env python3
"""J167 (PLAN.md): the quarterbacks' own build in the place of our old model at quarterback in the live mix, on 2022-2025, which no step-by-step number has been scored on. 2026 is read by --jan alone.
usage: (third_source/lab.py's folders) python3 lab.py QB.pkl {--selftest | --run | --practice | --jan}      --run: once, spent. --jan: the second look, once: 2026 added, when it is final and J24's answer is on file. --practice: the second look's own steps with 2025 in 2026's place, which has to give --run's numbers back"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FILE, MODE = sys.argv[1], sys.argv[2]; assert MODE in ("--selftest", "--run", "--practice", "--jan"); sys.argv = ["lab.py", "--none"]; sys.path[:0] = [os.path.join(HERE, "..")]
import numpy as np, pandas as pd            # noqa: E402,E401
from stamp import stamp                     # noqa: E402
s_ = importlib.util.spec_from_file_location("j153", os.path.join(HERE, "..", "espn_lines", "lab.py")); E = importlib.util.module_from_spec(s_); s_.loader.exec_module(E); J, C = E.J, E.C; K = ["season", "week", "player_id"]
LEAST, OTHERS = .3, .03      # the quarterbacks' squared error has to fall by at least this (half a percent of about 60), and nobody else's may rise by more than the other. Hand-set before the run (NUMBERS N355)


def number(G, c):
    """c at quarterback in the place of our old model, in the blend and in the inputs; the men our model has no number for keep Sleeper's, as now. Nobody else is touched"""
    H = G.copy(); m = (H.position == "QB") & H.inpool.astype(bool); H.loc[m, "oursf"] = H.loc[m, c]; H["gap"] = H.oursf - H.sl; H["inc"] = H.sl + H.w * H.gap; return H


def score(G, F, c, yrs):
    """today's number (now), it with the new build (new), and both with ESPN's number in (now_es, new_es); each season fitted as the live form is, on the seasons before it"""
    f = lambda Q: pd.concat([E.season(Q, S, F, ("now", "new")) for S in yrs]).reset_index(drop=True); a, b = f(G), f(number(G, c)); assert (a[K].values == b[K].values).all(); R = a.rename(columns={"new": "now_es"}); R["new"], R["new_es"] = b.now.values, b.new.values; return R.merge(G[K + ["ours", "inpool", c]].rename(columns={c: "own"}), on=K, how="left")


def verdict(R, say=print):
    q, o = R[R.position == "QB"].reset_index(drop=True), R[R.position != "QB"].reset_index(drop=True); d, lo, hi, up, n = J.gap(q, "new", "now"); x, y, k = J.pairs(q, "new", "now"); e, l2, h2, u2, _ = J.gap(q, "new_es", "now_es"); u, v, _ = J.pairs(q, "new_es", "now_es"); z, zl, zh, _, _ = J.gap(o, "new", "now"); sq = lambda w, c: ((w[c] - w.ppr) ** 2).mean()
    say(f"  quarterbacks, {len(q)} games: squared error {sq(q, 'now'):.2f} to {sq(q, 'new'):.2f}, {d:+.3f} [95% {lo:+.3f}, {hi:+.3f}], lower in {up} of {n} seasons ({', '.join(f'{s} {sq(g, chr(110) + chr(101) + chr(119)) - sq(g, chr(110) + chr(111) + chr(119)):+.2f}' for s, g in q.groupby('season'))}); average miss {(q.now - q.ppr).abs().mean():.3f} to {(q.new - q.ppr).abs().mean():.3f}; close calls right {y:.2f} to {x:.2f} in 100 ({k})")
    say(f"  with ESPN in: {e:+.3f} [{l2:+.3f}, {h2:+.3f}], {u2} of {n}; close calls {v:.2f} to {u:.2f}. Everybody else, {len(o)} games: {z:+.3f} [{zl:+.3f}, {zh:+.3f}]")
    r = {f"{LEAST} or more": d <= -LEAST, "its range under 0": hi < 0, f"{n - 1} of {n} seasons": up >= n - 1, "lower with ESPN in": e < 0, "close calls not fewer": x >= y, "nobody else worse": z <= OTHERS}; say("  " + "; ".join(f"{a}: {'yes' if b else 'NO'}" for a, b in r.items())); return all(r.values()), d


def rows(last):
    """J153's rows up to a season. 2026's men with no stat line from ESPN have no gap there, as everybody without one"""
    if last == 2025: return E.rows()
    J.LAST, C.W26 = last, 18; G, F = J.rows(); G = J.mended(G); L = E.lines()[K + ["other"] + ["e" + c[1:] for c in E.IDS]]; L["player_id"] = L.player_id.astype(object); n = len(G); G = G.merge(L, on=K, how="left"); assert len(G) == n and G.season.max() == last; return E.put(G), F


def read(last=2025):
    G, F = rows(last); q = pd.read_pickle(FILE); q["own"] = (q.steps + q.straight) / 2; q["player_id"] = q.player_id.astype(object); n = len(G); G = G.merge(q[K + ["own"]], on=K, how="left"); assert len(G) == n and G.loc[G.position == "QB", "own"].notna().all() and G.season.max() == last; return G, F


def second(last, say=print):
    """the second look: every season since 2022 together, the first look's rule with one season of them allowed to go the wrong way"""
    G, F = read(last); yrs = tuple(range(2022, last + 1)); R = score(G, F, "own", yrs); say(f"\nTHE SECOND LOOK: {yrs[0]}-{yrs[-1]}, each season fitted on the seasons before it"); ok, _ = verdict(R, say); say("PASS" if ok else "NO PASS: it stops here (PLAN.md)"); return R


if __name__ == "__main__":
    if MODE == "--practice": second(2025); sys.exit()
    if MODE == "--jan":
        from season_final import BUILD, once, require_final; raw = os.path.expanduser(os.environ["RAW_DIR"]); games = require_final(os.path.join(raw, "games.csv"), BUILD); first = os.path.join(HERE, "..", "third_source", "out", "jan.txt"); assert os.path.exists(first), "J24's exam reads 2026 first: its answer isn't on file (third_source/out/jan.txt)"
        with once(os.path.join(HERE, "out", "jan.txt"), raw): print(stamp(__file__)); J.LAST, C.W26 = 2026, 18; G = J.rows()[0]; J.full(J.mended(G), games, 2026, set(J.holes(G).index)); second(2026)      # full: stops unless every week, every team, the ranks, the team context and ESPN's number are there
        sys.exit()
    G, F = read()
    if MODE == "--selftest":      # made-up numbers in the build's place: one that knows a part of the result has to pass, one that knows nothing and today's own model mustn't. The build's own number on 2022-2025 isn't scored here
        rng = np.random.default_rng(167); G["truth"], G["noise"] = G.ppr * .15 + G.ours.fillna(G.sl) * .85, G.sl + rng.normal(0, 3, len(G)); G["same"] = G.ours.where(G.inpool.astype(bool), G.sl)
        for c, want in (("truth", True), ("noise", False), ("same", False)):
            print(c); R = score(G, F, c, E.NEW); ok, d = verdict(R); assert ok == want, c
            if c == "same": assert abs(d) < 1e-9, "the same number in its own place has to change nothing"
        sys.exit(print("selftest ok"))
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "run once"; L = []; say = lambda *a: (print(*a, flush=True), L.append(" ".join(map(str, a)))); say(stamp(__file__)); R = score(G, F, "own", E.NEW); say("\nTHE LOOK: 2022-2025, each season fitted on the seasons before it"); ok, d = verdict(R, say)
    say("PASS" if ok else "NO PASS" + (": right way, its range crosses 0. 2026 is added in January, once (PLAN.md)" if d < 0 else ""))
    q = R[(R.position == "QB") & R.inpool.astype(bool)]; say(f"\nReport only. By themselves, {len(q)} games our old model has a number for, average miss and squared error: " + ", ".join(f"{n} {(q[c] - q.ppr).abs().mean():.3f} / {((q[c] - q.ppr) ** 2).mean():.2f}" for n, c in (("our old model", "ours"), ("the new build", "own"), ("Sleeper", "sl"))))
    for s, g in q.groupby("season"): say(f"  {s}: " + ", ".join(f"{((g[c] - g.ppr) ** 2).mean():.2f}" for c in ("ours", "own", "sl")))
    open(out, "w").write("\n".join(L) + "\n"); R.to_pickle(os.path.expanduser("~/proj_lab/where/own_qb.pkl"))
