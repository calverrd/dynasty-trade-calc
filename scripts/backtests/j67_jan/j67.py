#!/usr/bin/env python3
"""J67's January check (PLAN.md, filed with this file before any 2026 row is read). One candidate, one run.
usage: SL=... REPO=<main's checkout> RAW_DIR=... LAB_DIR=... [J67_DIR=~/proj_lab/j67] python3 j67.py MODE
  selftest  the rules and the guard on made-up results: every rule must be able to fail by itself, every hole in the data must stop the run
  ours      our own model with last_snap, walk-forward 2018-2026 -> J67_DIR/ls.pkl; scores nothing. Stops unless 2026 is final
  score     the check, once. Stops unless 2026 is final
  dry       score's own code on 2022-2025 only, all seen before, against r2_last2/out/run.txt; no verdict"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[1] if len(sys.argv) > 1 else ""; sys.path.insert(0, os.path.join(HERE, "..", "r2_last2")); sys.argv = [sys.argv[0]]
import run as R2                       # noqa: E402  r2_last2/run.py: number() (the page's form), and with it Fit, curve, ss, bmae, W25, TC, LINE, frame, load, K3, POS, LAB
from run import np, pd                 # noqa: E402
OUTD = os.path.expanduser(os.environ.get("J67_DIR", "~/proj_lab/j67")); SEEN, NEW = [2022, 2023, 2024, 2025], 2026; L = []; say = lambda t="": (MODE == "score" or print(t, flush=True), L.append(str(t)))      # score keeps its lines until the last one is worked out (season_final.tell)
SIZE = -.02          # rule 1: hand-set (NUMBERS N238). JANUARY_PROCESS section 14's yardstick 3 (a judgement, not tested), put on 2026 alone; PLAN.md, "Why these bars"
FLOOR = dict(ranks=.50, last_snap=.80, ours=.80, rows=9.)   # the guard, week by week (NUMBERS N239, hand-set between what a whole week has shown and a hole): share of rows with a rank, with last_snap, with our number; rows a team
FLOOR_POS = .50      # and each of the three shares within every position, since the ranks come one page a position (N239)
GAMES = 272          # the league's regular season since 2021 (17 games, 32 teams)
TM = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}


def rows():
    """r2_last2's rows with last_snap, 2026 kept whole (sk.rows() stops at Week 15, so its three joins are repeated here; dry checks them)"""
    G = R2.load(); G["player_id"] = G.player_id.astype(object); G = G.merge(pd.read_pickle(R2.LAB + "/tc_rows.pkl")[R2.K3 + R2.TC.NEW], on=R2.K3, how="left")
    E = pd.read_pickle(R2.LAB + "/ecr.pkl").dropna(subset=["player_id"])[["season", "week", "player_id", "pos", "ecr", "sd"]].rename(columns={"sd": "ecr_sd", "pos": "epos"}); E["player_id"] = E.player_id.astype(object)
    G = G.merge(E.drop_duplicates(R2.K3), on=R2.K3, how="left"); G.loc[G.epos != G.position, ["ecr", "ecr_sd"]] = np.nan
    d, T, X = R2.W25.last_snap(); G = G.merge(X[R2.K3 + ["last_snap"]].drop_duplicates(R2.K3), on=R2.K3, how="left").reset_index(drop=True); assert not G.duplicated(R2.K3).any(); return G, d, T, X


def games(): g = pd.read_csv(os.path.join(os.path.expanduser(os.environ["RAW_DIR"]), "games.csv"), low_memory=False); return g[(g.game_type == "REG")]


