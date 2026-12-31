"""J97 step 3: do the Stats tab's untested numbers come true? Rules: PLAN.md, filed with this file.
python -W ignore lab.py WORK PRICES [--counts | --dry SEED [--plant] | --real]
--counts: who is flagged and how many can be graded, no result printed. --dry: every later game and later price dealt to another man of about the same points (or price). --plant: a known effect put on top of the deal. --real: once, from committed code."""
import datetime as dt, json, os, subprocess, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from prep import load_prices, CHECK
K = 19; STRICT = 5 / K                               # nineteen looks share a one-sided 5%
NEAR, LEAST, TOL = 8, 3, 1.5                         # similar men for points: the 8 nearest within 1.5 points a game, 3 at least
VNEAR, VLEAST, DR, DA = 8, 4, 30, 3                  # similar men for prices, J81's: within 30 places and 3 years, 4 at least
AFTER = {"6 weeks": (42, 14), "6 months": (182, 28)} # days later, and how far off a saved file may be (J81's)
PLANT = {"pts": 1.5, "val": .30}                     # --plant: points a game, and log value


def boot(y, g, d, w=None, draws=10000, seed=97):
    """seasons drawn again, then the men inside each drawn season. -> draws of the weighted mean"""
    r = np.random.default_rng(seed); w = np.ones(len(d)) if w is None else np.asarray(w, float); t = pd.DataFrame({"y": np.asarray(y), "g": np.asarray(g), "n": np.asarray(d, float) * w, "w": w}).groupby(["y", "g"])[["n", "w"]].sum(); R = []
    for _, s in t.groupby(level=0): v = s.values; R.append(r.multinomial(len(v), np.full(len(v), 1 / len(v)), size=draws) @ v)
    R = np.stack(R); S = len(R); tot = np.zeros((draws, 2))
    for _ in range(S): tot += R[r.integers(0, S, draws), r.integers(0, draws, draws)]
    return tot[:, 0] / tot[:, 1]


class Look:
    """one claim. want: +1 or -1. main and second: frames with y, gid, pos, d (already less similar men; for prices less 0.5)"""
    def __init__(self, name, want, unit): self.name, self.want, self.unit = name, want, unit; self.rows = {}
    def add(self, hor, T): self.rows[hor] = T
    def judge(self, draws):
        out = {}; f = (lambda v: f"{100 * v:+.0f}") if self.unit == "%" else (lambda v: f"{v:+.2f}")
        for h, T in self.rows.items():
            if len(T) < 30: out[h] = None; continue
            b = boot(T.y, T.gid, T.d, draws=draws); per = T.groupby("y").d.mean(); right = int((np.sign(per) == self.want).sum())
            out[h] = dict(m=T.d.mean(), lo=np.percentile(b, STRICT), hi=np.percentile(b, 100 - STRICT), l9=np.percentile(b, 5), h9=np.percentile(b, 95), per=per, right=right, n=len(T), men=T.gid.nunique(), pos=T.groupby("pos").d.agg(["mean", "size"]))
        (a, A), (b, B) = list(out.items())[:2]
        if A is None or B is None: v = "TOO FEW"
        else:
            far, near = (A["lo"], A["hi"]) if self.want > 0 else (-A["hi"], -A["lo"]); same = np.sign(B["m"]) == self.want
            v = "HOLDS" if far > 0 and same and A["right"] >= .75 * len(A["per"]) else "RUNS AGAINST" if near < 0 and not same else "can't tell"
            if v == "can't tell": v += ", leans " + ("its way" if (A["l9"] if self.want > 0 else -A["h9"]) > 0 else "against" if (A["h9"] if self.want > 0 else -A["l9"]) < 0 else "neither way")
        self.verdict = v; print(f"\n{self.name}\n   => {v}")
        for h, o in out.items():
            if o is None: print(f"   {h}: fewer than 30 graded"); continue
            print(f"   {h}: {f(o['m'])} [strict {f(o['lo'])}, {f(o['hi'])}; plain 90% {f(o['l9'])}, {f(o['h9'])}], {o['n']} places, {o['men']} men, {o['right']} of {len(o['per'])} seasons its way; by position " + ", ".join(f"{p} {f(q['mean'])} ({int(q['size'])})" for p, q in o["pos"].iterrows()))
            print("      by season " + " ".join(f"{str(y)[2:]}:{f(v_)}" for y, v_ in o["per"].items()))
        return out


