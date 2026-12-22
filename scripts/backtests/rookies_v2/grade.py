"""Rookies 2.0 graded on classes 2011-2023, by PLAN.md. python3 grade.py  ->  scorecard.txt, summary.json, <pos>_odds.csv (every held-out number the tab shows)"""
import json, os, sys, warnings
import numpy as np, pandas as pd
import forms as F
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(HERE, "..", "prospects_v3")); import live_on_b2s as LB      # the Prospects 2.0 Beta tab's models: draft-day odds
FIRST, LAST = 2011, 2023; KS = list(range(4, 16)) + [F.FINAL]; L = []; OUT = {}
def say(s=""): print(s, flush=True); L.append(s)


def load(pos): R, W = (pd.read_csv(os.path.join(HERE, f"{pos.lower()}_{n}.csv")) for n in ("rookies", "weeks")); return R[R.yr >= FIRST].sort_values(["yr", "pick"]).reset_index(drop=True), W[W.yr >= FIRST]


def draft_day(pos, R):
    """{class held out: every rookie's draft-day log-odds}, held out twice: his own class is out as well. Key 0: for the classes after 2023"""
    D, _ = LB.frame(pos); D = R[["yr", "pick"]].merge(D[["yr", "pick", "X", "best_two"]], on=["yr", "pick"], how="left"); assert D.X.notna().all(); A = D[D.yr <= LAST].sort_values(["yr", "pick"]); ys = sorted(A.yr.unique()); fit = lambda T, Q: F.lgt(LB.odds(pos, T, Q, "two", [F.SPEC[pos]["head"]])[:, 0]); out = {}
    for c in ys + [0]:
        o = np.zeros(len(D)); base = A[A.yr != c]
        for j in ys: o[(D.yr == j).values] = fit(base[base.yr != j], D[D.yr == j])
        if (D.yr > LAST).any(): o[(D.yr > LAST).values] = fit(base, D[D.yr > LAST])
        out[c] = o
    return out


def career(S):
    """odds of a hit season (8+ games) at any point in his career. Done already if Year 1 is over, Week 18 included (l1 is blank until then), and was one. Otherwise an ordinary logistic on draft-day odds and points shown, fit on classes to 2020: later ones haven't had the time.
    Plan Amendment 1: the first version built it from the paths and ran 20-25% low at WR and TE."""
    h = S["head"] - 1e-9
    def f(T, Q):
        a, b = F.shown(T, Q, S); over = Q.left.values.max() == 0 and not Q.l1.isna().any(); m = (T.yr.values <= 2020) & ~(over & (T.l1.values >= h)); p = F.chance(np.column_stack([T.prior.values, a])[m], (T.best_any.values[m] >= h).astype(int), .3)(np.column_stack([Q.prior.values, b]))
        return {"career": np.where(over & (Q.l1.values >= h), 1.0, p)[:, None]}
    return f


