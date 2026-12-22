"""What the old team codes cost this week. The live builder (build_proj.py) reads the schedule's STL / SD / OAK beside the stats file's LA / LAC / LV and loses those teams' 2013-2019 games from what it learns. Same model fit both ways, ten random holdouts each and averaged
(one fit alone moves a player 0.1 on average, 1.2 at most, by which tenth of the rows it holds back to know when to stop), so what's left is the bug. Nothing here is scored against results.
usage: python3 impact_teamcodes.py"""
from common import *
import ss1_proj as S1, weekly as W
A = W.cached("frame2", W.frame); B = W.cached("frame_lose", lambda: W.frame(lose=True)); N = 10
def mean(F):
    s, w, k = W.masks(F); o = collections.defaultdict(list); o6 = collections.defaultdict(list)
    for sd in range(N):
        for i, v in W.ours(F, k == 1, k == 2, seed=sd).items():
            p = F["g2s"].get(F["M"][i][0])
            if p: o[p].append(v[0]); o6[p].append(v[1])
    return {p: float(np.mean(v)) for p, v in o.items()}, {p: None if v[0] is None else float(np.mean(v)) for p, v in o6.items()}, {p: float(np.ptp(v)) for p, v in o.items()}
used = lambda F: sum(m[5] == 1 and m[10] for m in F["M"])
(a, a6, ra), (b, b6, rb) = W.cached("impact", lambda: (mean(A), mean(B))); print(f"games learned from: {used(B)} live, {used(A)} with the codes matched ({used(A) - used(B)} lost: Rams 2013-15, Chargers 2013-16, Raiders 2013-19)")
pick = W.pickle.load(open(os.path.join(W.WORK, "mine.pkl"), "rb")); F, O = W.build(); R, Q, Y = W.mixrows(F, O, W.cached("archive", W.archive)); go = W.mixfit(F, R, Q, Y); ix = {F["g2s"].get(m[0]): i for i, m in enumerate(F["M"]) if m[5] == 2}; out = []
for p in a:
    x = S1.FEED.get(p)
    if not x or p not in b: continue
    r = W.sleeper_row(x); po = F["M"][ix[p]][4]; f = F["X"][ix[p]]
    if not r or r[0] <= 0: continue
    def shown(o): st1 = r[0] + W.SHARE[po] * (o - r[0]); return max(0, st1 + go(po, np.array([r[0], o, st1] + r[1]), f))
    out.append((shown(a[p]) - shown(b[p]), a[p] - b[p], f"{x['player']['first_name']} {x['player']['last_name']}", po, x["team"], b[p], a[p], shown(b[p]), shown(a[p])))
d1 = [abs(o[1]) for o in out]; d2 = [abs(o[0]) for o in out]; print(f"{len(out)} players: our number moves {np.mean(d1):.2f} PPG on average, {max(d1):.2f} at most; the shown number {np.mean(d2):.2f} on average, {max(d2):.2f} at most; {sum(x > .3 for x in d2)} move more than 0.3")
print("one random holdout against another, same data: our number", round(float(np.mean([ra[p] for p in ra])), 2), "apart on average between the highest and the lowest of ten,", round(max(ra.values()), 2), "at most")
print(f"\n{'moves most':26s}{'':10s}{'our number':>18s}{'shown (full PPR)':>20s}"); print(f"{'':36s}{'live':>9s}{'fixed':>9s}{'live':>10s}{'fixed':>10s}")
for o in sorted(out, key=lambda o: -abs(o[0]))[:15]: print(f"{o[2]:26s}{o[3]:4s}{o[4]:6s}{o[5]:9.1f}{o[6]:9.1f}{o[7]:10.1f}{o[8]:10.1f}   {o[0]:+.2f}")
