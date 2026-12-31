#!/usr/bin/env python3
"""Do our prospect odds beat draft capital, and where do they stand beside guide A's prospect scores? (PLAN.md, filed with this file before its run.) A comparison of odds already on file: nothing is fit to choose a model. Classes 2011-2023; no result of 2024 on is read.
usage: BASE=<checkout> RAW_DIR=<stats_YYYY.csv> [GUIDE_A=<csv: ver, yr, pos, name, score>] [GUIDE_A_TABLE=<csv: pos, n, mark, hits>] python3 lab.py {check|run}. Both guide A files are from paid guides: they stay off the repo and only totals are printed, to a file outside it"""
import os, sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; MODE = sys.argv[1] if len(sys.argv) > 1 else ""; HERE = os.path.dirname(os.path.abspath(__file__)); BASE, RAW = (os.path.expanduser(os.environ[k]) for k in ("BASE", "RAW_DIR")); sys.argv = ["live_on_b2s.py", BASE]; V3 = os.path.join(BASE, "scripts/backtests/prospects_v3"); sys.path.insert(0, V3)
import numpy as np, pandas as pd, live_on_b2s as LV   # noqa: E402
from sklearn.metrics import roc_auc_score
POS = ["WR", "RB", "TE", "QB"]; AL = .05 / 4 / 2; N = 20000; L = []; say = lambda s="": (print(s, flush=True), L.append(str(s)))
WAYS = {"p_head": "Prospects 2.0", "now": "the original", "cap": "draft pick"}
key = lambda s: s.str.lower().str.replace(r"[^a-z ]", "", regex=True).str.replace(r" (jr|sr|ii|iii|iv|v)$", "", regex=True).str.strip()


def frame(): T = pd.read_csv(os.path.join(V3, "live_on_b2s.csv")); T = T[T.yr.between(2011, 2023)].copy(); assert (T.status == "finished").all(); T["cap"] = -T.pick; return T.reset_index(drop=True)


def pairs(score, fut, yr, even=False, differ=None):
    """{class: (right, all)}: two prospects of one class and position, is the one who did better ranked higher? Counted by the points a game between them (even: all the same). differ: only pairs this other order puts the other way round"""
    o = {}
    for c in np.unique(yr):
        i = yr == c; s, f = score[i], fut[i]; a, b = np.triu_indices(i.sum(), 1); g = np.abs(f[a] - f[b]); w = (g > 1e-9) * 1.0 if even else g; q = np.sign(s[a] - s[b])
        if differ is not None: d = differ[i]; w = w * (q * np.sign(d[a] - d[b]) < 0)
        o[c] = (float((w * (.5 + .5 * q * np.sign(f[a] - f[b]))).sum()), float(w.sum()))
    return o


share = lambda o: sum(a for a, _ in o.values()) / max(sum(b for _, b in o.values()), 1e-9)
def gap(a, b, al): c = sorted(a); d = np.array([a[k][0] - b[k][0] for k in c]); w = np.array([a[k][1] for k in c]); i = np.random.default_rng(11).integers(0, len(c), (N, len(c))); g = d[i].sum(1) / w[i].sum(1); return d.sum() / w.sum(), np.quantile(g, al), np.quantile(g, 1 - al), int((d > 1e-12).sum()), int((np.abs(d) <= 1e-12).sum())
def only(o, al): c = sorted(o); a, w = (np.array([o[k][j] for k in c]) for j in (0, 1)); i = np.random.default_rng(12).integers(0, len(c), (N, len(c))); g = a[i].sum(1) / np.maximum(w[i].sum(1), 1e-9); return a.sum() / w.sum(), np.quantile(g, al), np.quantile(g, 1 - al)
ll = lambda y, p: -(y * np.log(np.clip(p, .001, .999)) + (1 - y) * np.log(1 - np.clip(p, .001, .999)))