def future(G):
    """{(y, W): frame by gid} of what came after each week: six games, four games, four weeks, the rest; and his last four weeks before it"""
    R = []
    for (y, g, p), t in G.groupby(["y", "gid", "pos"], sort=False):
        w, v = t.w.values, t.pts.values; o = np.argsort(w); w, v = w[o], v[o]
        for W in CHECK:
            k = np.searchsorted(w, W, side="right")
            if k == 0: continue
            a = v[k:]; m = v[k:][w[k:] <= W + 4]; l4 = v[:k][w[:k] > W - 4]
            R.append((y, W, p, g, v[:k].mean(), l4.mean() if len(l4) else np.nan, len(a), a[:6].mean() if len(a) >= 3 else np.nan, a[:4].mean() if len(a) >= 2 else np.nan, m.mean() if len(m) >= 2 else np.nan, a.mean() if len(a) >= 3 else np.nan))
    return pd.DataFrame(R, columns=["y", "W", "pos", "gid", "ppg_", "l4"] + OUTC)


OUTC = ["left", "n6", "n4", "w4", "ros"]
def shuffle(F, seed):
    """every man's later games dealt among the 12 men around him in points a game, position and week: points a game go on meaning what they mean, nothing else does"""
    if seed is None: return F
    r = np.random.default_rng(seed); F = F.sort_values(["y", "W", "pos", "ppg_"], ascending=[True, True, True, False]).reset_index(drop=True); band = F.groupby(["y", "W", "pos"]).cumcount() // 12; X = F[OUTC].values.copy()
    for ix in F.groupby([F.y, F.W, F.pos, band]).indices.values(): X[ix] = X[r.permutation(ix)]
    F[OUTC] = X; return F


def nearest(me, C, tol, k, least):
    """rows of C all within tol of me, the k nearest; None under least"""
    d = np.abs(C - me) / tol; ok = np.flatnonzero((d <= 1).all(1))
    return None if len(ok) < least else ok[np.argsort(d[ok].sum(1), kind="stable")[:k]]


def points(D, side, out, keys=("ppg",), tol=(TOL,)):
    """each flagged man's later points less the average of similar men on the same chart that week who aren't flagged either way, the last of the gap in the keys taken out by a line per position"""
    keys, R, few, gone = list(keys), [], 0, 0; Q = D[(D.list == 0) & D[out].notna()]; S = {p: np.linalg.lstsq(np.column_stack([np.ones(len(q)), q[keys].values]), q[out].values, rcond=None)[0][1:] for p, q in Q.groupby("pos")}; C = {k: (q[keys].values, q[out].values) for k, q in Q.groupby(["y", "W", "pos"])}
    for t in D[D.list == side][["y", "W", "pos", "gid", out] + keys].itertuples(index=False):
        if t[4] != t[4]: gone += 1; continue
        c = C.get((t.y, t.W, t.pos)); me = np.array(t[5:], float); j = None if c is None else nearest(me, c[0], np.array(tol), NEAR, LEAST)
        if j is None: few += 1; continue
        gap = me - c[0][j].mean(0); R.append((t.y, t.W, t.pos, t.gid, t[4] - c[1][j].mean() - float(gap @ S[t.pos]), gap[0]))
    T = pd.DataFrame(R, columns=["y", "W", "pos", "gid", "d", "gap"]); T.attrs.update(few=few, gone=gone, share=float(D[D.list == 0][out].isna().mean())); return T


class Prices:
    def __init__(self, folder, work, seed=None):
        self.days, self.book, self.seed = load_prices(folder), json.load(open(f"{work}/prices.json")), seed
    def change(self, y, W, name):
        k = self.book.get(f"{y}|{W}")
        if k is None: return None
        d = dt.date.fromisoformat(k["date"]); days, off = AFTER[name]; t = d + dt.timedelta(days=days); c = [x for x in self.days if abs((x - t).days) <= off]
        if not c: return None
        l = min(c, key=lambda x: (abs((x - t).days), x)); a = self.days[d].merge(self.days[l][["id", "lv"]].rename(columns={"lv": "lv1"}), on="id", how="left"); a["gone"] = a.lv1.isna(); a["ch"] = a.lv1.fillna(0).clip(lower=0) - a.lv.clip(lower=0)      # off the list: a value of 1
        if self.seed is not None:
            r = np.random.default_rng([self.seed, d.toordinal()]); a["band"] = a.groupby("pos")["rank"].rank(method="first").sub(1) // 12; X = a[["ch", "gone"]].values.copy()
            for h in a.groupby(["pos", "band"]).indices.values(): X[h] = X[r.permutation(h)]
            a["ch"], a["gone"] = X[:, 0].astype(float), X[:, 1].astype(bool)
        a["y"], a["W"] = y, W; return a[["y", "W", "id", "age", "rank", "ch", "gone"]].rename(columns={"id": "pid"})
    def all(self, name): return pd.concat([c for y in range(2020, 2026) for W in CHECK if (c := self.change(y, W, name)) is not None])


