"""J131: Prospects 2.0's odds averaged, half and half, with the odds his place in real rookie drafts implies. Does the average beat both? PLAN.md has the plan and the pass rules.

    python3 lab.py --selftest          # made-up results only
    python3 lab.py > out/run.txt       # once
"""
import os, sys, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE)
sys.path[:0] = [BT, os.path.join(BT, "prospects_v3"), os.path.join(BT, "rookies_v2"), os.path.join(os.path.dirname(BT), "predraft")]
ARGS, sys.argv = sys.argv, sys.argv[:1]; import live_on_b2s as L; from nextup import against, pairs; sys.argv = ARGS
from stamp import stamp
POS, FIRST, LAST = ("QB", "RB", "WR", "TE"), 2011, 2023
HALF = .5                       # the weight on the room. Not fitted, not tried at any other value
LONG = 1.25                     # a drafted man no room took counts as 1.25 times the list's length (N215's)
FLOOR = .002                    # odds are kept between .2% and 99.8% before they are averaged as log-odds
DRAWS, WORSE = 20000, .02


def market():
    """his overall place in the class's one-quarterback rookie drafts, the one kind that is real in every year: MyFantasyLeague 2011-2018 (draft_list_v2/orders.csv), public values 2019-2020 and Sleeper 2021-2023 (draft_list/market_orders.csv)"""
    a = pd.read_csv(os.path.join(BT, "draft_list_v2", "orders.csv")); b = pd.read_csv(os.path.join(BT, "draft_list", "market_orders.csv")); b = b[b.yr >= 2019]
    M = pd.concat([a, b])[["yr", "fmt", "place", "pos", "pick"]]; M = M[(M.fmt == "1qb") & M.yr.between(FIRST, LAST)]; assert M.yr.nunique() == 13 and not M.duplicated(["yr", "pos", "pick"]).any(); return M


