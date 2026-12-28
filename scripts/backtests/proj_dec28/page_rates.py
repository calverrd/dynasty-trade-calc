#!/usr/bin/env python3
"""PLAN.md, Amendment 2, "The rates the page states": the start / sit rates the page, METHODS and the README quote, counted by the function that made the ones printed there
now (dec24_day/wk_page.py's pairs(): close pairs inside each position's tier, the tier set on the average of the two numbers compared), for the number as built.
export_cons.py printed these with wk_lib's ss(), another count; today's number came out 57.39% against 56.30% there, where the page says 57.5% and 56.4%. This uses the page's own count.
usage: SL=... REPO=<the checkout with the build> RAW_DIR=... LAB_DIR=... python3 page_rates.py run       Never reads 2026 past Week 15. Fits nothing new: the same walk-forward fits as export_cons.py."""
import ast, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); assert sys.argv[1:] == ["run"], __doc__; sys.argv = [sys.argv[0], "check"]
import export_cons as X                                 # noqa: E402
from export_cons import *                               # noqa: E402,F403
from slib import TIER                                   # noqa: E402  stack_lab: the start / sit tiers by position
_n = next(n for n in ast.parse(open(os.path.join(HERE, "..", "dec24_day", "wk_page.py"), encoding="utf-8").read()).body if isinstance(n, ast.FunctionDef) and n.name == "pairs")
_ns = {"np": np, "pd": pd, "TIER": TIER}; exec(compile(ast.Module([_n], []), "wk_page.pairs", "exec"), _ns); page_pairs = _ns["pairs"]   # the function itself, lifted from the script (it runs on import)


def line(q, a, b, lab, rng):
    T = page_pairs(q, a, b); W = T.groupby(["s", "w"])[["n", "a", "b"]].sum().values; v = W[rng.integers(0, len(W), (3000, len(W)))].sum(1); d = 100 * (v[:, 1] - v[:, 2]) / v[:, 0]; t = T[["n", "a", "b"]].sum(); ps = T.groupby("s")[["n", "a", "b"]].sum()
    assert t.a != t.b or a == b, "the two numbers order every pair alike"
    say(f"  {lab}: close pairs right {100 * t.a / t.n:.1f}% vs {100 * t.b / t.n:.1f}% ({100 * t.a / t.n:.2f} vs {100 * t.b / t.n:.2f}), {100 * (t.a - t.b) / t.n:+.2f} [95% {np.percentile(d, 2.5):+.2f}, {np.percentile(d, 97.5):+.2f}] (point difference; range by bootstrap over season-weeks), ahead in {int((ps.a > ps.b).sum())} of {len(ps)} seasons, {int(t.n)} pairs")


def main():
    G, F = rows(); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; FE0 = ["sl", "oursf", "gap", "has_ours"] + LINE + F + CONS; FE1 = FN + CONS; rng = np.random.default_rng(12)
    Z = pd.concat([season(G, S, FN, FE0, FE1) for S in (2022, 2023, 2024, 2025, 2026)]).reset_index(drop=True); as_built(Z); assert not ((Z.season == 2026) & (Z.week > 15)).any()
    say(f"\n# The page's start / sit rates for the number as built; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; each season by fits on earlier ones; 2026 through Week 15 (a used veto window)")
    for lab, q in (("2022-2025", Z[Z.season <= 2025]), ("2026 Weeks 1-15", Z[Z.season == 2026]), ("2022-2026", Z)):
        q = q.reset_index(drop=True); dv = (q.built - q.ppr) ** 2 - (q.sl - q.ppr) ** 2; lo, hi, _ = W25.rng_(dv, q); se = dv.groupby(q.season).mean()
        say(f"\n## {lab}: {len(q)} player-games; RMSE as built {((q.built - q.ppr) ** 2).mean() ** .5:.3f}, today's number {((q.live - q.ppr) ** 2).mean() ** .5:.3f}, Sleeper {((q.sl - q.ppr) ** 2).mean() ** .5:.3f}")
        line(q, "live", "sl", "today's number against Sleeper (the page prints 57.5% vs 56.4% for 2022-2026)", rng); line(q, "built", "sl", "as built against Sleeper", rng); line(q, "built", "live", "as built against today's number", rng)
        say(f"  as built against Sleeper, squared error: {dv.mean():+.3f} [95% {lo:+.3f}, {hi:+.3f}] (point difference; range by bootstrap), lower in {int((se < 0).sum())} of {len(se)} seasons")
        for c, n in (("inc", "step 1 (the fixed shares)"), ("live", "today's number")):   # added after the first run, for the About page's "below the w formula and Sleeper in all 5 seasons" and its report card
            dv = (q.built - q.ppr) ** 2 - (q[c] - q.ppr) ** 2; lo, hi, _ = W25.rng_(dv, q); se = dv.groupby(q.season).mean(); say(f"  as built against {n}, squared error: {dv.mean():+.3f} [95% {lo:+.3f}, {hi:+.3f}] (point difference; range by bootstrap), lower in {int((se < 0).sum())} of {len(se)} seasons")
        line(q, "built", "inc", "as built against step 1", rng)
    open(os.path.join(HERE, "out", "page_rates.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
