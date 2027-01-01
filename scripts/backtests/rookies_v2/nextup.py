"""What's next (PLAN.md, Amendment 5): the B2S a receiver, back or tight end is expected to put up over Years 2-4. Built as a second way to sort the tab and left off it the same night: ahead.py's odds answer the same question at every mark (Amendment 6). It keeps Year 4, the target and the pairs measure for them.

    python3 nextup.py --years RAW      # year4.csv: Year 4 of the classes to LEARN, by the tab's own season rule. RAW is refresh.py's folder: nfl_week_<year>.csv (nflverse, stats_player_week), snaps_<year>.csv from 2013 and players.csv. Once a season
    python3 nextup.py      # the test on past classes: nextup.txt, nextup.json

A straight line on two things: his draft-day odds, and his points a game pulled toward them (forms.shown, what the tab's odds already use). It is fit to his best two seasons of Years 2-4, averaged, where a year that doesn't count is a 0.
That is what guide A's Year 2 model has predicted since its 2026 guide (receivers and backs; it has no tight ends), so the two can be laid side by side.
The class of 2023 hasn't finished Year 4: it is graded on Years 2 and 3 and no fit learns from it.
The form comes from scripts/backtests/rookies_v5 (branch swarm/dec-updates), where it was tested at the end of the rookie year. Here: does it also hold up during the season?
Classes 2011-2023 only, each by a fit without it. Quarterbacks have none: their order did worse with it.
"""
import json, os, sys, warnings; ARG = sys.argv[1:]      # before grade.py clears it
import numpy as np, pandas as pd
import forms as F, grade as G
sys.path.insert(0, os.path.join(G.HERE, "..", "..", "predraft")); import mended
from seasons import DONE, FLOOR, FOUR
from ladder import SHOWS
warnings.filterwarnings("ignore"); HERE = G.HERE; POS = ("WR", "RB", "TE")
LEARN = FOUR      # the newest class with a finished Year 4 (2022 in December 2026)
GAMES = 2      # NUMBERS.md N248: rookie games before he has a number, the rule the odds' grades use


def years(raw):
    """year4.csv, and the same rule run on Years 1-3 has to give what <pos>_rookies.csv has"""
    out = []; S_ = {}
    for y in range(FLOOR, DONE + 1): s = pd.read_csv(os.path.join(raw, f"nfl_week_{y}.csv"), low_memory=False, usecols=["player_id", "season", "week", "season_type", "receptions", "targets", "carries", "attempts", "passing_tds", "fantasy_points_ppr"]); S_[y] = s[s.season_type == "REG"].fillna(0)
    N = pd.concat([pd.read_csv(os.path.join(raw, f"snaps_{y}.csv"), low_memory=False, usecols=["season", "week", "game_type", "pfr_player_id", "offense_snaps"]) for y in range(mended.SNAPS, max(S_) + 1)]); on = mended.games(pd.concat(S_.values()), N[N.game_type == "REG"], pd.read_csv(os.path.join(raw, "players.csv"), low_memory=False))      # WR, RB, TE: a season's games by the owner's rule of Dec 21, as build.py counts them
    for pos in F.SPEC:
        R, _ = G.load(pos); R = R[R.yr <= G.LAST].reset_index(drop=True); t = {}
        for y, s in S_.items(): g = s[s.player_id.isin(R.gsis) & ((s.week <= 17) | (pos == "QB"))].assign(p=lambda d: d.fantasy_points_ppr + (.5 * d.receptions if pos == "TE" else 2 * d.passing_tds if pos == "QB" else 0)).groupby("player_id").agg(n=("week", "nunique"), p=("p", "sum")); q = on[(on.season == y) & (on.week <= 17) & on.player_id.isin(R.gsis)].groupby("player_id").size(); g = g if pos == "QB" else pd.DataFrame(dict(n=q, p=g.p.reindex(q.index).fillna(0))); t.update({(i, y): p / n for i, n, p in g.itertuples() if n >= F.SPEC[pos]["gate"]})
        Y = np.array([[t.get((i, c + k), 0.0) for k in range(4)] for i, c in zip(R.gsis, R.yr)]); gap = np.abs(Y[:, :3] - R[["y1", "y2", "y3"]].values.astype(float)).max(); assert gap < 2e-3, (pos, gap); print(f"{pos}: Years 1-3 match the tab's file, largest gap {gap:.4f}")
        out.append(R.assign(pos=pos, y4=Y[:, 3].round(4))[R.yr <= LEARN][["pos", "name", "yr", "pick", "y4"]])
    pd.concat(out).to_csv(os.path.join(HERE, "year4.csv"), index=False)


def future(pos, R):
    """his best two of Years 2-4, averaged (QB: the best one). (what it is graded on: the class after LEARN on Years 2 and 3; what a fit may learn from: classes to LEARN). Later classes: blank"""
    Y = pd.read_csv(os.path.join(HERE, "year4.csv")); Y = Y[Y.pos == pos]; y4 = R[["yr", "pick"]].merge(Y[["yr", "pick", "y4"]], on=["yr", "pick"], how="left", validate="1:1").y4.values; yr = R.yr.values; assert (~np.isnan(y4) == (yr <= LEARN)).all(), f"year4.csv has to hold the classes to {LEARN} and no other: nextup.py --years"
    a = np.sort(np.column_stack([R.y2.values.astype(float), R.y3.values.astype(float), np.nan_to_num(y4)]), 1); a = a[:, 2] if F.SPEC[pos]["kind"] == "one" else a[:, 1:].mean(1); a[yr > G.LAST] = np.nan; return a, np.where(yr <= LEARN, a, np.nan)


