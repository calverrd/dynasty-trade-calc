"""J130: can the projected best two seasons (B2S) on Prospects 2.0 come closer, by reading it off the odds themselves? PLAN.md has the plan and the pass rules.

    python3 lab.py --selftest          # made-up results only: drawn from the odds (a world where it must win) and from today's line (one where it mustn't)
    python3 lab.py > out/run.txt       # once
"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.dirname(HERE), os.path.join(ROOT, "scripts", "backtests", "prospects_v3"), os.path.join(ROOT, "scripts", "predraft")]
ARGS, sys.argv = sys.argv, sys.argv[:1]; import live_on_b2s as L, b2s_proj as BP; sys.argv = ARGS      # live_on_b2s reads its own folder from the command line
from stamp import stamp
POS, FIRST, LAST = ("QB", "RB", "WR", "TE"), 2011, 2023
MARKS = [.01, *range(1, 31)]        # .01 = he has a season that counts at all (7+ games). To 30: nobody has averaged more
REACHED = 3        # a mark fewer than three men of the fit reached counts as never reached (as the career marks on the Rookies tab, N191)
DRAWS, LOOKS = 20000, 2; LEVEL = 1 - .05 / LOOKS; WORSE, CLASSES = .02, 8      # a position may lose 2% at most; better in 8 of 13 classes


def players(pos):
    D, _ = L.frame(pos); A = D[D.yr.between(FIRST, LAST)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); A["who"] = A.n.where(A.n.notna(), A["name"]); assert A.best_two.notna().all() and A.yr.nunique() == 13, pos; return A


def reads(S):
    """from his chances at the marks: the average it implies, the middle (half the time more, half less; 0 when he more likely has no season), the middle if he plays, and where the middle half of the outcomes lie"""
    x = np.array([0, *MARKS[1:]], float); mean = ((S[:, :-1] + S[:, 1:]) / 2 * np.diff(x)).sum(1)
    def at(p):      # the points his chance falls through p at. p: one number a player
        out = np.zeros(len(S))
        for i, (s, q) in enumerate(zip(S, p)):
            if s[0] <= q: continue
            j = int(np.argmax(s <= q)) if (s <= q).any() else len(s) - 1
            out[i] = x[j] if s[j] > q else x[j - 1] + (s[j - 1] - q) / max(s[j - 1] - s[j], 1e-12) * (x[j] - x[j - 1])
        return out
    half = np.full(len(S), .5); return dict(mean=mean, middle=at(half), plays=S[:, 0], if_plays=at(S[:, 0] / 2), lo=at(half * 1.5), hi=at(half * .5))


def fits(pos, T, U):
    """today's line and the odds at every mark, both learned from T only"""
    m = BP.fit(L.b2_inputs(pos, T), T.best_two.values); now = BP.pred(m, L.b2_inputs(pos, U)).clip(0); left = T.best_two.values - BP.pred(m, L.b2_inputs(pos, T)).clip(0)
    dist = np.stack([(np.clip(now[:, None] + left[None], 0, None) >= k - 1e-9).mean(1) for k in MARKS], 1); ks = [k for k in MARKS if (T.best_two.values >= k - 1e-9).sum() >= REACHED]; S = np.zeros((len(U), len(MARKS))); S[:, :len(ks)] = L.odds(pos, T, U, "two", ks); return now, dist, S, np.full(len(U), T.best_two[T.best_two > 0].mean())


def crps(S, y):
    """how far a whole spread of outcomes is from what happened, in points (the miss, for a forecast that is one number)"""
    x = np.array([0, *MARKS[1:]], float); e = (S - (y[:, None] >= np.array(MARKS)[None] - 1e-9)) ** 2; return ((e[:, :-1] + e[:, 1:]) / 2 * np.diff(x)).sum(1)