def values(D, side, age=True, keys=()):
    """share of the flagged whose price did better than the middle one of the 8 men most like him on the same chart, less a half. side 0: the same for men nobody flagged"""
    R, few = [], 0; tol = np.array([DR] + ([DA] if age else []) + [TOL for _ in keys], float); ks = ["rank"] + (["age"] if age else []) + list(keys); D = D[D[ks].notna().all(axis=1) & D.ch.notna()]
    Z, ch, gn, who, li = D[ks].values.astype(float), D.ch.values.astype(float), D.gone.values.astype(bool), D.gid.values, D.list.values
    for (y, W, p), ix in D.groupby(["y", "W", "pos"]).indices.items():
        c = ix[li[ix] == 0]
        for t in ix[li[ix] == side]:
            o = c[who[c] != who[t]]; j = nearest(Z[t], Z[o], tol, VNEAR, VLEAST)
            if j is None: few += 1; continue
            ex = 0. if gn[t] and gn[o][j].mean() >= .5 else ch[t] - np.median(ch[o][j]); R.append((y, W, p, who[t], (ex > 0) + .5 * (ex == 0) - .5, ex))
    T = pd.DataFrame(R, columns=["y", "W", "pos", "gid", "d", "ex"]); T.attrs.update(few=few); return T


def lines(V, ms, out):
    """each measure's own line (position and week, learned on earlier seasons only, three at least): how far each misses"""
    o = []
    for (p, W), q in V[V[out].notna()].groupby(["pos", "W"]):
        for y in range(2014, 2026):
            a, b = q[q.y < y], q[q.y == y]
            if not len(b): continue
            e = {"y": y, "W": W, "pos": p, "gid": b.gid.values}
            for m in ms: s, i = np.polyfit(a[m], a[out], 1); e[m] = np.abs(i + s * b[m].values - b[out].values)
            o.append(pd.DataFrame(e))
    return pd.concat(o, ignore_index=True)


def forecast(work, G, seed=None, plant=False):
    """the ≈ PPG, same form and same inputs as the page's, each season by a fit on 2013 to the season before; his season points a game; and a line on those points a game that knows how many games they rest on"""
    from sklearn.linear_model import Ridge
    X = pd.read_csv(f"{work}/rf.csv"); men = pd.read_csv(f"{work}/men.csv"); X = X.merge(men, on="gid", how="left"); shut = int((X.rookie >= 2024).sum()); X = X[~(X.rookie >= 2024)].copy(); g = G.sort_values(["y", "gid", "w"]); k = g.groupby(["y", "gid"]).pts      # nobody drafted in 2024 or later is learned from or graded
    f = np.column_stack([k.shift(-i).values for i in (1, 2, 3, 4)]); n = np.isfinite(f).sum(1); N = pd.DataFrame({"y": g.y.values, "W": g.w.values, "gid": g.gid.values, "nf": n, "nxt": np.where(n > 0, np.nansum(f, 1) / np.maximum(n, 1), np.nan)}); X = X.merge(N, on=["y", "W", "gid"], how="left"); assert X.nf.notna().all(); X = X[X.nf > 0].reset_index(drop=True)
    fs = [f"f{i}" for i in range(37)]; X["ppg"] = X.f9; X["thin"] = X.f10; X["pt"] = X.ppg * X.thin
    if seed is not None:      # dealt: the line on his points a game is right, and what is left over goes to other men of the same position and about the same points
        r = np.random.default_rng(seed)
        for p, q in X.groupby("pos"):
            A = np.column_stack([np.ones(len(q)), q[["ppg", "thin", "pt"]].values]); s = np.sqrt(q.nf.values); fitd = np.clip(A @ np.linalg.lstsq(A * s[:, None], q.nxt.values * s, rcond=None)[0], 0, None); e = q.nxt.values - fitd; band = np.argsort(np.argsort(q.ppg.values, kind="stable")) // 200
            for ix in pd.Series(range(len(q))).groupby(band).indices.values(): e[ix] = e[r.permutation(ix)]
            X.loc[q.index, "nxt"] = fitd + e
        if plant: X["nxt"] = .5 * X.nxt + .5 * X.ship
    def fit(a, b, cs): w = a.nf.values; A = a[cs].values; mu = np.average(A, axis=0, weights=w); sd = np.sqrt(np.average((A - mu) ** 2, axis=0, weights=w)) + 1e-9; return np.clip(Ridge(alpha=30.).fit((A - mu) / sd, a.nxt, sample_weight=w).predict((b[cs].values - mu) / sd), 0, None)      # role_v3's fit
    o = []
    for p, q in X.groupby("pos"):
        for y in range(2016, 2026): a, b = q[q.y < y], q[q.y == y].copy(); b["rf"], b["line"] = fit(a, b, fs), fit(a, b, ["ppg", "thin", "pt"]); o.append(b)
    return pd.concat(o, ignore_index=True), shut


