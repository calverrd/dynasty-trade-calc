"""After J107, no rule and no result read: what does the "right" count of college seasons really count? The plan said "seasons in which he played in 5 or more of his team's games". It doesn't quite.
  PYTHONPATH= python what_counts.py RAW      RAW holds the college player_box_, team_box_ and cfb_schedule_ files of 2004-2022 (wr_build_inputs.py); writes out/what_counts.txt
wr_build_inputs.py can't see a game he played without a touch, so it estimates games from touches a game. A year of one game and one catch comes out as a full season."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = sys.argv[1]; sys.argv = sys.argv[:1]; sys.path[:0] = [HERE, os.path.join(HERE, "..", "prospects_v3")]
import lab as J, wr_build_inputs as W
out = []
def say(s=""): print(s); out.append(s)
assert os.path.exists(f"{RAW}/player_box_2022.csv"), "no college files there"      # else wr_build_inputs downloads them
P, fbs = W.college_seasons(W.Raw(RAW), 2022); w = pd.read_csv(os.path.join(HERE, "..", "prospects_v3", "wr_inputs.csv")); D = J.load(); D = D[D.yr.between(J.FIRST, J.LAST)]
D = D.drop(columns=[c for c in ("college", "seasons_seen", "age") if c in D]).merge(w[["yr", "pick", "college", "seasons_seen", "age"]], on=["yr", "pick"], how="left")
R = P[P.team_id.isin(fbs) | (P.tg > 1)]; D["aid"] = W.link(D, R[R.team.notna() & ~R.team.astype(str).str.contains("All-Star|^National$|^American$")]); by = dict(list(P.groupby("athlete_id"))); T = []
for r in D.itertuples():
    if pd.isna(r.aid): T.append({}); continue
    S = by[int(r.aid)]; S = S[(S.season < r.yr) & S.fbs & (S.gp >= np.minimum(W.GAMES, .5 * S.tg))]; T.append(S.groupby("season").g.sum().astype(int).to_dict())
D["games"] = T; D["n"] = [len(t) if t else np.nan for t in T]; ok = D.seasons_seen.notna(); assert (D.n[ok] == D.seasons_seen[ok]).all(), "not the file's own count"
D = D[ok & D.now_.notna()]; young = D.age < 21.5
short = lambda k: ((D.games.map(lambda t: sum(v >= k for v in t.values())) <= 3) | young) * 1.0
assert (short(1) == D.now_).all()
say(f"{len(D)} receivers of {J.FIRST}-{J.LAST} with college seasons on file, counts only. Short career: the site {int(D.was.sum())}, the right count {int(D.now_.sum())}. If a season needed at least")
for k in (2, 3, 5): z = short(k); say(f"  {k} games with a touch: {int(z.sum())} short; {int((z != D.now_).sum())} differ from the right count, {int((z != D.was).sum())} from the site's")
c = D[(D.was == 1) & (D.now_ == 0)]; f = lambda k: int((c.games.map(lambda t: sum(v >= k for v in t.values())) >= 4).sum())
say(f"The {len(c)} the site called short and the right count doesn't: {f(5)} have four seasons of 5 or more games with a touch, {f(3)} of 3 or more, {f(2)} of 2 or more; the other {len(c) - f(2)} have a season of a single game in their four:")
for r in c[c.games.map(lambda t: sum(v >= 2 for v in t.values())) < 4].itertuples(): say(f"  {r.name} ({r.yr}, pick {int(r.pick)}): " + ", ".join(f"{y}: {v}" for y, v in r.games.items()))
open(f"{HERE}/out/what_counts.txt", "w").write("\n".join(out) + "\n")
