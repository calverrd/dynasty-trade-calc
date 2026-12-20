#!/usr/bin/env python3
"""Active-odds lab, Stage B input (PLAN.md amendments, after Fable's review): weekly frame rows for the weeks a
Questionable player sat, built the way the live build projects any upcoming game.

The live build (scripts/proj/build_proj.py, exec'd with the patches below; every patch marker is asserted) already
makes "upcoming" rows (fut = 1): no stats, every lag built from the games before. A sat week goes in as one of those.
A fut row in the middle of a player's history would count as a game in his later rows' shift / rolling lags, so:
- pass 0 builds the normal frame (no placeholders) and writes train.pkl / games.pkl / F.pkl for pl_base.py;
- pass k (1..K) inserts each player's k-th sat week only, and keeps just those rows. A placeholder's own lags see
  only real games before it, and the rows it would contaminate (later in his history) are thrown away.
usage: build_frame_ph.py RAW_DIR OUT_DIR WORK_DIR(prep_inputs.py's) [--passes K] [--from 2019] [--only-pass N]"""
import os, sys, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW, OUTD, WD = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]; os.makedirs(OUTD, exist_ok=True)
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
FROM, ONLY = arg("--from", 2019), arg("--only-pass", -1)
SRC = open(os.path.join(REPO, "scripts", "proj", "build_proj.py")).read()
PATCH = [   # (marker, replacement): each must occur exactly once
    ('FIRST_TRAIN = 2013   #', 'FIRST_TRAIN = int(os.environ.get("LAB_FIRST_TRAIN", "2013"))   #'),
    ('fresh=(y == cur))', 'fresh=False)   # lab: the cached nflverse snapshot'),
    ('games = pd.read_csv(get(GAMES_URL, "games.csv", fresh=True), low_memory=False)', 'games = pd.read_csv(get(GAMES_URL, "games.csv", fresh=False), low_memory=False)'),
    ('    df = pd.concat([s, fut], ignore_index=True)\n',
     '    df = pd.concat([s, fut], ignore_index=True); df["ph"] = 0\n'
     '    if PH is not None and len(PH):   # lab: sat-week placeholders, as upcoming rows\n'
     '        ph = PH.assign(fut=1, ph=1); df = pd.concat([df, ph], ignore_index=True)\n'),
    ('        df = df[~((df.fut == 1) & df.player_id.isin(out_now))]', '        df = df[~((df.fut == 1) & (df.ph == 0) & df.player_id.isin(out_now))]   # lab: placeholders stay'),
    ('    train = df[(df.fut == 0) & played & df.implied_team_total.notna() & (df.season >= FIRST_TRAIN)]\n',
     '    train = df[(df.fut == 0) & played & df.implied_team_total.notna() & (df.season >= FIRST_TRAIN)]\n'
     '    LAB_HOOK(df, train, F, games, locals().get("out")); return\n'),
]
for m, r in PATCH:
    assert SRC.count(m) == 1, f"build_proj.py patch marker not found exactly once: {m[:60]!r}"
    SRC = SRC.replace(m, r)
# the sat weeks: Questionable on the final report, inactive / reserve on game day (prep_inputs.py's files)
I = pd.read_csv(os.path.join(WD, "inj_rows.csv.gz")); R = pd.read_csv(os.path.join(WD, "roster_rows.csv.gz"))
Q = I[(I.report_status == "Questionable") & (I.season >= FROM)].drop_duplicates(["season", "week", "gsis_id"])
Q = Q.merge(R[["season", "week", "gsis_id", "status"]], on=["season", "week", "gsis_id"])
SNP = pd.read_csv(os.path.join(WD, "snap_rows.csv.gz"))   # (amended) sat = no offensive snap, the Stage A label
Q = Q[Q.status.isin(["ACT", "INA", "RES"])].merge(SNP, on=["season", "week", "gsis_id"], how="left")
Q = Q[Q.offense_snaps.fillna(0) <= 0].rename(columns={"gsis_id": "player_id"}).sort_values(["player_id", "season", "week"])
Q["k"] = Q.groupby("player_id").cumcount() + 1
K = arg("--passes", int(Q.k.max()))
print(f"sat weeks (Questionable, no offensive snap) {FROM}+: {len(Q)} for {Q.player_id.nunique()} players; passes 1..{K}", flush=True)
def run(PH, tag):
    out = {}
    def hook(df, train, F, games, outs):
        out.update(df=df, train=train, F=F, games=games, outs=outs)
    g = {"__name__": "lab", "PH": PH, "LAB_HOOK": hook}
    sys.argv = ["build_proj.py", RAW, os.path.join(OUTD, f"_unused_{tag}.json")]
    exec(compile(SRC, "build_proj.py (lab patches)", "exec"), g); g["main"]()
    return out
os.environ.setdefault("PROJ_SLEEPER_PLAYERS", os.path.join(OUTD, "_sl_empty.json")); json.dump({}, open(os.environ["PROJ_SLEEPER_PLAYERS"], "w"))
os.environ.setdefault("PROJ_LOCAL_IDS", "1")
passes = [ONLY] if ONLY >= 0 else list(range(0, K + 1))
for k in passes:
    if k == 0:
        o = run(None, "base"); tr = o["train"]
        keep = [c for c in tr.columns if tr[c].dtype != object or c in ("player_id", "position", "team", "opp", "player_display_name")]
        tr[keep].reset_index(drop=True).to_pickle(os.path.join(OUTD, "train.pkl")); o["games"].to_pickle(os.path.join(OUTD, "games.pkl"))
        import pickle; pickle.dump(o["F"], open(os.path.join(OUTD, "F.pkl"), "wb"))
        assert o["outs"] is not None, "the build's Out list wasn't found (pl_base.py reads out.pkl)"
        o["outs"].to_pickle(os.path.join(OUTD, "out.pkl"))
        print(f"pass 0: frame {tr.shape}, seasons {tr.season.min()}-{tr.season.max()}", flush=True); continue
    P = Q[Q.k == k][["season", "week", "player_id", "team", "position"]].copy()
    if "full_name" in Q: P["player_display_name"] = Q[Q.k == k].full_name.values
    o = run(P, f"p{k}"); d = o["df"]
    got = d[d.ph == 1].copy()
    assert len(got) == len(P), f"pass {k}: {len(P)} placeholders in, {len(got)} out"   # none dropped silently
    got.to_pickle(os.path.join(OUTD, f"ph_pass{k}.pkl"))
    print(f"pass {k}: {len(got)} placeholder rows; Vegas found {got.implied_team_total.notna().mean():.0%}, "
          f"ppr_l4 found {got.ppr_l4.notna().mean():.0%}", flush=True)
