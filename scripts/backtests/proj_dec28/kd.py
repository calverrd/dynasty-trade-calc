#!/usr/bin/env python3
"""Kickers and D/ST under the 2011 floor (PLAN.md, part K). Rows, base, fit and measure are kdst_v2's and kdst_v3's, imported from a checkout of main, not copied.
K1  the live kicker form (K2) fit from 2011 instead of 2000          D1  the live D/ST inputs refit (kdst_v3's control) from 2011 instead of 2000
K2f K1 with the pace counted on field-goal points alone (no extra points)
usage: REPO=<an export of main> RAW_DIR=... LAB_DIR=... GIT_DIR=<this repo's .git> python3 kd.py {check|score}
check = parity and self-tests only, no candidate is scored. Never reads 2026 past Week 15."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.environ["REPO"], "scripts/backtests/kdst_v3")); MODE = sys.argv[1]; sys.argv = sys.argv[:1]
import lab as L3   # noqa: E402  kdst_v3/lab.py: T (kdst_v2's table), walk, score, show, say, OUT, F = kdst_v2/forms.py, KL = the pinned kdst_log.py
F, T, KL = L3.F, L3.T, L3.KL
FLOOR = 2011                 # the owner's floor (CLAUDE.md rule 5, NUMBERS N236)
YEARS = range(2016, 2026)    # scored seasons: each fit has 5+ seasons from 2011 behind it (PLAN.md; hand-set for the lab)
PULL = 8                     # games toward the league average, the live kicker pace's own pull (NUMBERS P13)
K2F = ["dimp", "spread", "dome", "own_fg", "cold"]; say = L3.say
assert not ((T.season == 2026) & (T.week > 15)).any(), "a 2026 week past 15 is in the table"


def fg_pace():
    """T['own_fg']: the team's field-goal points a game so far this season (makes only, the site's values: 3 / 4 / 5), pulled PULL games toward the league's, minus the league's.
    Made the way forms.table() makes own_k, from the same rows; extra points and misses are left out."""
    K = pd.read_pickle(f"{F.LAB}/kd/rows.pkl")["k"].copy(); K["fg"] = 3 * (K.f0 + K.f20 + K.f30) + 4 * K.f40 + 5 * (K.f50 + K.f60); K["all"] = [KL.k_points(r) for r in K.to_dict("records")]; o = {}
    for (y, w), _ in T.groupby(["season", "week"]):
        k = K[(K.season == y) & (K.w < w)]
        for c in ("fg", "all"):
            lg = k[c].mean(); a = k.groupby("tm")[c].agg(["sum", "size"]); v = (a["sum"] + PULL * lg) / (a["size"] + PULL) - lg
            for t, x in v.items(): o[(y, w, t, c)] = x
    T["own_fg"] = [o.get((y, w, t, "fg"), np.nan) for y, w, t in zip(T.season, T.week, T.tm)]; T["own_chk"] = [o.get((y, w, t, "all"), np.nan) for y, w, t in zip(T.season, T.week, T.tm)]
    m = T.own_k.notna(); gap = float((T.own_chk - T.own_k)[m].abs().max()); assert gap < 1e-9, f"the pace made here is not the table's own_k (largest gap {gap})"
    assert T.own_fg[m].notna().all() and (T.own_fg - T.own_k)[m].abs().max() > 0.1, "own_fg is missing or the same as own_k"


def selftests():
    b = F.walk(T, "k", YEARS); a = L3.walk(T, "k", L3.K2, YEARS, first=F.FIRST); m = b.notna(); g = float((a - b)[m].abs().max()); assert g < 1e-9 and (a.notna() == m).all(), f"the 2000 fit here is not forms.walk's ({g})"
    say(f"self-test: K2 fit from {F.FIRST} here equals kdst_v2/forms.walk on {int(m.sum())} team-weeks (largest gap {g:.1e}); own_fg is made the way own_k is (checked against the table's column)")
    D = T.copy(); i = D[(D.season == 2020) & D.k.notna()].index[0]; D.loc[i, "own_fg"] = np.nan; p = L3.walk(D, "k", K2F, [2020], first=FLOOR); assert np.isnan(p[i]) and p[D.season == 2020].notna().sum() > 400, "a row with a missing input was projected"
    say("self-test: a team-week with a missing input is left out, not filled (one injected)")


def verdict(lab, r, need, floor_refit):
    lo, hi, qlo, qhi = r["lo"], r["hi"], r["qlo"], r["qhi"]
    if floor_refit:
        v = "WORSE than the fit from 2000" if (hi < 0 or qlo > 0) else "BETTER than the fit from 2000" if (lo > 0 and r["dq"] <= 0) else "NO WORSE than the fit from 2000 (the ranges take in 0)"
    else:
        ok = [lo > 0, r["up"] >= need, r["dq"] <= 0, r["mm"][0] <= r["mm"][1]]; v = f"conditions (pairs range above 0, {need} of {r['yrs']} seasons, squared error not worse, mean-matched miss not worse): {ok} -> " + ("PASS" if all(ok) else "NO PASS")
    say(" " * 31 + f"=> {lab}: {v}")


def main():
    fg_pace(); selftests()
    if MODE == "check":
        return
    T["k2_2000"], T["k1"], T["k2f"] = (L3.walk(T, "k", c, list(YEARS) + [2026], first=f) for c, f in ((L3.K2, F.FIRST), (L3.K2, FLOOR), (K2F, FLOOR)))
    T["d_2000"], T["d1"] = (L3.walk(T, "d", L3.CTL, list(YEARS) + [2026], first=f) for f in (F.FIRST, FLOOR))
    say(f"\n# Kickers and D/ST under the 2011 floor; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; scored {YEARS[0]}-{YEARS[-1]}, {len(YEARS)} seasons, each by a fit on seasons before it; Weeks 3+; pairs = of two teams the same week, the one projected higher scored more")
    say(f"team-weeks scored: kickers {int((T.season.isin(list(YEARS)) & T.k.notna() & T.k1.notna()).sum())}, D/ST {int((T.season.isin(list(YEARS)) & T.d.notna() & T.d1.notna()).sum())}; ranges by week clusters, 3,000 draws; point differences and bootstrap means are both printed")
    say("\n## Kickers (2 candidates: ranges at 97.5%)")
    r = L3.score(T, "k1", "k2_2000", "k", YEARS, k=2); L3.show("K1 from 2011 vs K2 from 2000", r, 2); verdict("K1", r, 7, True)
    r = L3.score(T, "k2f", "k1", "k", YEARS, k=2); L3.show("K2f vs K1 (both from 2011)", r, 2); verdict("K2f", r, 7, False)
    r = L3.score(T, "k2f", "k2_2000", "k", YEARS, k=2); L3.show("K2f vs K2 from 2000", r, 2); say(" " * 31 + f"=> K2f must also be no worse than the live form's fit: pairs {r['dp']:+.2f}, squared error {r['dq']:+.3f} -> {'holds' if r['dp'] >= 0 and r['dq'] <= 0 else 'does not hold'}")
    say("\nBeside them, not candidates (the live forms on these seasons; on file by season already):")
    for a, b, lab in (("k2_2000", "live_k", "K2 from 2000 vs the formula before it"), ("k1", "live_k", "K1 from 2011 vs the formula before it")): L3.show(lab, L3.score(T, a, b, "k", YEARS))
    say("\n## D/ST (1 candidate: range at 95%)")
    r = L3.score(T, "d1", "d_2000", "d", YEARS); L3.show("D1 from 2011 vs the control from 2000", r); verdict("D1", r, 7, True)
    say("\nBeside it, not candidates:")
    for a, lab in (("d_2000", "the control from 2000 vs the live formula"), ("d1", "D1 from 2011 vs the live formula")): L3.show(lab, L3.score(T, a, "live_d", "d", YEARS))
    say("\n## 2026 Weeks 3-15 (used before as a veto for these tools; a veto here too, not a fresh check)")
    for a, b, p, lab in (("k1", "k2_2000", "k", "K1 vs K2 from 2000"), ("k2f", "k1", "k", "K2f vs K1"), ("d1", "d_2000", "d", "D1 vs the control from 2000")):
        r = L3.score(T, a, b, p, [2026], wk=15); L3.show(lab + ", 2026", r); say(" " * 31 + ("=> VETOED: pairs and squared error both worse" if r["dp"] < 0 and r["dq"] > 0 else "=> not vetoed"))
    say("\n## The weights, fit through 2025")
    for lab, p, c, f in (("K2 from 2000 (live)", "k", L3.K2, F.FIRST), ("K1 from 2011", "k", L3.K2, FLOOR), ("K2f from 2011", "k", K2F, FLOOR), ("control from 2000", "d", L3.CTL, F.FIRST), ("D1 from 2011", "d", L3.CTL, FLOOR)): say(f"{lab:22s} {L3.weights(T, p, c, first=f)}")
    open(os.path.join(HERE, "out", "kd.txt"), "w").write("\n".join(L3.OUT) + "\n")


if __name__ == "__main__": main()
