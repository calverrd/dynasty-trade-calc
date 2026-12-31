#!/usr/bin/env python3
"""PLAN.md: Questionable, no practice all week, and he plays. A flat cut or a share, against S4 (2022-2026), the page's older form (2018-2021) and our own model (2016-2017).
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab S4DIR=<mix_average/avg.py's season files, real_2022..2026.pkl> python3 test.py {trial|score}
trial = results drawn from the numbers themselves plus shuffled misses, and once with a planted point. Never reads 2026 past Week 15."""
import os, sys
MYHERE = os.path.dirname(os.path.abspath(__file__)); ASKED = sys.argv[1]; assert ASKED in ("trial", "score"); sys.argv = [sys.argv[0], "check"]; sys.path.insert(0, os.path.join(MYHERE, "..", "proj_dec28"))
import cons as C                        # noqa: E402
from cons import *                      # noqa: E402,F403
L.clear()                               # ASKED, not RUN: cons.py has a RUN of its own, and `import *` put it over mine (PLAN.md, top)
NOTINJ = ["not injury related", "rest", "coach", "personal"]      # injury_detail/inj_lib.py's list: the practice line says nothing about his body
PULL = 34                               # PLAN.md: 5.8 squared / 1 squared
DRAWS = 3000


def reports():
    I = pd.concat([pd.read_csv(f"{os.path.expanduser(os.environ['RAW_DIR'])}/inj_{y}.csv", low_memory=False) for y in range(2016, 2027)]); I = I[(I.game_type == "REG") & I.gsis_id.notna() & ((I.season < 2026) | (I.week <= 15))].copy(); T = lambda s: s.replace(TC.TEAM)
    g = pd.read_csv(os.path.expanduser(os.environ["RAW_DIR"]) + "/games.csv", low_memory=False); g = g[g.game_type == "REG"]; k = pd.concat([g[["season", "week", "gameday", "gametime", c]].rename(columns={c: "team"}) for c in ("home_team", "away_team")]); k["team"], I["team"] = T(k.team), T(I.team)
    I = I.merge(k.drop_duplicates(["season", "week", "team"]), on=["season", "week", "team"], how="left"); ko = pd.to_datetime(I.gameday + " " + I.gametime.fillna("13:00")).dt.tz_localize("America/New_York").dt.tz_convert("UTC"); I = I[~(pd.to_datetime(I.date_modified, utc=True, errors="coerce") > ko)].drop_duplicates(["season", "week", "gsis_id"])
    t = I.report_primary_injury.fillna(I.practice_primary_injury).fillna("").str.lower(); body = ~t.map(lambda s: any(w in s for w in NOTINJ)) & (t != ""); no = I.practice_status.fillna("").str.strip().str.lower().str.startswith("did not")
    return I[no & body & (I.report_status == "Questionable")][["season", "week", "gsis_id"]].rename(columns={"gsis_id": "player_id"}).assign(hit=1.0)


def rows():
    """one row a player-game with `num`, the number it is judged against: our model alone 2016-2017, the page's older form 2018-2021 (each season held out of the other three), S4 from 2022"""
    G, F = C.rows(); FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F + TC.NEW; o = []
    for S in (2018, 2019, 2020, 2021): te = G[G.season == S].copy(); te["num"] = (te.inc + np.where(te.has_ours > 0, Fit(G[G.season.between(2018, 2021) & (G.season != S)], FN)(te), 0)).clip(lower=0).values; o.append(te)
    for S in range(2022, 2027): x = pd.read_pickle(f"{os.path.expanduser(os.environ['S4DIR'])}/real_{S}.pkl"); o.append(x.assign(num=x.S4))
    B = pd.read_pickle(LAB + "/base_oof.pkl"); B = B[B.season.isin([2016, 2017])]; o.append(B.assign(num=B.proj.clip(lower=0)))
    R = pd.concat([x[K3 + ["position", "ppr", "num"]].astype({"player_id": object}) for x in o], ignore_index=True); assert not R.duplicated(K3).any() and not ((R.season == 2026) & (R.week > 15)).any(); I = reports(); I["player_id"] = I.player_id.astype(object); R = R.merge(I, on=K3, how="left"); return R[R.num.notna()].reset_index(drop=True)


def size(D):
    """the two sizes learned on rows D: points, and share of his number"""
    m = (D.num - D.ppr).sum() / (len(D) + PULL); return max(m, 0.0), max(m / D.num.mean(), 0.0)


def mean_range(D, r):
    g = D.assign(d=D.ppr - D.num).groupby("player_id").d.agg(["sum", "size"]).values; v = g[r.integers(0, len(g), (DRAWS, len(g)))].sum(1); return np.percentile(v[:, 0] / v[:, 1], [2.5, 97.5])


