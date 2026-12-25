"""When our Year 2-3 odds and the trade market disagree. PLAN.md has the rows, the rule and what each cut is for.
  python3 -I lab.py --step0 DP      counts only, no outcome
  python3 -I lab.py --run DP        the test (out/result.txt)
DP: a clone of github.com/dynastyprocess/data (history needed; --filter=blob:none is enough)"""
import io, os, re, subprocess, sys, unicodedata, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from scipy.stats import t as T_
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
CLASSES = list(range(2018, 2024)); POS = ["QB", "RB", "WR", "TE"]; HIT = dict(QB=20, RB=14, WR=14, TE=12)
GAP, NAMES, SWAP = 10, 15, .15      # points of odds, points for the list of names, price band of a swap: PLAN.md, chosen before the run
FILE = "files/values-players.csv"
lgt = lambda p: np.log(np.clip(p, .005, .995) / (1 - np.clip(p, .005, .995))); ll = lambda y, p: -(y * np.log(np.clip(p, .005, .995)) + (1 - y) * np.log(1 - np.clip(p, .005, .995)))
def norm(s): s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower(); return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s))      # backtest_market.py's


ALIAS = dict(scottymiller="scottmiller", gabedavis="gabrieldavis", joshpalmer="joshuapalmer", chigokonkwo="chigoziemokonkwo", dwayneeskridge="deeeskridge")      # the value list's spelling, at some dates; found by last name and position before the run
def find(v, k):
    """his value: by position and name, then the other spelling, then the same name at another position (he moved)"""
    p, n = k.split("|"); names = [n] + ([ALIAS[n]] if n in ALIAS else []); return next((v[q] for q in [f"{p}|{x}" for x in names] + [f"{o}|{x}" for x in names for o in POS if o != p] if q in v.index), np.nan)


class Values:
    def __init__(self, dp): self.dp = dp; self.c = [q.split() for q in subprocess.run(["git", "-C", dp, "log", "--format=%H %ad", "--date=short", "--", FILE], capture_output=True, text=True, check=True).stdout.splitlines()]; self.m = {}
    def date(self, d): b = [q for q in self.c if q[1] <= d]; return b[0] if b else self.c[-1]      # newest first; before the history starts, its first list
    def at(self, d):
        h, day = self.date(d)
        if h not in self.m:
            x = pd.read_csv(io.StringIO(subprocess.run(["git", "-C", self.dp, "show", f"{h}:{FILE}"], capture_output=True, check=True).stdout.decode("utf-8-sig"))); n = "player" if "player" in x else "mergename"; e = "ecr_2qb" if "ecr_2qb" in x else "dyno2QBECR"
            x["k"] = x["pos"].replace({"FB": "RB"}) + "|" + x[n].map(norm); x["v"] = 10500 * np.exp(-.0235 * pd.to_numeric(x[e], errors="coerce")); self.m[h] = x.dropna(subset=["v"]).groupby("k").v.max()
        return self.m[h], day


def rows(V):
    r = []
    for p in POS:
        o = pd.read_csv(os.path.join(HERE, "..", "rookies_v2", f"{p.lower()}_odds.csv")); o = o[o.yr.isin(CLASSES)]; o["pos"] = p; r.append(o[["name", "pos", "yr", "pick", "games", "ppg", "y2", "y3", "livenext", "next"]])
    D = pd.concat(r, ignore_index=True); D["k"] = D.pos + "|" + D.name.map(norm); D["n0"] = 1
    for c in CLASSES:
        m = D.yr == c
        for col, d in (("feb", f"{c + 1}-02-15"), ("sep", f"{c + 1}-09-08"), ("feb1", f"{c + 2}-02-15"), ("sep1", f"{c + 2}-09-08"), ("feb2", f"{c + 3}-02-15")): v, day = V.at(d); D.loc[m, col] = [find(v, k) for k in D.k[m]]; D.loc[m, col + "_day"] = day
    D["nx"] = np.where(D.pos == "QB", D[["y2", "y3"]].max(axis=1), (D.y2 + D.y3) / 2); D["hit"] = (D.nx >= D.pos.map(HIT) - 1e-9).astype(int); return D


def X_(d, start, extra=None):
    x = np.column_stack([np.log(d[start]) - 7] + [(d.pos == p) * 1.0 for p in POS[1:]]); return x if extra is None else np.column_stack([x, extra])
def held(d, x): p = np.zeros(len(d)); yr = d.yr.values; [p.__setitem__(yr == c, LogisticRegression(C=1, max_iter=5000).fit(x[yr != c], d.hit.values[yr != c]).predict_proba(x[yr == c])[:, 1]) for c in np.unique(yr)]; return p
def expected(d, start, end):
    """value a year later from the price and position, on the other classes: a log line fit to totals (Poisson)"""
    import statsmodels.api as sm
    x = np.column_stack([np.ones(len(d)), X_(d, start)]); y = d[end].fillna(0).values; e = np.zeros(len(d)); yr = d.yr.values
    for c in np.unique(yr): e[yr == c] = np.exp(x[yr == c] @ sm.GLM(y[yr != c] / 1000, x[yr != c], family=sm.families.Poisson()).fit().params) * 1000
    return e