def main():
    for pos, S in F.SPEC.items():
        R, W = load(pos); R, W = R[R.yr <= LAST], W[W.yr <= LAST]; prior = draft_day(pos, R); R["prior"] = [prior[c][i] for i, c in enumerate(R.yr)]; yr, v = R.yr.values, R.hit.values; h, j = S["head"], S["rungs"].index(S["head"]); y = (v >= h - 1e-9).astype(int); R["nx"] = R[["y2", "y3"]].max(axis=1) if S["kind"] == "one" else (R.y2 + R.y3) / 2
        A = {k: F.after(R, W, k, S) for k in KS}; E = A[F.FINAL]; m = (E.gP >= 2).values; G = {k: F.held(A[k], F.paths(S, ("main", "next")), prior) for k in KS}; C = {k: F.held(A[k], career(S), prior) for k in KS}; live = F.pooled(A, S, "hit", prior); old = F.pooled(A, S, "nx", prior)[F.FINAL]
        new = {k: G[k]["main"] for k in KS}; P, N, Q = new[F.FINAL], G[F.FINAL]["next"], live[F.FINAL]; day = F.plain(E, S, ["prior"], "hit", prior); fair = F.plain(E, S, ["prior", "ppg", "y1"], "hit", prior); b = m & ~np.isnan(Q[:, j]); say(f"\n==== {pos}: {'best single season of Years 1-3' if S['kind'] == 'one' else 'B2S'} {h}+ ====\n{len(R)} drafted, {y.sum()} hits. Played 2+ games as rookies: {m.sum()}, {y[m].sum()} hits" + (f"; graded on the {b.sum()} the live model covers ({y[b].sum()} hits)" if b.sum() < m.sum() else ""))
        for n, p in (("draft-day odds alone", day), ("draft-day odds + points a game + Year 1", fair), ("R: the live rookie model, converted", Q), ("the new model", P)): say(f"  {n:42s} error {F.ll(y, p[:, j])[b].mean():.4f}  AUC {F.auc(y[b], p[b, j]):.3f}  ladder {F.rps(v, p, S['rungs'])[b].mean():.4f}")
        def test(name, p, q, y, v, m):
            d = (F.ll(y, p[:, j]) - F.ll(y, q[:, j]))[m]; lo, hi = F.boot(d, yr[m]); c = pd.Series(d).groupby(yr[m]).sum().values; r = (F.rps(v, p, S["rungs"]) - F.rps(v, q, S["rungs"]))[m].mean(); fl = F.flips(c); say(f"  {name}: {d.mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}], better in {(c < 0).sum()} of {len(c)} classes, sign flips {fl:.3f}, ladder {r:+.4f}"); return dict(diff=round(float(d.mean()), 4), lo=round(lo, 4), hi=round(hi, 4), better=int((c < 0).sum()), classes=len(c), flips=round(fl, 4), ladder=round(float(r), 4))
        t = test("new minus R, season end", P, Q, y, v, b); f = test("new minus the fair rival, season end", P, fair, y, v, b)
        z = [(k, (A[k].gP >= 2).values & ~np.isnan(live[k][:, j])) for k in KS]; i = np.concatenate([np.where(w)[0] for _, w in z]); d = np.concatenate([(F.ll(y, new[k][:, j]) - F.ll(y, live[k][:, j]))[w] for k, w in z]); d = pd.Series(d).groupby(i).mean(); lo, hi = F.boot(d.values, yr[d.index]); c = d.groupby(yr[d.index]).sum(); w = dict(diff=round(float(d.mean()), 4), lo=round(lo, 4), hi=round(hi, 4), better=int((c < 0).sum()), classes=len(c)); say(f"  new minus R, Games 4-15 and season end, every rookie counting once: {w['diff']:+.4f} [90% {lo:+.4f}, {hi:+.4f}], better in {w['better']} of {w['classes']}")
        verdict = "better" if t["diff"] < 0 and t["hi"] < 0 and t["better"] > t["classes"] / 2 and w["diff"] < 0 else "leaning better" if t["diff"] < 0 and w["diff"] < 0 else "level or worse"; shows = "new" if verdict != "level or worse" else "R"; say(f"  VERDICT: {verdict}. The tab shows {'the new model' if shows == 'new' else 'the live model, converted'}")
        yn = (R.nx.values >= h - 1e-9).astype(int); say(f"the next two years alone at {h}+: {yn[b].sum()} hits"); nx = test("new minus R retrained on it", N, old, yn, R.nx.values, b); test("new minus the fair rival fit to it", N, F.plain(E.assign(nx=R.nx), S, ["prior", "ppg", "y1"], "nx", prior), yn, R.nx.values, b)
        top = lambda p, n: int(y[[i for i in np.argsort(-p, kind="stable") if b[i]][:n]].sum()); say("hits among the same number of names: " + "; ".join(f"top {n}: new {top(P[:, j], n)}, R {top(np.nan_to_num(Q[:, j], nan=-1), n)}, points a game {top(E.ppg.values, n)}, draft day {top(day[:, j], n)}" for n in (10, 20, 30))); T = []
        for lab, p in (("new", P[:, j]), ("R", Q[:, j])):
            for n, lo_, hi_ in (("A", .5, 1.01), ("B", .25, .5), ("C", .1, .25), ("D", -1, .1)): g = b & (p >= lo_) & (p < hi_); T.append(dict(model=lab, tier=n, n=int(g.sum()), said=round(100 * float(p[g].mean()), 1) if g.any() else None, hit=int(y[g].sum()), next=int(yn[g].sum()))); say(f"  {lab:3s} tier {n}: {g.sum():3d}  said {p[g].mean() if g.any() else 0:.0%}  hit {y[g].sum()}  next two years {yn[g].sum()}")
        ca = np.maximum(C[F.FINAL]["career"][:, 0], P[:, j]); yc = (R.best_any.values >= h - 1e-9).astype(int); g = (yr <= 2020); ok = abs(ca[g].sum() - yc[g].sum()) <= .2 * yc[g].sum(); say(f"career number, classes 2011-2020, everyone drafted: said {ca[g].sum():.1f}, did {yc[g].sum()}; " + "; ".join(f"{a_}-{min(b_, 100)}% said {100 * ca[q].mean():.0f} did {100 * yc[q].mean():.0f} (n {q.sum()})" for a_, b_ in ((0, 10), (10, 25), (25, 50), (50, 75), (75, 101)) for q in [g & (100 * ca >= a_) & (100 * ca < b_)] if q.any()) + f". AUC {F.auc(yc[g], ca[g]):.3f}. {'Shown' if ok else 'NOT shown: it misses by more than 20%'}")
        OUT[pos] = dict(n=int(b.sum()), hits=int(y[b].sum()), verdict=verdict, shows=shows, test=t, fair=f, weekly=w, next=nx, auc=dict(new=round(F.auc(y[b], P[b, j]), 3), live=round(F.auc(y[b], Q[b, j]), 3), ppg=round(F.auc(y[b], E.ppg.values[b]), 3), draft=round(F.auc(y[b], day[b, j]), 3)), tiers=T, career_ok=bool(ok))
        O = R[["name", "yr", "rd", "pick", "rank", "y1", "y2", "y3", "hit", "best_any", "best_yr", "seasons", "hits"]].copy(); O["games"], O["hurt"], O["benched"], O["ppg"], O["draft_day"] = E.gP.astype(int), E.gH.astype(int), E.gB.astype(int), E.ppg.round(4), (100 * F.sig(R.prior)).round(4)
        for a, r in enumerate(S["rungs"]): O[f"new{r}"], O[f"live{r}"] = (100 * P[:, a]).round(4), (100 * Q[:, a]).round(4)
        O["livenext"] = (100 * old[:, j]).round(4); O["next"], O["career"] = (100 * N[:, j]).round(4), (100 * C[F.FINAL]["career"][:, 0]).round(4)
        for k in KS[:-1]: O[f"new_g{k}"], O[f"live_g{k}"], O[f"career_g{k}"], O[f"gp_g{k}"] = (100 * new[k][:, j]).round(4), (100 * live[k][:, j]).round(4), (100 * C[k]["career"][:, 0]).round(4), A[k].gP.astype(int)
        O.to_csv(os.path.join(HERE, f"{pos.lower()}_odds.csv"), index=False)
    json.dump(OUT, open(os.path.join(HERE, "summary.json"), "w"), indent=1); open(os.path.join(HERE, "scorecard.txt"), "w").write("Rookies 2.0, classes 2011-2023, graded Dec 22 2026 (PLAN.md). Error is log loss at the hit mark; the ladder covers every mark (lower is better for both)\n" + "\n".join(L) + "\n")


if __name__ == "__main__": main()
