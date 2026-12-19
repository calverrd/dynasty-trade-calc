#!/usr/bin/env python3
"""J5 (staged Dec 18 2026): the injury rules on the season's prediction-log snapshots (data/pred-log/<date>.json).
Report only: the redraft cut and rbuy_ir's horizon are the owner's calls once the numbers are in.

  csell_ir  contender SELL for a player out for the season with little redraft value left (index.html: rdv under
            25% of his position's median redraft value, RDV_MED). The question (NOTES J5, Fable): how many of these
            players actually played again that season (Fable's guess: maybe 42%). Graded here: every (league, player)
            tagged csell_ir in a snapshot, first snapshot only; outcome = he played a regular-season game after that
            snapshot's projection week (nflverse weekly stats). Read after Week 18 (--stats with the final file).
  rbuy_ir   rebuilder BUY for a young player out for the season: its horizon (6-month flip vs 12-month hold) settles in
            mid / late 2027 on value logs, not in January. Listed here with the first snapshot's value so the later
            grade starts from a fixed list.
What the logs can't do: the 25% cut can't be moved in a backtest, because the snapshots keep each player's redraft rank,
not his rdv or the position median; only the shipped cut is graded. (Suggestion for next season's log: add rdv and
RDV_MED to the tag rows.)
usage: python3 -I j5_injury_cuts.py REPO OUT_FILE [--stats STATS_CSV --ids DB_PLAYERIDS_CSV]
"""
import argparse, glob, json, os

import pandas as pd


def tagged(folder):
    out = []
    for f in sorted(glob.glob(os.path.join(folder, "*.json"))):
        d = json.load(open(f)); day = os.path.basename(f)[:10]; wk = d.get("proj_week"); cols = d["fields"]["tags"]
        for L in d.get("leagues", []):
            for r in L.get("tags", []):
                x = dict(zip(cols, r))
                for side, rule in (("C", "C_rule"), ("R", "R_rule")):
                    if x.get(rule) in ("csell_ir", "rbuy_ir"):
                        out.append(dict(day=day, week=wk, season=d.get("proj_season"), league=L["key"], sid=str(x["sleeper_id"]), name=x["name"],
                                        pos=x["pos"], value=x["value"], rule=x[rule], tag=x[side]))
    T = pd.DataFrame(out)
    return T.sort_values("day").drop_duplicates(["league", "sid", "rule"]) if len(T) else T


def played_after(T, stats_csv, ids_csv):
    st = pd.read_csv(stats_csv, low_memory=False); st = st[st.season_type == "REG"] if "season_type" in st else st
    ids = pd.read_csv(ids_csv, low_memory=False)
    s2g = {str(int(s)): g for g, s in zip(ids.gsis_id, pd.to_numeric(ids.sleeper_id, errors="coerce")) if isinstance(g, str) and pd.notna(s)}
    weeks = st.groupby("player_id").week.apply(set).to_dict()
    return [int(any(w > (wk or 0) for w in weeks.get(s2g.get(sid), ()))) for sid, wk in zip(T.sid, T.week)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("repo"); ap.add_argument("out"); ap.add_argument("--stats"); ap.add_argument("--ids")
    a = ap.parse_args()
    T = tagged(os.path.join(a.repo, "data", "pred-log"))
    L = [f"# J5 injury rules on the prediction log (report only)"]
    snaps = sorted(glob.glob(os.path.join(a.repo, "data", "pred-log", "*.json")))
    L.append(f"snapshots: {len(snaps)} ({', '.join(os.path.basename(s)[:10] for s in snaps)})")
    for rule in ("csell_ir", "rbuy_ir"):
        X = T[T.rule == rule] if len(T) else T
        L.append(f"\n## {rule}: {len(X)} (league, player) tags at their first snapshot, {X.sid.nunique() if len(X) else 0} players")
        if not len(X):
            continue
        if rule == "csell_ir":
            if a.stats:
                X = X.assign(back=played_after(X, a.stats, a.ids))
                P = X.drop_duplicates("sid")
                L.append(f"  played again after the snapshot's week: {int(P.back.sum())} of {len(P)} players ({P.back.mean():.0%}); Fable's guess 42%")
                L += [f"    {r.name} ({r.pos}), first {r.day}: {'played again' if r.back else 'did not'}" for r in P.itertuples()]
            else:
                L.append("  outcome waits for the final season's box scores (--stats / --ids after Week 18)")
                L += [f"    {r.name} ({r.pos}), first {r.day}, week {r.week}" for r in X.drop_duplicates('sid').itertuples()]
        else:
            L.append("  horizon settles in 2027 (6-month and 12-month value changes); the list, frozen at its first snapshot:")
            L += [f"    {r.name} ({r.pos}), first {r.day}, value {r.value}, league {r.league}" for r in X.itertuples()]
    L.append("\nNot testable from these logs: moving the 25% redraft cut (the snapshots keep redraft rank, not rdv or RDV_MED).")
    open(a.out, "w").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
