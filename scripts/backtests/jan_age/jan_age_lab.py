#!/usr/bin/env python3
"""January next-year tests J2 (WR) and J4 (TE), staged Dec 18 2026: the rules are in PLAN.md (this folder), written
before any run. Run once, after Week 18, when the 2026 regular season is final (the script refuses to run before
then: base season 2025's outcome is 2026). Writes only OUT_FILE.

J2 WR (shipped: scripts/age/next_year_wr.py's formula, C = 1, refit in each fold on the same rows):
  A  the same formula at C = 0.25 (tighter fit)
  B  the games-left shrink for a season still in progress: his PPG over his first g games (g = 8..15, 12+ PPG so far)
     pulled toward last season's PPG (the training mean if none) with w = 4 x (16 - g) / 16 games of weight, then
     the shipped formula; against the same formula on the raw g-game PPG. Same next-season outcome.
J4 TE (shipped: the sell table's TE cells, recounted in each fold without the scored season; data/age-curves.json's
  cell layout): B2 = the formula on PPG without touchdowns (TE premium: 0.1 a yard, 1.5 a catch), last season's the
  same way, age, no-prev flag, C = 0.25; outcome 12+ TE-premium PPG next season (8+ games).
Each: base seasons --first (2011, the floor: rule 5, owner Dec 28 2026; J12 had 2000) .. last - 1 held out by season and walk-forward from
--walk (2016: five training seasons; was 2005); the top band
(85%+ WR, 80%+ TE) pooled and on 2011+ (the band that sets the display cap, settled Dec 12); then base season `last`
scored once by fits on --first .. last - 1 (the confirmation).
usage: python3 -I jan_age_lab.py RAW_DIR OUT_FILE [--part j2|j4|all] [--first 2011] [--walk 2016]
       RAW_DIR: nflverse stats_<year>.csv (weekly player stats) for --first - 1 .. last + 1, players.csv, games.csv
"""
import argparse, json, os, sys

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "age"))
import nextyear_lib as NL  # noqa: E402

FIRST_FINAL = 2026        # the season whose end makes base season 2025 scoreable: no run before it is final
C_SHIP, C_TIGHT = 1.0, 0.25
G_RANGE = range(8, 16)    # partial seasons the card shows (8+ games so far, short of a full season)
K_J2, K_J4 = 2, 1         # Bonferroni counts: J2 has two candidates, J4 one


def mk(cols, C):
    return lambda tr: (lambda te, M=NL.fit(tr, cols, C): NL.predict(M, te))


def partial_rows(weeks, ss, mark, first, last, g):
    """WR base seasons cut to his first g games: x_ppg = PPG over those games (12+ so far), prev / noprev / age / y as
    the full season's (the outcome is still next season)."""
    wk = weeks[(weeks.season_type == "REG") & (weeks.position == "WR") & weeks.season.between(first, last)].sort_values("week")
    wk = wk.assign(f=pd.to_numeric(wk.fantasy_points_ppr, errors="coerce").fillna(0))
    head = wk.groupby(["player_id", "season"]).head(g).groupby(["player_id", "season"]).agg(hn=("week", "count"), hpts=("f", "sum")).reset_index()
    head = head[head.hn == g]
    full = NL.base_rows(ss, 0.0, first, last)          # every 8+-game season, its prev and outcome (mark applied below)
    ok = ss[ss.gp >= NL.MIN_GAMES]; P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
    full["y"] = [int(P.get((p, s + 1), 0.0) >= mark) for p, s in zip(full.player_id, full.season)]
    R = full.merge(head, on=["player_id", "season"])
    R["x_ppg"] = R.hpts / g; R["g"] = g
    return R[R.x_ppg >= mark].reset_index(drop=True)


