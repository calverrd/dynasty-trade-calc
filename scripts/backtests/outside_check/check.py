#!/usr/bin/env python3
"""J95: two checks on our weekly number, from a public ranker's free Week 17 page (PLAN.md, filed with this file before its run). Report only; nothing on the site reads it.
    PYTHONPATH=../dec24_day:$HOME/proj_lab/sl python3 check.py --selftest | --run OUT
A: a man we cut a lot below Sleeper (the experts doubt him) who then plays: is our number too low? B: do our 20-80 ranges hold for the kinds of players he says swing more or less?
Rows: ~/proj_lab/injury/scored.pkl (S4, the number the page shows since Dec 28, 2022-2025 walk-forward) and ~/dec22_lab/{stack,frame}.pkl. No 2026."""
import os, sys
import numpy as np, pandas as pd
HOME = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "proj"))
CUT = 2.0        # points below (or above) Sleeper's number that make a big cut (or raise)
LOW = 5.0        # Sleeper's number has to be at least this: men worth a thought
DRAWS, BAR = 4000, (17.0, 23.0)      # the range lab's bar for each tail
K3 = ["season", "week", "player_id"]


def rng(x, who, q=.05, draws=DRAWS, seed=95):
    """average of x and its range, players redrawn"""
    G, at = np.unique(who, return_inverse=True); s, n = np.bincount(at, x), np.bincount(at); i = np.random.default_rng(seed).integers(0, len(G), (draws, len(G))); m = s[i].sum(1) / n[i].sum(1)
    return float(np.mean(x)), float(np.quantile(m, q / 2)), float(np.quantile(m, 1 - q / 2))


def cuts(D):
    D = D[D.sl >= LOW].copy(); D["shown"] = (D.S4 - D.inj_dnp).clip(lower=0); D["gap"] = D.shown - D.sl; out = []      # inj_dnp: Questionable and missed the last practice, 1 point off (live since Dec 29)
    hurt = (D.inj_dnp + D.inj_lim + D.inj_full + D.inj_low) > 0
    for lab, q in (("cut 2+ below Sleeper", D.gap <= -CUT), ("  on the injury report", (D.gap <= -CUT) & hurt), ("  not on it", (D.gap <= -CUT) & ~hurt), ("cut 3+", D.gap <= -CUT - 1), ("within 2", D.gap.abs() < CUT), ("raised 2+", D.gap >= CUT)):
        d = D[q]; m, lo, hi = rng((d.ppr - d.shown).values, d.player_id.values) if len(d) > 30 else (np.nan,) * 3; z = rng((d.ppr - d.sl).values, d.player_id.values)[0] if len(d) > 30 else np.nan; out.append((lab, len(d), m, lo, hi, z, (abs(d.ppr - d.shown).mean() if len(d) else np.nan), (abs(d.ppr - d.sl).mean() if len(d) else np.nan)))
    return out


def ranged():
    import ranges as RG
    S = pd.read_pickle(f"{HOME}/dec22_lab/stack.pkl"); T = pd.read_pickle(f"{HOME}/dec22_lab/frame.pkl")["train"][K3 + ["td_dep"]].drop_duplicates(K3)
    for x in (S, T): x["player_id"] = x.player_id.astype(object)
    S = S[S.season <= 2025].merge(T, on=K3, how="left").sort_values(["player_id", "season", "week"]); g = S.groupby(["player_id", "season"]).td_dep; S["td_dep"] = g.bfill().fillna(g.ffill())      # ranges_cons.py's
    H = S[S.has_stat.astype(bool) & S.ours.notna() & S.ppr.notna()].copy(); H["proj"] = H.ours; D = pd.read_pickle(f"{HOME}/proj_lab/injury/scored.pkl")[K3 + ["S4"]]; D["player_id"] = D.player_id.astype(object)
    Z = H.merge(D, on=K3); out = []
    for s in range(2022, 2026):
        h = H[(H.season >= RG.RANGE_FIRST) & (H.season < s)]; t = Z[Z.season == s]; P = RG.player_ranges(h, t, t.S4.values, RG.fit_quantiles(h)); out.append(t.assign(lo=t.ppr.values < P[:, 0], hi=t.ppr.values > P[:, 2], w=P[:, 2] - P[:, 0]))
    return pd.concat(out)