def points(T, Q, S):
    """expected B2S over Years 2-4 for the rookies in Q, learned on T. T.n4: future()'s second answer, blank where a fit may not look"""
    a, b = F.shown(T, Q, S); m = (T.gP.values >= GAMES) & T.n4.notna().values; v = F.line(np.column_stack([T.prior.values, a])[m], T.n4.values[m].astype(float))(np.column_stack([Q.prior.values, b])); return np.where(Q.gP.values >= GAMES, np.maximum(v, 0), np.nan)


def pairs(score, real, yr, use):
    """two rookies of one class at a time: is the one who did better ranked higher? Each pair counts by the points between them; a tie is half right. {class: (right, all)}"""
    o = {}
    for c in np.unique(yr[use]): i = use & (yr == c); s, f = score[i], real[i]; a, b = np.triu_indices(i.sum(), 1); w = np.abs(f[a] - f[b]); o[c] = (float((w * (.5 + .5 * np.sign(s[a] - s[b]) * np.sign(f[a] - f[b]))).sum()), float(w.sum()))
    return o


def against(new, old, a=.05):
    """share of pairs right, old and new, and the range of the difference by redrawing classes (a: what each end leaves out, so .05 is a 90% range and .025 a 95% one). new, old: lists of pairs(), one a game, added up class by class"""
    c = sorted({k for o in old for k in o}); add = lambda L: np.array([[sum(o[k][j] for o in L if k in o) for j in (0, 1)] for k in c]); n, o = add(new), add(old); i = np.random.default_rng(11).integers(0, len(c), (4000, len(c))); g = (n[i, 0] - o[i, 0]).sum(1) / o[i, 1].sum(1); r = lambda x: round(float(x), 4)
    return dict(was=r(o[:, 0].sum() / o[:, 1].sum()), now=r(n[:, 0].sum() / n[:, 1].sum()), lo=r(np.quantile(g, a)), hi=r(np.quantile(g, 1 - a)), better=int((n[:, 0] - o[:, 0] > 1e-9).sum()), classes=len(c))


def main():
    L, OUT = [], {}
    def say(s): print(s, flush=True); L.append(s)
    for pos in POS:
        S = F.SPEC[pos]; R, W = G.load(pos); P = R[R.yr <= G.LAST].reset_index(drop=True); w = W[W.yr <= G.LAST]; real, P["n4"] = future(pos, P); pr = G.draft_day(pos, P); P["prior"] = [pr[c][i] for i, c in enumerate(P.yr)]; yr = P.yr.values
        D = P[["yr", "pick"]].merge(pd.read_csv(os.path.join(HERE, f"{pos.lower()}_odds.csv")), on=["yr", "pick"], how="left", validate="1:1"); m = SHOWS[pos]; tab = lambda k: D[f"{m}{S['head']}" if k == F.FINAL else f"{m}_g{k}"].values.astype(float); new, old = {}, {}
        for k in G.KS:
            A = F.after(P, w, k, S); v = F.held(A, lambda T_, Q_: {"v": points(T_, Q_, S)[:, None]}, pr)["v"][:, 0]; use = (A.gP >= GAMES).values & ~np.isnan(tab(k)); assert not np.isnan(v[use]).any(); assert (np.argsort(v[use]) != np.argsort(tab(k)[use])).any(), "the two orders are the same"
            new[k], old[k] = pairs(v, real, yr, use), pairs(tab(k), real, yr, use)
            if k == F.FINAL: n = int(use.sum()); rng = np.random.default_rng(0); coin = np.mean([against([pairs(rng.normal(size=len(yr)), real, yr, use)], [old[k]])["now"] for _ in range(60)]); assert abs(coin - .5) < .02 and against([pairs(real, real, yr, use)], [old[k]])["now"] == 1, coin; miss = float(np.abs(v - real)[use].mean()); bias = float((v - real)[use].mean())
        end, mid, last = against([new[F.FINAL]], [old[F.FINAL]]), against([new[k] for k in G.KS[:-1]], [old[k] for k in G.KS[:-1]]), against([new[k] for k in range(12, 16)], [old[k] for k in range(12, 16)]); ok = mid["now"] > mid["was"] and last["now"] > last["was"] and mid["lo"] > -.01      # PLAN.md, Amendment 5; NUMBERS.md N248
        f = lambda z: f"{z['was']:.1%} -> {z['now']:.1%} ({z['now'] - z['was']:+.1%} [90% {z['lo']:+.1%}, {z['hi']:+.1%}]), better in {z['better']} of {z['classes']} classes"
        say(f"\n==== {pos}: {n} rookies with {GAMES}+ games, classes {yr.min()}-{yr.max()}, each held out ====\n  the end of the rookie year: {f(end)}; its number is off by {miss:.1f} points a game on average, {bias:+.2f} too high\n  after team games 4-15: {f(mid)}\n  after team games 12-15: {f(last)}\n  by game: " + "; ".join(f"{k} {against([new[k]], [old[k]])['now'] - against([new[k]], [old[k]])['was']:+.1%}" for k in G.KS[:-1]) + f"\n  => {'SHOWN during the season' if ok else 'NOT SHOWN until his rookie year is over'}")
        OUT[pos] = dict(n=n, end=end, season=mid, late=last, miss=round(miss, 2), during=bool(ok))
    json.dump(OUT, open(os.path.join(HERE, "nextup.json"), "w"), indent=1); open(os.path.join(HERE, "nextup.txt"), "w").write("PLAN.md Amendment 5. python3 nextup.py. Share of pairs of rookies in a class put in the right order, each pair counted by the points between them: the tab's odds -> What's next. Graded on the best two of Years 2-4, averaged (class of {LEARN + 1}: Years 2 and 3)\n" + "\n".join(L) + "\n")


if __name__ == "__main__": years(os.path.abspath(ARG[1])) if ARG[:1] == ["--years"] else main()
