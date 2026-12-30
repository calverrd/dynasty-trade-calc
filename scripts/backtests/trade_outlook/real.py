"""J76. Real dynasty trades of 2020-2023: which side scored more later, and how big is the bonus real people put on the best man? PLAN4.md has the forms and the rules.
  python real.py prep RAW TRADE_LAB                -> TRADE_LAB/real_in.json for edges.mjs (prices only, no result)
  python real.py stud RAW TRADE_LAB                -> out/stud.txt (prices only, no result)
  python real.py score RAW TRADE_LAB [--shuffle]   -> out/real.txt, out/real.json. --shuffle deals results as lab.py does (nothing is written)"""
import datetime, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from team import J  # noqa: E402  J73's lab
import picks as P  # noqa: E402

YEARS = (2020, 2021, 2022, 2023); WINDOW = ((6, 15), (10, 15)); DRAWS = 3000; out_ = []      # N274: the price list is each summer's start, so only trades from mid-June to mid-October are priced by it
def say(s=""): print(s, flush=True); out_.append(s)
# the price list a league trades at, as the page picks it: superflex, or 20 starting quarterbacks and more (useSfValues)
def kind(g): return ("2" if g["sf"] or g["teams"] * g["spots"].count("QB") >= 20 else "1") + ("T" if g["tep"] >= .75 else "t" if g["tep"] >= .25 else "")


def setting(g):
    """a league's own lineup and scoring as J65 writes them. Kickers, defenses and defensive players are left out"""
    c = {x: g["spots"].count(x) for x in set(g["spots"])}; n = lambda *x: sum(c.get(q, 0) for q in x); sf = n("SUPER_FLEX") + max(0, n("QB") - 1)
    return J.J65.L(g["teams"], n("RB"), n("WR"), n("FLEX", "WRRB_FLEX", "REC_FLEX"), sf, rec=float(g["rec"] or 0), tep=float(g["tep"] or 0), ptd=float(g["ptd"] or 4)), n("TE")


def trades(raw, lab):
    """the real two-team trades this can price: every man on that summer's list, picks one or two drafts out of a class that has finished what is read of it (none after 2023), no waiver money"""
    d = pd.read_csv(f"{lab}/prices.csv"); at = {(i, y): r for r, (i, y) in enumerate(zip(d.id, d.yr))}; q = pd.read_csv(f"{raw}/db_playerids.csv", usecols=["sleeper_id", "gsis_id", "position"], low_memory=False); S = {str(int(a)): g for a, g in zip(q.sleeper_id, q.gsis_id) if a == a and isinstance(g, str)}; out, why = [], {}
    for g in json.load(open(f"{lab}/trades.json"))["seasons"]:
        g["sf"] = "SUPER_FLEX" in g["spots"] or g["spots"].count("QB") > 1; l, te = setting(g); y = g["season"]
        for t in g["trades"]:
            dt = datetime.datetime.fromtimestamp(t["t"], datetime.timezone.utc); no = lambda s: why.__setitem__(s, why.get(s, 0) + 1)
            if dt.year != y or not WINDOW[0] <= (dt.month, dt.day) <= WINDOW[1]: no("outside mid-June to mid-October"); continue
            if len(t["sides"]) != 2 or any(s["faab"] for s in t["sides"]): no("three teams or waiver money"); continue
            if te != 1 or l["teams"] < 8: no("a league without one tight end spot, or under 8 teams"); continue
            men, pk, bad = [], [], ""
            for s in t["sides"]:
                m = [at.get((S.get(x), y)) for x in s["players"]]; p = [(q_[0] - y, q_[1], q_[2], S.get(q_[3]) if q_[3] else None) for q_ in s["picks"]]
                if any(x is None for x in m): bad = bad or "a man not on the summer's price list"
                if any(o not in (1, 2) or y + o > 2023 or not 1 <= r <= 4 for o, r, *_ in p): bad = bad or "a pick of a class after 2023, of this year's or past round 4"
                men.append(m); pk.append(p)
            if not bad and any(not m and not p for m, p in zip(men, pk)): bad = "a side with nothing"
            if bad: no(bad); continue
            out.append(dict(lg=g["lg"], y=y, l=l, sf=int(g["sf"]), kind=kind(g), men=men, picks=pk))
    return d, out, why


