#!/usr/bin/env python3
"""J86: the weekly low and high ends, second repair (PLAN.md, filed with this file before any real result). J60's two jobs: quarterbacks, and everyone else's weeks without a touch.

    REPO=<checkout> RAW_DIR=.. LAB_DIR=.. SL=<stack_lab and role_v3 scripts> PYTHONPATH=$SL python3 lab.py --rows ROWS.pkl    # January, on the rebuilt lab: a row a player-week with the number the page would show. Prints counts only
    python3 lab.py --trial ROWS.pkl           # made-up results: once drawn from today's ends, once from the new ones. Never a real one
    python3 lab.py --real ROWS.pkl RAW        # once, after Week 18, from committed code: real.txt here. RAW: the folder the rows were built from

live   scripts/proj/ranges.py as it is: three models taught on games with a touch, centred on the shown number
new    RB, WR, TE: those same three models for the weeks he gets the ball, and one more model for the chance that he doesn't (put right by position from earlier seasons); the ends are read off the two together. Then the high end moved per position (move(), from earlier seasons)
       QB: the three models taught on every game he was on the field for, then both ends moved the same way (part Y's form C, which already fit)"""
import os, subprocess, sys
import numpy as np, pandas as pd
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); sys.path.insert(0, os.path.join(ROOT, "scripts", "proj"))
import ranges as RG
from sklearn.ensemble import HistGradientBoostingClassifier as HGC, HistGradientBoostingRegressor as HGB
POS = ["QB", "RB", "WR", "TE"]; K3 = ["season", "week", "player_id"]
# NUMBERS.md N287, all set before any real result
FIRST, SCORED = 2022, (2023, 2026)      # the first season with a shown number of this kind (experts' ranks start in 2020, the mix is fit on two seasons); it only sets the factors
LOOKS = {"QB": ["QB"], "RB, WR, TE": ["RB", "WR", "TE"]}; ALPHA = .05 / len(LOOKS) / 2      # two looks: 97.5% ranges
LOW, HIGH = .17, .23      # the range lab's bar for an end meant to catch 20% (N136)
STEP, CLIP = .25, (.5, 2.0)      # part Y's: an end sits at least a quarter point from the shown number when its factor is learned; a factor never under half or over double
FRESH = 16      # 2026 weeks nobody has scored
TXT = os.path.join(HERE, "real.txt"); USED = ["PLAN.md", "lab.py", "../season_final.py", "../stamp.py", "../../proj/ranges.py", "../proj_dec28/sk.py", "../proj_dec28/cons.py"]
DRAWS = 3000
r1 = lambda v: np.round(np.asarray(v, float) + 1e-9, 1)
pin = lambda y, P: np.mean([np.maximum(q * (y - P[:, j]), (q - 1) * (y - P[:, j])) for j, q in enumerate(RG.QS)], axis=0)


