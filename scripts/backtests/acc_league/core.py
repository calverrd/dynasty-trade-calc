"""J98, test 4: do added-up odds ("Young Core", the Trade Calc's "expected hits") match real hits? PLAN.md has the rules.
  python core.py MAIN RAW PRICES.csv --luck SEED | --plant SEED | --real
MAIN: a checkout of origin/main (304e74c7): the page's odds files and build_pick_odds.py, which is run as it is. RAW: ~/draft_lab/raw. PRICES.csv: J74's startup prices by summer."""
import contextlib, io, json, os, runpy, subprocess, sys, tempfile
import numpy as np, pandas as pd
from scipy.stats import rankdata, t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); K = 8; DEALS = 200; TEAMS = 12; TAG = .3; CLOSE = .15; FLIP = .05; out_ = []      # DEALS a summer; TAG: the page names an edge from 0.3 hits; CLOSE, FLIP: PLAN.md's lines (judgement)
SUMMERS, PRICED = range(2012, 2023), range(2015, 2023)      # summer y: rookies of class y, second-year men of class y - 1. Startup prices are real from 2015
def say(s=""): print(s); out_.append(s)


def load(MAIN, RAW, PRICES):
    old = sys.argv; f = os.path.join(tempfile.mkdtemp(), "p.json"); sys.argv = ["build_pick_odds.py", RAW, f]
    with contextlib.redirect_stdout(io.StringIO()): B = runpy.run_path(f"{MAIN}/scripts/build_pick_odds.py")
    sys.argv = old; live, mine = json.load(open(f"{MAIN}/data/pick-odds.json")), json.load(open(f)); same = live["sf"] == mine["sf"] and live["oneQb"] == mine["oneQb"]; HIT = B["HIT"]
    w = pd.concat([pd.read_csv(f"{RAW}/stats_player_week_{y}.csv", usecols=["player_id", "season", "season_type", "week", "fantasy_points_ppr", "receptions", "passing_tds"], low_memory=False) for y in range(2011, 2026)]); w = w[w.season_type == "REG"].fillna(0); w["tep"], w["qb6"] = w.fantasy_points_ppr + .5 * w.receptions, w.fantasy_points_ppr + 2 * w.passing_tds
    s = w.groupby(["player_id", "season"]).agg(gp=("week", "count"), ppr=("fantasy_points_ppr", "sum"), tep=("tep", "sum"), qb6=("qb6", "sum")).reset_index(); s = s[s.gp >= 8]; P = {(g, y): (a / n, b / n, c / n) for g, y, n, a, b, c in zip(s.player_id, s.season, s.gp, s.ppr, s.tep, s.qb6)}      # the builder's own sums, from 2011 (it reads from 2015)
    b = B["ss"]; assert len(b) == (s.season >= 2015).sum() and all(abs(P[(g, y)][0] - q / n) < 1e-6 for g, y, n, q in zip(b.player_id, b.season, b.gp, b.ppr)), "not the builder's seasons"; col = dict(QB=2, RB=0, WR=0, TE=1)
    def hit(g, p, a, b): return float(any(P.get((g, y), (0, 0, 0))[col[p]] >= HIT[p] for y in range(a, b + 1)))      # a season of 8+ games at the mark, seasons a to b
    d = pd.read_csv(f"{RAW}/draft_picks.csv", low_memory=False); gid = {(int(a), int(b)): g for a, b, g in zip(d.season, d.pick, d.gsis_id) if isinstance(g, str)}; R = []
    y2 = {(p, x["yr"], x["pk"]): x for p, v in json.load(open(f"{MAIN}/data/rookie-y2.json"))["pos"].items() for x in v["players"] if x["yr"] <= 2022}
    for p, o in (("WR", "p14"), ("RB", "ph"), ("TE", "ph"), ("QB", "ph")):
        q = json.load(open(f"{MAIN}/data/predraft-{p.lower()}.json")); F = {k: i for i, k in enumerate(q["fields"])}
        for r in q["rows"]:
            if not 2011 <= (r[F["yr"]] or 0) <= 2022 or not r[F["oof"]] or r[F["pk"]] is None: continue      # classes 2011-2022, odds from fits that never saw the class
            y, g = r[F["yr"]], gid.get((r[F["yr"]], r[F["pk"]]))
            if not g: continue
            e = y2.get((p, y, r[F["pk"]])); end = min(y + 2, 2025) if p == "QB" else 2025
            R.append(dict(pos=p, yr=y, gid=g, pre=r[F[o]] / 100, h_any=hit(g, p, y, end), h3=hit(g, p, y, y + 2), h1=hit(g, p, y, y), h23=hit(g, p, y + 1, y + 2), y2=None if e is None or e["now"] is None else e["now"] / 100))
    D = pd.DataFrame(R); pr = pd.read_csv(PRICES); pr = pr[pr.yr <= 2022]; price = {(a, b): (u, v) for a, b, u, v in zip(pr.id, pr.yr, pr.v1, pr.v2)}; z = d[d.season.between(2011, 2022) & d.position.isin(list(HIT))][["season", "pick", "position", "gsis_id"]].rename(columns={"gsis_id": "gid"}); o = B["order"](z, 0)
    picks = [dict(yr=int(a), rk=int(b), h_any=hit(g, p, a, 2025), h3=hit(g, p, a, a + 2)) for a, b, g, p in zip(o.season, o.rk, o.gid, o.position)]; return D, price, pd.DataFrame(picks), live["sf"], same


