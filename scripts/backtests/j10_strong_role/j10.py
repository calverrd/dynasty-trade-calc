#!/usr/bin/env python3
"""J10 (PLAN.md, filed first): Waivers "Strong role" split into newcomers and jumps? Runs brief 41's wv41.py row
builder and matcher unchanged (its source, executed up to its report loop), then the plan's three questions.
usage: python3 -I j10.py REPO OUT_FILE [--season 2026]     (default: 2016-2025, the brief's seasons)
"""
import os, re, sys

import numpy as np
import pandas as pd

REPO, OUT = sys.argv[1], sys.argv[2]
ONE = int(sys.argv[sys.argv.index("--season") + 1]) if "--season" in sys.argv else None
src = open(os.path.join(REPO, "scripts/backtests/brief41/wv41.py")).read()
head = src[:src.index("for pool, nm in")]                  # rows, matched(), report(): everything before the printing loop
if ONE is not None:
    assert head.count("for season in range(2016, 2026):") == 1
    head = head.replace("for season in range(2016, 2026):", f"for season in [{ONE}]:")
ns = {"__name__": "wv41"}; sys.argv = ["wv41.py", REPO]
exec(compile(head, "wv41.py", "exec"), ns)
D, matched, NB, rng = ns["D"], ns["matched"], ns["NB"], ns["rng"]

L = []; say = lambda t: (print(t, flush=True), L.append(t))
X = D[D.pool == "A"]; U = X[X.tag == "none"]
say(f"# J10 Strong role halves (PLAN.md), pool A, seasons {sorted(X.season.unique())[0]}-{sorted(X.season.unique())[-1]}: "
    f"{int((X.tag == 'role').sum())} tags ({int(((X.tag == 'role') & X.newcomer).sum())} newcomers, {int(((X.tag == 'role') & ~X.newcomer).sum())} jumps)")


def per_season(M):
    m = M.dropna(subset=["y", "cy"]); return m.groupby("season").apply(lambda x: (x.y - x.cy).mean(), include_groups=False), m


def rng_of(per):
    ys = list(per.index); bs = [per.loc[rng.choice(ys, len(ys))].mean() for _ in range(NB)]
    return per.mean(), np.percentile(bs, 5), np.percentile(bs, 95), int((per > 0).sum()), len(ys)


halves = {"newcomer": X[(X.tag == "role") & X.newcomer], "jumped": X[(X.tag == "role") & ~X.newcomer]}
P1, keep = {}, {}
say("\n## 1. Each half against untagged players with the same last-3 PPG (keeps a tag: range above 0, 7+ of 10 seasons)")
for k, T in halves.items():
    per, m = per_season(matched(T, U, "l3")); P1[k] = per; d, lo, hi, won, n = rng_of(per)
    keep[k] = lo > 0 and won >= 7
    say(f"  {k:<9} {len(m)} matched rows: next-4 {m.y.mean():.2f} vs {m.cy.mean():.2f} PPG, edge {d:+.2f} ({lo:+.2f} to {hi:+.2f}), above in {won} of {n} -> {'keeps a tag' if keep[k] else 'no tag'}")
say("\n## 2. Each half against non-jumpers over the same xFP bar (matched on xFP/G; wording only)")
for k, T in halves.items():
    per, m = per_season(matched(T, U[U.top & ~U.up], "xfpg")); d, lo, hi, won, n = rng_of(per)
    say(f"  {k:<9} {len(m)} matched rows: edge {d:+.2f} ({lo:+.2f} to {hi:+.2f}), above in {won} of {n}")
say("\n## 3. Split? (newcomer edge minus jump edge, by season; split if the range is above 0 and newcomers lead 8+ of 10)")
both = P1["newcomer"].index.intersection(P1["jumped"].index)
diff = P1["newcomer"].loc[both] - P1["jumped"].loc[both]; d, lo, hi, won, n = rng_of(diff)
split = lo > 0 and won >= 8
say(f"  difference {d:+.2f} ({lo:+.2f} to {hi:+.2f}), newcomers lead in {won} of {n} seasons")
verdict = ("split into two tags (\"New starter\" for newcomers, \"Bigger role\" for jumps)" if split and all(keep.values())
           else "split, but only the half that keeps a tag shows" if split else "keep one \"Strong role\" tag (the tooltip can give both halves)")
say(f"\nverdict: {verdict}")
say("\n## Where I'd look hardest for my own error")
say("- Same seasons that raised the question (brief 41): this decides the wording and split, it doesn't prove them; 2026 (--season 2026) is the fresh check.")
say("- Matches are the 5 nearest untagged players within 1.5 PPG (wv41's rule); a tag with no match drops out of the edge.")
open(OUT, "w").write("\n".join(L) + "\n")
