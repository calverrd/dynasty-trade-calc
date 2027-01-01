#!/usr/bin/env python3
"""J3 (staged Dec 18 2026): missed-season veterans' next-year odds. Run once, after the 2026 season is final.

Rows (lab 50 Part D, scripts/backtests/lab50/l50.py): an RB / WR / TE with a 12+ PPG season (8+ games; TE + 0.5 a
catch) in s - 1, then 1-7 games in season s (graded rows); outcome: 12+ PPG (8+ games) in s + 1. The model is fit on
every veteran row of that kind (any games in s), with last full season's PPG ("prior"), age, games in s, a missed flag
(1-7 games) and position flags; L2 logistic, C 1 (lab 50's). Base: the missed rows' repeat share in the training
seasons (today's card shows no percent for these players; NOTES J3's flat base rate, 21% then).
Window (rule 5 with its 2011 floor, owner Dec 28 2026; J12 had 2001): s = 2011 .. 2024 graded, each held out, walk-forward from
2016; s = 2025 (outcome 2026), the new season, scored once by a fit on 2011-2024. The 2010 season is read only as s - 1 for 2011.
Rule (NOTES J3, filed before lab 50; lab 50 P50-5 settled the bins): pass if the Brier change's 90% season-bootstrap
range is below 0 and walk-forward is better; the "every 10-point bin within 5 points" part is graded only in bins
with 20+ players and reported as "can't tell" below that (P50-5: the rule can't be met at this size). Then the card
can show a percent again; otherwise the line keeps no percent.
usage: python3 -I j3_missed_season.py RAW_DIR [--first 2011]      -> out/j3.txt, once
"""
import argparse, os, sys

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "age"))
import nextyear_lib as NL  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

FIRST_FINAL = 2026; SPEC = ["prior", "age", "gp_s", "missed", "isRB", "isTE"]; BIN_MIN = 20; NB = 5000


def rows(ss_by_pos, first, last):
    out = []
    for pos, ss in ss_by_pos.items():
        G = {(p, s): g for p, s, g in zip(ss.player_id, ss.season, ss.gp)}
        ok = ss[ss.gp >= NL.MIN_GAMES]; P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
        for r in ok[(ok.ppg >= 12) & ok.season.between(first - 1, last - 1) & ok.age.notna()].itertuples():
            s = int(r.season) + 1
            out.append(dict(player_id=r.player_id, pos=pos, season=s, prior=r.ppg, age=r.age + 1, gp_s=G.get((r.player_id, s), 0),
                            y=int(P.get((r.player_id, s + 1), 0) >= 12)))
    D = pd.DataFrame(out)
    D = D[D.gp_s >= 1].reset_index(drop=True)
    D["missed"] = (D.gp_s <= 7).astype(float); D["isRB"] = (D.pos == "RB").astype(float); D["isTE"] = (D.pos == "TE").astype(float)
    return D


def fit_pred(tr, te):
    X0, X1 = tr[SPEC].astype(float).values, te[SPEC].astype(float).values; mu, sd = X0.mean(0), X0.std(0) + 1e-9
    m = LogisticRegression(C=1.0, max_iter=4000).fit((X0 - mu) / sd, tr.y.values)
    return m.predict_proba((X1 - mu) / sd)[:, 1]


