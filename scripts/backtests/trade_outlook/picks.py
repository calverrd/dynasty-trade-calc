"""J75, part 1. What a rookie pick turns into, in the league's own points, and whether a pick is a good buy for a rebuilder. A record, no rule: PLAN3.md.
  python picks.py RAW TRADE_LAB [--shuffle]      -> out/picks.txt, out/picks.json. --shuffle deals the classes' results among rookies of nearly one place (nothing is written)
TRADE_LAB: prices.csv, evenpk_KIND_page.json and evenpk_KIND_real.json (even_picks.mjs)."""
import json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pageval import edge  # noqa: E402  the page's own trade formula
from team import J  # noqa: E402  J73's lab

YEARS = list(range(2015, 2023)); CLASSES = list(range(2011, 2024)); FORM = ["F1", "F2", "F3", "F4"]; T90 = 1.8946      # summers with next year's class finished two seasons by 2025; J73's form for the men; Student's t, 7 degrees of freedom, one-sided 95%
DEEP = 72; SHAPE = ["1 man for 1 pick", "1 man for 2 picks", "1 man for a man and a pick", "2 men for a man and a pick", "1 man for a man and 2 picks", "2 men for a man and 2 picks"]
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)


def rookies(S, l, fmt, raw, shuffle):
    """class, place in real rookie drafts -> league points over a replacement in his first and second season. A place nobody of ours holds (a kicker, a man without an id) counts 0"""
    c = ["yr", "fmt", "place", "pos", "pick"]; o = pd.concat([pd.read_csv(os.path.join(HERE, "..", *f))[c] for f in (("draft_list_v2", "orders.csv"), ("draft_list", "market_orders.csv"))]); o = o[(o.fmt == fmt) & (o.place <= DEEP) & (o.yr <= CLASSES[-1])].sort_values(["yr", "place"]).reset_index(drop=True); assert sorted(o.yr.unique()) == CLASSES and not o.duplicated(["yr", "place"]).any() and o.groupby("yr").size().min() >= 36, "a class without an order"
    pk = pd.read_csv(f"{raw}/players.csv", usecols=["gsis_id", "draft_year", "draft_pick"], low_memory=False).dropna().drop_duplicates(["draft_year", "draft_pick"]); o = o.merge(pk.rename(columns={"gsis_id": "id", "draft_year": "yr", "draft_pick": "pick"}), on=["yr", "pick"], how="left"); assert o.id.notna().mean() > .97, "rookies without an id"
    s, R = S.seasons(l), S.replacement(l); W = {(i, y): max(0., (a - R[(p, y)]) * g) for i, y, p, a, g in zip(s.player_id, s.season, s.position, s.ppg, s.g)}; y1 = np.array([W.get((i, y), 0.) for i, y in zip(o.id, o.yr)]); y2 = np.array([W.get((i, y + 1), 0.) for i, y in zip(o.id, o.yr)])
    if shuffle:
        r = np.random.default_rng(75); z = o
        for c in CLASSES: h = np.flatnonzero(z.yr == c); q = np.concatenate([r.permutation(h[i:i + 8]) for i in range(0, len(h), 8)]); y1[h], y2[h] = y1[q].copy(), y2[q].copy()
    return o.yr.values, o.place.values.astype(float), y1, y2, o.id.values


def curve(yr, pl, y, skip):
    """expected points by place, from the classes not in skip: J73's price curve, which may only fall with the place"""
    tr = ~np.isin(yr, skip); X = np.column_stack(J.price(np.zeros(len(pl)), pl)); c = J.pois(X[tr], y[tr], J.PEN[0]); g = np.arange(1., DEEP + 1); return J.pred(c, np.column_stack(J.price(np.zeros(DEEP), g)))


def third(v, T, rd, k):
    """the mean over the slots of a third of a round (Early, Mid, Late)"""
    a = (rd - 1) * T + k * T // 3; return float(np.mean(v[a:a + T // 3]))