def rows(out):
    """the lab's rows with the number as built (proj_dec28/ranges_cons.py's two steps, without its stop at Week 15)"""
    LAB = os.environ["LAB_DIR"]; sys.path.insert(0, os.path.join(HERE, "..", "proj_dec28")); sys.argv = [sys.argv[0], "check"]; import cons as C
    G, F = C.rows(); FN = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW; FE0 = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.CONS; FE1 = FN + C.CONS; T = []
    for s in range(FIRST, SCORED[1] + 1):
        x = G[G.season <= s].copy(); x["week"] = np.where(x.season == s, x.week, x.week); keep = x.season == 2026; w = x.week.copy(); x.loc[keep, "week"] = 1; r = C.season(x, s, FN, FE0, FE1); r["week"] = w.loc[r.index]; T.append(r)      # C.season drops 2026 past Week 15: the week is hidden from it and put back, nothing in it reads the week
    R = pd.concat(T).reset_index(drop=True); has = R.groupby(["season", "week"]).ecr.transform(lambda v: v.notna().any()).astype(bool); R["shown"] = np.where(has, R.S4, R.live)
    S = pd.read_pickle(LAB + "/stack.pkl"); S["player_id"] = S.player_id.astype(object); D = pd.read_pickle(LAB + "/frame.pkl")["train"][K3 + ["td_dep"]].drop_duplicates(K3); D["player_id"] = D.player_id.astype(object); S = S.merge(D, on=K3, how="left").sort_values(["player_id", "season", "week"]); g = S.groupby(["player_id", "season"]).td_dep; S["td_dep"] = g.bfill().fillna(g.ffill())
    S = S[(S.season >= RG.RANGE_FIRST) & S.ours.notna() & S.ppr.notna()].copy(); S["proj"] = S.ours; S["touch_"] = S.has_stat.astype(bool); S["on"] = S.touch_ | S.onfield.astype(bool); R["player_id"] = R.player_id.astype(object); S = S.merge(R[R.has_ours > 0][K3 + ["shown"]], on=K3, how="left"); assert not S.duplicated(K3).any()
    Z = S[S.on][K3 + ["position", "ppr", "touch_", "shown"] + RG.PX].reset_index(drop=True); Z.to_pickle(out); print(f"{len(Z)} player-weeks on the field, {RG.RANGE_FIRST}-{Z.season.max()} (last week {Z[Z.season == Z.season.max()].week.max()}), {int(Z.shown.notna().sum())} with a shown number, {1 - Z.touch_.mean():.0%} without a touch")


def mixed(P, p0):
    """the 20th, 50th and 80th of all his weeks, from those of the weeks he gets the ball (P) and the chance he gets none (p0, a 0). Between two known points the ends run straight; from 0 up to the 20th too"""
    K = np.column_stack([np.zeros(len(P)), P]); at = np.array([0., *RG.QS]); out = np.zeros((len(P), 3)); p0 = np.clip(p0, 0, .99)
    for j, q in enumerate(RG.QS): lv = np.clip((q - p0) / (1 - p0), 0, .8); k = np.clip(np.searchsorted(at, lv, side="right") - 1, 0, 2); i = np.arange(len(P)); out[:, j] = K[i, k] + (K[i, k + 1] - K[i, k]) * (lv - at[k]) / (at[k + 1] - at[k])
    return out


def factor(y, c, e, up): d = np.maximum((e - c) if up else (c - e), STEP); r = ((y - c) if up else (c - y)) / d; return float(np.clip(np.quantile(r, .8), *CLIP))      # range_fix.py's
def move(P, c, pos, A):
    Q = P.copy()
    for p, (a, b) in A.items():
        m = pos == p
        if a is not None: Q[m, 0] = c[m] - a * np.maximum(c[m] - P[m, 0], STEP)
        Q[m, 2] = c[m] + b * np.maximum(P[m, 2] - c[m], STEP)
    return np.maximum(np.sort(Q, axis=1), 0.)


def cal(past): return {p: (factor(x.ppr.values, x.shown.values, x.n0_lo.values, False) if p == "QB" else None, factor(x.ppr.values, x.shown.values, x.n0_hi.values, True)) for p, x in past.groupby("position")}
def put(te, n, P): return te.assign(**{n + "_lo": P[:, 0], n + "_mid": P[:, 1], n + "_hi": P[:, 2], n + "_pin": pin(te.ppr.values, P)})