def rows(pos, A):
    parts = [fits(pos, A[A.yr != y], A[A.yr == y]) for y in sorted(A.yr.unique())]; now, dist, S, flat = (np.concatenate([p[i] for p in parts]) for i in range(4)); y = A.best_two.values; r = reads(S)
    return pd.DataFrame(dict(pos=pos, yr=A.yr, who=A.who, pick=A.pick, y=y, now=now, flat=flat, **r, sq_now=(now - y) ** 2, sq_new=(r["mean"] - y) ** 2, ab_now=abs(now - y), ab_new=abs(r["middle"] - y), cr_now=crps(dist, y), cr_new=crps(S, y)))


def look(R, a, b, pos=POS, seed=130):
    """b against a: the change in error as a share of today's, each position counting the same; the range from redrawing whole classes"""
    G = {p: R[R.pos == p].groupby("yr")[[a, b]].sum().sort_index().values for p in pos}; f = lambda w: np.mean([(w @ g[:, 1]) / (w @ g[:, 0]) - 1 for g in G.values()], axis=0); n = len(next(iter(G.values())))
    W = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), DRAWS).astype(float); d = f(W); lo, hi = np.quantile(d, [(1 - LEVEL) / 2, (1 + LEVEL) / 2]); each = {p: float(g[:, 1].sum() / g[:, 0].sum() - 1) for p, g in G.items()}
    C = np.mean([g[:, 1] / g[:, 0] - 1 for g in G.values()], axis=0) if len(pos) > 1 else next(iter(G.values()))[:, 1] - next(iter(G.values()))[:, 0]
    return dict(all=float(f(np.ones(n))), lo=lo, hi=hi, each=each, better=int((C < 0).sum()), ok=bool(hi < 0 and max(each.values()) <= WORSE and (C < 0).sum() >= CLASSES))


def verdicts(R): return dict(mean=look(R, "sq_now", "sq_new"), middle=look(R, "ab_now", "ab_new"), spread=look(R, "cr_now", "cr_new", ("QB",)))


def selftest():
    """two made-up worlds on the real players' inputs. In the first the results come from the odds at the marks; the plan must find it. In the second they come from today's line with its own misses, drawn even; it must (nearly) never pass"""
    D = {p: players(p) for p in POS}; rng = np.random.default_rng(7); made = {}
    for p, A in D.items():      # the two worlds' makers, fit once on everybody. No verdict or error against a real result is printed
        now, dist, S, _ = fits(p, A, A); m = BP.fit(L.b2_inputs(p, A), A.best_two.values); made[p] = (S, now, float(np.std(A.best_two.values - now)))
    def world(kind):
        out = []
        for p, A in D.items():
            S, now, sd = made[p]; B = A.copy(); u = rng.random(len(A))
            if kind == "odds": r = np.zeros(len(A)); x = np.array([0, *MARKS[1:]], float); k = (S > u[:, None]).sum(1); r = np.where(k > 0, x[np.clip(k - 1, 0, len(x) - 1)] + rng.random(len(A)) * (k > 0), 0)
            else: r = np.clip(now + sd * .5 * rng.standard_normal(len(A)), 0, None)      # a straight line with even misses, half as wide, so few are cut off at 0
            B["best_two"] = r; B["best_any"] = r; out.append(rows(p, B))
        return verdicts(pd.concat(out, ignore_index=True))
    for kind, n in (("odds", 12), ("line", 12)):
        V = [world(kind) for _ in range(n)]; print(f"{kind:5s}: " + "; ".join(f"{k} passes {sum(v[k]['ok'] for v in V)} of {n}, middle change {np.median([v[k]['all'] for v in V]):+.3f}" for k in ("mean", "middle", "spread")))
    r = reads(np.array([[.4] + [.4] * 10 + [0] * 20, [1.] + [1.] * 10 + [0] * 20])); assert abs(r["mean"][0] - 4.2) < 1e-9 and r["middle"][0] == 0 and 10 <= r["if_plays"][0] <= 11 and abs(r["mean"][1] - 10.5) < 1e-9 and 10 <= r["middle"][1] <= 11, r
    a = players("QB"); base = rows("QB", a); b = a.copy(); b.loc[b.yr == 2019, "best_two"] = 0.0; ch = rows("QB", b); same = (base.yr == 2019).values; assert np.allclose(base.now[same], ch.now[same]) and np.allclose(base["mean"][same], ch["mean"][same]) and not np.allclose(base["mean"][~same], ch["mean"][~same])
    print("a class's own results don't reach its projections; other classes' do. The four readings are right on two curves drawn by hand")