KEY = ["y", "W", "pos", "gid"]; PTS = [("next 6 games", "n6"), ("rest of the season", "ros")]; SOON = [("next 4 games", "n4"), ("next 6 games", "n6")]


class Data:
    def __init__(self, work, folder):
        self.G = pd.read_csv(f"{work}/games.csv"); V = pd.read_csv(f"{work}/views.csv", dtype={"pid": str}); M = pd.read_csv(f"{work}/marks.csv").rename(columns={"ou": "list"}); B = pd.read_csv(f"{work}/wb.csv").rename(columns={"listed": "list"}); assert (V.list != 9).all()
        self.raw = V, M, B; self.PX = Prices(folder, work); self.ID = V[V["view"] == "value"][KEY + ["pid"]]; self.F0 = future(self.G); self.deal(None)
    def deal(self, seed, pts=0., val=0.):
        """seed None: what happened. pts, val: a known effect put on the flagged men, in the claimed direction"""
        self.pts, self.val = pts, val; F = shuffle(self.F0, seed); V, M, B = [d.merge(F, on=KEY, how="left") for d in self.raw]
        assert (V.ppg - V.ppg_).abs().max() < .006 and (M.ppg - M.ppg_).abs().max() < .013 and V.ppg_.notna().all()      # the page's points a game (the table rounds his total to 0.1 first) are the ones from Weeks 1 to W, and nothing later
        self.PX.seed = seed; self.CH = {h: self.PX.all(h) for h in AFTER}; J = {n: V[V["view"] == n].drop(columns="pid") for n in ("td", "mom", "wopr")}; J["value"] = V[V["view"] == "value"]; J["marks"] = M; J["wbA"], J["wbD"] = B[B.own == "A"].drop(columns="own"), B[B.own == "D"].drop(columns="own")
        self.J = J; self.VR = J["value"].merge(self.CH["6 weeks"][["y", "W", "pid", "rank", "age"]], on=["y", "W", "pid"]); return self
    def priced(self, n, h): D = self.J[n]; D = D if "pid" in D else D.merge(self.ID, on=KEY, how="inner"); return D.merge(self.CH[h], on=["y", "W", "pid"], how="inner")
    def push(self, D, col, amount, way):
        if amount: D = D.copy(); D[col] = D[col] + way * amount * D["list"]
        return D
    def looks(self):
        LK = []
        def look(name, want, unit): LK.append(Look(f"Look {len(LK) + 1}. {name}", want, unit)); return LK[-1]
        for n, hi, lo in (("td", '"TD-lucky (sell)", the list of six', '"Due for TDs (buy)", the list of six'), ("marks", "▲ Over", "▼ Under")):
            for s, nm in ((1, hi), (-1, lo)):
                l = look(f"{nm}: scores {'less' if s > 0 else 'more'} than men with his points a game", -s, "pts")
                for h, c in PTS: l.add(h, points(self.push(self.J[n], c, self.pts, -1), s, c))
            for s, nm in ((1, hi), (-1, lo)):
                l = look(f"{nm}: his price {'falls behind' if s > 0 else 'gets ahead of'} similar men's", -s, "%")
                for h in AFTER: l.add(h, values(self.push(self.priced(n, h), "ch", self.val, -1), s))
        for s, nm in ((-1, '"Cheap for the opportunity", the list of six'), (1, '"Pricey for the opportunity", the list of six')):
            l = look(f"{nm}: his price {'gets ahead of' if s < 0 else 'falls behind'} men at his price", -s, "%")
            for h in AFTER: l.add(h, values(self.push(self.priced("value", h), "ch", self.val, -1), s, age=False))
        for s, nm in ((-1, "Cheap"), (1, "Pricey")):
            l = look(f"{nm}: scores {'more' if s < 0 else 'less'} than men at his price (points a game alone would do this too: see the reports)", -s, "pts")
            for h, c in PTS: l.add(h, points(self.push(self.VR, c, self.pts, -1), s, c, ("rank",), (DR,)))
        for s, nm in ((1, '"Rising roles", the list of six'), (-1, '"Fading roles", the list of six')):
            l = look(f"{nm}: scores {'more' if s > 0 else 'less'} than men with his points a game", s, "pts")
            for h, c in SOON: l.add(h, points(self.push(self.J["mom"], c, self.pts, 1), s, c))
        l = look('"Waiver Breakouts", the box of ten: scores more than other free men with his points a game', 1, "pts")
        for h, c in SOON: l.add(h, points(self.push(self.J["wbA"], c, self.pts, 1), 1, c))
        assert len(LK) == 15; return LK


