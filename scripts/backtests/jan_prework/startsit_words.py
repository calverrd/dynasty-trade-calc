#!/usr/bin/env python3
"""R59 (NUMBERS N142; shadow, Dec 18 2026): do the start / sit call words hold up?

The page (index.html muCall): same position, chance = Phi(gap / 9.6); "coin flip" under 54%, "slight lean" under 58%,
"lean" under 63%, "clear call" at 63%+. So the words sit at gaps of 0.96 / 1.94 / 3.19 points at every position.
Here: the blend (Sleeper's archived projection + BLEND x (ours - Sleeper), what the page shows) on 2022-2025, ours from
lab_variants.py's base dump (walk-forward, training from 2013). Pairs: every same-position pair in a week, the
population the 9.6 was fit on (scripts/backtests/startsit/startsit.py: both projected 6+, QB 12+); ties in points out.
Checks, by word and by position: the share the higher number won vs the chance the page says (calibration), and the
gap where the observed win rate reaches 54 / 58 / 63% (a logistic fit of "higher won" on the gap, no intercept, so
a 0 gap is 50%: chance = 1 / (1 + exp(-b x gap)); the crossing gap = logit(p) / b). Season-cluster bootstrap for b.
usage: python3 -I startsit_words.py REPO BASE_PKL IDS_CSV OUT_FILE [QB=11.2,...]   (a position's own divisor; default 9.6 everywhere)
"""
import ast, glob, math, os, re, sys
import numpy as np, pandas as pd

REPO, BASE, IDS, OUT = sys.argv[1:5]
DIVPOS = dict(kv.split("=") for kv in sys.argv[5].split(",")) if len(sys.argv) > 5 else {}   # e.g. QB=11.2: a position's own divisor
DIV = 9.6; CUTS = [(0.54, "coin flip"), (0.58, "slight lean"), (0.63, "lean"), (1.01, "clear call")]   # index.html muCall
FLOOR = {"QB": 12.0, "RB": 6.0, "WR": 6.0, "TE": 6.0}   # the 9.6 fit's population (startsit.py)
NB = 1000; rng = np.random.default_rng(59)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
word = lambda p: next(w for c, w in CUTS if p < c)

D = pd.read_pickle(BASE); D = D[D.season.between(2022, 2025) & D.ppr.notna() & D.proj.notna()].copy()
ids = pd.read_csv(IDS, low_memory=False)
g2s = {g: str(int(s)) for g, s in zip(ids.gsis_id, pd.to_numeric(ids.sleeper_id, errors="coerce")) if isinstance(g, str) and pd.notna(s)}
BLEND = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(os.path.join(REPO, "scripts/proj/build_proj.py")).read(), re.M).group(1))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4]))
                for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz")))])
SA = SA[SA.pos.isin(list(FLOOR))].drop_duplicates(["season", "week", "sleeper_id"])
D["sid"] = D.player_id.map(g2s)
D = D.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"], how="inner")
D["v"] = D.sl + D.position.map(BLEND) * (D.proj - D.sl)
D = D[D.v >= D.position.map(FLOOR)]

out = []
for (y, w, pos), g in D.groupby(["season", "week", "position"]):
    v, a = g.v.values, g.ppr.values; i, j = np.triu_indices(len(g), 1); m = (a[i] != a[j]) & (v[i] != v[j])
    out.append(pd.DataFrame({"pos": pos, "season": y, "gap": np.abs(v[i] - v[j])[m], "right": ((v[i] - v[j]) * (a[i] - a[j]) > 0)[m]}))