def part1(T):
    say("\n## 1. Ours against draft capital, each class held out. 98.75% ranges by redrawing classes"); zz = {}
    for p in POS:
        t = T[T.pos == p]; y = t.yr.values; f = t.best_two.values; cap = pairs(t.cap.values, f, y); h = LV.SPEC[p]["head"]; hit = (f >= h - 1e-9) * 1.0; say(f"\n{p}: {len(t)} drafted, {int(hit.sum())} hits ({h}+). Pairs in the right order, by points apart: " + ", ".join(f"{n} {share(pairs(t[k].values.astype(float), f, y)):.1%}" for k, n in WAYS.items()))
        for k in ("p_head", "now"):
            s = t[k].values.astype(float); d = gap(pairs(s, f, y), cap, AL); e = gap(pairs(s, f, y, True), pairs(t.cap.values, f, y, True), AL); q = only(pairs(s, f, y, differ=t.cap.values), AL); zz[p, k] = d; say(f"  {WAYS[k]} minus draft pick: {d[0]:+.1%} [{d[1]:+.1%}, {d[2]:+.1%}], better in {d[3]} of 13 classes, same in {d[4]}; counted evenly {e[0]:+.1%} [{e[1]:+.1%}, {e[2]:+.1%}]. Where the two disagree, ours is right {q[0]:.0%} of the time [{q[1]:.0%}, {q[2]:.0%}] => " + ("BETTER" if d[1] > 0 else "WORSE" if d[2] < 0 else "NOT SHOWN"))
            for lab, m in (("picks 1-100", t.pick.values <= 100), ("after 100", t.pick.values > 100)): g = gap(pairs(s[m], f[m], y[m]), pairs(t.cap.values[m], f[m], y[m]), AL); say(f"    {lab} ({m.sum()}, {int(hit[m].sum())} hits): {g[0]:+.1%} [{g[1]:+.1%}, {g[2]:+.1%}]")
        e = ll(hit, t.p_head.values / 100) - ll(hit, t.slot.values / 100); c = pd.Series(e).groupby(y); r = np.random.default_rng(13).integers(0, 13, (N, 13)); a, n = c.sum().values, c.size().values; g = a[r].sum(1) / n[r].sum(1); say(f"  the odds themselves, error at the hit mark: 2.0 {ll(hit, t.p_head.values / 100).mean():.4f}, odds from draft pick alone {ll(hit, t.slot.values / 100).mean():.4f}, {e.mean():+.4f} [{np.quantile(g, AL):+.4f}, {np.quantile(g, 1 - AL):+.4f}]")
    for k in ("p_head", "now"):
        A = {c: tuple(np.sum([pairs(t[k].values.astype(float), t.best_two.values, t.yr.values)[c] for _, t in T.groupby("pos")], 0)) for c in range(2011, 2024)}; B = {c: tuple(np.sum([pairs(t.cap.values, t.best_two.values, t.yr.values)[c] for _, t in T.groupby("pos")], 0)) for c in range(2011, 2024)}; d = gap(A, B, .025); say(f"\nAll four together, {WAYS[k]} minus draft pick: {d[0]:+.2%} [95% {d[1]:+.2%}, {d[2]:+.2%}], better in {d[3]} of 13")


def part2(T):
    J = pd.read_csv(os.path.expanduser(os.environ["GUIDE_A"])); J["k"] = key(J["name"]); T = T.assign(k=key(T["name"])); say("\n## 2. Beside his prospect scores, on the drafted players he scored. No verdict: the counts are small")
    for (v, yr), j in J[J.yr <= 2023].groupby(["ver", "yr"]):
        x = j.merge(T, on=["yr", "pos", "k"], how="left"); miss = x[x.pick.isna()]; x = x.dropna(subset=["pick"]); say(f"\nhis {v} model, class of {yr}: {len(j)} scored, {len(x)} drafted and matched; left out: {', '.join(miss.name_x) or 'none'}")
        for p, t in x.groupby("pos"):
            f, y = t.best_two.values, t.yr.values; s = lambda k: share(pairs(t[k].values.astype(float), f, y)); r = np.random.default_rng(3); q = []
            for _ in range(2000): i = r.integers(0, len(t), len(t)); q.append(share(pairs(t.p_head.values[i], f[i], y[i])) - share(pairs(t.score.values[i], f[i], y[i])))
            say(f"  {p} ({len(t)}, {int((f >= LV.SPEC[p]['head'] - 1e-9).sum())} hits): his {s('score'):.1%}, " + ", ".join(f"{n} {s(k):.1%}" for k, n in WAYS.items()) + f". 2.0 minus his: 90% range by redrawing players [{np.quantile(q, .05):+.1%}, {np.quantile(q, .95):+.1%}]")


