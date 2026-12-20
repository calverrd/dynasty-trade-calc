#!/usr/bin/env python3
"""QB-change lab (PLAN.md). usage: python3 -I run_qb_change.py REPO STATS_DIR PBP_DIR PLAYERS_CSV OUT_TXT"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
REPO, SD, PD, PLC, OUT = sys.argv[1:6]
sys.path.insert(0, os.path.join(REPO, "scripts/age")); import nextyear_lib as L
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
SHRINK = 150   # PLAN: hand-set, no source
Y = range(1999, 2026)
wk = pd.concat([pd.read_csv(os.path.join(SD, f"stats_{y}.csv"), low_memory=False) for y in Y], ignore_index=True)
players = pd.read_csv(PLC, low_memory=False)
# per player-season team: most games
pt = wk[wk.season_type == "REG"].groupby(["player_id", "season", "team"]).size().reset_index(name="g")
pt = pt.sort_values("g").drop_duplicates(["player_id", "season"], keep="last").set_index(["player_id", "season"]).team.to_dict()
TF = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}; tf = lambda t: TF.get(t, t)
Q, START = {}, {}
for y in Y:
    d = pd.read_csv(os.path.join(PD, f"play_by_play_{y}.csv.gz"), usecols=["season_type", "week", "posteam", "qb_dropback", "qb_epa", "passer_player_id"], low_memory=False)
    d = d[(d.season_type == "REG") & (d.qb_dropback == 1) & d.passer_player_id.notna()]; d["posteam"] = d.posteam.map(tf)
    a = d.groupby("passer_player_id").qb_epa.agg(["sum", "count"])
    for p, r in a.iterrows(): Q[(p, y)] = r["sum"] / (r["count"] + SHRINK)
    tm = d.groupby(["posteam", "passer_player_id"]).size().reset_index(name="n").sort_values("n").drop_duplicates("posteam", keep="last")
    for t, p in zip(tm.posteam, tm.passer_player_id): START[("season", t, y)] = p
    e = d[d.week <= 4].groupby(["posteam", "passer_player_id"]).size().reset_index(name="n").sort_values("n").drop_duplicates("posteam", keep="last")
    for t, p in zip(e.posteam, e.passer_player_id): START[("early", t, y)] = p
qmean = float(np.mean(list(Q.values())))
def add(B):
    B = B.copy(); now, nxt, new, mv, cov = [], [], [], [], []
    for p, s in zip(B.player_id, B.season):
        t0, t1 = tf(pt.get((p, s), "")), tf(pt.get((p, s + 1), pt.get((p, s), "")))
        q0p = START.get(("season", t0, s)); q1p = START.get(("early", t1, s + 1))
        now.append(Q.get((q0p, s), qmean)); v = Q.get((q1p, s)); new.append(float(v is None)); nxt.append(qmean if v is None else v)
        mv.append(float(t0 != t1)); cov.append(q0p is not None and q1p is not None)
    B["qb_now"], B["qb_next"], B["qb_next_new"], B["moved"] = now, nxt, new, mv
    B["qb_delta"] = B.qb_next - B.qb_now; B["covered"] = cov
    return B
CFG = {"WR": dict(mark=12, ppg="ppg", C=1.0), "TE": dict(mark=12, ppg="ppg_notd", C=0.25)}
VAR = {"+qb_now": ["qb_now"], "+qb_delta": ["qb_delta", "qb_next_new"], "+moved (control)": ["moved"], "+qb_now+delta": ["qb_now", "qb_delta", "qb_next_new"]}
say(f"# QB-change lab (PLAN.md), base seasons 2000-2024 (target the next season, 8+ games); QB quality = EPA per dropback, shrunk n + {SHRINK}")
for pos, c in CFG.items():
    ss = L.season_table(wk, players, pos)
    B = add(L.base_rows(ss, c["mark"], 2000, 2024, ppg=c["ppg"]))
    B = B[B.covered].reset_index(drop=True); y = B.y.values
    mk = lambda cols: (lambda tr: (lambda M: (lambda te: L.predict(M, te)))(L.fit(tr, cols, c["C"])))
    base = L.held_out(B, mk(L.COLS)); bwf = L.walk_forward(B, mk(L.COLS), 2011)
    say(f"\n## {pos} {c['mark']}+ ({c['ppg']}, C {c['C']}): {len(B)} base seasons, {int(y.sum())} repeated; qb_delta nonzero on {(B.qb_delta.abs() > 1e-9).mean():.0%}, "
        f"moved {B.moved.mean():.0%}, new QB {B.qb_next_new.mean():.0%}; base held-out log loss {L.logloss(base, y):.4f}")
    nb, sb, db = L.band(base, y, 0.80)
    for nm, extra in VAR.items():
        p = L.held_out(B, mk(L.COLS + extra)); wf = L.walk_forward(B, mk(L.COLS + extra), 2011)
        d, lo, hi, won, ns = L.season_diff_range(B, p, base, k=4)
        m = ~np.isnan(wf); dwf = L.logloss(wf[m], y[m]) - L.logloss(bwf[m], y[m])
        n8, s8, d8 = L.band(p, y, 0.80); M = L.fit(B, L.COLS + extra, c["C"])
        ok = hi < 0 and won > ns / 2 and (abs(s8 - d8) <= abs(sb - db) + 1e-9 if n8 and nb else True)
        say(f"  {nm:18} Δ{d:+.4f} [{lo:+.4f},{hi:+.4f}] better {won}/{ns}; walk-forward {dwf:+.4f}; 80%+ said {s8:.0f} did {d8:.0f} (n {n8}; base {sb:.0f}/{db:.0f}); "
            f"coef {', '.join(f'{e} {M[e]:+.3f}' for e in extra)} -> {'PASS' if ok else 'no'}")
open(OUT, "w").write("\n".join(lines) + "\n")