X = pd.concat(out, ignore_index=True)
X["chance"] = [Phi(gp / float(DIVPOS.get(p, DIV))) for gp, p in zip(X.gap, X.pos)]; X["word"] = [word(p) for p in X.chance]
say(f"# R59: start / sit call words, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
say(f"divisors: {DIV} (" + (", ".join(f"{k} {v}" for k, v in DIVPOS.items()) or "every position") + ")")
say(f"pairs: {len(X)} same-position, same-week pairs of the blend 2022-2025 (both projected 6+, QB 12+; Sleeper's archive "
    f"x ours walk-forward from 2013): {X.pos.value_counts().to_dict()}")
say(f"page cutoffs as gaps (Phi(gap / {DIV})): " + ", ".join(f"{c:.0%} at {DIV * float(np.sqrt(2)) * float(__import__('scipy.special', fromlist=['erfinv']).erfinv(2 * c - 1)):.2f} pts" for c, _ in CUTS[:3]))

say("\n## By word: the chance the page shows (mean) vs how often the higher number won")
say("pos    " + "".join(f"{w:>26}" for _, w in CUTS))
for pos in list(FLOOR) + ["ALL"]:
    Y = X if pos == "ALL" else X[X.pos == pos]
    say(f"{pos:<5}  " + "".join(f"{Y[Y.word == w].chance.mean():>8.1%} -> {Y[Y.word == w].right.mean():6.1%} ({(Y.word == w).sum():>6})" if (Y.word == w).any() else f"{'-':>26}" for _, w in CUTS))

def fit_b(gap, right):   # one-parameter logistic through 50% at gap 0 (Newton)
    b = 0.1
    for _ in range(50):
        z = np.clip(b * gap, -30, 30); p = 1 / (1 + np.exp(-z)); g1 = ((right - p) * gap).sum(); h = -(p * (1 - p) * gap * gap).sum()
        b -= g1 / h
    return b
logit = lambda p: math.log(p / (1 - p))
say("\n## Where the observed win rate reaches each cutoff (points of gap; logistic fit, 90% season-bootstrap range) vs the page")
say("pos    b        " + "".join(f"{f'{round(c * 100)}%: fit [range] / page':>34}" for c, _ in CUTS[:3]))
summary = {}
for pos in list(FLOOR) + ["ALL"]:
    Y = X if pos == "ALL" else X[X.pos == pos]
    b = fit_b(Y.gap.values, Y.right.values.astype(float))
    seasons = sorted(Y.season.unique()); bs = []
    for _ in range(NB):
        pick = rng.choice(seasons, len(seasons)); Z = pd.concat([Y[Y.season == s] for s in pick])
        bs.append(fit_b(Z.gap.values, Z.right.values.astype(float)))
    lo, hi = np.percentile(bs, [5, 95]); cells = []
    for c, _ in CUTS[:3]:
        page = float(DIVPOS.get(pos, DIV)) * math.sqrt(2) * float(__import__("scipy.special", fromlist=["erfinv"]).erfinv(2 * c - 1))
        cells.append(f"{logit(c) / b:6.2f} [{logit(c) / hi:4.2f}-{logit(c) / lo:4.2f}] / {page:4.2f}")
        summary[(pos, c)] = (logit(c) / b, logit(c) / hi, logit(c) / lo, page)
    say(f"{pos:<5}  {b:.4f}  " + "".join(f"{x:>34}" for x in cells))
say("\n## Verdict per cutoff (holds = the page's gap is inside the fit's 90% range)")
for pos in list(FLOOR) + ["ALL"]:
    say(f"{pos:<5} " + "  ".join(f"{round(c * 100)}%: {'holds' if lo_ <= page <= hi_ else ('page too strict' if page > hi_ else 'page too loose')}"
                               for c, _ in CUTS[:3] for (fit, lo_, hi_, page) in [summary[(pos, c)]]))
say("\n## Where I'd look hardest for my own error")
say("- The pairs overlap (one player is in many pairs), so the bootstrap resamples whole seasons; with 4 seasons the range is rough.")
say("- The fit forces 50% at a 0 gap; a page number with a real edge at tiny gaps would show as a too-small b, not a bias.")
say("- Only rows Sleeper projected and both players 6+ (QB 12+); the page also calls pairs below those floors.")
open(OUT, "w").write("\n".join(lines) + "\n")