def tr(v): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5; return v.mean(), v.mean() - h, v.mean() + h
def txt(v, k=1, u=""): m, a, b = tr(v); return f"{m:+.{k}f}{u} [{a:+.{k}f}, {b:+.{k}f}], above 0 in {int((np.asarray(v) > 0).sum())} of {len(v)} classes"


def prep(D, start): d = D[D[start].notna() & D.livenext.notna()].reset_index(drop=True); d["price"] = held(d, X_(d, start)); d["ours"] = d.livenext / 100; d["gap"] = 100 * (d.ours - d.price); return d
def A(d, start, extra): g = ll(d.hit, d.price) - ll(d.hit, held(d, X_(d, start, extra))); return g.groupby(d.yr).mean().values
def B(d, start, end, gap):
    e = expected(d, start, end); z = d[end].fillna(0).values; out = []; n = [0, 0]
    for c in np.unique(d.yr):
        a, b = (d.yr == c) & (gap >= GAP), (d.yr == c) & (gap <= -GAP); n[0] += a.sum(); n[1] += b.sum()
        if a.any() and b.any(): out.append((100 * (z[a].sum() / e[a].sum() - 1), 100 * (z[b].sum() / e[b].sum() - 1)))
    return np.array(out), n
def verdict(a, b): return "NO EDGE SHOWN" if tr(a)[1] <= 0 else "AN EDGE" if tr(b)[1] > 0 else "POINTS, NOT PRICE"


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("--step0", "--run"): sys.exit(__doc__)
    from stamp import stamp
    L = []
    def say(s=""): print(s, flush=True); L.append(s)
    say(stamp(__file__)); D = rows(Values(sys.argv[2])); d = prep(D, "feb")
    say(f"rows: drafted QB / RB / WR / TE of 2018-2023: {len(D)}; with our odds (2+ rookie games) {int(D.livenext.notna().sum())}; of those on the value list at the decision date {len(d)} ({', '.join(f'{p} {int((d.pos == p).sum())}' for p in POS)})")
    say("lists used: " + "; ".join(f"{c}: {g.feb_day.iloc[0]}, a year on {g.feb1_day.iloc[0]}, two {g.feb2_day.iloc[0]}, September {g.sep_day.iloc[0]}" for c, g in D.groupby("yr")))
    say("not on the list, by name: " + ", ".join(D[D.livenext.notna() & D.feb.isna()].sort_values("pick").head(12).name))
    say(f"we like MORE than the price (10+ points): {int((d.gap >= GAP).sum())}; LESS: {int((d.gap <= -GAP).sum())}; by class " + ", ".join(f"{c} {int((g.gap >= GAP).sum())}/{int((g.gap <= -GAP).sum())}" for c, g in d.groupby("yr")))
    if sys.argv[1] == "--step0": return
    say(f"hits (Years 2-3): {int(d.hit.sum())} of {len(d)}; " + ", ".join(f"{p} {int(d.hit[d.pos == p].sum())} of {int((d.pos == p).sum())}" for p in POS))
    a = A(d, "feb", lgt(d.ours)); b, n = B(d, "feb", "feb1", d.gap); say("\nMAIN A, points: error with our odds added to the price, against the price alone (+ = ours helps, x 1000): " + txt(1000 * a)); say(f"MAIN B, trades: value a year later against what the price said, MORE ({n[0]} men) minus LESS ({n[1]}): {txt(b[:, 0] - b[:, 1], 0, ' points')}; MORE {b[:, 0].mean():+.0f}%, LESS {b[:, 1].mean():+.0f}%"); say("VERDICT: " + verdict(a, b[:, 0] - b[:, 1]))
    say("\nReported, no bar"); say(f"  hit rate where we disagree: MORE said {100 * d.ours[d.gap >= GAP].mean():.0f}%, price said {100 * d.price[d.gap >= GAP].mean():.0f}%, {int(d.hit[d.gap >= GAP].sum())} of {int((d.gap >= GAP).sum())} hit; LESS said {100 * d.ours[d.gap <= -GAP].mean():.0f}%, price {100 * d.price[d.gap <= -GAP].mean():.0f}%, {int(d.hit[d.gap <= -GAP].sum())} of {int((d.gap <= -GAP).sum())} hit")
    say(f"  error alone: price {ll(d.hit, d.price).mean():.4f}, our odds {ll(d.hit, d.ours).mean():.4f}; ours better by class (x 1000) {txt(1000 * (ll(d.hit, d.price) - ll(d.hit, d.ours)).groupby(d.yr).mean().values)}")
    b2, _ = B(d, "feb", "feb2", d.gap); say("  B at two years: " + txt(b2[:, 0] - b2[:, 1], 0, " points")); s = prep(D, "sep"); say(f"  from September ({len(s)} men): A {txt(1000 * A(s, 'sep', lgt(s.ours)))}"); bs, ns = B(s, "sep", "sep1", s.gap); say(f"     B {txt(bs[:, 0] - bs[:, 1], 0, ' points')} ({ns[0]} MORE, {ns[1]} LESS)")
    z = d["next"].notna(); q = d[z].reset_index(drop=True); say(f"  the 2.0 model's odds in ours' place: A {txt(1000 * A(q, 'feb', lgt(q['next'] / 100)))}"); pp = np.column_stack([d.ppg * (d.pos == p) for p in POS]); say(f"  rookie points a game in ours' place: A {txt(1000 * A(d, 'feb', pp / 10))}")
    both = ll(d.hit, held(d, X_(d, "feb", pp / 10))) - ll(d.hit, held(d, X_(d, "feb", np.column_stack([pp / 10, lgt(d.ours)])))); say(f"  our odds on top of the price and rookie points a game: {txt(1000 * both.groupby(d.yr).mean().values)}")
    H = pd.concat([pd.read_csv(os.path.join(HERE, "..", "rookies_v2", f"{p.lower()}_odds.csv")).assign(pos=p) for p in POS]); H = H[H.games >= 2]; H["nx"] = np.where(H.pos == "QB", H[["y2", "y3"]].max(axis=1), (H.y2 + H.y3) / 2); H["hit"] = (H.nx >= H.pos.map(HIT) - 1e-9) * 1; w = np.full(len(d), np.nan)
    for c in CLASSES:
        for p in POS: t, m = H[(H.pos == p) & (H.yr <= c - 2)], ((d.yr == c) & (d.pos == p)).values; f = lambda g: np.column_stack([np.log(g.pick) - 4, g.ppg / 10]); w[m] = LogisticRegression(C=1).fit(f(t), t.hit).predict_proba(f(d[m]))[:, 1] if m.any() else w[m]
    say(f"  walk-forward (pick and rookie points a game, finished classes only): A {txt(1000 * A(d, 'feb', lgt(w)))}"); d["walk"] = w; bw, nw = B(d, "feb", "feb1", 100 * (d.walk - d.price)); say(f"     B {txt(bw[:, 0] - bw[:, 1], 0, ' points')} ({nw[0]} MORE, {nw[1]} LESS)")
    g1 = pd.Series(ll(d.hit, d.price) - ll(d.hit, held(d, X_(d, "feb", lgt(d.ours))))); e = expected(d, "feb", "feb1"); say("  by position, A x 1000 and value against expected: " + "; ".join(f"{p} {1000 * g1[d.pos == p].mean():+.0f}, MORE " + " / LESS ".join(f"{100 * (d.feb1.fillna(0)[m].sum() / e[m].sum() - 1):+.0f}% ({int(m.sum())})" if m.any() else "none" for m in ((d.pos == p) & (d.gap >= GAP), (d.pos == p) & (d.gap <= -GAP))) for p in POS))
    S = []
    for (c, p), g in d.groupby(["yr", "pos"]):
        g = g.reset_index(drop=True)
        for i in range(len(g)):
            for j in range(len(g)):
                if g.ours[i] - g.ours[j] >= GAP / 100 and abs(np.log(g.feb[i] / g.feb[j])) <= np.log(1 + SWAP): S.append((c, p, g.nx[i] > g.nx[j], g.nx[i] == g.nx[j], (g.feb1.fillna(0)[i] > g.feb1.fillna(0)[j]), g.feb1.fillna(0)[i] / g.feb[i] - g.feb1.fillna(0)[j] / g.feb[j], g.name[i], g.name[j]))
    S = pd.DataFrame(S, columns=["yr", "pos", "pts", "tie", "val", "dv", "a", "b"]); say(f"  same-price swaps: {len(S)} pairs, {S.a.nunique()} men liked, {S.b.nunique()} given up; the one we liked gave more in Years 2-3 {100 * S.pts[~S.tie].mean():.0f}% of the time ({int(S.tie.sum())} ties left out), was worth more a year later {100 * S.val.mean():.0f}%; by class " + ", ".join(f"{c} {100 * g.val.mean():.0f}% ({len(g)})" for c, g in S.groupby("yr")))
    for n_, m in (("We liked 15+ points MORE", d.gap >= NAMES), ("We liked 15+ points LESS", d.gap <= -NAMES)): say(f"\n{n_} than the price ({int(m.sum())}): " + "; ".join(f"{r.name_} {r.yr} {r.pos} ours {100 * r.ours:.0f} price {100 * r.price:.0f}, {'HIT' if r.hit else 'no'} ({r.nx:.1f}), value {r.feb:.0f} to {0 if np.isnan(r.feb1) else r.feb1:.0f}" for r in d[m].rename(columns=dict(name="name_")).sort_values("gap", key=abs, ascending=False).itertuples()))
    open(os.path.join(HERE, "out", "result.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