def table_pred(B, tab):
    """Held-out probabilities from the TE sell table's cell layout, recounted without each scored season."""
    groups = {}
    for side in ("top", "bot"):
        for i, c in enumerate(tab[side]):
            groups.setdefault((side, tuple(c)), []).append(i)
    key = {}
    for (side, _), ix in groups.items():
        for i in ix:
            key[(side, i)] = (side, tuple(ix))
    k = [key[("top" if p >= tab["med"] else "bot", sum(a >= x for x in tab["ages"]))] for a, p in zip(B.age, B.ppg)]
    B = B.assign(cell=k)
    def make(tr):
        rate = {c: g.y.mean() for c, g in tr.groupby("cell")}; base = tr.y.mean()
        return lambda te: np.array([rate.get(c, base) for c in te.cell])
    return B, make


def report_pair(B, pc, pb, k, name, ref, out, band_lo):
    d, lo, hi, won, n = NL.season_diff_range(B, pc, pb, k=k)
    y = B.y.values; recent = (B.season >= 2011).values
    nb, sb, db = NL.band(pc, y, band_lo); nr, sr, dr = NL.band(pc[recent], y[recent], band_lo)
    out(f"  {name} - {ref}: {d:+.4f} [{lo:+.4f}, {hi:+.4f}] (90%, Bonferroni k = {k}), better in {won} of {n} seasons; "
        f"{band_lo:.0%}+ said {sb:.0f} did {db:.0f} (n {nb}); 2011+ said {sr:.0f} did {dr:.0f} (n {nr})")
    return dict(d=d, hi=hi, won=won, n=n, band_ok=abs(sb - db) <= 5 if nb else False, recent_gap=(sr - dr) if nr else np.nan)


def j2(weeks, ss, first, last, walk, out):
    B = NL.base_rows(ss, 12.0, first, last - 1)
    out(f"## J2 WR: base seasons {first}-{last - 1}, {len(B)} seasons at 12+, {int(B.y.sum())} repeated")
    ship, tight = NL.held_out(B, mk(NL.COLS, C_SHIP)), NL.held_out(B, mk(NL.COLS, C_TIGHT))
    rA = report_pair(B, tight, ship, K_J2, "A (C 0.25)", "shipped (C 1)", out, 0.85)
    wa = NL.season_diff_range(B, NL.walk_forward(B, mk(NL.COLS, C_TIGHT), walk), NL.walk_forward(B, mk(NL.COLS, C_SHIP), walk))[0]
    out(f"  walk-forward from {walk}: {wa:+.4f}")
    rA["pass"] = rA["hi"] < 0 and wa < 0 and rA["band_ok"]
    R = pd.concat([partial_rows(weeks, ss, 12.0, first, last - 1, g) for g in G_RANGE], ignore_index=True)
    raw, shr = np.full(len(R), np.nan), np.full(len(R), np.nan)
    for s in sorted(R.season.unique()):
        te = (R.season == s).values; M = NL.fit(B[B.season != s], NL.COLS, C_SHIP)
        T = R[te]; raw[te] = NL.predict(M, T)
        raw_x = T.x_ppg.values
        shr[te] = NL.predict(M, T.assign(x_ppg=NL.games_left_shrink(raw_x, T.g.values, T.prev.values, M["prevMean"])))
    out(f"  B (games-left shrink): {len(R)} partial seasons (g = {G_RANGE.start}-{G_RANGE.stop - 1} games, 12+ so far)")
    rB = report_pair(R, shr, raw, K_J2, "B (shrunk)", "raw partial PPG", out, 0.85)
    for g in G_RANGE:
        m = (R.g == g).values
        out(f"    g = {g}: {NL.logloss(shr[m], R.y.values[m]) - NL.logloss(raw[m], R.y.values[m]):+.4f} ({int(m.sum())})")
    wb_s, wb_r = np.full(len(R), np.nan), np.full(len(R), np.nan)
    for s in sorted(R.season.unique()):
        if s < walk: continue
        te = (R.season == s).values; M = NL.fit(B[B.season < s], NL.COLS, C_SHIP); T = R[te]
        wb_r[te] = NL.predict(M, T); wb_s[te] = NL.predict(M, T.assign(x_ppg=NL.games_left_shrink(T.x_ppg.values, T.g.values, T.prev.values, M["prevMean"])))
    wb = NL.season_diff_range(R, wb_s, wb_r)[0]; out(f"  walk-forward from {walk}: {wb:+.4f}")
    rB["pass"] = rB["hi"] < 0 and wb < 0
    T = NL.base_rows(ss, 12.0, last, last)
    if len(T):
        p_s, p_t = NL.predict(NL.fit(B, NL.COLS, C_SHIP), T), NL.predict(NL.fit(B, NL.COLS, C_TIGHT), T)
        out(f"  confirmation, base season {last} (outcome {last + 1}), scored once: {len(T)} WRs, {int(T.y.sum())} repeated; "
            f"log loss shipped {NL.logloss(p_s, T.y):.4f}, A {NL.logloss(p_t, T.y):.4f}")
    out(f"  verdicts: A {'PASS' if rA['pass'] else 'no'}; B {'PASS' if rB['pass'] else 'no'}; 90%+ cap: "
        f"{'off' if rA['pass'] and abs(rA['recent_gap']) <= 5 else 'stays'}")
    return rA, rB