def holes(G, g, S=NEW):
    """What is missing from season S. Empty = it can be scored. Every team that played must have rows that week; every week must clear FLOOR. Not asked: ranks in Weeks 1 and 18 (no seen season had them), last_snap in Week 1 (there is no last game)"""
    g = g[g.season == S]; q = G[G.season == S]; out = []; tm = lambda s: s.replace(TM)
    if sorted(g.week.unique()) != list(range(1, 19)): out.append(f"the schedule has {g.week.nunique()} weeks, not 18")
    if len(g) != GAMES: out.append(f"{len(g)} games on the schedule, not {GAMES}")
    n = int((g.home_score.isna() | g.away_score.isna()).sum())
    if n: out.append(f"{n} games have no score")
    for w in range(1, 19):
        t = set(tm(pd.concat([g[g.week == w].home_team, g[g.week == w].away_team]))); miss = t - set(tm(q[q.week == w].team))
        if miss or not t: out.append(f"Week {w}: no rows for {len(miss)} of {len(t)} teams")
        else:
            z = q[q.week == w]; c = dict(rows=len(z) / len(t), ours=z.inpool.mean()); c.update({} if w == 1 else dict(last_snap=z.last_snap.notna().mean())); c.update({} if w in (1, 18) else dict(ranks=z.ecr.notna().mean()))
            out += [f"Week {w}: {k} {v:.2f}, under {FLOOR[k]:.2f}" for k, v in c.items() if not v >= FLOOR[k]]
            for p in R2.POS:   # a position with no rows at all gives nan, which is not >= anything: it stops too
                y = z[z.position == p]; c = dict(ours=y.inpool.mean()); c.update({} if w == 1 else dict(last_snap=y.last_snap.notna().mean())); c.update({} if w in (1, 18) else dict(ranks=y.ecr.notna().mean()))
                out += [f"Week {w}, {p}: {k} {v:.2f}, under {FLOOR_POS:.2f}" for k, v in c.items() if not v >= FLOOR_POS]
    if q.tm_sl.isna().mean() > max(G[G.season == s].tm_sl.isna().mean() for s in SEEN) + 1e-9: out.append("team context is missing on more rows than in any seen season")
    return out


def stop_unless_final(G):
    h = holes(G, games())
    if h: sys.exit("NOT RUN: 2026 is not whole.\n  " + "\n  ".join(h))


def ours(G, d, T, X):
    """our model with last_snap as an input, each season from the ones before; beside it the form without it must equal the stored number"""
    os.makedirs(OUTD, exist_ok=True); d2 = dict(d, F=d["F"] + ["last_snap"]); out = []
    for S in R2.OLD + SEEN + [NEW]:
        te = X[(X.season == S) & X.implied_team_total.notna()]; tr = T[T.season < S]; z = te[R2.K3].assign(ls=R2.predict_ppr(tr, te, d2)); out.append(z)
        if S in (R2.OLD[0], NEW): c = G[(G.season == S) & G.inpool].merge(te[R2.K3].assign(o=R2.predict_ppr(tr, te, d)), on=R2.K3); m = (c.o - c.ours).abs().max(); assert len(c) and m < 1e-6, (S, len(c), m)
        print(S, len(te), flush=True)
    pd.concat(out).to_pickle(OUTD + "/ls.pkl")


def numbers(G, F, Y, src):
    G = G.merge(pd.read_pickle(src)[R2.K3 + ["ls"]], on=R2.K3, how="left"); G = G[G.season <= max(Y)].reset_index(drop=True); assert not G.loc[G.inpool, "ls"].isna().any(), "a player of ours has no last_snap number"
    H = G.copy(); H["oursf"] = np.where(H.inpool, H.ls, H.sl); H["gap"] = H.oursf - H.sl; H["inc"] = H.sl + H.w * H.gap; out = []
    for S in Y: out.append(G[G.season == S].assign(live_n=R2.number(G, S, F, []), ls_n=R2.number(H, S, F, ["last_snap"]))); print(S, flush=True)
    return pd.concat(out).reset_index(drop=True)