def players(pos, M):
    D, _ = L.frame(pos); A = D[D.yr.between(FIRST, LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); assert A.best_two.notna().all() and A.yr.nunique() == 13, pos
    A = A.merge(M[M.pos == pos][["yr", "pick", "place"]], on=["yr", "pick"], how="left"); A["listed"] = A.place.notna(); A["place"] = A.place.fillna(A.yr.map(LONG * M.groupby("yr").place.max())); A["who"] = A.n.where(A.n.notna(), A["name"]); return A


def room(T, Q, marks):
    """the odds his place alone implies: one logistic line a mark on log place, learned on T"""
    x, q = np.log(T.place.values), np.log(Q.place.values); m, s = x.mean(), x.std(); P = []
    for k in marks:
        y = T.best_two.values >= k - 1e-9; P.append(LogisticRegression(C=1., max_iter=2000).fit(((x - m) / s)[:, None], y).predict_proba(((q - m) / s)[:, None])[:, 1] if y.any() else np.zeros(len(q)))
    return np.minimum.accumulate(np.column_stack(P), 1)


def mix(a, b): l = lambda p: np.log(np.clip(p, FLOOR, 1 - FLOOR) / (1 - np.clip(p, FLOOR, 1 - FLOOR))); return 1 / (1 + np.exp(-(HALF * l(a) + (1 - HALF) * l(b))))


def points(P, six): return P @ np.diff([0, *six])      # as live_on_b2s.py's `points`: the first mark's points, then the step to each next one


def rows(pos, A):
    """every man's odds at the six marks, from fits without his class"""
    six = L.SIX[pos]; ours = L.held(A, lambda T, Q: L.odds(pos, T, Q, "two", six)); adp = L.held(A, lambda T, Q: room(T, Q, six)); both = mix(adp, ours); y = A.best_two.values[:, None] >= np.array(six)[None] - 1e-9
    e = lambda P: ((P - y) ** 2).mean(1); R = pd.DataFrame(dict(pos=pos, yr=A.yr, who=A.who, pick=A.pick, place=A.place, listed=A.listed, y=A.best_two, e_ours=e(ours), e_adp=e(adp), e_both=e(both), s_ours=points(ours, six), s_adp=-A.place, s_both=points(both, six), s_draft=-A.pick))
    h = six.index(L.SPEC[pos]["head"]); R["h_ours"], R["h_adp"], R["h_both"], R["hit"] = ours[:, h], adp[:, h], both[:, h], y[:, h]; return R


def error(R, a, b, level=.95, seed=131):
    """b's error against a's as a share, each position counting the same; the range from redrawing whole classes"""
    G = {p: R[R.pos == p].groupby("yr")[[a, b]].sum().sort_index().values for p in POS}; f = lambda w: np.mean([(w @ g[:, 1]) / (w @ g[:, 0]) - 1 for g in G.values()], axis=0); W = np.random.default_rng(seed).multinomial(13, np.full(13, 1 / 13), DRAWS).astype(float); lo, hi = np.quantile(f(W), [(1 - level) / 2, (1 + level) / 2])
    C = np.mean([g[:, 1] / g[:, 0].mean() - g[:, 0] / g[:, 0].mean() for g in G.values()], axis=0); return dict(all=float(f(np.ones(13))), lo=lo, hi=hi, each={p: float(g[:, 1].sum() / g[:, 0].sum() - 1) for p, g in G.items()}, better=int((C < 0).sum()))


def order(R, a, b, pos=POS):
    """share of pairs in the right order, b against a, 90% range"""
    q = lambda s: [pairs(g[s].values.astype(float), g.y.values, g.yr.values, np.ones(len(g), bool)) for _, g in R[R.pos.isin(pos)].groupby("pos")]; x = against(q(b), q(a), .05); return dict(x, gain=x["now"] - x["was"])


def verdict(R):
    E = {k: error(R, f"e_{k}", "e_both") for k in ("ours", "adp")}; O = {k: order(R, f"s_{k}", "s_both") for k in ("ours", "adp", "draft")}
    a = all(x["all"] < 0 for x in E.values()) and max(E["ours"]["each"].values()) <= WORSE; b = all(x["gain"] > 0 for x in O.values()); return E, O, bool(a), bool(b)


def selftest(n=16):
    """three made-up worlds on the real players, their real places and our real inputs. 'both': results drawn from the average (it must win). 'ours' / 'adp': drawn from one side alone, where half of the other can only hurt (it mustn't pass)"""
    M = market(); D = {p: players(p, M) for p in POS}; rng = np.random.default_rng(5); made = {}
    for p, A in D.items(): six = L.SIX[p]; o, m = L.odds(p, A, A, "two", six), room(A, A, six); made[p] = dict(ours=o, adp=m, both=mix(m, o))
    def world(k):
        while True:
            try: return once(k)
            except ValueError: pass      # a draw in which nobody reaches a mark can't be fitted: drawn again
    def once(k):
        out = []
        for p, A in D.items(): P, six = made[p][k], np.array(L.SIX[p], float); u = rng.random(len(A)); j = (P > u[:, None]).sum(1); B = A.copy(); B["best_two"] = np.where(j > 0, six[np.clip(j - 1, 0, 5)] + 2 * rng.random(len(A)) * (j > 0), six[0] * np.clip(1 - (u - P[:, 0]) / (1 - P[:, 0]), 0, .999)); out.append(rows(p, B))
        return verdict(pd.concat(out, ignore_index=True))
    for k in ("both", "ours", "adp"):
        V = [world(k) for _ in range(n)]; print(f"world '{k}': passes {sum(a and b for *_, a, b in V)} of {n} (error rule {sum(a for *_, a, _ in V)}, order rule {sum(b for *_, b in V)}); middle change in error against ours {np.median([e['ours']['all'] for e, *_ in V]):+.3f}, against the room {np.median([e['adp']['all'] for e, *_ in V]):+.3f}; order {100 * np.median([o['ours']['gain'] for _, o, *_ in V]):+.2f} and {100 * np.median([o['adp']['gain'] for _, o, *_ in V]):+.2f}", flush=True)
    a = D["WR"]; b = a.copy(); b.loc[b.yr == 2019, "best_two"] = 0.; x, z = rows("WR", a), rows("WR", b); s = (a.yr == 2019).values; assert np.allclose(x.s_both[s], z.s_both[s]) and not np.allclose(x.s_both[~s], z.s_both[~s])
    for p, A in D.items():      # the average has to change something, and sits between its two sides
        r = rows(p, A); assert (r.groupby("yr").s_both.rank() != r.groupby("yr").s_ours.rank()).any() and ((r.h_both <= np.maximum(r.h_ours, r.h_adp).clip(FLOOR) + 1e-9) & (r.h_both >= np.minimum(r.h_ours, r.h_adp).clip(upper=1 - FLOOR) - 1e-9)).all(), p; print(f"{p}: {len(A)} players, {A.listed.sum()} on a room's list; the average moves {(r.groupby('yr').s_both.rank() != r.groupby('yr').s_ours.rank()).mean():.0%} of them in our order")
    print("a class's own results don't reach its odds; other classes' do")


if __name__ == "__main__":
    print(stamp(__file__))
    if "--selftest" in sys.argv: selftest(); sys.exit()
    M = market(); R = pd.concat([rows(p, players(p, M)) for p in POS], ignore_index=True); R.round(5).to_csv(os.path.join(HERE, "out", "rows.csv"), index=False); E, O, a, b = verdict(R)
    print(f"Prospects 2.0 averaged half and half with the odds of his place in rookie drafts. Classes {FIRST}-{LAST}, each scored by fits that never saw it; {len(R)} drafted players ({', '.join(f'{p} {(R.pos == p).sum()}' for p in POS)}), {R.listed.sum()} on a room's list. Result: best two of Years 1-3 averaged (QB best one)")
    say = {"ours": "Prospects 2.0", "adp": "the room (ADP)", "draft": "draft order"}; print("\nError of the odds over six marks, the average against ...  (95% range)")
    for k, x in E.items(): print(f"  {say[k]:16s} {x['all']:+.1%} [{x['lo']:+.1%}, {x['hi']:+.1%}], better in {x['better']} of 13; " + ", ".join(f"{p} {v:+.1%}" for p, v in x["each"].items()))
    print("\nPairs of one class and position in the right order, the average against ...  (90% range)")
    for k, x in O.items(): print(f"  {say[k]:16s} {x['now']:.1%} against {x['was']:.1%}: {100 * x['gain']:+.2f} [{100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}], better in {x['better']} of 13")
    for p in POS: print(f"    {p}: " + ", ".join(f"{say[k]} {100 * order(R, f's_{k}', 's_both', (p,))['was']:.1f}" for k in O) + f", the average {100 * order(R, 's_ours', 's_both', (p,))['now']:.1f}")
    print(f"\nTHE RULES: error {'passes' if a else 'fails'}, order {'passes' if b else 'fails'}: {'PASS' if a and b else 'no pass'}{', and the gain on 2.0 is shown (95% range under 0)' if a and b and E['ours']['hi'] < 0 else ''}")
    print("\nReport only. Said and came true at the hit mark, the average's odds"); c = pd.cut(R.h_both, [0, .05, .1, .2, .35, .5, .75, 1]); g = R.groupby(c, observed=True); print((pd.DataFrame(dict(men=g.size(), said=100 * g.h_both.mean(), came=100 * g.hit.mean())).round(1)).to_string())
    for w, q in (("2011-2018, older rooms", R.yr < 2019), ("2019-2023", R.yr >= 2019), ("without 2019 and 2020, whose places are public values", ~R.yr.isin([2019, 2020]))): print(f"  {w}: order {100 * order(R[q], 's_ours', 's_both')['gain']:+.2f} against ours, {100 * order(R[q], 's_adp', 's_both')['gain']:+.2f} against the room")
