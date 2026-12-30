"""The WR rookie model graded on classes 2011-2023, by PLAN.md. python3 grade.py  ->  scorecard.txt, odds.csv (every held-out number), summary.json

Every class is graded by fits that never saw it. Draft-day odds are held out twice: when class A is graded, class B's odds come from a fit without A or B.
"""
import json, os, sys, warnings
import numpy as np, pandas as pd
import forms as F
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); V3 = os.path.join(HERE, "..", "prospects_v3")
sys.argv = sys.argv[:1]; sys.path.insert(0, V3); import live_on_b2s as LB      # the live WR prospect model retrained on B2S (the beta tab's odds)
FIRST, LAST = 2011, 2023; KS = list(range(4, 17)); J14 = F.RUNGS.index(14); L = []; S = {}
def say(s=""): print(s, flush=True); L.append(s)


def draft_day(R):
    """{class held out: every rookie's draft-day log-odds of B2S 14+}, plus the same for classes after 2023 (key 0: fit on 2011-2023, their own class still out)"""
    D, _ = LB.frame("WR"); D = R[["yr", "pick"]].merge(D[["yr", "pick", "X", "best_two"]], on=["yr", "pick"], how="left"); assert D.X.notna().all(); A = D[D.yr <= LAST]; ys = sorted(A.yr.unique()); fit = lambda T, Q: F.lgt(LB.odds("WR", T, Q, "two", [14])[:, 0]); out = {}
    for c in ys + [0]:
        o = np.zeros(len(D)); base = A[A.yr != c]
        for j in ys: o[(D.yr == j).values] = fit(base[base.yr != j], D[D.yr == j])
        if (D.yr > LAST).any(): o[(D.yr > LAST).values] = fit(base, D[D.yr > LAST])
        out[c] = o
    return out


def held(A, f, prior):
    """each class by a fit without it, on that class's own set of draft-day odds"""
    out = np.zeros((len(A), len(F.RUNGS)))
    for c in sorted(A.yr.unique()): B = A.assign(prior=prior[c]); m = (A.yr == c).values; out[m] = f(B[~m], B[m])
    return out


def line(name, P, m, b, y): p = P[:, J14]; say(f"  {name:46s} error at 14+ {F.ll(y, p)[m].mean():.4f}  AUC {F.auc(y[m], p[m]):.3f}  ladder {F.rps(b, P)[m].mean():.4f}")


def versus(name, P, Q, m, yr, b, y, a=.05):
    d = (F.ll(y, P[:, J14]) - F.ll(y, Q[:, J14]))[m]; r = (F.rps(b, P) - F.rps(b, Q))[m]; lo, hi = F.boot(d, yr[m], a); l2, h2 = F.boot(r, yr[m], a); c = pd.Series(d).groupby(yr[m]).mean()
    say(f"  {name}: {d.mean():+.4f} [{100 - 200 * a:.0f}% {lo:+.4f}, {hi:+.4f}], better in {(c < 0).sum()} of {len(c)} classes | ladder {r.mean():+.4f} [{l2:+.4f}, {h2:+.4f}]"); return dict(diff=round(float(d.mean()), 4), lo=round(float(lo), 4), hi=round(float(hi), 4), classes=int((c < 0).sum()), ladder=round(float(r.mean()), 4), ladder_lo=round(float(l2), 4), ladder_hi=round(float(h2), 4))


