"""The new model's odds for the 2024-2026 rookies, trained on classes 2011-2023. python3 current.py  ->  locked_2024_2026.csv and its hash, current.txt

2024 and 2025: at the end of their rookie years. 2026: after the games their teams have played. No later season of these classes is read (build.py leaves 2024's blank; 2025's and 2026's haven't finished).
Graded only after the January list's own tests are done (PLAN.md).
"""
import hashlib, json, os, warnings
import numpy as np, pandas as pd
import forms as F, grade as G
warnings.filterwarnings("ignore"); HERE = G.HERE; L = []
def say(s=""): print(s, flush=True); L.append(s)


R = pd.read_csv(os.path.join(HERE, "rookies.csv")); W = pd.read_csv(os.path.join(HERE, "weeks.csv")); R = R[R.yr >= 2011].sort_values(["yr", "pick"]).reset_index(drop=True); R["prior"] = G.draft_day(R)[0]; assert R[R.yr > 2023][["y2", "y3", "b2s"]].isna().all().all()
J = json.load(open(os.path.join(G.ROOT, "data", "rookie-y2.json"))); live = {(p["yr"], p["pk"]): p for p in J["pos"]["WR"]["players"]}; rows = []; tr = R.yr <= 2023; f = F.in_season()
for y in (2024, 2025, 2026):
    k = int(W[W.yr == y].k.max()); k = 16 if y < 2026 else int(W[W.yr == y].groupby("pick").k.max().min()); A = F.after(R, W, k); Q = A[(R.yr == y).values]; P = f(A[tr.values], Q)
    if y == 2026: say(f"2026 rookies after {k} team games (week {int(W[W.yr == y].week.max())}); trained on classes 2011-2023")
    for q, p in zip(Q.itertuples(), P): rows.append([y, q.pick, q.name, k, int(q.gP), int(q.gH), int(q.gB), round(q.pts / max(q.gP, 1), 1), round(100 * F.sig(q.prior), 1)] + [round(100 * v, 1) for v in p])
O = pd.DataFrame(rows, columns=["yr", "pick", "name", "team_games", "games", "hurt", "benched", "ppg", "draft_day"] + [f"b2s{r}" for r in F.RUNGS]); p = os.path.join(HERE, "locked_2024_2026.csv"); O.to_csv(p, index=False); h = hashlib.sha256(open(p, "rb").read()).hexdigest(); open(os.path.join(HERE, "locked.sha256"), "w").write(f"{h}  locked_2024_2026.csv\n")
C = O[O.yr == 2026].copy(); C["live"] = [(live.get((a, b)) or {}).get("now") for a, b in zip(C.yr, C.pick)]
say("odds of B2S 14+ now, on draft day, and the live page's odds (its own target: one 14+ season in Years 2-3)"); [say(f"  {r.name:22s} pick {r.pick:3d}  {r.ppg:4.1f} points in {r.games:2d} games, {r.hurt} hurt, {r.benched} benched   now {r.b2s14:5.1f}%   12+ {r.b2s12:5.1f}%   draft day {r.draft_day:5.1f}%   live page {r.live if r.live is not None else '-'}") for r in C.sort_values("b2s14", ascending=False).itertuples(name="r") if r.b2s12 >= 3 or r.draft_day >= 15]
say(f"locked: {h}"); open(os.path.join(HERE, "current.txt"), "w").write("\n".join(L) + "\n")
