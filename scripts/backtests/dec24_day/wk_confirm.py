#!/usr/bin/env python3
"""The weekly projection with team context (PLAN.md, part W), scored on seasons its inputs weren't chosen on. Walk-forward: every fit uses earlier seasons only.
usage: SL=... RAW_DIR=... LAB_DIR=... python3 wk_confirm.py [--veto | --shuffle | --early]"""
from wk_lib import *
VETO, SHUF, EARLY = ("--veto" in ARGV), ("--shuffle" in ARGV), ("--early" in ARGV); SEAS = [2026] if VETO else [2022, 2023, 2024, 2025]; rng = np.random.default_rng(24)
G, F = rows(); g3 = pd.read_pickle(LAB + "/g3.pkl")[["season", "week", "player_id", "ecr", "ecr_sd"]]; g3["player_id"] = g3.player_id.astype(object); G = G.merge(g3.drop_duplicates(K3), on=K3, how="left"); G = G[~((G.season == 2026) & (G.week > 15))].reset_index(drop=True)
FN = ["sl", "oursf", "gap", "has_ours"] + LINE + F; FE = FN + ["ep", "epgap", "ecr_sd"]
if SHUF:   # the grader's own check: new inputs handed to the wrong players of the same position and week must not help
    ix = G.groupby(["season", "week", "position"], sort=False).ngroup(); p = G.assign(g=ix, r=rng.random(len(G))).sort_values(["g", "r"]).index.values; q = G.assign(g=ix).sort_values("g", kind="stable").index.values; G.loc[q, NEW] = G.loc[p, NEW].values


def models(S):
    """what's live (stack_lab's E+, fit with the ranks in, served with them blank), the same form fit without ranks, and the new one"""
    tr = G[G.season < S].copy(); tc = tr[tr.season >= 2020]; tr["ep"] = curve(tc, tr); tr["E"] = (tr.inc + .35 * (tr.ep - tr.inc)).fillna(tr.inc); tr["epgap"] = tr.ep - tr.sl
    a, b, c = Fit(tr, FE, base="E"), Fit(tr, FN), Fit(tr, FN + NEW)
    def shown(te):
        t = te.assign(ep=np.nan, epgap=np.nan, ecr_sd=np.nan); h = te.has_ours > 0
        return te.assign(live=(te.inc + np.where(h, a(t), 0)).clip(lower=0), plain=(te.inc + np.where(h, b(te), 0)).clip(lower=0), new=(te.inc + np.where(h, c(te), 0)).clip(lower=0))
    return shown


def rng_(dv, G, al=.025):
    best = None
    for nm, k in (("player", G.player_id), ("season-week", G.season * 100 + G.week)):
        t = pd.DataFrame({"d": dv.values, "n": 1.0}).groupby(k.values).sum().values; v = t[rng.integers(0, len(t), (3000, len(t)))].sum(1); v = v[:, 0] / v[:, 1]; lo, hi = np.percentile(v, [100 * al, 100 * (1 - al)]); best = (lo, hi, nm) if best is None or hi - lo > best[1] - best[0] else best
    return best


def verdict(R, c, base):
    dv = (R[c] - R.ppr) ** 2 - (R[base] - R.ppr) ** 2; lo, hi, nm = rng_(dv, R); se = dv.groupby(R.season).mean(); bad = []
    print(f"\n{c} against {base}: squared error {dv.mean():+.4f} [95% {lo:+.4f}, {hi:+.4f}] ({nm} clusters), better in {(se < 0).sum()} of {len(se)} seasons | " + " ".join(f"{s} {v:+.3f}" for s, v in se.items()))
    for p in POS: m = R.position == p; l, h, _ = rng_(dv[m], R[m]); bad.append(l > 0); print(f"   {p} {dv[m].mean():+.3f} [{l:+.3f}, {h:+.3f}] n {m.sum()}", end="")
    a, b, n, la, lb = ss(R, c, base); bm = bmae(R, c) - bmae(R, base); print(f"\n   bias-matched miss {bm:+.4f}; start/sit {100 * a:.2f}% vs {100 * b:.2f}% ({n} pairs); bias {(R[c] - R.ppr).mean():+.2f} (was {(R[base] - R.ppr).mean():+.2f})")
    return dv, hi < 0, (se < 0).sum(), any(bad), bm <= 0, a >= b, lo > 0