if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); raise SystemExit
    print(stamp(__file__)); R = pd.concat([rows(p, players(p)) for p in POS], ignore_index=True); V = verdicts(R); pct = lambda v: f"{100 * v:+.1f}%"
    print(f"\nclasses {FIRST}-{LAST}, each held out; {len(R)} players, {R.groupby('pos').size().to_dict()}; result = best two seasons of Years 1-3 averaged (a quarterback's best one), 7+ games, a shorter season 0; ranges {100 * LEVEL:.2f}%, whole classes redrawn")
    for k, t in (("middle", "1. the middle off the odds against today's line, the miss"), ("spread", "2. quarterbacks: the whole spread, chance to play and points if he does, against today's number with its usual misses around it"), ("mean", "report: the average off the odds against today's line, squared error")):
        v = V[k]; print(f"{t}: {pct(v['all'])} [{pct(v['lo'])}, {pct(v['hi'])}], better in {v['better']} of 13 classes; " + ", ".join(f"{p} {pct(x)}" for p, x in v["each"].items()) + f": {'report only' if k == 'mean' else 'PASSES' if v['ok'] else 'does not pass'}")
    print("\nusual miss in points      today   average   middle   everybody the same")
    for p in POS: g = R[R.pos == p]; print(f"{p:24s} {g.ab_now.mean():6.2f}   {abs(g['mean'] - g.y).mean():6.2f}   {g.ab_new.mean():6.2f}   {abs(g.y - g.y.median()).mean():6.2f}")
    print("\nwhere the miss comes from (today's number)")
    for p in POS: g = R[R.pos == p]; z = g.y == 0; print(f"  {p}: {int(z.sum())} of {len(g)} never had a season that counts, missed by {g.ab_now[z].mean():.1f}; the other {int((~z).sum())} by {g.ab_now[~z].mean():.1f}")
    print("\nmen who had a season that counts: the miss of today's number, of the middle if he plays, and of one number for all of them")
    for p in POS: g = R[(R.pos == p) & (R.y > 0)]; print(f"  {p}: {g.ab_now.mean():.2f}, {abs(g.if_plays - g.y).mean():.2f}, {abs(g.flat - g.y).mean():.2f}")
    print("\nthe chance to have a season that counts: said, and came true")
    for p in POS:
        g = R[R.pos == p]; print(f"  {p}: " + "; ".join(f"{int(100 * a)}-{int(100 * b)}% {len(h)} men said {100 * h.plays.mean():.0f}% came {100 * (h.y > 0).mean():.0f}%" for a, b in ((0, .25), (.25, .5), (.5, .75), (.75, 1.01)) if len(h := g[(g.plays >= a) & (g.plays < b)])))
    print("\nthe middle half of his outcomes: how often the result was under it, in it and over it (a quarter, half, a quarter if right)")
    for p in POS: g = R[R.pos == p]; print(f"  {p}: {100 * (g.y < g.lo - 1e-9).mean():.0f} / {100 * ((g.y >= g.lo - 1e-9) & (g.y <= g.hi + 1e-9)).mean():.0f} / {100 * (g.y > g.hi + 1e-9).mean():.0f}")
    print("\nby today's number: men, today's average, what came, the average off the odds")
    for p in POS:
        g = R[R.pos == p]; print(f"  {p}: " + "; ".join(f"{a}-{b if b < 99 else ''} n {len(h)}: {h.now.mean():.1f}, came {h.y.mean():.1f}, off the odds {h['mean'].mean():.1f}" for a, b in BP.BANDS if len(h := g[(g.now >= a) & (g.now < b)])))
    R.round(4).to_csv(os.path.join(HERE, "out", "rows.csv"), index=False)
