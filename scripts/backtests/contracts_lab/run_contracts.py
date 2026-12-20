#!/usr/bin/env python3
"""Contracts lab (Dec 20 2026, owner: "dig into what you can"). Pre-registered here, before any run. Lab only.

Question: a team's money says how much it plans to use a player. Do contract inputs from Over The Cap (via nflverse's
free `contracts` release, read with rds.py since this machine has no parquet reader) improve the WR / TE next-year
odds beyond the shipped inputs (his PPG, last season, age)?

Rows, scoring and pass rule: exactly the QB-change lab's (qb_change_lab/PLAN.md): nextyear_lib season_table / base_rows,
WR 12+ (ppg, C 1.0), TE 12+ (ppg_notd, C 0.25); held-out log loss leaving each base season out; season-cluster bootstrap
3,000, 90%, Bonferroni k = 4; pass = range below 0, better in more than half the seasons, the 80%+ band no worse.
Window: base seasons from the first season the contracts cover well (the first year with 50%+ of base rows matched to a
contract in force; printed) through 2024. Rule 5: the contract data sets the start.

Inputs for base season S (target S+1), from contracts signed in year S+1 or earlier (all knowable before S+1 starts;
OTC's year_signed is the league year, so March-August signings count):
  own_cap   apy_cap_pct of his contract in force for S+1 (latest one with year_signed <= S+1 and year_signed + years > S+1)
  new_deal  1 if he signed a contract with year_signed == S+1 (re-signed, extended or moved)
  room_new  sum of apy_cap_pct over other players at his position who signed with his S+1 team with year_signed == S+1
            (new paid competition)
Variants: +own_cap; +new_deal; +room_new; +all three.
Caveats filed before the run: his S+1 team comes from who he played for in S+1 (as the QB lab's `moved`), a little
more than the offseason knows; a contract missing from OTC reads as 0 cap, flagged by `nocap`.
"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
REPO, SD, PLC, RDS, OUT = sys.argv[1:6]
sys.path.insert(0, os.path.join(REPO, "scripts/age")); import nextyear_lib as L
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rds
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
x = rds.read(RDS); names = x.attr["names"]
keep = ["player", "position", "team", "year_signed", "years", "apy", "guaranteed", "apy_cap_pct", "gsis_id", "draft_year"]
C = pd.DataFrame({k: list(x[names.index(k)]) for k in keep})
C = C[C.gsis_id.notna() & C.year_signed.notna() & C.years.notna()].copy()
C["year_signed"] = C.year_signed.astype(int); C["years"] = C.years.astype(int); C["apy_cap_pct"] = C.apy_cap_pct.astype(float).fillna(0)
TF = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}; tf = lambda t: TF.get(t, t)
OTC = {"Raiders": "LV", "Chargers": "LAC", "Rams": "LA"}   # OTC team names map below by nickname
Y = range(1999, 2026)
wk = pd.concat([pd.read_csv(os.path.join(SD, f"stats_{y}.csv"), low_memory=False) for y in Y], ignore_index=True)
players = pd.read_csv(PLC, low_memory=False)
pt = wk[wk.season_type == "REG"].groupby(["player_id", "season", "team"]).size().reset_index(name="g")
pt = pt.sort_values("g").drop_duplicates(["player_id", "season"], keep="last").set_index(["player_id", "season"]).team.to_dict()
# OTC teams are nicknames ("Bills"); map nickname -> abbreviation from the stats' players file isn't possible, so use a fixed table
NICK = {"Cardinals": "ARI", "Falcons": "ATL", "Ravens": "BAL", "Bills": "BUF", "Panthers": "CAR", "Bears": "CHI", "Bengals": "CIN", "Browns": "CLE",
        "Cowboys": "DAL", "Broncos": "DEN", "Lions": "DET", "Packers": "GB", "Texans": "HOU", "Colts": "IND", "Jaguars": "JAX", "Chiefs": "KC",
        "Raiders": "LV", "Chargers": "LAC", "Rams": "LA", "Dolphins": "MIA", "Vikings": "MIN", "Patriots": "NE", "Saints": "NO", "Giants": "NYG",
        "Jets": "NYJ", "Eagles": "PHI", "Steelers": "PIT", "49ers": "SF", "Seahawks": "SEA", "Buccaneers": "TB", "Titans": "TEN", "Commanders": "WAS",
        "Washington": "WAS", "Redskins": "WAS", "Football Team": "WAS"}
C["tm"] = C.team.map(lambda t: NICK.get(str(t).split()[-1] if str(t) not in NICK else str(t), NICK.get(str(t), None)))
unmapped = C[C.tm.isna()].team.value_counts().head(5).to_dict()
byp = {g: d.sort_values("year_signed") for g, d in C.groupby("gsis_id")}
def add(B, pos):
    B = B.copy(); oc, nd, rm, nc = [], [], [], []
    for p, s in zip(B.player_id, B.season):
        d = byp.get(p); t1 = tf(pt.get((p, s + 1), pt.get((p, s), "")))
        if d is None: oc.append(0.0); nd.append(0.0); nc.append(1.0)
        else:
            f = d[(d.year_signed <= s + 1) & (d.year_signed + d.years > s + 1)]
            oc.append(float(f.apy_cap_pct.iloc[-1]) if len(f) else 0.0); nc.append(float(len(f) == 0))
            nd.append(float((d.year_signed == s + 1).any()))
        o = C[(C.position == pos) & (C.tm == t1) & (C.year_signed == s + 1) & (C.gsis_id != p)]
        rm.append(float(o.apy_cap_pct.sum()))
    B["own_cap"], B["new_deal"], B["room_new"], B["nocap"] = oc, nd, rm, nc
    return B
CFG = {"WR": dict(mark=12, ppg="ppg", C=1.0), "TE": dict(mark=12, ppg="ppg_notd", C=0.25)}
VAR = {"+own_cap": ["own_cap", "nocap"], "+new_deal": ["new_deal"], "+room_new": ["room_new"], "+all three": ["own_cap", "nocap", "new_deal", "room_new"]}
say(f"# Contracts lab (docstring plan). Contracts: {len(C)} with a gsis_id, signed {C.year_signed.min()}-{C.year_signed.max()}; unmapped teams {unmapped}")
for pos, c in CFG.items():
    ss = L.season_table(wk, players, pos)
    B0 = add(L.base_rows(ss, c["mark"], 2000, 2024, ppg=c["ppg"]), pos)
    cov = B0.groupby("season").nocap.apply(lambda v: 1 - v.mean())
    start = int(next(s for s, v in cov.items() if v >= 0.5))
    say(f"\n## {pos}: contract coverage by base season " + " ".join(f"{s}:{v:.0%}" for s, v in cov.items()) + f" -> window {start}-2024")
    B = B0[B0.season >= start].reset_index(drop=True); y = B.y.values
    mk = lambda cols: (lambda tr: (lambda M: (lambda te: L.predict(M, te)))(L.fit(tr, cols, c["C"])))
    base = L.held_out(B, mk(L.COLS))
    say(f"  {len(B)} base seasons, {int(y.sum())} repeated; new_deal on {B.new_deal.mean():.0%}, room_new > 0 on {(B.room_new > 0).mean():.0%}, no contract found {B.nocap.mean():.0%}; base held-out log loss {L.logloss(base, y):.4f}")
    nb, sb, db = L.band(base, y, 0.80)
    for nm, extra in VAR.items():
        p = L.held_out(B, mk(L.COLS + extra))
        d, lo, hi, won, ns = L.season_diff_range(B, p, base, k=4)
        n8, s8, d8 = L.band(p, y, 0.80); M = L.fit(B, L.COLS + extra, c["C"])
        ok = hi < 0 and won > ns / 2 and (abs(s8 - d8) <= abs(sb - db) + 1e-9 if n8 and nb else True)
        say(f"  {nm:12} Δ{d:+.4f} [{lo:+.4f},{hi:+.4f}] better {won}/{ns}; 80%+ said {s8:.0f} did {d8:.0f} (n {n8}; base {sb:.0f}/{db:.0f}); coef {', '.join(f'{e} {M[e]:+.3f}' for e in extra)} -> {'PASS' if ok else 'no'}")
open(OUT, "w").write("\n".join(lines) + "\n")