def prep(raw, lab):
    d, T, why = trades(raw, lab); top = {(y, k): float(d.loc[d.yr == y, f"v{k}"].max()) for y in YEARS for k in ("1", "1t", "1T", "2", "2t", "2T")}
    side = lambda t, i: [[float(d.at[r, f"v{t['kind']}"]), d.at[r, "pos"], float(d.at[r, "age"])] for r in t["men"][i]] + [[p[0], p[1]] for p in t["picks"][i]]
    json.dump([dict(sf=int(t["kind"][0] == "2"), teams=t["l"]["teams"], top=top[(t["y"], t["kind"])], a=side(t, 0), b=side(t, 1)) for t in T], open(f"{lab}/real_in.json", "w")); print(f"{len(T)} trades from {len({t['lg'] for t in T})} leagues; left out: {why}")


def stud(raw, lab):
    """prices only: at which strength of the adjustment do real uneven trades come out even?"""
    _, T, why = trades(raw, lab); E = json.load(open(f"{lab}/real_edges.json")); assert len(E) == len(T); K = np.arange(16) / 10; n = np.array([[len(t["men"][i]) + len(t["picks"][i]) for i in (0, 1)] for t in T]); G = np.array([e[0] for e in E]); few = np.where(n[:, 0] < n[:, 1], 1, -1); G = G * few[:, None]; y = np.array([t["y"] for t in T]); tm = np.array([t["l"]["teams"] for t in T]); sf = np.array([t["sf"] for t in T]); lg = np.array([t["lg"] for t in T]); u = n[:, 0] != n[:, 1]; pk = np.array([bool(t["picks"][0] or t["picks"][1]) for t in T])
    best = lambda h: float(K[np.argmin(np.median(np.abs(G[h]), 0))]); r = np.random.default_rng(76); ids = np.unique(lg)
    say(f"THE BONUS FOR THE BEST MAN, prices only: {u.sum()} real trades of unequal numbers, {YEARS[0]}-{YEARS[-1]}, {len(np.unique(lg[u]))} leagues. + = the side with fewer pieces got more. The page starts KeepTradeCut's adjustment at 1.0 (P15)")
    for name, h in [("all", u), ("players only", u & ~pk), ("with picks", u & pk), ("8 or 10 teams", u & (tm <= 10)), ("12 teams", u & (tm == 12)), ("14 teams and more", u & (tm >= 14)), ("superflex", u & (sf == 1)), ("one QB", u & (sf == 0)), ("1 for 2", u & (n.min(1) == 1) & (n.max(1) == 2)), ("1 for 3 or more", u & (n.min(1) == 1) & (n.max(1) >= 3)), ("others", u & (n.min(1) > 1))]:
        if h.sum() < 30: say(f"  {name}: {h.sum()} trades, too few"); continue
        by = {i: np.flatnonzero(h & (lg == i)) for i in np.unique(lg[h])}; ks = list(by); b = [best(np.concatenate([by[ks[j]] for j in r.integers(0, len(ks), len(ks))])) for _ in range(400)]
        say(f"  {name}: {h.sum()} trades; middle gap (either way) at 0 / 0.5 / 1.0 / 1.5: " + " / ".join(f"{np.median(np.abs(G[h][:, i])):.1f}%" for i in (0, 5, 10, 15)) + "; who got more, middle trade: " + " / ".join(f"{np.median(G[h][:, i]):+.1f}%" for i in (0, 5, 10, 15)) + f"; evenest at {best(h):.1f} [90% {np.percentile(b, 5):.1f} to {np.percentile(b, 95):.1f}]")
    q = u & ~pk; w = [(z, best(q & (y != z)), np.median(np.abs(G[q & (y == z)]), 0)) for z in YEARS]; say(f"  RULE, the {int(q.sum())} trades of players only: the strength that made the other three seasons' trades evenest against 1.0, middle gap in the season left out: " + ", ".join(f"{z} {k:.1f}: {m[int(round(k * 10))]:.1f}% against {m[10]:.1f}%" for z, k, m in w) + f" => {'PASSES' if sum(m[int(round(k * 10))] < m[10] - 1e-9 for _, k, m in w) >= 3 and np.mean([m[10] - m[int(round(k * 10))] for _, k, m in w]) >= .5 else 'the page keeps 1.0'}")
    open(os.path.join(HERE, "out", "stud.txt"), "w").write("\n".join(out_) + "\n")


