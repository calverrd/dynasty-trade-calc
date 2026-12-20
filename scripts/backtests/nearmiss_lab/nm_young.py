#!/usr/bin/env python3
"""Near-miss items 8 and 9 (PLAN.md), WR and TE (owner, Dec 20: every position that was close; the original labs ran
WR and TE). Young players without a track record: Years 1-3, an 8+ game season under 12 PPG; target 12+ next season
(8+ games). Inputs from the contracts lab and the QB-change lab, exec'd unchanged; scoring = nextyear_lib's held-out log
loss, season bootstrap, Bonferroni k = 3 per item. usage: nm_young.py REPO STATS_DIR PBP_DIR PLAYERS_CSV RDS OUT"""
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
MARK, YRS = 12, 3   # PLAN: under 12 PPG, Years 1-3
def young_rows(ss, first, last, ppg):
    ok = ss[ss.gp >= L.MIN_GAMES]; anyg = ss[ss.gp >= 1]
    rook = anyg.groupby("player_id").season.min().to_dict()
    P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}; Qv = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok[ppg])}
    B = ok[(ok.ppg < MARK) & ok.season.between(first, last) & ok.age.notna()].copy()
    B["yr_in"] = B.season - B.player_id.map(rook) + 1; B = B[B.yr_in.between(1, YRS)].reset_index(drop=True)
    B["nxt"] = [P.get((p, s + 1), 0.0) for p, s in zip(B.player_id, B.season)]; B["y"] = (B.nxt >= MARK).astype(int)
    B["x_ppg"] = B[ppg].astype(float); B["prev"] = [Qv.get((p, s - 1), np.nan) for p, s in zip(B.player_id, B.season)]; B["noprev"] = B.prev.isna().astype(float)
    return B
CFG = {"WR": dict(ppg="ppg", C=1.0), "TE": dict(ppg="ppg_notd", C=0.25)}
for pos, c in CFG.items():
    ss = L.season_table(wk, players, pos)
    B0 = young_rows(ss, 2000, 2024, c["ppg"])
    B0 = QBL["add"](B0); B0 = B0[B0.covered].reset_index(drop=True)
    B0 = CTL["add"](B0, pos)
    cov = B0.groupby("season").nocap.apply(lambda v: 1 - v.mean()); start_c = int(next(s for s, v in cov.items() if v >= 0.5))
    mk = lambda cols: (lambda tr: (lambda M: (lambda te: L.predict(M, te)))(L.fit(tr, cols, c["C"])))
    for item, start, VAR in [("9, QB quality", 2000, {"a) +QB quality now": ["qb_now"], "b) +QB change next season": ["qb_delta", "qb_next_new"], "c) both": ["qb_now", "qb_delta", "qb_next_new"]}),
                             ("8, contracts", start_c, {"a) +own cap share": ["own_cap", "nocap"], "b) +new paid competition": ["room_new"], "c) both": ["own_cap", "nocap", "room_new"]})]:
        B = B0[B0.season >= start].reset_index(drop=True); y = B.y.values; base = L.held_out(B, mk(L.COLS))
        say(f"## {pos}, item {item}: young players (Years 1-{YRS}, 8+ games, under {MARK} PPG), base seasons {start}-2024: {len(B)} rows, {int(y.sum())} reached {MARK}+ next season ({y.mean():.0%}); base log loss {L.logloss(base, y):.4f}")
        for nm, ex in VAR.items():
            p = L.held_out(B, mk(L.COLS + ex)); d, lo, hi, won, ns = L.season_diff_range(B, p, base, k=3)
            M = L.fit(B, L.COLS + ex, c["C"])
            say(f"  {nm:28} Δ{d:+.4f} [{lo:+.4f},{hi:+.4f}] better {won}/{ns}; coef {', '.join(f'{e} {M[e]:+.3f}' for e in ex)} -> {'PASS' if hi < 0 and won > ns / 2 else 'no'}")
open(OUT, "w").write("\n".join(lines) + "\n")