def figures(R, fresh):
    dv = (R.ls_n - R.ppr) ** 2 - (R.live_n - R.ppr) ** 2; assert (np.abs(R.ls_n - R.live_n) > 1e-9).mean() > .5, "last_snap moves too few rows"; f = R.season == fresh; r = lambda m: (dv[m].mean(),) + R2.W25.rng_(dv[m], R[m])[:2]; a, b, k, _, _ = R2.ss(R, "ls_n", "live_n")
    return dict(all=r(f | True), fresh=r(f), seen=r(~f), late=r(f & (R.week >= 16)), pos={p: r(R.position == p) for p in R2.POS}, by=dv.groupby(R.season).mean().to_dict(), bm=R2.bmae(R, "ls_n") - R2.bmae(R, "live_n"), ss=(a, b, k), n=(len(R), int(f.sum())))


def verdict(z):
    return {"1 2026 by itself, at least 0.02 lower": z["fresh"][0] <= SIZE, "2 all five seasons, range wholly below 0": z["all"][2] < 0,
            "3 no position worse with its range wholly above 0": not any(v[1] > 0 for v in z["pos"].values()), "4 bias-matched miss not higher, start / sit pairs not lower": z["bm"] <= 0 and z["ss"][0] >= z["ss"][1]}


def show(z, fresh):
    t = lambda v: f"{v[0]:+.4f} [95% {v[1]:+.4f}, {v[2]:+.4f}]"; a, b, k = z["ss"]
    say(f"last_snap against the page's number, squared error (point differences; ranges by bootstrap)\n   all {len(z['by'])} seasons {t(z['all'])} | {fresh} alone {t(z['fresh'])} | the seasons before it {t(z['seen'])}\n   {fresh} Weeks 16-18, report only {t(z['late'])}")
    say("   " + " ".join(f"{y} {x:+.3f}" for y, x in z["by"].items()) + "\n   " + "  ".join(f"{p} {t(v)}" for p, v in z["pos"].items())); say(f"   bias-matched miss {z['bm']:+.4f}; start / sit {100 * a:.2f}% vs {100 * b:.2f}% ({k} pairs)")