def j4(ss, first, last, walk, out):
    tab = json.load(open(os.path.join(ROOT, "data", "age-curves.json")))["sell"]["table"]["TE"]
    B = NL.base_rows(ss, 12.0, first, last - 1, ppg="ppg_notd")
    B, make_tab = table_pred(B, tab)
    out(f"## J4 TE: base seasons {first}-{last - 1}, {len(B)} seasons at 12+ (TE premium), {int(B.y.sum())} repeated")
    pt, pf = NL.held_out(B, make_tab), NL.held_out(B, mk(NL.COLS, C_TIGHT))
    r = report_pair(B, pf, pt, K_J4, "B2 (no-TD PPG, C 0.25)", "sell table (rebuilt in fold)", out, 0.80)
    w = NL.season_diff_range(B, NL.walk_forward(B, mk(NL.COLS, C_TIGHT), walk), NL.walk_forward(B, make_tab, walk))[0]
    out(f"  walk-forward from {walk}: {w:+.4f}")
    r["pass"] = r["hi"] < 0 and w < 0 and r["band_ok"]
    T = NL.base_rows(ss, 12.0, last, last, ppg="ppg_notd")
    if len(T):
        T, _ = table_pred(T, tab)
        pT = make_tab(B)(T); pF = NL.predict(NL.fit(B, NL.COLS, C_TIGHT), T)
        out(f"  confirmation, base season {last} (outcome {last + 1}), scored once: {len(T)} TEs; log loss table {NL.logloss(pT, T.y):.4f}, B2 {NL.logloss(pF, T.y):.4f}")
    out(f"  verdict: {'PASS' if r['pass'] else 'no'}; display cap from the 2011+ 80%+ band (gap {r['recent_gap']:+.0f} points)")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out")
    ap.add_argument("--part", default="all", choices=["j2", "j4", "all"])
    ap.add_argument("--first", type=int, default=2011); ap.add_argument("--walk", type=int, default=2016)      # the floor (rule 5, N233; were 2000 / 2005); 2016 = five training seasons
    a = ap.parse_args()
    games = pd.read_csv(os.path.join(a.raw, "games.csv"), low_memory=False)
    done = NL.last_complete(games)
    if done < FIRST_FINAL:
        sys.exit(f"the last complete season is {done}: these tests run once the {FIRST_FINAL} regular season is final (PLAN.md)")
    last = done - 1
    weeks = pd.concat([pd.read_csv(os.path.join(a.raw, f"stats_{y}.csv"), low_memory=False, usecols=lambda c: c in NL.WEEK_COLS)
                       for y in range(a.first - 1, last + 2)])
    pl = pd.read_csv(os.path.join(a.raw, "players.csv"), low_memory=False)
    L = []; out = lambda s: (print(s, flush=True), L.append(s))
    out(f"# January next-year tests (PLAN.md), base seasons {a.first}-{last - 1} graded, {last} confirmed once")
    if a.part in ("j2", "all"):
        j2(weeks, NL.season_table(weeks, pl, "WR"), a.first, last, a.walk, out)
    if a.part in ("j4", "all"):
        j4(NL.season_table(weeks, pl, "TE"), a.first, last, a.walk, out)
    open(a.out, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
