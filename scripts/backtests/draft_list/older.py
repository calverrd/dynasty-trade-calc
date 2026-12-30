"""J65, classes 2005-2010: six classes the odds never trained on (Fable S8; the owner, Dec 24: "whichever is best"). PLAN.md's "The older classes" is the plan; reported, not a bar.

  python3 older.py --odds ROOT     older_odds.csv: star / hit / starter odds for 2005-2010 from the forms in prospects_v3/live_on_b2s.py as they are, fit once on 2011-2023. ROOT = the repo as it
                                   stood when live_on_b2s.csv was last built (git archive b58a137 data scripts): the live files it reads have moved on since. It first rebuilds 2011-2023 with
                                   each class left out and stops unless that is the file on record, so this is also the check on the RB odds that Fable's reads could only lean on
  python3 -I older.py RAW          the list on 2005-2010, Years 1-3 (out/older.txt). RAW as for lab.py, plus stats_player_week_2005.csv to _2010.csv"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, pandas as pd
OLD = list(range(2005, 2011)); ODDS = os.path.join(HERE, "older_odds.csv")


def odds(root):
    sys.argv = ["x", root]; sys.path.insert(0, os.path.join(root, "scripts", "backtests", "prospects_v3")); import live_on_b2s as V
    F = pd.read_csv(os.path.join(HERE, "..", "prospects_v3", "live_on_b2s.csv")); out = []
    for p, S in V.SPEC.items():
        D, _ = V.frame(p); A = D[D.yr.between(2011, 2023)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); O = D[D.yr.between(2005, 2010)].sort_values(["yr", "pick"], kind="stable").reset_index(drop=True); M = [S["second"], S["head"], S["top"]]
        H = 100 * V.held(A, lambda T, Q: V.odds(p, T, Q, "two", M)); q = F[(F.pos == p) & F.yr.between(2011, 2023)].merge(A[["yr", "pick"]].assign(a=H[:, 0], b=H[:, 1], c=H[:, 2]), on=["yr", "pick"]); gap = max(np.abs(q.a - q.p_second).max(), np.abs(q.b - q.p_head).max(), np.abs(q.c - q.p_top).max())
        E = 100 * V.odds(p, A, A, "two", M); e = A[["yr", "pick"]].assign(e=E[:, 1]).merge(q, on=["yr", "pick"]); print(f"{p}: {len(q)} men of 2011-2023; the file against each class left out: worst gap {gap:.3f} points; against a fit with every class in: mean {np.abs(e.e - e.p_head).mean():.2f}, worst {np.abs(e.e - e.p_head).max():.1f}")
        assert len(q) == len(A) and gap < .2, (p, "isn't the file on record"); P = 100 * V.odds(p, A, O, "two", M); assert not np.isnan(P).any(); out.append(O[["yr", "pick"]].assign(pos=p, p_second=P[:, 0], p_head=P[:, 1], p_top=P[:, 2]))      # QB .11: the file copies the live odds
    T = pd.concat(out, ignore_index=True); T["name"] = ""; T["best_two"] = np.nan; T.round(3).to_csv(ODDS, index=False); print(f"wrote {len(T)} men, no results in it")


def main():
    if sys.argv[1] == "--odds": odds(sys.argv[2]); return
    import lab as Z; from scipy.stats import t as T_; from sklearn.linear_model import LogisticRegression; from stamp import stamp
    raw = sys.argv[1]; say_ = []
    def say(s): print(s, flush=True); say_.append(s)
    say(stamp(__file__)); A = Z.Lab(raw, 2025); B = Z.Lab(raw, 2012, 2005, pd.read_csv(ODDS)); D = B.D; C = list(range(2011, 2024))
    say(f"rows: drafted QB / RB / WR / TE of 2005-2010 with odds ({len(D)} men), odds from a fit on 2011-2023; worths and curve from 2011-2023; stand-in prices (N71); weight on the market {Z.W_MARKET}; Years 1-3, % over the market's haul, 1,500 drafts a seat")
    at = A.tier(); lp = lambda d: (np.log(d.pick.values) - 4.5)[:, None]; slot = np.zeros_like(B.P)
    for p in Z.POS:
        tr, te = ((A.D.pos == p) & A.D.yr.between(2011, 2023)).values, (D.pos == p).values; q = np.maximum.accumulate(np.array([LogisticRegression(C=1).fit(lp(A.D)[tr], (at[tr] <= i) * 1).predict_proba(lp(D)[te])[:, 1] for i in (0, 1, 2)])); slot[te] = np.column_stack([q[0], q[1] - q[0], q[2] - q[1], 1 - q[2]])
    G = {n: {} for n in ("the site's odds", "draft slot in their place")}
    for k, (l, fmt, R) in Z.LEAGUES.items():
        y5 = A.worth(l, Z.YEARS, C); b = A.curve(y5, {c: o for c, o in A.orders(fmt).items() if c <= 2023}); W = {p: A.tier_worth(y5, p) for p in Z.POS}; y3 = B.worth(l, 3, OLD)
        for n, P in zip(G, (B.P, slot)):
            r = {}
            for c in OLD:
                d = D[D.yr == c]; key = d.pick - 18 * (d.pos == "RB") + (0 if fmt == "sf" else 40) * (d.pos == "QB"); o = list(d.assign(k=key).sort_values(["k", "pick"]).index); pl = np.arange(1, len(o) + 1); e = np.array([P[i] @ W[D.pos[i]] for i in o]); r[c] = Z.sim(-pl.astype(float), Z.value(b, pl, e), y3[o].values, l["teams"], R)
            base = np.mean([m for m, _ in r.values()]); G[n][k] = {c: 100 * (x - m) / base for c, (m, x) in r.items()}
    J = {}
    for p, ks in Z.PAIRS.items():
        for n in G: v = np.array([np.mean([G[n][k][c] for k in ks]) for c in OLD]); h = T_.ppf(.95, 5) * v.std(ddof=1) / 6 ** .5; say(f"{p} (League {' and '.join(ks)}), {n}: {v.mean():+.1f}% [{v.mean() - h:+.1f}, {v.mean() + h:+.1f}], ahead in {int((v > 0).sum())} of 6; " + ", ".join(f"{c} {x:+.0f}" for c, x in zip(OLD, v))); J.setdefault(p, []).append(round(float(v.mean()), 1))
    json.dump({p: dict(list=a, slot=b) for p, (a, b) in J.items()}, open(os.path.join(HERE, "out", "older.json"), "w"))      # lab.py --build puts it in the page's file: the note says how the older classes went
    open(os.path.join(HERE, "out", "older.txt"), "w").write("\n".join(say_) + "\n")


if __name__ == "__main__": main()
