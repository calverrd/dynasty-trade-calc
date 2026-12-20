#!/usr/bin/env python3
"""Near-miss round 2, R2-E (young WR cap share) and R2-F (young TE paid competition) (PLAN.md round 2). Built on items 8 and 9, WR and TE (owner, Dec 20: every position that was close; the original labs ran
WR and TE). Young players without a track record: Years 1-3, an 8+ game season under 12 PPG; target 12+ next season
(8+ games). Inputs from the contracts lab and the QB-change lab, exec'd unchanged; scoring = nextyear_lib's held-out log
loss, season bootstrap, Bonferroni k = 3 per item. usage: nm_r2_young.py REPO STATS_DIR PBP_DIR PLAYERS_CSV RDS OUT"""
import os, sys, numpy as np, pandas as pd
REPO, SD, PD, PLC, RDS, OUT = sys.argv[1:7]
BK = os.path.join(REPO, "scripts", "backtests")
def load(path, argv, cut):
    g = {"__name__": "lab", "__file__": path}; sys.argv = argv
    exec(compile(open(path).read().split(cut)[0], path, "exec"), g); return g
QBL = load(os.path.join(BK, "qb_change_lab", "run_qb_change.py"), ["x", REPO, SD, PD, PLC, "/dev/null"], "\nCFG = ")
CTL = load(os.path.join(BK, "contracts_lab", "run_contracts.py"), ["x", REPO, SD, PLC, RDS, "/dev/null"], "\nCFG = ")
L = QBL["L"]; wk = QBL["wk"]; players = QBL["players"]
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
UNDRAFTED = 300   # log-pick stand-in for undrafted players: past the last pick (262); hand-set for this lab only

def young_rows(ss, first, last, ppg, MARK=12, YRS=3):
    ok = ss[ss.gp >= L.MIN_GAMES]; anyg = ss[ss.gp >= 1]
    rook = anyg.groupby("player_id").season.min().to_dict()
    P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}; Qv = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok[ppg])}
    B = ok[(ok.ppg < MARK) & ok.season.between(first, last) & ok.age.notna()].copy()
    B["yr_in"] = B.season - B.player_id.map(rook) + 1; B = B[B.yr_in.between(1, YRS)].reset_index(drop=True)
    B["nxt"] = [P.get((p, s + 1), 0.0) for p, s in zip(B.player_id, B.season)]; B["y"] = (B.nxt >= MARK).astype(int)
    B["x_ppg"] = B[ppg].astype(float); B["prev"] = [Qv.get((p, s - 1), np.nan) for p, s in zip(B.player_id, B.season)]; B["noprev"] = B.prev.isna().astype(float)
    return B

pk = players[["gsis_id", "draft_pick"]].dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id").draft_pick
def prep(pos, ppg, yrs, mark):
    ss = L.season_table(wk, players, pos); B = young_rows(ss, 2000, 2024, ppg, mark, yrs)
    B = QBL["add"](B); B = B[B.covered].reset_index(drop=True); B = CTL["add"](B, pos)
    B["lpick"] = np.log(B.player_id.map(pk).fillna(UNDRAFTED).astype(float)); return B
def start_of(B): cov = B.groupby("season").nocap.apply(lambda v: 1 - v.mean()); return int(next(s for s, v in cov.items() if v >= 0.5))
def score(pos, C, B, VAR, k, title, report=False):
    mk = lambda cols: (lambda tr: (lambda M: (lambda te: L.predict(M, te)))(L.fit(tr, cols, C)))
    B = B[B.season >= start_of(B)].reset_index(drop=True); y = B.y.values; base = L.held_out(B, mk(L.COLS))
    say(f"## {pos}, {title}: base seasons {B.season.min()}-2024: {len(B)} rows, {int(y.sum())} reached the mark next season ({y.mean():.0%}); base log loss {L.logloss(base, y):.4f}; k = {k}")
    for nm, ex in VAR.items():
        p = L.held_out(B, mk(L.COLS + ex)); d, lo, hi, won, ns = L.season_diff_range(B, p, base, k=k); M = L.fit(B, L.COLS + ex, C)
        ok = hi < 0 and won > ns / 2
        say(f"  {nm:34} Δ{d:+.4f} [{lo:+.4f},{hi:+.4f}] better {won}/{ns}; coef {', '.join(f'{e} {M[e]:+.3f}' for e in ex)} -> {'report only' if report else ('PASS' if ok else 'no')}")
W3, W4 = prep("WR", "ppg", 3, 12), prep("WR", "ppg", 4, 12)
say(f"WR Years 1-3 rows: corr(own cap share, log pick) among rows with a contract {W3[W3.nocap == 0][['own_cap', 'lpick']].corr().iloc[0, 1]:+.2f}")
score("WR", 1.0, W3, {"a) log pick in place of cap share": ["lpick"], "b) cap share + log pick": ["own_cap", "nocap", "lpick"]}, 3, "R2-E young WR (Years 1-3, under 12 PPG)")
score("WR", 1.0, W4, {"c) cap share, Years 1-4": ["own_cap", "nocap"]}, 3, "R2-E young WR (Years 1-4, under 12 PPG)")
T4, T3, T3m = prep("TE", "ppg_notd", 4, 12), prep("TE", "ppg_notd", 3, 12), prep("TE", "ppg_notd", 3, 10)
score("TE", 0.25, T4, {"a) new paid competition, Years 1-4": ["room_new"]}, 2, "R2-F young TE (Years 1-4, under 12 PPG)")
score("TE", 0.25, T3, {"b) new paid competition + log pick": ["room_new", "lpick"]}, 2, "R2-F young TE (Years 1-3, under 12 PPG)")
score("TE", 0.25, T3m, {"(10+ PPG target) new paid competition": ["room_new"]}, 2, "R2-F report only: young TE (Years 1-3, under 10 PPG, target 10+)", report=True)
open(OUT, "w").write("\n".join(lines) + "\n")