def ends(Z, seasons=range(FIRST, SCORED[1] + 1), draw=None):
    """both sets of ends, each season by models taught on the seasons before it. draw: replaces the results of the season being scored (the trial)"""
    done = []; Z = Z.sort_values(K3).reset_index(drop=True); jit = np.random.default_rng(7).uniform(0, 1e-3, len(Z))
    for s in seasons:
        h = Z[Z.season < s]; te = Z[(Z.season == s) & Z.shown.notna()].copy(); assert len(h) and len(te) and (h.season < s).all(), s; X = te[RG.PX].copy(); X["proj"] = te.shown.values; srt = lambda M: np.maximum(np.sort(np.column_stack([m.predict(X) for m in M]), axis=1), 0.)
        L = srt(RG.fit_quantiles(h[h.touch_])); blank = HGC(**{k: v for k, v in RG.HGB.items()}).fit(h[RG.PX], ~h.touch_).predict_proba(X)[:, 1]; te["blank0"] = blank
        if done: w = pd.concat(done).groupby("position").agg(did=("touch_", lambda v: 1 - v.mean()), said=("blank0", "mean")); blank = np.minimum(blank * te.position.map(w.did / w.said).values, .99)      # taught with our own number and asked with the shown one, it says too many blanks at TE (23% against 17%, seen in the trial's printout): put right by position from earlier seasons
        N = mixed(L, blank); q = (te.position == "QB").values; B = srt([HGB(loss="quantile", quantile=k, **RG.HGB).fit(h[RG.PX], h.ppr + jit[h.index]) for k in RG.QS]); N[q] = B[q]
        if draw is not None: te["ppr"] = draw(L, N, blank, q, s)
        te = put(put(te, "live", L), "n0", N); te["blank"] = blank
        if done: A = cal(pd.concat(done)); te = put(te, "new", move(N, te.shown.values, te.position.values, A)); te.attrs = {}
        done.append(te)
    return pd.concat(done)


def share(x, n): y, lo, hi = r1(x.ppr), r1(x[n + "_lo"]), r1(x[n + "_hi"]); return (y < lo).mean(), (y <= lo).mean(), (y > hi).mean(), (y >= hi).mean()
def fits(s): return s[0] <= HIGH and s[1] >= LOW, s[2] <= HIGH and s[3] >= LOW      # rounded to a tenth as the page shows them, ties counted (Fable, D24-06): at most 23% past the end, at least 17% at or past it


def err(x):
    d = x.new_pin - x.live_pin; g = d.groupby(x.player_id).agg(["sum", "size"]).values; i = np.random.default_rng(24).integers(0, len(g), (DRAWS, len(g))); z = g[i, 0].sum(1) / g[i, 1].sum(1); return float(d.mean()), float(np.quantile(z, ALPHA)), float(np.quantile(z, 1 - ALPHA))


def score(R, say, fresh=FRESH):
    """PLAN.md's four conditions, a look at a time"""
    A = R[R.season.between(*SCORED)]; out = {}; txt = lambda x, n: (lambda s, f: f"{n} low {s[0]:.0%} to {s[1]:.0%} {'ok' if f[0] else 'OUT'}, high {s[2]:.0%} to {s[3]:.0%} {'ok' if f[1] else 'OUT'}")(share(x, n), fits(share(x, n)))
    for look, P in LOOKS.items():
        a = A[A.position.isin(P)]; e = err(a); say(f"\n{look}: {len(a)} weeks on the field, {SCORED[0]}-{SCORED[1]}. Range error, new minus today's: {e[0]:+.4f} [97.5% {e[1]:+.4f}, {e[2]:+.4f}] (today's {a.live_pin.mean():.4f})"); inside = []
        for p in P: x = a[a.position == p]; inside += fits(share(x, "new")); say(f"  {p} ({len(x)}): {txt(x, 'live')} | {txt(x, 'new')}; width {(x.live_hi - x.live_lo).median():.1f} to {(x.new_hi - x.new_lo).median():.1f}; no touch {1 - x.touch_.mean():.0%}, said {x.blank.mean():.0%}")
        for lab, lo, hi in (("under 5", -1, 5), ("5 to 8", 5, 8), ("8 and up", 8, 99)): x = a[(a.shown >= lo) & (a.shown < hi)]; say(f"  shown {lab} ({len(x)}): {txt(x, 'live')} | {txt(x, 'new')}; range error {(x.new_pin - x.live_pin).mean():+.4f}") if len(x) else None
        b = a[a.shown >= 8]; e8 = err(b); f = a[(a.season == 2026) & (a.week >= fresh)]; d = float((f.new_pin - f.live_pin).mean()) if len(f) else np.nan; say(f"  shown 8 and up, range error {e8[0]:+.4f} [{e8[1]:+.4f}, {e8[2]:+.4f}]; 2026 Weeks {fresh} on, unseen ({len(f)}): {d:+.4f}")
        ok = [e[2] < 0, all(inside), not e8[1] > 0, bool(d <= 0) if look != "QB" else True]; out[look] = ok; say(f"  range error lower: {ok[0]}; every end inside: {ok[1]}; no worse at 8 and up: {ok[2]}; the unseen weeks agree: {ok[3] if look != 'QB' else 'printed only, too few'} => {'PASS' if all(ok) else 'NO PASS'}")
    return out