def grade(D, first_walk):
    M = (D.missed == 1).values; y = D.y.values.astype(float)
    p, b, pw, bw = (np.full(len(D), np.nan) for _ in range(4))
    for s in sorted(D.season.unique()):
        te = (D.season == s).values
        p[te] = fit_pred(D[~te], D[te]); b[te] = y[~te & M].mean()
        if s >= first_walk:
            tr = (D.season < s).values; pw[te] = fit_pred(D[tr], D[te]); bw[te] = y[tr & M].mean()
    d = pd.DataFrame({"s": D.season.values[M], "d": ((p - y) ** 2 - (b - y) ** 2)[M]})
    per = d.groupby("s").d.agg(["sum", "count"]); rng = np.random.default_rng(3)
    ix = rng.integers(0, len(per), (NB, len(per))); bs = per["sum"].values[ix].sum(1) / per["count"].values[ix].sum(1)
    k = M & ~np.isnan(pw); wdiff = float(np.mean(((pw - y) ** 2 - (bw - y) ** 2)[k]))
    bins = []
    for lo in range(0, 100, 10):
        m = M & (p >= lo / 100) & (p < (lo + 10) / 100)
        if m.any():
            gap = 100 * (p[m].mean() - y[m].mean())
            v = "can't tell" if m.sum() < BIN_MIN else ("ok" if abs(gap) <= 5 else "off")
            bins.append((lo, int(m.sum()), 100 * p[m].mean(), 100 * y[m].mean(), v))
    return dict(n=int(M.sum()), hits=int(y[M].sum()), d=float(d.d.mean()), lo=float(np.percentile(bs, 5)), hi=float(np.percentile(bs, 95)),
                won=int((per["sum"] / per["count"] < 0).sum()), seasons=len(per), walk=wdiff, bins=bins,
                skill=float(1 - np.mean(((p - y) ** 2)[M]) / np.mean(((b - y) ** 2)[M])))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("raw"); ap.add_argument("--first", type=int, default=2011)
    a = ap.parse_args(); here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, "..")); from season_final import read_once, tell; out = os.path.join(here, "out", "j3.txt"); read_once(out, a.raw)      # one name for its printout: under another the test could have been read again (Fable, check 27)
    games = pd.read_csv(os.path.join(a.raw, "games.csv"), low_memory=False); done = NL.last_complete(games)
    if done < FIRST_FINAL:
        sys.exit(f"the last complete season is {done}: J3 runs once the {FIRST_FINAL} regular season is final (base season 2025's outcome)")
    last = done - 1
    wk = pd.concat([pd.read_csv(os.path.join(a.raw, f"stats_{y}.csv"), low_memory=False, usecols=lambda c: c in NL.WEEK_COLS) for y in range(a.first - 1, last + 2)])
    pl = pd.read_csv(os.path.join(a.raw, "players.csv"), low_memory=False)
    ss = {}
    for pos in ("RB", "WR", "TE"):
        t = NL.season_table(wk, pl, pos); ss[pos] = t if pos == "TE" else t.assign(ppg=t.pts / t.gp)
    D = rows(ss, a.first, last); H = D[D.season < last]; T = D[D.season == last]
    L = []; say = lambda s: L.append(s)      # said at the end, once it is on file (season_final.tell)
    g = grade(H, a.first + 5)
    ok = g["hi"] < 0 and g["walk"] < 0 and all(b[4] != "off" for b in g["bins"])
    say(f"# J3 missed-season veterans: seasons s {a.first}-{last - 1} graded, {last} confirmed once")
    say(f"graded rows (1-7 games in s): {g['n']}, {g['hits']} posted 12+ in s + 1; Brier change {g['d']:+.4f} (90% {g['lo']:+.4f} to {g['hi']:+.4f}), "
        f"skill {g['skill']:+.3f}, better in {g['won']} of {g['seasons']} seasons; walk-forward {g['walk']:+.4f}")
    say("bins: " + "; ".join(f"{lo}-{lo + 10}%: n {n} said {s:.0f} did {d:.0f} ({v})" for lo, n, s, d, v in g["bins"]))
    Tm = T[T.missed == 1]
    if len(Tm):
        p = fit_pred(H, Tm); base = H[H.missed == 1].y.mean()
        say(f"confirmation, s = {last} (outcome {last + 1}), scored once: {len(Tm)} players, {int(Tm.y.sum())} posted 12+; Brier model "
            f"{np.mean((p - Tm.y) ** 2):.4f}, base rate ({base:.0%}) {np.mean((base - Tm.y) ** 2):.4f}")
    say(f"verdict: {'PASS: the card can show a percent again' if ok else 'no: the line keeps no percent'}")
    tell(out, L)


if __name__ == "__main__":
    main()