def judge(R, talk=True):
    H = R[R.hit == 1]; r = np.random.default_rng(29); put = {"A": lambda D, z: (D.num - z[0]).clip(lower=0), "B": lambda D, z: D.num * (1 - z[1])}; e = lambda D, q: float(((q - D.ppr) ** 2 - (D.num - D.ppr) ** 2).mean()); say_ = say if talk else (lambda *a: None)
    say_("season  n   his number  scored  scored minus number"); [say_(f"  {int(s)} {len(d):4d}   {d.num.mean():6.2f}   {d.ppr.mean():6.2f}   {(d.ppr - d.num).mean():+.2f}") for s, d in H.groupby("season")]; ok = {}
    froz = size(H[H.season.between(2018, 2025)]); lo, hi = mean_range(H, r); allm = (H.ppr - H.num).mean(); new = {"2016-2017": H[H.season <= 2017], "2026 Weeks 1-15": H[H.season == 2026]}; N = pd.concat(new.values())
    say_(f"all of 2016-2026: {len(H)} games of {H.player_id.nunique()} men, scored minus number {allm:+.2f} [95% {lo:+.2f}, {hi:+.2f}]; sizes learned on 2018-2025: {froz[0]:.2f} points, {froz[1]:.1%}")
    for k, lab in (("A", "flat cut"), ("B", "share of his number")):
        P = [(S, H[H.season == S], size(H[H.season.between(2018, S - 1)])) for S in range(2022, 2026)]; by = {S: e(d, put[k](d, z)) for S, d, z in P}; tot = sum(by[S] * len(d) for S, d, _ in P) / sum(len(d) for _, d, _ in P); f = {n: ((d.ppr - d.num).mean(), e(d, put[k](d, froz)), len(d)) for n, d in new.items()}; both = e(N, put[k](N, froz))
        one = tot < 0 and sum(v < 0 for v in by.values()) >= 3; two = all(v[0] < 0 for v in f.values()) and both < 0; three = hi < 0; ok[k] = (one and two and three, tot)
        say_(f"\n{k}, {lab}: 2022-2025 squared error on his games {tot:+.3f} ({sum(len(d) for _, d, _ in P)} games), by season " + " ".join(f"{S} {v:+.2f}" for S, v in by.items()) + "; sizes used " + " ".join(f"{z[0 if k == 'A' else 1]:.2f}" for *_, z in P))
        say_("   unseen: " + "; ".join(f"{n}: n {v[2]}, scored minus number {v[0]:+.2f}, squared error {v[1]:+.3f}" for n, v in f.items()) + f"; together {both:+.3f}\n   rules 1-3: {[bool(one), bool(two), bool(three)]} " + ("PASS" if ok[k][0] else "NO PASS"))
    return ok, froz


def main():
    R = rows(); say(f"# Questionable, no practice all week, and he played; {'MADE-UP RESULTS; ' if ASKED == 'trial' else ''}{len(R)} player-games of 2016-2026 Week 15, {int(R.hit.sum())} his")
    if ASKED == "trial":
        g = np.random.default_rng(5); miss = (R.ppr - R.num).values; base = R.copy(); n = {}
        for lab, shift in (("no miss", 0.0), ("a planted miss of 1 point", 1.0)):
            c = 0
            for _ in range(300): D = R[R.hit == 1].copy(); D["ppr"] = D.num.values + (g.choice(miss, len(D)) - miss.mean()) - shift; ok, _z = judge(D, talk=False); c += ok["A"][0]
            n[lab] = c / 300; say(f"made-up results, {lab}: form A passes {c / 300:.0%} of 300 tries")
        assert n["a planted miss of 1 point"] > n["no miss"]
    else:
        ok, _z = judge(R); w = [k for k in ok if ok[k][0]]
        if w:
            b = min(w, key=lambda k: ok[k][1]); z = size(R[(R.hit == 1) & (R.season >= 2018)]); say(f"\nTO BUILD: form {b}; size learned on 2018 to 2026 Week 15 ({int(R[R.season >= 2018].hit.sum())} games): " + (f"{z[0]:.2f} points" if b == "A" else f"{z[1]:.1%} of his number"))
        X = R[R.season.between(2022, 2025)].copy(); z = _z; X["cut"] = np.where(X.hit == 1, (X.num - z[0]).clip(lower=0), X.num); a, b_, k, _, _ = ss(X, "cut", "num"); say(f"report only: start / sit pairs 2022-2025, all players, with form A at its frozen size {100 * a:.2f}% against {100 * b_:.2f}% ({k} pairs)")
    open(os.path.join(MYHERE, "out", ASKED + ".txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