def ppr(R):
    """best two of Years 1-3 at 1 point a catch, 7+ games, Weeks 1-17: his tight end scoring"""
    P = pd.read_csv(os.path.join(BASE, "scripts/backtests/rookies_v2/te_rookies.csv"))[["yr", "pick", "gsis"]]; o = {}
    for y in range(2011, 2026): s = pd.read_csv(f"{RAW}/stats_{y}.csv", low_memory=False, usecols=["player_id", "week", "season_type", "fantasy_points_ppr"]); g = s[(s.season_type == "REG") & (s.week <= 17) & s.player_id.isin(P.gsis)].groupby("player_id").agg(n=("week", "nunique"), p=("fantasy_points_ppr", "sum")); o.update({(i, y): p / n for i, n, p in g.itertuples() if n >= 7})
    m = R[["yr", "pick"]].merge(P, on=["yr", "pick"], how="left", validate="1:1"); assert m.gsis.notna().mean() > .9, m.gsis.isna().sum(); return np.array([np.sort([o.get((i, y + k), 0.0) for k in range(3)])[1:].mean() for i, y in zip(m.gsis, m.yr)])


def part3(T):
    H = pd.read_csv(os.path.expanduser(os.environ["GUIDE_A_TABLE"])); say("\n## 3. His 2026 guide's hit-rate tables, classes 2011-2023: his best N against our best N and the first N drafted. His model had seen these classes, so ours is shown both ways. His pool adds undrafted players; no verdict")
    for p, h in H.groupby("pos", sort=False):
        A = LV.frame(p)[0]; A = A[A.yr.between(2011, 2023)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); t = T[T.pos == p].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); assert (A.pick.values == t.pick.values).all(); m = LV.SPEC[p]["head"]; seen = LV.odds(p, A, A, "two", [m])[:, 0]; f = ppr(t) if p == "TE" else t.best_two.values; say(f"\n{p}" + (" at 1 point a catch, his scoring" if p == "TE" else ""))
        for n, mark, hits in h[["n", "mark", "hits"]].itertuples(index=False):
            top = lambda s: int((f[np.argsort(-np.asarray(s, float), kind="stable")[:n]] >= mark - 1e-9).sum()); say(f"  best {n}, {mark}+: his {hits}; Prospects 2.0 having seen them {top(seen)}, held out {top(t.p_head)}; the original held out {top(t.now)}; first {n} drafted {top(t.cap)}")


def main():
    T = frame(); say(f"# Prospect odds against draft capital; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; classes 2011-2023, all finished; drafted: " + ", ".join(f"{p} {(T.pos == p).sum()}" for p in POS) + "; graded on the best two of Years 1-3 averaged (QB the best one; TE 1.5 a catch)")
    if MODE == "check":
        t = T[T.pos == "WR"]; f, y = t.best_two.values, t.yr.values; assert share(pairs(f, f, y)) == 1 and share(pairs(-f, f, y)) == 0; r = np.random.default_rng(1); c = np.mean([share(pairs(r.normal(size=len(f)), f, y)) for _ in range(60)]); assert abs(c - .5) < .02, c; d = gap(pairs(t.cap.values, f, y), pairs(t.cap.values, f, y), AL); assert d[:3] == (0, 0, 0); say(f"the answer itself gets 100% of pairs, backwards 0%, a coin {c:.1%} (60 tries); draft pick against itself 0")
        for w in (3, 6, 12): z = []; [z.append(gap(pairs(t.cap.values / 40 + (f + np.random.default_rng(90 + s).normal(size=len(f)) * w) / 4, f, y), pairs(t.cap.values, f, y), AL)) for s in range(12)]; say(f"  WR, draft pick helped by a made-up scout (his future + noise {w}): {np.mean([q[0] for q in z]):+.1%}, shown {sum(q[1] > 0 for q in z)} of 12")
        [say(f"  {p}: 2.0 and draft pick put {np.mean([np.corrcoef(g.p_head.rank(), g.cap.rank())[0, 1] for _, g in T[T.pos == p].groupby('yr')]):.3f} of a class the same way (rank tie)") for p in POS]; x = ppr(T[T.pos == "TE"]); v = T[T.pos == "TE"].best_two.values; assert (x <= v + 1e-6).all() and (x < v - .3).sum() > 30; say(f"  TE at 1 a catch: never above the 1.5 number, {int((x >= 10).sum())} at 10+"); open(os.path.join(HERE, "out", "check.txt"), "w").write("\n".join(L) + "\n"); return
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "it has been run: one run only"; part1(T); open(out, "w").write("\n".join(L) + "\n")
    if os.environ.get("GUIDE_A"): part2(T); part3(T); open(os.path.expanduser(os.environ.get("PRIVATE", "~/proj_lab/rookies_v4/prospect_rank.txt")), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main() if MODE in ("check", "run") else sys.exit(__doc__)