def grade(a):
    """the trades of some league settings: our read and the real result, points in seasons two and three (and today's this-season read, this season)"""
    raw, lab, shuffle, G = a; S = J.Seasons(raw); d = J.table(raw, lab); d["_"] = 0; out = []; pos, yr = d.pos.values, d.yr.values; rng = lambda: np.random.default_rng(73); m0 = {}; ids = d.id.values
    for (lk, kd), ix in G:
        l = dict(lk); d["p"], d["v"] = d[f"p{kd}"], d[f"v{kd}"]; Y, rate, gm = J.outcomes(S, d, l)
        if shuffle:
            r = rng()
            for y in np.unique(yr):
                for p in J.POS: h = np.flatnonzero((yr == y) & (pos == p)); h = h[np.argsort(d.p1.values[h])]; q = np.concatenate([r.permutation(h[i:i + 8]) for i in range(0, len(h), 8)]); Y = {f: (lambda w: (w.__setitem__(h, v[q]), w)[1])(v.copy()) for f, v in Y.items()}
        X, X1 = J.design(d, P.FORM, rate, gm), J.design(d, ["F1"], rate, gm); cy, pl, y1, y2, _ = P.rookies(S, l, "sf" if kd[0] == "2" else "1qb", raw, shuffle); s, R = S.seasons(l), S.replacement(l); W = {(i, y): max(0., (a_ - R[(p, y)]) * g) for i, y, p, a_, g in zip(s.player_id, s.season, s.position, s.ppg, s.g)}; T = l["teams"]; fit, cur, spot = {}, {}, {}
        for i, t in ix:
            y = t["y"]
            if y not in fit:
                past = [z for z in J.YEARS if z <= y - 3]; fit[y] = [np.nan_to_num(J.fitted(x, Y["long"], yr, pos, z, [y])) for x, z in ((X, past), (X, [z for z in J.YEARS if z != y]), (X1, past))]; late = [c for c in P.CLASSES if c > y - 2]; cur[y] = {1: P.curve(cy, pl, y1 + y2, late), 2: P.curve(cy, pl, y1, late)}      # the read a reader had that day: only summers whose seasons were over. Beside it: J73's way, every summer but this one; and the price at a position alone
                at = lambda z: (yr == z) & (d.p.values > J.SPOT[0] * T) & (d.p.values <= J.SPOT[1] * T); f = {z: float(Y["long"][at(z)].mean()) if at(z).sum() >= 10 else 0. for z in J.YEARS}; spot[y] = (f[y], float(np.mean([f[z] for z in past])))
            def rnd(v, r): a_ = (r - 1) * T; return float(np.mean(v[a_:a_ + T])) if a_ < len(v) else 0.
            ex, re = [], []
            for m, p in zip(t["men"], t["picks"]):
                ex.append([sum(q[r] for r in m) + sum(rnd(cur[y][o], r) for o, r, *_ in p) for q in fit[y]]); v = sum(Y["long"][r] for r in m)
                for o, r, _, who in p: v += rnd(cur[y][o], r) if who is None or shuffle else W.get((who, y + 1), 0.) + W.get((who, y + 2), 0.)      # the man really taken with it, in the trade's seasons two and three; a pick we can't follow counts as our read of it, so it favours nobody
                re.append(v)
            n = [len(m) + len(p) for m, p in zip(t["men"], t["picks"])]
            for j in (0, 1): k = max(n[1 - j] - n[j], 0); re[j] += k * spot[y][0]; ex[j] = [e + k * spot[y][1] for e in ex[j]]
            out.append((i, *[ex[0][q] - ex[1][q] for q in range(3)], *re))
    return out