def selftest():
    good = dict(all=(-.02, -.03, -.005), fresh=(-.03, -.06, 0.), pos={p: (-.01, -.05, .03) for p in R2.POS}, bm=-.001, ss=(.58, .57, 9)); assert all(verdict(good).values())
    bad = [dict(fresh=(-.0199, -.05, .01)), dict(all=(-.01, -.03, .0001)), dict(pos=dict(good["pos"], TE=(.04, .01, .07))), dict(bm=.0001), dict(ss=(.569, .57, 9))]
    for want, b in zip((0, 1, 2, 3, 3), bad): v = list(verdict(dict(good, **b)).values()); assert [i for i, x in enumerate(v) if not x] == [want], (b, v)
    T = [f"T{i:02d}" for i in range(32)]; g = pd.DataFrame([(s, w, T[i], T[i + 16], 20., 17.) for s in SEEN + [NEW] for w in range(1, 19) for i in range(16 if w in (1, 18) else 15)], columns=["season", "week", "home_team", "away_team", "home_score", "away_score"])
    G = pd.concat([g[["season", "week", c]].rename(columns={c: "team"}) for c in ("home_team", "away_team")]).assign(ecr=1., tm_sl=1., last_snap=.5, inpool=True); G = pd.concat([G.assign(k=i, position=("QB", "RB", "WR", "WR", "TE")[i // 2]) for i in range(10)], ignore_index=True); assert holes(G, g) == []; assert holes(G.assign(ecr=G.ecr.where(~G.week.isin([1, 18])), last_snap=G.last_snap.where(G.week > 1)), g) == []; n = G.season == NEW; at = lambda *w: n & G.week.isin(w)
    for lab, a, b in (("a game with no score", G, g.assign(home_score=g.home_score.where(~((g.season == NEW) & (g.week == 18) & (g.home_team == "T00"))))), ("Sleeper's file cut at Week 15", G[~(n & (G.week > 15))], g), ("one team's rows gone", G[~(n & (G.week == 9) & (G.team == "T07"))], g),
                      ("no Week 18 on the schedule", G, g[~((g.season == NEW) & (g.week == 18))]), ("the ranks missing", G.assign(ecr=G.ecr.where(~n)), g), ("the team inputs missing", G.assign(tm_sl=G.tm_sl.where(~at(3))), g),
                      ("the ranks missing in Week 17 alone", G.assign(ecr=G.ecr.where(~at(17))), g), ("last_snap blank in Weeks 16-18", G.assign(last_snap=G.last_snap.where(~at(16, 17, 18))), g), ("no number of ours in Week 18", G.assign(inpool=G.inpool & ~at(18)), g),
                      ("half of every team's rows gone in Week 16", G[~(at(16) & (G.k % 2 == 0))], g), ("the TE ranks alone missing in Week 9", G.assign(ecr=G.ecr.where(~(at(9) & (G.position == "TE")))), g), ("QBs' last_snap alone blank in Week 5", G.assign(last_snap=G.last_snap.where(~(at(5) & (G.position == "QB")))), g), ("one game off the schedule", G, g[~((g.season == NEW) & (g.week == 18) & (g.home_team == "T00"))])): h = holes(a, b); assert h, lab; print(f"stops on {lab}: {h[0]}")
    print("selftest passed: each rule fails by itself, 13 of 13 holes stop the run")


def main():
    if MODE == "selftest": return selftest()
    G, d, T, X = rows(); F = list(d["F"])
    if MODE == "dry":
        h = holes(G, games(), 2025); assert not h, h; q = lambda *w: (G.season == 2025) & G.week.isin(w)
        for lab, Z in (("ranks gone in Week 17", G.assign(ecr=G.ecr.where(~q(17)))), ("last_snap blank in Weeks 16-18", G.assign(last_snap=G.last_snap.where(~q(16, 17, 18)))), ("no number of ours in Week 18", G.assign(inpool=G.inpool & ~q(18))), ("TE ranks gone in every week", G.assign(ecr=G.ecr.where(~((G.season == 2025) & (G.position == "TE"))))), ("QBs' last_snap blank in Week 9", G.assign(last_snap=G.last_snap.where(~(q(9) & (G.position == "QB"))))), ("every other row gone in Weeks 16-18", G[~(q(16, 17, 18) & (G.index % 2 == 0))])): h = holes(Z, games(), 2025); assert h, lab; print(f"2025 with {lab}: stops, {h[0]}")
        print("2025 counts as whole; 2026 today:", len(holes(G, games())), "holes"); src = os.path.expanduser("~/proj_lab/r2/ls.pkl"); src = OUTD + "/ls.pkl" if os.path.exists(OUTD + "/ls.pkl") else src
        R = numbers(G, F, SEEN, src); z = figures(R, 2025); show(z, 2025); assert len(R) == 23144 and round(z["all"][0], 4) == -.0123, "not r2_last2/out/run.txt's 2022-2025 figure"; print("equals r2_last2's -0.0123 on 23,144 player-games. DRY RUN: all of it seen before, no verdict"); open(os.path.join(HERE, "out", "dry.txt"), "w").write("# DRY RUN on 2022-2025, all seen before; not a verdict; full PPR, the page's form\n" + "\n".join(L) + "\n"); return
    stop_unless_final(G)
    if MODE == "ours": return ours(G, d, T, X)
    out = os.path.join(HERE, "out", "run.txt"); assert not os.path.exists(out), "it has been run: one run only"
    R = numbers(G, F, SEEN + [NEW], OUTD + "/ls.pkl"); z = figures(R, NEW)
    say(f"# J67 last_snap, January check; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; {z['n'][0]} player-games Sleeper projected and who were on the field, 2022-2026 (5 seasons, walk-forward, ranks in), {z['n'][1]} of them 2026 Weeks 1-18; full PPR"); show(z, NEW); v = verdict(z)
    for k, o in v.items(): say(f"rule {k}: {'holds' if o else 'FAILS'}")
    say("=> " + ("J67 PASSES: into the refit" if all(v.values()) else "J67 is closed")); sys.path.insert(0, os.path.join(HERE, "..")); from season_final import tell; tell(out, L)


if __name__ == "__main__": main() if MODE in ("selftest", "ours", "score", "dry") else sys.exit(__doc__)