def kinds(O):
    O = O[O.S4 >= LOW]; rb = O[O.position == "RB"]; wt = O[O.position.isin(["WR", "TE"])].assign(adot=lambda x: x.air_yards_std / x.targets_std.clip(lower=.5)); sk = O[O.position != "QB"]; sh = lambda x: 6 * (x.s_rush_td.fillna(0) + x.s_rec_td.fillna(0)) / x.s_pts_ppr.clip(lower=1); t = sh(sk); a, b = t.quantile([1 / 3, 2 / 3]); c, d = wt.adot.quantile([1 / 3, 2 / 3]); fav = O.team_spread * np.sign(O.team_spread.corr(O.implied_team_total))      # points favored by, whichever way the file signs it
    return [("RB under 11 touches", rb[rb.s_rush_att.fillna(0) + rb.s_rec.fillna(0) < 11]), ("RB 11+ touches", rb[rb.s_rush_att.fillna(0) + rb.s_rec.fillna(0) >= 11]), ("few points from touchdowns", sk[t <= a]), ("middle", sk[(t > a) & (t <= b)]), ("many points from touchdowns", sk[t > b]),
            ("short targets", wt[wt.adot <= c]), ("middle depth", wt[(wt.adot > c) & (wt.adot <= d)]), ("deep targets", wt[wt.adot > d]), ("favorites by 6+", O[fav >= 6]), ("underdogs by 6+", O[fav <= -6])]


def say_b(O):
    for lab, q in kinds(O):
        r = []
        for e in ("lo", "hi"): m, l, h = (100 * v for v in rng(q[e].values.astype(float), q.player_id.values)); r.append(f"{m:.1f}% [{l:.1f}, {h:.1f}]{' OFF' if not BAR[0] <= m <= BAR[1] and not l <= 20 <= h else ''}")
        print(f"  {lab:28s} n {len(q):>5} | under the floor {r[0]:28s} | over the ceiling {r[1]:28s} | floor to ceiling {q.w.mean():.1f} on {q.S4.mean():.1f}")


def main(D, O):
    print(f"A. When we cut a man and he plays, {int(D.season.min())}-{int(D.season.max())}, men Sleeper has at {LOW:.0f}+ (his points less our number; above 0 = we were too low; 95% range, players redrawn)")
    for lab, n, m, lo, hi, z, a, b in cuts(D): print(f"  {lab:24s} n {n:>5} | {m:+.2f} [{lo:+.2f}, {hi:+.2f}] | against Sleeper's {z:+.2f} | average miss: ours {a:.2f}, Sleeper's {b:.2f}" + (" -> TOO LOW" if lab.startswith("cut 2+") and lo > 0 else " -> too high" if lab.startswith("cut 2+") and hi < 0 else " -> holds" if lab.startswith("cut 2+") else ""))
    print(f"B. Our 20-80 ranges by kind of player, projected {LOW:.0f}+, 2022-2025 (each tail should be 20%; bar {BAR[0]:.0f}-{BAR[1]:.0f})"); say_b(O)


if __name__ == "__main__":
    D = pd.read_pickle(f"{HOME}/proj_lab/injury/scored.pkl"); assert D.season.max() == 2025 and len(D) == 23144
    if "--selftest" in sys.argv:
        g = np.random.default_rng(1); F = D.copy(); F["ppr"] = (F.S4 - F.inj_dnp).clip(lower=0) + g.normal(0, 6, len(F)); a = {x[0]: x for x in cuts(F)}; c = a["cut 2+ below Sleeper"]; assert c[3] < 0 < c[4] and c[1] > 100, c
        F.loc[F.S4 - F.sl <= -CUT, "ppr"] += 1.5; c = {x[0]: x for x in cuts(F)}["cut 2+ below Sleeper"]; assert c[3] > 0, c; assert {x[0]: x for x in cuts(F)}["raised 2+"][1] > 100
        print("ok: with our number right the cut men hold; 1.5 points planted is seen;", {k: v[1] for k, v in a.items()})
    elif "--run" in sys.argv:
        o = sys.argv[-1]; assert not os.path.exists(o), "run once already"; O = ranged(); import contextlib, io; b = io.StringIO()
        with contextlib.redirect_stdout(b): main(D, O)
        open(o, "w").write(b.getvalue()); print(b.getvalue())
