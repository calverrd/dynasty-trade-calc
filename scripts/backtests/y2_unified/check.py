"""After the score: does one class or one player carry it, and what does it say about the 2026 rookies? No new variant. usage: as lab.py"""
from lab import *  # noqa: F401,F403
S = pd.read_pickle("/home/claude/work/y2u.pkl"); y = S.y.values
for n in "YM":
    e = LL(y, S[n].values) - LL(y, S.o.values); w = S.w1.values; tot = lambda m: (e * w)[m].sum() / w[m].sum(); yr = S.yr.values
    print(n, "all", round(tot(yr > 0), 4), "| leaving one class out, weakest", max((round(tot(yr != c), 4), c) for c in range(2011, 2024)), "| by class", {c: round(tot(yr == c), 3) for c in range(2011, 2024)})
    g = pd.Series(e * w, index=S.n + " " + S.yr.astype(str)).groupby(level=0).sum(); print("   most helped", g.nsmallest(5).round(2).to_dict(), "| most hurt", g.nlargest(5).round(2).to_dict()); t = g.nsmallest(5).index; m = ~(S.n + " " + S.yr.astype(str)).isin(t).values; print("   without its 5 best players", round(tot(m), 4))
N = F[F.scored & (F.yr == 2026)].copy(); N["pj"] = N.pos.map(POS.index); N["mark"] = N.pos.map(HIT); N["u"] = np.where(N.pos == "RB", (N.car + 2.5 * N.tgt) / N.k, N.U); N["pr"] = N.ppg / N.mark; N["r"] = 0.; N = N.sort_values("k").groupby("gid").tail(1)
g = pick(D); N["o"] = ours(D, N); N["Y"] = rebuild(D, N, *g); N["M"] = sig((lgt(N.Y) + lgt(N.o)) / 2); N["d"] = 100 * (N.M - N.o); print("\nsettings", g, "| 2026 rookies", len(N), "median move", round(N.d.abs().median(), 1), "points")
pd.set_option("display.width", 200); q = N[(N.o >= .1) | (N.M >= .1)].sort_values("M", ascending=False)[["n", "pos", "k", "gp", "ppg", "pd", "o", "Y", "M", "d"]]; q[["o", "Y", "M"]] *= 100; print(q.round(1).to_string(index=False))