def drawn(which, seed):
    """made-up results from one set of ends: a straight line between the points, and past the high end three times as far as the middle is under it"""
    r = np.random.default_rng(seed)
    def f(L, N, blank, q, s):
        def one(P): u = r.random(len(P)); K = np.column_stack([np.zeros(len(P)), P, P[:, 2] + 3 * (P[:, 2] - P[:, 1]) + 1]); return np.array([np.interp(a, [0, .2, .5, .8, 1], k) for a, k in zip(u, K)])
        if which == "live": return one(L)
        y = one(L); y[r.random(len(L)) < blank] = 0; y[q] = one(np.column_stack([N[:, 0], N[:, 1], N[:, 1] + 1.3 * (N[:, 2] - N[:, 1])]))[q]; return y
    return f


def ready():
    git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True); s = git("status", "--porcelain", "--", *USED)
    return "" if s.returncode == 0 and not s.stdout.strip() and all(git("ls-files", "--error-unmatch", "--", x).returncode == 0 for x in USED) else "commit the plan and the code first"


def whole(Z):
    """the rows themselves reach Week 18, with no week of 2026 thin"""
    n = Z[Z.season == 2026].groupby("week").size().reindex(range(1, 19), fill_value=0); thin = n[n < n.median() / 2]
    return "" if len(thin) == 0 and n.median() > 0 else "ROWS is short of players in 2026 Week " + ", ".join(map(str, thin.index)) + ": build it again (--rows)"


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--rows": return rows(a[1])
    if len(a) == 2 and a[0] == "--trial":
        Z = pd.read_pickle(a[1])
        for w, t in (("live", "results drawn from today's ends: nothing should pass"), ("new", "results drawn with blank weeks as the model has them, and a third more spread above for quarterbacks: both should pass")): print(f"\n==== made-up results: {t}"); score(ends(Z, draw=drawn(w, 1)), print, fresh=int(Z[Z.season == 2026].week.max()) - 2)
        return
    if len(a) == 3 and a[0] == "--real":
        sys.path.insert(0, os.path.join(HERE, "..")); from season_final import require_final; from stamp import stamp
        if os.path.exists(TXT): sys.exit("real.txt is there already: this runs once")
        require_final(os.path.join(a[2], "games.csv")); (ready() and sys.exit(ready())); Z = pd.read_pickle(a[1]); (whole(Z) and sys.exit(whole(Z)))
        L = []; say = lambda s="": (print(s, flush=True), L.append(str(s))); say(stamp(os.path.join(HERE, "lab.py"))); R = ends(Z); score(R, say); P = cal(R)
        say("\nfactors a live version would carry: " + ", ".join(f"{p} {'' if x[0] is None else f'low {x[0]:.3f}, '}high {x[1]:.3f}" for p, x in P.items())); open(TXT, "w").write("\n".join(L) + "\n"); return
    sys.exit(__doc__)


if __name__ == "__main__": main()