def judge(T, E, V, picks=False):
    h = [i for i, t in enumerate(T) if bool(t["picks"][0] or t["picks"][1]) == picks]; T, E, V = [T[i] for i in h], [E[i] for i in h], V[h]
    y = np.array([t["y"] for t in T]); lg = np.array([t["lg"] for t in T]); sf = np.array([t["sf"] for t in T]); two = np.array([e[1] for e in E]); now = np.array([e[0][10] for e in E]); ex, re = V[:, 1], V[:, 4] - V[:, 5]; c = 100 / V[:, 4:6].mean(); eq = np.array([len(t["men"][0]) + len(t["picks"][0]) == len(t["men"][1]) + len(t["picks"][1]) for t in T]); near = np.abs(now) <= 10
    N, O, M = c * np.sign(ex) * re, c * np.sign(two) * re, c * np.sign(now) * re; N2, N1 = c * np.sign(V[:, 2]) * re, c * np.sign(V[:, 3]) * re; D = N - O; r = np.random.default_rng(760); ids, inv = np.unique(lg, return_inverse=True); s = np.bincount(inv, D); k = np.bincount(inv); dr = [(lambda j: s[j].sum() / k[j].sum())(r.integers(0, len(ids), len(ids))) for _ in range(DRAWS)]; lo = float(np.percentile(dr, 5)); by = [D[y == z].mean() for z in YEARS]; right = lambda s_, h: 100 * np.mean((s_ * re)[h & (re != 0) & (s_ != 0)] > 0); al = np.ones(len(T), bool)
    say(f"\nREAL TRADES {'WITH PICKS (no rule)' if picks else 'OF PLAYERS ONLY'}, seasons two and three: {len(T)} trades of {len(ids)} leagues, summers " + ", ".join(f"{z} {int((y == z).sum())}" for z in YEARS) + f"; within 10% at the market {int(near.sum())}")
    say(f"  the favoured side's lead, % of a side's average points, and how often it scored more: the market's winner {M.mean():+.1f}, {right(np.sign(now), al):.0f}%; today's 2-year read {O.mean():+.1f}, {right(np.sign(two), al):.0f}%; the new read {N.mean():+.1f}, {right(np.sign(ex), al):.0f}%")
    parts = {"superflex": sf == 1, "one QB": sf == 0, "as many pieces each": eq, "unequal": ~eq, "within 10% at the market": near}; rule = {"low end above 0": lo > 0, "3 of 4 summers": sum(b > 0 for b in by) >= 3, "both kinds of league": min(D[sf == 1].mean(), D[sf == 0].mean()) >= 0, "as many pieces each": D[eq].mean() >= 0, "more than price by position": N.mean() >= N1.mean()}
    say(f"  {'' if picks else 'RULE: '}the new read over today's {D.mean():+.1f}, low end {lo:+.1f} (leagues drawn again {DRAWS} times); " + ", ".join(f"{z} {b:+.1f}" for z, b in zip(YEARS, by)) + "; " + "; ".join(f"{n} {D[h].mean():+.1f} ({int(h.sum())}: today {O[h].mean():+.1f}, new {N[h].mean():+.1f})" for n, h in parts.items())); ok = all(rule.values()); say(f"  beside it: price by position alone {N1.mean():+.1f}, over today's {(N1 - O).mean():+.1f}; the new read fitted on every summer but this one, as J73 was (it shares seasons with the result) {N2.mean():+.1f}, over today's {(N2 - O).mean():+.1f}"); picks or say("  => " + ("PASSES" if ok else "FAILS on " + ", ".join(n for n, v in rule.items() if not v)))
    q = np.argsort(-np.abs(ex), kind="stable"); say("  by how sure the new read is, fifths from surest: " + ", ".join(f"{N[h].mean():+.1f} ({right(np.sign(ex), np.isin(np.arange(len(T)), h)):.0f}%)" for h in np.array_split(q, 5)))
    return dict(passes=bool(ok), rule={n: bool(v) for n, v in rule.items()}, lead=float(D.mean()), low=lo, by=[float(b) for b in by], n=len(T))


def main(raw, lab, shuffle):
    import hashlib
    git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip(); sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:12]; t0 = time.time()
    if not shuffle and git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in ("PLAN4.md", "real.py", "edges.mjs", "picks.py", "lab.py")]): sys.exit("the plan and the code must be committed before a real run")
    _, T, why = trades(raw, lab); E = json.load(open(f"{lab}/real_edges.json")); assert len(E) == len(T); G = {}
    for i, t in enumerate(T): G.setdefault((tuple(sorted(t["l"].items())), t["kind"]), []).append((i, t))
    say(f"stamp: real.py {sha('real.py')}, commit {git('log', '-1', '--format=%h at %cI')}; " + ("SHUFFLED RESULTS" if shuffle else "real results") + f"; results through 2025, no class after 2023; {len(G)} league settings; left out: {why}"); W = sorted(G.items(), key=lambda g: -len(g[1])); W = [W[i::4] for i in range(4)]
    with ProcessPoolExecutor(4) as ex: V = np.array(sorted(r for q in ex.map(grade, [(raw, lab, shuffle, w) for w in W]) for r in q))
    assert (V[:, 0] == np.arange(len(T))).all(); o = judge(T, E, V); judge(T, E, V, True); say(f"\n{time.time() - t0:.0f} seconds")
    if not shuffle: open(os.path.join(HERE, "out", "real.txt"), "w").write("\n".join(out_) + "\n"); json.dump(o, open(os.path.join(HERE, "out", "real.json"), "w"))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--shuffle"]
    if len(a) != 3 or a[0] not in ("prep", "stud", "score"): sys.exit(__doc__)
    {"prep": prep, "stud": stud, "score": lambda r, l: main(r, l, "--shuffle" in sys.argv)}[a[0]](a[1], a[2])