def main():
    R = pd.read_csv(os.path.join(HERE, "rookies.csv")); W = pd.read_csv(os.path.join(HERE, "weeks.csv")); R = R[R.yr.between(FIRST, LAST)].sort_values(["yr", "pick"]).reset_index(drop=True); W = W[W.yr.between(FIRST, LAST)]
    prior = draft_day(R); R["prior"] = [prior[c][i] for i, c in enumerate(R.yr)]; F.PRIOR.update({c: dict(enumerate(prior[c])) for c in prior if c}); yr, b = R.yr.values, R.b2s.values; y = (b >= 14 - 1e-9).astype(int); A = {k: F.after(R, W, k) for k in KS}; E = A[16]; m = (E.gP >= 2).values
    J = json.load(open(os.path.join(ROOT, "data", "rookie-y2.json"))); now = {(p["yr"], p["pk"]): p for p in J["pos"]["WR"]["players"]}; lv = np.array([(now.get((a, p)) or {}).get("now") if (now.get((a, p)) or {}).get("now") is not None else np.nan for a, p in zip(yr, R.pick)], float) / 100
    say(f"WR rookie model on B2S, classes {FIRST}-{LAST}, graded Dec 22 2026 (PLAN.md)\n{len(R)} drafted, {y.sum()} with B2S 14+. Played 2+ games as rookies: {m.sum()}, {y[m].sum()} hits ({(~np.isnan(lv)).sum()} of them have live odds)")
    one = lambda P: np.repeat(np.asarray(P, float)[:, None], len(F.RUNGS), 1)

    # ---- models, season end and every game from 4
    a, usage = F.in_season(), F.in_season(usage=True); PA = {k: held(A[k], a, prior) for k in KS}; PU = {k: held(A[k], usage, prior) for k in KS}; PR = F.pooled(A, ["prior", "U", "A"]); mix = {k: np.minimum.accumulate(F.sig((F.lgt(PA[k]) + F.lgt(PR[k])) / 2), 1) for k in KS}
    day = held(E, F.logit(F.cols("prior")), prior); ppg = held(E, F.logit(F.cols("ppg")), prior); both = held(E, F.logit(F.cols("prior", "ppg")), prior)
    say(f"\nSEASON END, the {m.sum()} rookies with 2+ games. Error is log loss at 14+; the ladder covers 10 to 20 (lower is better for both)")
    for n, P in (("draft-day odds alone", day), ("rookie points a game alone", ppg), ("the two together", both), ("R: the live rookie model converted to B2S", PR[16]), ("A: the new model", PA[16]), ("A + usage", PU[16]), ("average of A and R", mix[16])): line(n, P, m, b, y)
    q = m & ~np.isnan(lv); say(f"  the live odds as they are, by order only: AUC {F.auc(y[q], lv[q]):.3f} (A on the same {q.sum()}: {F.auc(y[q], PA[16][q, J14]):.3f}, R {F.auc(y[q], PR[16][q, J14]):.3f})"); S["auc"] = dict(new=F.auc(y[m], PA[16][m, J14]), live_b2s=F.auc(y[m], PR[16][m, J14]), draft=F.auc(y[m], day[m, J14]), ppg=F.auc(y[m], ppg[m, J14]))
    say("\nTHE TEST"); S["test"] = versus("A minus R, season end", PA[16], PR[16], m, yr, b, y)
    wk = [(k, (A[k].gP >= 2).values) for k in KS]; stack = lambda P: np.vstack([P[k][w] for k, w in wk]); Y = np.concatenate([y[w] for k, w in wk]); B = np.concatenate([b[w] for k, w in wk]); C = np.concatenate([yr[w] for k, w in wk]); I = np.concatenate([np.where(w)[0] for k, w in wk]); wt = 1 / pd.Series(I).groupby(I).transform("size").values
    e = lambda P: F.ll(Y, stack(P)[:, J14]); d = pd.DataFrame(dict(i=I, c=C, d=(e(PA) - e(PR)) * wt, r=(F.rps(B, stack(PA)) - F.rps(B, stack(PR))) * wt)).groupby(["i", "c"]).sum().reset_index(); lo, hi = F.boot(d.d.values, d.c.values); l2, h2 = F.boot(d.r.values, d.c.values); c = d.groupby("c").d.mean()
    say(f"  A minus R, Games 4-16, every rookie counting once: {d.d.mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}], better in {(c < 0).sum()} of {len(c)} classes | ladder {d.r.mean():+.4f} [{l2:+.4f}, {h2:+.4f}]"); S["weekly"] = dict(diff=round(float(d.d.mean()), 4), lo=round(float(lo), 4), hi=round(float(hi), 4), classes=int((c < 0).sum()), ladder=round(float(d.r.mean()), 4))
    versus("Look 2, A + usage minus A", PU[16], PA[16], m, yr, b, y, .025); versus("Look 3, average minus A", mix[16], PA[16], m, yr, b, y, .025); versus("for the record, A minus the two together", PA[16], both, m, yr, b, y); versus("for the record, average minus R", mix[16], PR[16], m, yr, b, y)
    t = S["test"]; w = S["weekly"]["diff"]; v = "BETTER" if t["diff"] < 0 and t["hi"] < 0 and t["classes"] >= 7 and w < 0 else "LEANING BETTER" if t["diff"] < 0 and w < 0 else "LEVEL OR WORSE"; say(f"  verdict by the filed rule: {v}" + ("" if t["ladder"] * t["diff"] > 0 else "  (the ladder disagrees)")); S["verdict"] = v
    say("\nBy game, 2+ games so far: error at 14+ and AUC, R then A")
    for k in (4, 6, 8, 10, 12, 14, 16): w = (A[k].gP >= 2).values; say(f"  after game {k:2d}  n {w.sum():3d}  {F.ll(y, PR[k][:, J14])[w].mean():.4f} / {F.auc(y[w], PR[k][w, J14]):.3f}   {F.ll(y, PA[k][:, J14])[w].mean():.4f} / {F.auc(y[w], PA[k][w, J14]):.3f}")

    # ---- names, tiers, calibration
    say("\nTOP NAMES at season end, hits among the same number of names"); top = lambda P, n, ok=m: np.array([i for i in np.argsort(-P[:, J14], kind="stable") if ok[i]][:n])
    for n in (10, 20, 30, 40, 50): say(f"  top {n}: A {y[top(PA[16], n)].sum()}, R {y[top(PR[16], n)].sum()}, live as it is {y[top(one(np.nan_to_num(lv, nan=-1)), n)].sum()}, points a game {y[top(ppg, n)].sum()}, draft-day odds {y[top(day, n)].sum()}")
    say("\nTIERS (the live page's cuts), season end, 2+ games: players, said, B2S 14+, 12-13.9, Years 2 and 3 averaging 14+"); nx = (R.y2 + R.y3).values / 2
    for n, P in (("A", PA[16]), ("R", PR[16])):
        for t_, lo_, hi_ in (("A", .5, 1.01), ("B", .25, .5), ("C", .1, .25), ("D", -1, .1)): g = m & (P[:, J14] >= lo_) & (P[:, J14] < hi_); say(f"  {n} tier {t_}: {g.sum():3d}  said {P[g, J14].mean():.0%}  hit {y[g].sum()} ({y[g].mean():.0%})  {((b[g] >= 12) & (b[g] < 14)).sum()}  {(nx[g] >= 14).sum()}")
    say("\nSAID against DID at each mark, season end, 2+ games (A)  " + "  ".join(f"{r}+ {PA[16][m, j].mean():.1%}/{(b[m] >= r - 1e-9).mean():.1%}" for j, r in enumerate(F.RUNGS)))
    say("Three eras, error at 14+, R then A: " + "  ".join(f"{u}-{v_} {F.ll(y, PR[16][:, J14])[z].mean():.4f} {F.ll(y, PA[16][:, J14])[z].mean():.4f}" for u, v_ in ((2011, 2015), (2016, 2019), (2020, 2023)) for z in [m & (yr >= u) & (yr <= v_)]))

    # ---- all drafted; the next two years alone; the live model's own target
    say(f"\nEVERY DRAFTED ROOKIE ({len(R)}). R keeps a rookie with 0-1 games on his draft-day odds, as the live page does"); R0 = np.where(m[:, None], PR[16], day); allm = np.ones(len(R), bool); line("R", R0, allm, b, y); line("A", PA[16], allm, b, y); versus("A minus R", PA[16], R0, allm, yr, b, y)
    say("\nTHE NEXT TWO YEARS ALONE: Years 2 and 3 averaged, season end, 2+ games"); R["nx"] = nx; An = {k: A[k].assign(nx=nx) for k in KS}; yn = (nx >= 14 - 1e-9).astype(int); PN = held(E, F.in_season(what="next"), prior); RN = F.pooled(An, ["prior", "U", "A"], label="nx")[16]; say(f"  {yn[m].sum()} reached 14+"); line("R, retrained on this", RN, m, nx, yn); line("A, the same paths", PN, m, nx, yn); S["next"] = versus("A minus R", PN, RN, m, yr, nx, yn)
    say("\nTHE LIVE MODEL'S OWN TARGET: best single season of Years 2-3 at 14+, 8+ games, season end"); lb = np.maximum(R.l2, R.l3).values; yl = (lb >= 14 - 1e-9).astype(int); own = F.lgt(np.array([(now.get((a_, p)) or {}).get("pd") or np.nan for a_, p in zip(yr, R.pick)], float) / 100); q = q & ~np.isnan(own); same = {c: own for c in prior}
    T = E.assign(prior=np.where(np.isnan(own), np.nanmin(own), own)); PL = held(T, F.in_season(what="one", later=("l2", "l3")), {c: T.prior.values for c in prior}); say(f"  {q.sum()} rookies, {yl[q].sum()} hits; both on the live pre-draft odds"); line("the live odds, as published", one(lv), q, lb, yl); line("A aimed at it", PL, q, lb, yl)
    d = (F.ll(yl, PL[:, J14]) - F.ll(yl, lv))[q]; lo, hi = F.boot(d, yr[q]); c = pd.Series(d).groupby(yr[q]).mean(); say(f"  A minus the live odds: {d.mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}], better in {(c < 0).sum()} of {len(c)} classes"); S["own"] = dict(diff=round(float(d.mean()), 4), lo=round(float(lo), 4), hi=round(float(hi), 4), classes=int((c < 0).sum()), auc_live=F.auc(yl[q], lv[q]), auc_new=F.auc(yl[q], PL[q, J14]))

    # ---- who moved
    say("\nBIGGEST DIFFERENCES at season end, A against R"); g = pd.DataFrame(dict(n=R.name, yr=yr, a=PA[16][:, J14], r=PR[16][:, J14], b=b, hurt=E.gH, m=m)); g = g[g.m]; g["d"] = F.ll((g.b >= 14 - 1e-9) * 1.0, g.a) - F.ll((g.b >= 14 - 1e-9) * 1.0, g.r)
    for n, x in (("helped", g.sort_values("d").head(8)), ("hurt", g.sort_values("d").tail(8)[::-1])): say(f"  {n}: " + ", ".join(f"{v.n} {v.yr} (R {v.r:.0%}, A {v.a:.0%}, B2S {v.b:.1f})" for v in x.itertuples()))
    O = R[["name", "yr", "rd", "pick", "y1", "y2", "y3", "b2s"]].copy(); O["g1"], O["hurt"], O["benched"], O["ppg"] = E.gP.astype(int), E.gH.astype(int), E.gB.astype(int), (E.pts / E.gP.clip(lower=1)).round(2); O["draft_day"] = (100 * F.sig(R.prior)).round(1); O["live"] = (100 * lv).round(1)
    for j, r in enumerate(F.RUNGS): O[f"new{r}"] = (100 * PA[16][:, j]).round(2)
    O["conv14"], O["usage14"], O["next14"], O["own14"] = (100 * PR[16][:, J14]).round(2), (100 * PU[16][:, J14]).round(2), (100 * PN[:, J14]).round(2), (100 * PL[:, J14]).round(2)
    for k in KS[:-1]: O[f"new_g{k}"], O[f"conv_g{k}"] = (100 * PA[k][:, J14]).round(2), (100 * PR[k][:, J14]).round(2)
    O.to_csv(os.path.join(HERE, "odds.csv"), index=False); json.dump(S, open(os.path.join(HERE, "summary.json"), "w"), indent=1); open(os.path.join(HERE, "scorecard.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