if __name__ == "__main__" and not EARLY:
    R = pd.concat([models(S)(G[G.season == S]) for S in SEAS]).reset_index(drop=True); R.to_pickle(LAB + f"/wk_confirm{'_2026' if VETO else ''}.pkl") if not SHUF else None
    print(f"# Weekly projection with team context, {'2026 Weeks 1-15 (veto)' if VETO else 'walk-forward 2022-2025'}{' SHUFFLED' if SHUF else ''}: {len(R)} player-games Sleeper projected and who were on the field"); rep(R, ["inc", "sl", "live", "plain", "new"], base="live")
    v = verdict(R, "new", "live"); verdict(R, "new", "plain"); verdict(R, "new", "sl"); verdict(R, "new", "inc")
    i = pd.concat([pd.read_csv(f"{RAW_}/inj_{y}.csv", low_memory=False) for y in SEAS]); i = i[(i.report_status == "Questionable") & i.position.isin(["QB", "RB", "WR", "TE", "FB"])]; X = pd.read_pickle(LAB + "/xframe.pkl"); on = set(map(tuple, X[X.onfield][["player_id", "season", "week"]].values))
    i = i[[(a, b, c) not in on for a, b, c in zip(i.gsis_id, i.season, i.week)]]; late = set(zip(i.season, i.week, i.team.replace({"OAK": "LV", "LAR": "LA"}))); cl = pd.Series([(a, b, c) not in late for a, b, c in zip(R.season, R.week, R.team)], index=R.index)
    print(f"\nteam-weeks where no Questionable teammate sat out (n {cl.sum()}): {v[0][cl].mean():+.4f}; the others (n {(~cl).sum()}): {v[0][~cl].mean():+.4f}"); b = pd.cut(R.sl, [0, 3, 6, 10, 15, 40]); print("by Sleeper's number:", v[0].groupby(b).mean().round(3).to_dict()); print("weeks 1-4, 5-9, 10-14, 15+:", v[0].groupby(pd.cut(R.week, [0, 4, 9, 14, 18])).mean().round(3).tolist())
    m = (R.new - R.live).abs(); print(f"moves the live number by {m.mean():.2f} on average, 1+ point for {(m >= 1).mean():.1%}")
    if VETO: print("=> veto:", "2026 GOES AGAINST IT" if v[6] else "not vetoed")
    else: ok = [v[1], v[2] >= 3 and not v[3], v[4], v[5], v[0][cl].mean() < 0]; print("=> conditions", ok, "PASS" if all(ok) else "NO PASS")
elif __name__ == "__main__":
    # early-week numbers: every projected player's Sleeper number (and stat line) moved back by a real first-run-to-last-run move of a player at his position with a similar number, then every team sum made again
    import json; from datetime import datetime, timezone; from zoneinfo import ZoneInfo
    BAND = [0, 3, 6, 10, 15, 60]; g = pd.read_csv(RAW_ + "/games.csv", low_memory=False); g = g[(g.season == 2026) & (g.game_type == "REG")]; ET = ZoneInfo("America/New_York"); FIX = {"LAR": "LA"}; mv = []
    for w in (14, 15):
        ko = {}
        for r in g[g.week == w].itertuples(): ko[r.home_team] = ko[r.away_team] = datetime.strptime(f"{r.gameday} {r.gametime}", "%Y-%m-%d %H:%M").replace(tzinfo=ET).astimezone(timezone.utc)
        seen = {}
        for s in sorted(json.load(open(f"{os.environ['REPO']}/data/projlog/2026-w{w}.json"))["snaps"], key=lambda s: s["run"]):
            run = datetime.strptime(s["run"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
            for sid, v in s["p"].items():
                t = ko.get(FIX.get(v[5], v[5]))
                if t is not None and run < t and v[0] is not None and v[2]: seen.setdefault(sid, []).append((v[0], v[2], v[6]))
        mv += [(L[0][2], L[-1][0] - L[0][0], L[-1][1] - L[0][1], L[-1][1]) for L in seen.values() if len(L) > 1]
    M = pd.DataFrame(mv, columns=["position", "do", "ds", "s2"]); M = M[M.position.isin(POS)]; M["b"] = pd.cut(M.s2, BAND, labels=False); print(f"real moves, Weeks 14-15: {len(M)} players, Sleeper {M.ds.abs().mean():.2f} on average, ours {M.do.abs().mean():.2f}")
    P = {k: v[["ds", "do"]].values for k, v in M.groupby(["position", "b"])}; PP = {k: v[["ds", "do"]].values for k, v in M.groupby("position")}; S0 = feed(); S0["pos2"] = S0.spos.replace({"FB": "RB"}); out = []
    f = {S: models(S) for S in SEAS}
    for d_ in range(6):
        S = S0.copy(); b = pd.cut(S.sl, BAND, labels=False); dd = np.zeros((len(S), 2))
        for k, ix in S.groupby([S.pos2, b]).indices.items(): pool = P.get(k); pool = pool if pool is not None and len(pool) >= 10 else PP[k[0]]; dd[ix] = pool[rng.integers(0, len(pool), len(ix))]
        s1 = (S.sl.values - dd[:, 0]).clip(.05); r = np.where(S.sl > .3, np.clip(s1 / S.sl.clip(lower=.3), 0, 6), 1.0); S["sl"] = s1
        for c in SC: S[c] = S[c] * r
        X = G.drop(columns="sl").merge(S.assign(k_=r, do=dd[:, 1])[["season", "week", "sid", "sl", "k_", "do"]], on=["season", "week", "sid"], how="left"); X = X[X.sl.notna() & X.season.isin(SEAS)].copy()
        for c in LINE: X[c] = X[c] * X.k_
        X["oursf"] = np.where(X.has_ours > 0, (X.oursf - X.do).clip(lower=0), X.sl); X["gap"] = X.oursf - X.sl; X["inc"] = X.sl + X.w * X.gap; X = context(X, S)
        out += [f[y](X[X.season == y]).assign(draw=d_) for y in SEAS]
    R = pd.concat(out).reset_index(drop=True); print(f"# early-week numbers, 2022-2025, 6 draws: {len(R)} rows"); rep(R, ["inc", "sl", "live", "plain", "new"], base="live"); v = verdict(R, "new", "live"); verdict(R, "new", "sl"); print("=>", "HOLDS early in the week" if v[1] and v[2] >= 3 else "does not hold early in the week")