def pool(D, price):
    """a summer's young men a real roster could hold: on that summer's startup list. The number the page would show (a rookie: his pre-draft odds; a second-year man: his Year 2-3 odds, or 100 if his rookie season was a hit) and whether it came true on that number's own clock"""
    r = []
    for y in SUMMERS:
        for x in D[(D.yr == y) | (D.yr == y - 1)].itertuples():
            v = price.get((x.gid, y))
            if v is None: continue
            if x.yr == y: k, p, h = "rookie", x.pre, x.h_any
            elif x.h1: k, p, h = "already hit", 1., 1.
            elif x.y2 == x.y2 and x.y2 is not None: k, p, h = "second year", x.y2, x.h23
            else: k, p, h = "second year, pre-draft odds", x.pre, x.h_any
            r.append(dict(y=y, yr=x.yr, gid=x.gid, pos=x.pos, kind=k, p=p, h=h, h3=x.h3, v1=v[0], v2=v[1]))
    return pd.DataFrame(r)


def deal(Q, g):
    """twelve groups of 3 to 8 men from one summer, nobody twice"""
    n = g.integers(3, 9, TEAMS); q = g.permutation(len(Q)); n = np.minimum(n, max(3, len(Q) // TEAMS)) if n.sum() > len(Q) else n; c = np.r_[0, np.cumsum(n)]; return [q[a:b] for a, b in zip(c, c[1:])]
def rho(a, b): a, b = rankdata(a), rankdata(b); return float(np.corrcoef(a, b)[0, 1]) if a.std() and b.std() else 0.


def groups(Q, g):
    r = []
    for y, q in Q.groupby("y"):
        p, h, v1, v2 = (q[c].values for c in ("p", "h", "v1", "v2"))
        for _ in range(DEALS):
            t = deal(q, g); s, z, a, b = (np.array([x[i].sum() for i in t]) for x in (p, h, v1, v2)); n = np.array([len(i) for i in t]); top = np.argsort(-s)[:2]; r.append(dict(y=y, said=s.sum(), got=z.sum(), tsaid=s[top].sum(), tgot=z[top].sum(), odds=rho(s, z), price=rho(b, z), price1=rho(a, z), count=rho(n, z), size=n.mean(), off=np.abs(s - z).mean()))
    return pd.DataFrame(r)


def ratio(G, a, b, g):
    """hits per hit promised, and its 90% range over summers"""
    s = G.groupby("y")[[a, b]].sum().values; i = g.integers(0, len(s), (10000, len(s))); z = s[i, 1].sum(1) / s[i, 0].sum(1); return s[:, 1].sum() / s[:, 0].sum(), *np.percentile(z, [5, 95])


def clocks(Q, PK, sf, D, g, kf):
    """random trades of picks, rookies and second-year men: the page's sum against the same assets all counted to the end of Year 3"""
    f3 = lambda r: next((x[2] / 100 for x in sf if x[0] <= r <= x[1]), 0); r = []
    for y in SUMMERS:
        q = Q[(Q.y == y)]; k = PK[(PK.yr == y) & (PK.rk <= 48)]; A = [(p, p * kf[c], h) for p, c, h in zip(q.p, q.kind, q.h3)]; B = [(f3(a), f3(a) * kf["pick"], h) for a, h in zip(k.rk, k.h3)]
        for _ in range(2000):
            z = [[(B if g.random() < .4 else A) for _ in range(g.integers(1, 4))] for _ in range(2)]; s = [np.array([w[g.integers(len(w))] for w in x]).sum(0) for x in z]; d = s[0] - s[1]; r.append((y, d[0], d[1], d[2], len(z[0]) - len(z[1])))
    return np.array(r)


def main():
    a = sys.argv[1:]; mode = a[3][2:]; seed = int(a[4]) if len(a) > 4 else 0; assert mode in ("luck", "plant", "real"); f = os.path.join(HERE, "out", "core.txt"); git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True).stdout.strip()
    if mode == "real" and (os.path.exists(f) or git("status", "--porcelain", "--", ".")): sys.exit("the real run is made once, from committed code")
    D, price, PK, sf, same = load(*a[:3]); assert D.yr.max() <= 2022 and PK.yr.max() <= 2022; Q = pool(D, price); g = np.random.default_rng(980 + seed)
    if mode != "real":      # no real result is used: luck = every man of a kind has his kind's average chance; plant = his own
        Q["h"] = (g.random(len(Q)) < (Q.p if mode == "plant" else Q.groupby("kind").p.transform("mean"))).astype(float); Q["h3"] = Q.h * (g.random(len(Q)) < .7); PK["h_any"] = 1. * (g.random(len(PK)) < .3); PK["h3"] = PK.h_any * (g.random(len(PK)) < .7)
    say(f"J98 test 4, commit {git('log', '-1', '--format=%h')}; {dict(luck='MADE-UP RESULTS: every man of a kind has the same chance', plant='RESULTS DRAWN FROM THE ODDS', real='real')[mode]}; classes 2011-2022, summers {min(SUMMERS)}-{max(SUMMERS)}; {len(Q)} rows of {Q.gid.nunique()} men; the page's pick table rebuilt: {'the same' if same else 'NOT THE SAME'}")
    for k, q in Q.groupby("kind"): say(f"  {k}: {len(q)}, said {q.p.sum():.1f}, came true {q.h.sum():.0f}")
    G = groups(Q, g); a1, a2 = ratio(G, "said", "got", g), ratio(G, "tsaid", "tgot", g); u = G[G.y >= 2015]; say(f"  {len(G) * TEAMS:,} groups of {G['size'].mean():.1f} men on average: hits per hit promised {a1[0]:.2f} [90% {a1[1]:.2f}, {a1[2]:.2f}]; the two highest sums of each twelve {a2[0]:.2f} [{a2[1]:.2f}, {a2[2]:.2f}] (promised {G.tsaid.mean() / 2:.2f} each, got {G.tgot.mean() / 2:.2f}); a group's sum is off by {G.off.mean():.2f} hits on average; by summer {', '.join(f'{y} {q.got.sum() / q.said.sum():.2f}' for y, q in G.groupby('y'))}")
    N = Q[Q.kind != "already hit"].reset_index(drop=True); H = groups(N, g); b1, b2 = ratio(H, "said", "got", g), ratio(H, "tsaid", "tgot", g); say(f"  without the men who had already hit: {b1[0]:.2f} [{b1[1]:.2f}, {b1[2]:.2f}]; the two highest sums {b2[0]:.2f} [{b2[1]:.2f}, {b2[2]:.2f}]")
    ok = all(abs(x[0] - 1) <= CLOSE and x[1] <= 1 <= x[2] for x in (a1, a2)); say(f"LOOK the sum comes true: {'PASSES' if ok else 'DOES NOT PASS'} (within {CLOSE:.0%} and a range that includes 1, all groups and the top two)")
    s = u.groupby("y")[["odds", "price", "price1", "count"]].mean(); d = s.odds - s.price; n, m, se = len(d), d.mean(), d.std(ddof=1) / len(d) ** .5; lo = m - T_.ppf(1 - .05 / K, n - 1) * se; w = lo > 0 and (d > 0).sum() >= 6
    say(f"LOOK the sum over price, summers 2015-2022: rank match with hits inside a dozen, odds {s.odds.mean():.3f}, superflex price {s.price.mean():.3f}, 1QB price {s.price1.mean():.3f}, head count {s['count'].mean():.3f}; odds less price {m:+.3f} [90% {m - T_.ppf(.95, n - 1) * se:+.3f}, {m + T_.ppf(.95, n - 1) * se:+.3f}], strict low end {lo:+.3f}, {(d > 0).sum()} of {n} summers => {'PASSES' if w else 'NOT SHOWN'}")
    kf = {k: q.h3[q.h == 1].mean() if len(q[q.h == 1]) else 1. for k, q in Q.groupby("kind")}; kf["already hit"] = kf["second year"] = 1.; z = PK[PK.rk <= 48]; kf["pick"] = z.h3[z.h_any == 1].mean(); say("CLOCKS, the share of a kind's hits that had come by the end of Year 3: " + ", ".join(f"{k} {v:.0%}" for k, v in kf.items()))
    C = clocks(Q, PK, sf, D, g, kf); big = np.abs(C[:, 1]) >= TAG; flip = (np.sign(np.round(C[:, 1], 9)) != np.sign(np.round(C[:, 2], 9))); say(f"  {len(C):,} made-up trades of one to three pieces a side; the page names a leader (0.3 hits or more) in {big.mean():.0%}; on one clock the leader changes in {flip[big].mean():.1%} of those and {flip[~big].mean():.1%} of the closer ones => the mix {'MATTERS' if flip[big].mean() > FLIP else 'does not matter much'} (line {FLIP:.0%})")
    e = C[big & (C[:, 3] != 0)]; right = lambda j: np.mean(np.sign(e[:, j]) == np.sign(e[:, 3])); say(f"  where the page names a leader and one side did get more hits by Year 3 ({len(e):,}): the page's sum had it {right(1):.0%}, one clock {right(2):.0%}, more pieces {np.mean(np.sign(e[:, 4]) == np.sign(e[:, 3])) / max(np.mean(e[:, 4] != 0), 1e-9):.0%} (of those with unequal counts)")
    if mode == "real": open(f, "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
