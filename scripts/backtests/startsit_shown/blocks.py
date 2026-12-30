"""How much could three weeks say about the start / sit odds? (Dec 30 2026, for January's plan.) Seen data only: 2022-2025 and 2026 Weeks 1-15, all read before by run.py. Every season is cut into blocks of three
weeks; in each, today's divisor against 9.6 for everybody, and how far the share won strays from the chance shown. No look: it chooses nothing but whether to ask at all. Needs run.py's files in ~/proj_lab/startsit.
usage: python3 blocks.py   -> out/blocks.txt"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run as R  # noqa: E402
from run import np, pd, norm  # noqa: E402

Z = pd.concat([pd.read_pickle(f"{R.D}/{S}.pkl") for S in R.TRAIN + [2026]]); assert not ((Z.season == 2026) & (Z.week > 15)).any(), "a week of 2026 past the 15th"
Q = R.pairs(Z); Q["b"] = (Q.w - 1) // 3; Q["d"] = Q.kind.map(R.NOW); Q["sh"] = norm.cdf(Q.gap / Q.d); Q["ll"] = R.ll(Q.gap.values, Q.win.values, Q.d.values) - R.ll(Q.gap.values, Q.win.values, 9.6)
R.say(f"# Three weeks at a time; {len(Z)} player-games, 2022-2025 and 2026 Weeks 1-15, {len(Q)} pairs (both projected 6+, QB 12+)")
for k in R.NOW:
    g = Q[Q.kind == k].groupby(["s", "b"]); m = 100 * (g.win.mean() - g.sh.mean()); L = g.ll.mean(); R.say(f"{R.NAME[k]}: {len(m)} blocks of about {g.size().mean():.0f} pairs; won less shown {m.mean():+.1f} points on average, {m.min():+.1f} to {m.max():+.1f} block by block"
        + (f"; {R.NOW[k]} beats 9.6 (log loss) in {int((L < 0).sum())} of {len(L)} blocks, all together {Q.ll[Q.kind == k].mean():+.5f}" if R.NOW[k] != 9.6 else ""))
open(os.path.join(HERE, "out", "blocks.txt"), "w").write("\n".join(R.L) + "\n")