def main(argv):
    work, folder = argv[0], argv[1]; mode = argv[2] if len(argv) > 2 else "--counts"; assert mode in ("--counts", "--dry", "--real"), mode; seed = int(argv[3]) if mode == "--dry" else None; plant = "--plant" in argv; draws = 10000 if mode == "--real" else 4000
    if mode == "--real":
        git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip()
        if git("status", "--porcelain", "--", HERE) or os.path.exists(f"{HERE}/out/run.txt"): sys.exit("the real run needs committed code and no earlier answer")
        print(f"J97, the real run, on commit {git('rev-parse', '--short', 'HEAD')}")
    elif mode == "--dry": print(f"DRY RUN {seed}: later games and prices dealt to other men{', a known effect planted' if plant else ''}")
    A = Data(work, folder); G = A.G; J = A.J
    if mode == "--counts":
        for n, D in J.items(): print(f"{n:6s} {len(D):6d} men-weeks on the chart, {D.y.min()}-{D.y.max()}; flagged high {int((D.list == 1).sum())} ({D[D.list == 1].gid.nunique()} men), low {int((D.list == -1).sum())} ({D[D.list == -1].gid.nunique()} men); by position " + ", ".join(f"{p} {len(q)}: {int((q.list == 1).sum())} / {int((q.list == -1).sum())}" for p, q in D.groupby("pos")))
        for n in ("td", "marks", "value"):
            D = A.priced(n, "6 weeks").assign(ch=0., gone=False); print(f"{n}: {len(D)} of {int((J[n].y >= 2020).sum())} men-weeks since 2020 have a price that week")
            for s in (1, -1): T = values(D, s, age=n != "value"); print(f"   {'high' if s > 0 else 'low'}: {len(T)} places of {T.gid.nunique()} men have 4+ similar men, {T.attrs['few']} don't; seasons {T.groupby('y').size().to_dict()}")
        for n in ("wbA", "wbD"): D = J[n]; print(f"{n}: by step (0 the rule as named, 1 the 25th percentile, 2 the five most used) {D[D.list == 1].groupby(['pos', 'fallback']).size().unstack(fill_value=0).to_dict('index')}")
        return
    A.deal(seed, *((PLANT["pts"], PLANT["val"]) if plant else (0., 0.))); J, VR, priced = A.J, A.VR, A.priced
    print("\nPoints: a game, less similar men on the same chart that week. Prices: share that beat similar men, less 50, in points of %.")
    LK = A.looks(); [l.judge(draws) for l in LK]
    # ---- reports, no verdict
    print("\n\nREPORTS, no verdict (plain 90% ranges)"); rep = lambda nm, T, u="pts": print(f"   {nm}: " + ("too few" if len(T) < 30 else (lambda b, f: f"{f(T.d.mean())} [{f(np.percentile(b, 5))}, {f(np.percentile(b, 95))}], {len(T)} places, {int((T.groupby('y').d.mean() > 0).sum())} of {T.y.nunique()} seasons up")(boot(T.y, T.gid, T.d, draws=2000), (lambda v: f"{100 * v:+.0f}") if u == "%" else (lambda v: f"{v:+.2f}"))))
    X2 = dict(keys=("ppg", "xfpg"), tol=(TOL, TOL)); print(" Next 6 games against men with the same points a game AND the same expected points a game (is the TD view more than the ± xFP column?)"); [rep(nm, points(J["td"], s, "n6", **X2)) for s, nm in ((1, "TD-lucky"), (-1, "Due for TDs"))]
    print(" Next 4 games against men with the same season AND last-4 points a game (is momentum more than his recent points?)"); [rep(nm, points(J["mom"], s, "n4", ("ppg", "l4"), (TOL, 2 * TOL))) for s, nm in ((1, "Rising"), (-1, "Fading"))]
    print(" Next 6 games against men with the same price AND points a game (is cheap / pricey more than points beside price?)"); [rep(nm, points(VR, s, "n6", ("rank", "ppg"), (DR, 2 * TOL))) for s, nm in ((-1, "Cheap"), (1, "Pricey"))]
    print(" The Waiver Breakouts with deeper leagues' free men (past QB 53, RB 92, WR 118, TE 50), next 4 games"); rep("listed", points(J["wbD"], 1, "n4"))
    print(" Prices: the men nobody flagged, by the same count (should be about 0)"); [rep(f"{n}, {h}", values(priced(n, h), 0, age=n != "value"), "%") for n in ("td", "marks", "value") for h in AFTER]
    print(" Prices of the cheap and the pricey against men of the same price and age"); [rep(f"{nm}, {h}", values(priced("value", h), s), "%") for s, nm in ((-1, "Cheap"), (1, "Pricey")) for h in AFTER]
    print(" Middle price change against similar men"); [print(f"   {nm}, {h}: {100 * np.expm1(values(priced(n, h), s, age=n != 'value').ex.median()):+.0f}%") for n, s, nm in (("td", 1, "TD-lucky"), ("td", -1, "Due"), ("marks", 1, "Over"), ("marks", -1, "Under"), ("value", -1, "Cheap"), ("value", 1, "Pricey")) for h in AFTER]
    print(" Left out for playing too few games after (flagged / the rest of the chart), next 6 games: " + "; ".join(f"{n} {'high' if s > 0 else 'low'} {T.attrs['gone'] / max(1, int((J[n].list == s).sum())):.0%} / {T.attrs['share']:.0%}" for n in ("td", "marks", "mom") for s in (1, -1) for T in [points(J[n], s, "n6")]))
    # ---- 4. WOPR and target share
    print("\n\n4. WOPR and target share, WRs and TEs on the chart (6%+ of targets, 3+ games). Each measure's own line, learned on earlier seasons; the average miss in points a game, 2014-2025")
    D = J["wopr"].copy(); D["tgtg"] = [0.] * len(D); g = G.groupby(["y", "gid"]); tg = {k: (t.w.values, t.tgt.values) for k, t in g}; D["tgtg"] = [tg[(y, i)][1][tg[(y, i)][0] <= W].mean() for y, i, W in zip(D.y, D.gid, D.W)]
    if plant: s = D.groupby("pos").wopr.transform("std"); [D.__setitem__(c, 9 + 5 * (D.wopr - .4) / s + .3 * (D[c] - 9)) for c in ("w4", "ros")]
    ms = ["wopr", "tsh", "ppg", "xfpg", "tgtg"]; nm = {"wopr": "WOPR", "tsh": "target share", "ppg": "points a game", "xfpg": "xFP a game", "tgtg": "targets a game"}; E = {h: lines(D, ms, c) for h, c in (("next 4 weeks", "w4"), ("rest of the season", "ros"))}
    for h, e in E.items():
        for p, q in [("WR", e[e.pos == "WR"]), ("TE", e[e.pos == "TE"]), ("both", e), ("both, after Week 4", e[e.W == 4])]: print(f"   {h}, {p} ({len(q)} men-weeks, {q.gid.nunique()} men): " + ", ".join(f"{nm[m]} {q[m].mean():.3f}" for m in sorted(ms, key=lambda m: q[m].mean())))
    c = {"next 4 weeks": "w4", "rest of the season": "ros"}; print("   rank match inside a week and position (Spearman, average of weeks): " + "; ".join(f"{h}: " + ", ".join(f"{nm[m]} {np.mean([q[m].rank().corr(q[c[h]].rank()) for _, q in D[D[c[h]].notna()].groupby(['y', 'W', 'pos'])]):.3f}" for m in ms) for h in E))
    def best(me, others, name):
        ok = True; print(f"\nLook {best.n}. {name}"); best.n += 1
        for h, e in E.items():
            for o in others:
                d = e[o] - e[me]; b = boot(e.y, e.gid, d, draws=draws); lo, hi = np.percentile(b, [STRICT, 100 - STRICT]); per = d.groupby(e.y).mean(); good = lo > 0; ok &= good
                print(f"   {h}, against {nm[o]}: closer by {d.mean():+.3f} [strict {lo:+.3f}, {hi:+.3f}], {int((per > 0).sum())} of {len(per)} seasons" + ("" if good else "  <- not shown" if hi > 0 else "  <- it is worse"))
        print(f"   => {'HOLDS' if ok else 'NOT THE BEST'}"); return "HOLDS" if ok else "NOT THE BEST"
    best.n = 16; ver = [best("wopr", ["ppg", "xfpg", "tgtg"], '"WOPR ... with target share, the best early-season predictor of later PPG": it has to beat the other three'), best("tsh", ["ppg", "xfpg", "tgtg", "wopr"], '"Target share: best predictor of rest-of-season PPG": it has to beat the other four')]
    # ---- 5. the ≈ PPG
    X, shut = forecast(work, G, seed, plant); q = X[X.y == 2025]; print(f"\n\n5. The ≈ PPG (Role Forecast), after every game, against his next 1-4 games, 2016-2025: {len(X)} forecasts, {X.gid.nunique()} men (classes to 2023; {shut} rows of later classes left unread). My 2025 fit and the page's own weights agree at {np.corrcoef(q.rf, q.ship)[0, 1]:.4f}; the form was picked on 2013-2019, so 2020-2025 is the clean half")
    for lab, z in (("all", X), ("2020-2025", X[X.y >= 2020]), ("he or the forecast at 8+", X[(X.ppg >= 8) | (X.rf >= 8)]), ("after 1-3 games", X[X.n <= 3]), ("after 4-8", X[X.n.between(4, 8)]), ("after 9+", X[X.n >= 9])): print(f"   {lab}: " + "; ".join(f"{p} ({len(t)}) forecast {np.average(np.abs(t.rf - t.nxt), weights=t.nf):.2f}, points a game {np.average(np.abs(t.ppg - t.nxt), weights=t.nf):.2f}, line on points {np.average(np.abs(t.line - t.nxt), weights=t.nf):.2f}" for p, t in z.groupby("pos")))
    print("   rank match inside a week (Spearman): " + "; ".join(f"{p} " + ", ".join(f"{m} {np.mean([u[c_].rank().corr(u.nxt.rank()) for _, u in t.groupby(['y', 'W']) if len(u) > 9]):.3f}" for m, c_ in (("forecast", "rf"), ("points a game", "ppg"))) for p, t in X.groupby("pos")))
    for i, (o, name) in enumerate((("ppg", "The ≈ PPG is closer than his season points a game"), ("line", "The ≈ PPG is closer than a line on his season points a game"))):
        ok = True; print(f"\nLook {18 + i}. {name}, at all three positions")
        for p, t in X.groupby("pos"):
            d = np.abs(t[o] - t.nxt) - np.abs(t.rf - t.nxt); b = boot(t.y, t.gid, d, t.nf, draws=draws); lo, hi = np.percentile(b, [STRICT, 100 - STRICT]); per = (d * t.nf).groupby(t.y).sum() / t.nf.groupby(t.y).sum(); good = lo > 0 and (per > 0).sum() >= .75 * len(per); ok &= good
            print(f"   {p}: closer by {np.average(d, weights=t.nf):+.3f} [strict {lo:+.3f}, {hi:+.3f}], {int((per > 0).sum())} of {len(per)} seasons ({' '.join(f'{v:+.2f}' for v in per)})")
        ver.append("HOLDS" if ok else "NOT SHOWN"); print(f"   => {ver[-1]}")
    print("\n\nTHE NINETEEN: " + "; ".join(f"{i + 1} {v}" for i, v in enumerate([l.verdict for l in LK] + ver)))


if __name__ == "__main__": main(sys.argv[1:])