def one(a):
    raw, lab, k, shuffle = a; l, d, Y, rate, gm, yr, pos, _, spot, _, _ = J.load(raw, lab, k, shuffle); T = l["teams"]; fmt = "sf" if J.FMT[k][0] == "2" else "1qb"; cy, pl, y1, y2, rid = rookies(J.Seasons(raw), l, fmt, raw, shuffle); X = J.design(d, FORM, rate, gm); res = dict(k=k, run={}, shapes={}, side={}, rounds={}, table={}, kept={}); V = {(i, z): v for i, z, v in zip(d.id, d.yr, d.v)}
    act = {o: {} for o in (1, 2)}; exp = {o: {} for o in (1, 2)}; worth = {o: {} for o in (1, 2)}
    for y in YEARS:
        for o, v in ((1, y1 + y2), (2, y1)):      # one draft out: his first two seasons are the trade's seasons two and three; two drafts out: only his first is
            c = y + o
            if c > 2023: continue
            real = np.zeros(DEEP); h = cy == c; real[pl[h].astype(int) - 1] = v[h]; act[o][y] = real; exp[o][y] = curve(cy, pl, v, [y + 1, y + 2])
            if y + 2 <= 2023: w = np.zeros(DEEP); w[pl[h].astype(int) - 1] = [V.get((i, y + 2), 0.) for i in rid[h]]; worth[o][y] = w      # what the man taken there cost in dynasty drafts two summers after the trade
    for price in ("page", "real"):
        f = f"{lab}/evenpk_{J.FMT[k]}_{price}.json"
        if not os.path.exists(f):
            if price == "page" or T < 20: raise FileNotFoundError(f)
            continue
        E = json.load(open(f)); L = []; SH = []; SD = []; RD = {}; KP = []
        for y in YEARS:
            r = J.fitted(X, Y["long"], yr, pos, [z for z in J.YEARS if z != y], [y]); fill = {0: spot["long"][y], 1: J.fill(spot, "long", y)}; men = (np.nan_to_num(np.where(yr == y, Y["long"], np.nan)), np.nan_to_num(r)); tr = E[str(y)]; assert len(tr) == 6000 and all(yr[i] == y for t in tr[::40] for i in t[0] + t[2])
            pt = lambda p, j: third((act if j == 0 else exp)[p[0]][y], T, p[1], p[2])
            S_ = np.array([[sum(men[j][i] for i in m) + sum(pt(p, j) for p in q) for m, q in ((t[0], t[1]), (t[2], t[3])) for j in (0, 1)] + [len(t[0]) + len(t[1]), len(t[2]) + len(t[3]), t[4], t[5], len(t[1]) - len(t[3])] for t in tr]); n = S_[:, 4:6]
            for q, j in ((0, 0), (1, 1)):      # an open spot is filled as in J73: the side with fewer pieces gets a man from past the rosters
                for s_ in (0, 1): S_[:, 2 * s_ + q] += np.maximum(n[:, 1 - s_] - n[:, s_], 0) * fill[j]
            z = S_[:, 2] - S_[:, 0]; new = np.sign(S_[:, 3] - S_[:, 1]) * z; old = np.sign(S_[:, 7] - S_[:, 6]) * z; c = 100 / (S_[:, [0, 2]].mean()); shp = np.tile(np.repeat(np.arange(6), 1000), 1); L.append((c * new.mean(), c * old.mean())); SH.append([c * (new - old)[shp == i].mean() for i in range(6)])
            if y + 2 <= 2023:
                m2 = {i: V.get((d.id.values[i], y + 2), 0.) for i in np.flatnonzero(yr == y)}; top = max(v for (_, z), v in V.items() if z == y + 2); slot = lambda n, p: worth[p[0]][y][(p[1] - 1) * T + p[2] * T // 3 + n % (T // 3)]      # one real place of the third each time, in turn: a bonus for the best man doesn't work on averages
                kz = np.array([edge([m2[i] for i in t[2]] + [slot(n, p) for p in t[3]], [m2[i] for i in t[0]] + [slot(n, p) for p in t[1]], top) for n, t in enumerate(tr)]); KP.append(((np.where(S_[:, 8] > 0, -1, 1) * kz).mean(), (np.sign(S_[:, 3] - S_[:, 1]) * kz).mean(), (np.sign(S_[:, 7] - S_[:, 6]) * kz).mean()))
            w = np.where(S_[:, 8] > 0, -1, 1); SD.append((c * (w * z).mean(), c * (w * (S_[:, 3] - S_[:, 1])).mean()))      # the side with the picks less the side without: real, expected
            for t, x in zip(tr[:1000], (w * z)[:1000]): p = (t[1] or t[3])[0]; RD.setdefault((p[0], p[1]), {}).setdefault(y, []).append(c * x)
        res["run"][price] = L; res["shapes"][price] = SH; res["side"][price] = SD; res["kept"][price] = KP; res["rounds"][price] = {q: [float(np.mean(v[y])) if y in v else np.nan for y in YEARS] for q, v in RD.items()}
    # what a place in a rookie draft has turned into, all finished classes: shown on the page if the read passes
    res["table"] = {str(s): (float(a), float(b)) for s, a, b in zip(range(1, DEEP + 1), curve(cy, pl, y1 + y2, []), curve(cy, pl, y1, []))}; res["raw"] = {b: float(np.mean((y1 + y2)[(pl > b0) & (pl <= b)])) for b0, b in ((0, 3), (3, 6), (6, 12), (12, 24), (24, 36), (36, 48), (48, 72))}
    # the man the same price buys, by age: points in seasons two and three
    q = d[d.yr.isin(YEARS)]; res["n"] = int(len(q)); return res


def stat(v): v = np.asarray(v, float); s = T90 * v.std(ddof=1) / len(v) ** .5; return v.mean(), v.mean() - s, v.mean() + s
def fmt(v): m, lo, hi = stat(v); return f"{m:+.1f} [{lo:+.1f}, {hi:+.1f}], above 0 in {int((np.asarray(v) > 0).sum())} of {len(v)}"


fmt7 = lambda v: f"{np.mean(v):+.1f}, above 0 in {int((np.asarray(v) > 0).sum())} of {len(v)}"


def judge(R):
    ks = list(R); g = lambda p, i, K=ks: np.mean([[t[i] for t in R[k]["run"][p]] for k in K if p in R[k]["run"]], axis=0); lead = g("page", 0) - g("page", 1); real = g("real", 0, ["A", "C", "D"]) - g("real", 1, ["A", "C", "D"]); up = lambda v: int((np.asarray(v) > 0).sum()); kd = {n: float(np.mean(g("page", 0, K) - g("page", 1, K))) for n, K in (("superflex prices", ["A", "B"]), ("one-QB prices", ["C", "D"]))}; eq = np.mean([[s[3] for s in R[k]["shapes"]["page"]] for k in ks], axis=0) / 2 + np.mean([[s[0] for s in R[k]["shapes"]["page"]] for k in ks], axis=0) / 2
    say(f"\nEVEN TRADES WITH PICKS, seasons two and three: the favoured side's lead, % of a side's average points. Today's Hold line {g('page', 1).mean():+.1f}; men by J73's form and picks by what their place turned into {g('page', 0).mean():+.1f}")
    say("  the new read over today's " + fmt(lead) + " (" + ", ".join(f"{y} {x:+.1f}" for y, x in zip(YEARS, lead)) + f"); 2020-2022 {lead[-3:].mean():+.1f}; " + "; ".join(f"{n} {x:+.1f}" for n, x in kd.items()) + f"; equal numbers of pieces {eq.mean():+.1f}, {up(eq)} of 8; at real pick prices (12 teams) {fmt(real)}"); say("  points alone don't decide for picks (PLAN3.md): the market two summers later is below")
    say("  by shape: " + "; ".join(f"{n} {np.mean([[s[i] for s in R[k]['shapes']['page']] for k in ks]):+.1f}" for i, n in enumerate(SHAPE)))
    say("\nARE PICKS A GOOD BUY FOR A REBUILDER? In even trades, the side with the picks less the side without, seasons two and three (no rule)")
    for k in ks:
        for p in R[k]["run"]: v = np.array(R[k]["side"][p]); say(f"  {k}, picks at {'the page' if p == 'page' else 'real trade'}" + f"'s prices: {fmt(v[:, 0])} summers; our read expected {v[:, 1].mean():+.1f}. One man straight for one pick: " + "; ".join(f"{'next' if o == 1 else 'two out'} {['1st', '2nd', '3rd', '4th'][r - 1]} {np.nanmean(x):+.0f}" for (o, r), x in sorted(R[k]["rounds"][p].items())) + f". Two summers later, graded again by the page's formula at that day's prices (2015-2021): {np.mean([v_[0] for v_ in R[k]['kept'][p]]):+.1f}%, up in {sum(v_[0] > 0 for v_ in R[k]['kept'][p])} of {len(R[k]['kept'][p])}")
    kp = lambda i: np.mean([[v_[i] for v_ in R[k]["kept"]["page"]] for k in ks], axis=0); say(f"  The favoured side's edge two summers later, by the page's formula at that day's prices: the new read {fmt7(kp(1))}; today's Hold line {fmt7(kp(2))}")
    say("\nWHAT A PLACE IN A ROOKIE DRAFT HAS TURNED INTO: league points over a replacement in his first two seasons (his first alone), classes 2011-2023")
    for k in ks: say(f"  {k}: " + ", ".join(f"#{s} {R[k]['table'][str(s)][0]:.0f} ({R[k]['table'][str(s)][1]:.0f})" for s in (1, 2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 36, 48, 72)) + "; plain averages, places 1-3, 4-6, 7-12, 13-24, 25-36, 37-48, 49-72: " + ", ".join(f"{x:.0f}" for x in R[k]["raw"].values()))
    return dict(lead=lead.tolist(), real=real.tolist(), table={k: R[k]["table"] for k in ks})


def main(raw, lab, shuffle):
    import hashlib
    git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip(); sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:12]; t0 = time.time()
    if not shuffle and git("status", "--porcelain", "--", *[os.path.join(HERE, f) for f in ("PLAN3.md", "picks.py", "even_picks.mjs", "lab.py")]): sys.exit("the plan and the code must be committed before a real run")
    say(f"stamp: picks.py {sha('picks.py')}, commit {git('log', '-1', '--format=%h at %cI')}; " + ("SHUFFLED RESULTS" if shuffle else "real results") + f"; summers {YEARS[0]}-{YEARS[-1]} (8), classes {CLASSES[0]}-{CLASSES[-1]} (13), results through 2025, no class after 2023")
    with ProcessPoolExecutor(4) as ex: R = {r["k"]: r for r in ex.map(one, [(raw, lab, k, shuffle) for k in J.LG])}
    o = judge(R); say(f"\n{time.time() - t0:.0f} seconds")
    if not shuffle: open(os.path.join(HERE, "out", "picks.txt"), "w").write("\n".join(out_) + "\n"); json.dump(o, open(os.path.join(HERE, "out", "picks.json"), "w"))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--shuffle"]
    if len(a) != 2 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    main(a[0], a[1], "--shuffle" in sys.argv)
