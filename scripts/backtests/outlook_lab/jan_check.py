#!/usr/bin/env python3
"""2-year starter odds on the 2026 season (JAN_PLAN.md, filed with this script). The model is outlook.py's, unchanged.

usage: python3 -I jan_check.py REPO RAW_DIR --power      # the rule on each base season look 5 already scored (2004-2023)
       python3 -I jan_check.py REPO RAW_DIR --selftest   # made-up careers only
       python3 -I jan_check.py REPO RAW_DIR --score      # the one look: base 2024, outcome 2026; needs a finished stats_2026.csv"""
import contextlib, io, os, sys, tempfile

import numpy as np
import pandas as pd

MODE = [a for a in sys.argv[3:]]
sys.argv = sys.argv[:3]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import outlook as OL  # noqa: E402

NL, H, BASE = OL.NL, 2, 2024
Z_ALL, Z_FIFTH = 1.96, 2.33     # two-sided 95%, and 95% over five bands together


def rule(b):
    """b: one base season's rows with p0 (baseline), p5 (two-part odds) and y. -> pass, the parts, what was said and done."""
    d = NL.logloss(b.p5, b.y) - NL.logloss(b.p0, b.y); gap = lambda g: (100 * g.p5.mean(), 100 * g.y.mean(), 100 * float(np.sqrt((g.p5 * (1 - g.p5)).sum())) / len(g))
    al = gap(b); f = pd.qcut(b.p5.rank(method="first"), 5, labels=False); fifths = [gap(g) for _, g in b.groupby(f)]
    r = {"log loss": bool(d < 0), "everyone": abs(al[0] - al[1]) <= Z_ALL * al[2], "every fifth": all(abs(s - y) <= Z_FIFTH * e for s, y, e in fifths)}
    return all(r.values()), r, d, al, fifths


def final(raw, season, cols=("season_type", "week")):
    p = f"{raw}/stats_{season}.csv"
    if not os.path.exists(p): return False
    w = pd.read_csv(p, usecols=list(cols), low_memory=False); w = w[w.season_type == "REG"]; n = w.groupby("week").size(); return bool(len(n) and n.index.max() == 18 and n[18] > 0.6 * n.median())


def say(b):
    ok, r, d, al, F = rule(b); print(f"  {len(b)} players, {al[1]:.0f}% did it: log loss {NL.logloss(b.p5, b.y):.4f} against {NL.logloss(b.p0, b.y):.4f} ({d:+.4f}); everyone said {al[0]:.1f}, did {al[1]:.1f} (one standard error {al[2]:.1f})")
    print("  by fifth, said / did: " + ", ".join(f"{s:.0f} / {y:.0f} (±{Z_FIFTH * e:.0f})" for s, y, e in F)); print("  " + "; ".join(f"{k} {'ok' if v else 'NO'}" for k, v in r.items()) + f" -> {'PASS' if ok else 'no'}")


def power():
    b, _ = OL.two_part(OL.odds_all(OL.RAW, H), H); print(f"The January rule on each base season look 5 already scored ({int(b.season.min())}-{int(b.season.max())}, outcome two seasons on). Full-sample numbers.")
    R = [(int(s), *rule(g)[:3], len(g)) for s, g in b.groupby("season")]
    for s, ok, r, d, n in R: print(f"  {s}: n {n}, log loss {d:+.4f}; " + ", ".join(k for k, v in r.items() if not v) + ("passes" if ok else " missed"))
    print(f"passes in {sum(x[1] for x in R)} of {len(R)}; log loss better in {sum(x[2]['log loss'] for x in R)}, everyone in band {sum(x[2]['everyone'] for x in R)}, every fifth in band {sum(x[2]['every fifth'] for x in R)}")


def score():
    if not final(OL.RAW, 2026): sys.exit("stats_2026.csv isn't there or doesn't hold a whole Week 18: nothing read, nothing scored")
    B = OL.odds_all(OL.RAW, H, last=2026); was = OL.odds_all(OL.RAW, H, last=2025); a, c = B[B.season == 2023], was[was.season == 2023]
    k = ["player_id", "ppg", "y", "play"]; assert len(a) == len(c) and np.allclose(a.sort_values("player_id").ppg, c.sort_values("player_id").ppg) and (a.sort_values("player_id")[k[2:]].values == c.sort_values("player_id")[k[2:]].values).all(), "base 2023 isn't what the lab scored"
    b, _ = OL.two_part(B, H, only=[BASE]); assert set(b.season) == {BASE}; print("LOOK (JAN_PLAN.md): two-part starter odds, base 2024, outcome 2026. Trained on base seasons through 2022."); say(b)
    for p, g in b.groupby("pos"): print(f"    {p}: n {len(g)}, said {100 * g.p5.mean():.0f}, did {100 * g.y.mean():.0f}; log loss {NL.logloss(g.p5, g.y) - NL.logloss(g.p0, g.y):+.4f} (reported only)")


def selftest():
    ok = []
    def t(n, c, note=""): ok.append(bool(c)); print(("ok   " if c else "FAIL ") + n + (f"  ({note})" if note else ""))
    with tempfile.TemporaryDirectory() as raw:
        OL.fake(raw, "talent"); B = OL.odds_all(raw, H); b, _ = OL.two_part(B, H, range(2008, 2024)); R = {s: rule(g) for s, g in b.groupby("season")}
        t("an honest world passes most seasons", np.mean([r[0] for r in R.values()]) >= 0.6, f"{sum(r[0] for r in R.values())} of {len(R)}")
        z = b.copy(); z["p5"] = np.clip(z.p5 + 0.2, 0.01, 0.99); t("odds 20 points too high fail every season", not any(rule(g)[0] for _, g in z.groupby("season")))
        z = b.copy(); z["p5"] = z.groupby("season").p5.transform(lambda v: np.random.default_rng(2).permutation(v.values)); t("shuffled odds fail every season", not any(rule(g)[0] for _, g in z.groupby("season")))
        z = b.copy(); z["p5"] = z.p0; t("the baseline can't pass against itself", not any(rule(g)[0] for _, g in z.groupby("season")))
        c, _ = OL.two_part(B[B.season <= 2021].copy(), H, [2021]); x, y = c.set_index("player_id").p5.sort_index(), b[b.season == 2021].set_index("player_id").p5.sort_index(); t("later base seasons don't reach 2021's odds", len(x) > 60 and np.allclose(x, y), f"n {len(x)}")
        t("no 2026 file: refused", not final(raw, 2026)); w = pd.read_csv(f"{raw}/stats_2025.csv", low_memory=False); w = pd.concat([w.assign(week=k, season=2026) for k in range(1, 19)])
        w[w.week < 18].to_csv(f"{raw}/stats_2026.csv", index=False); t("17 weeks: refused", not final(raw, 2026)); w[(w.week < 18) | (np.arange(len(w)) % 9 == 0)].to_csv(f"{raw}/stats_2026.csv", index=False); t("a Week 18 with a few games in: refused", not final(raw, 2026)); w.to_csv(f"{raw}/stats_2026.csv", index=False); t("a whole Week 18: accepted", final(raw, 2026))
    print(f"{sum(ok)} of {len(ok)} passed"); sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    {"--power": power, "--selftest": selftest, "--score": score}.get(MODE[0] if MODE else "", lambda: sys.exit(__doc__))()
