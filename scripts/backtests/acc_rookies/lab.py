"""J99: do the untested numbers on the rookie and draft pages come true, and are they needed? Rules: PLAN.md.
python3 -W ignore lab.py WORK (--self | --counts | --fake SEED | --power | --real) [part ...]
WORK: a scratch folder outside the repo with site/ (the live site's files at SITE), frame.pkl (frame.py) and oh/ (the 2.0 odds at OH). Raw data is read where it lies.
--counts reads no result. --fake and --power make results up from the odds or the prices. --real runs only from committed code, once a part."""
import datetime as dt, functools, glob, json, math, os, re, subprocess, sys, unicodedata
import numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.expanduser("~")
SITE, OH = "304e74c7", "43db5ab4"            # origin/main and origin/january-merge, Dec 30 2026
POS = ("WR", "RB", "TE", "QB"); HEAD = {"WR": 14, "RB": 15, "TE": 12, "QB": 20}; HEAD2 = {"WR": 14, "RB": 14, "TE": 12, "QB": 20}
END = {2019: "2019-04-27", 2020: "2020-04-25", 2021: "2021-05-01", 2022: "2022-04-30", 2023: "2023-04-29", 2024: "2024-04-27", 2025: "2025-04-26", 2026: "2026-04-25"}   # the last day of each NFL draft
SHOWN = 2.5                    # the page shows a runout chip at 2.5 or fewer expected (N111)
LOOKS = {"1": 2, "2": 3, "3": 2, "4": 1, "5": 2, "6": 3}   # verdicts under each number; the one-sided 5% is shared by them
RNG = np.random.default_rng
day = dt.date.fromisoformat
P = print


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s))


def lgt(p): p = np.clip(np.asarray(p, float), .5, 99.5) / 100; return np.log(p / (1 - p))   # the site's own guard (N108)
def sig(z): return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def node(job):
    a, b = f"{WORK}/job.json", f"{WORK}/ans.json"; json.dump(job, open(a, "w"))
    subprocess.run(["node", f"{HERE}/pages.mjs", f"{WORK}/site", a, b], check=True); return json.load(open(b))


# ---------- the one yardstick: does an extra number lower the held-out error?
def logit(X, y, w, ridge=1e-3, b=None):
    b = np.zeros(X.shape[1]) if b is None else b.copy()
    for _ in range(25):
        p = sig(X @ b); g = X.T @ (w * (y - p)) - ridge * b; h = (X * (w * p * (1 - p))[:, None]).T @ X + ridge * np.eye(len(b)); s = np.linalg.solve(h, g); b += s
        if np.abs(s).max() < 1e-5: break
    return b


def loss(p, y): p = np.clip(p, .001, .999); return -np.where(y > .5, np.log(p), np.log(1 - p))


def held(X, y, w, cls, coef=False):
    """each class called by a fit on the others; coef: those fits' weights too"""
    out, b0, C = np.zeros(len(y)), logit(X, y, w), []
    for c in np.unique(cls): t = cls == c; b = logit(X[~t], y[~t], w[~t], b=b0); out[t] = sig(X[t] @ b); C.append(b)
    return (out, b0, np.array(C)) if coef else out


def by_class(v, w, cls): u = np.unique(cls); return u, np.array([(v * w)[cls == c].sum() for c in u]), np.array([w[cls == c].sum() for c in u])


def rng_of(num, den, tail):
    """a range for sum(num) / sum(den) from leaving out each class in turn (jackknife, t with classes - 1). Drawing 12 classes again passed too often with nothing there (13% of 30)"""
    G = len(num); k = (num.sum() - num) / (den.sum() - den); se = math.sqrt((G - 1) / G * ((k - k.mean()) ** 2).sum()); z = stats.t.ppf(1 - tail / 100, G - 1); v = num.sum() / den.sum(); return v - z * se, v + z * se


def adds(D, base, extra, tail, y="y", say=None):
    """does `extra` say anything `base` doesn't? A logistic with an intercept a position, the base and the extra. Its weight for one step (standard deviation), with a range from leaving out
    each class in turn (jackknife, t with classes - 1). ADDS: the range is clear of 0 on the plus side, the held-out error is lower with it, and lower in at least half of the classes"""
    pos = np.array([[float(q == p) for p in POS] for q in D.pos]); pos = pos[:, pos.any(0)]; w = D.w.values.astype(float); c = D.yr.values; t = D[y].values.astype(float); x = D[extra].values.astype(float)
    B = np.c_[pos, D[base].values]; E = np.c_[B, (x - x.mean()) / x.std()]; pb = held(B, t, w, c); pe, b, C = held(E, t, w, c, True); g = loss(pb, t) - loss(pe, t)
    u, n, d = by_class(g, w, c); G = len(u); k = C[:, -1]; se = math.sqrt((G - 1) / G * ((k - k.mean()) ** 2).sum()); z = stats.t.ppf(1 - tail / 100, G - 1); lo, hi = b[-1] - z * se, b[-1] + z * se
    r = dict(b=b[-1], lo=lo, hi=hi, gain=n.sum() / d.sum(), up=int((n > 0).sum()), of=G); r["ok"] = bool(lo > 0 and r["gain"] > 0 and r["up"] >= G / 2)
    if say: P(f"  {say}: one step multiplies his chance by {math.exp(r['b']):.2f} [{math.exp(lo):.2f}, {math.exp(hi):.2f}]; held-out error lower by {r['gain']:+.4f}, in {r['up']} of {G} classes -> {'ADDS' if r['ok'] else 'does not add'}")
    return r


def auc(s, y): s, y = np.asarray(s, float), np.asarray(y); a, b = s[y > .5], s[y < .5]; return np.nan if not len(a) or not len(b) else ((a[:, None] > b).mean() + .5 * (a[:, None] == b).mean())


def fake(p, seed): return (RNG(seed).random(len(p)) < np.asarray(p)).astype(int)


# ---------- the data
@functools.lru_cache(None)
def models():
    """the prospect files the live pages read: drafted classes 2011-2023 only, the rest dropped as they are read"""
    out = {}
    for p in POS:
        d = json.load(open(f"{WORK}/site/data/predraft-{p.lower()}.json")); F = d["fields"]; pk = "p14" if p == "WR" else "ph"; mk = d.get("marks") or [10, 12, 14, 16, 18, 20]; hd = d.get("head") or 14; hi = max(1, mk.index(hd)); assert hd == HEAD[p]
        R = [dict(zip(F, a)) for a in d["rows"]]; R = [r for r in R if r["yr"] <= 2023 and r.get("pk")]
        for r in R: r.update(pos=p, odds=r[pk], odds2=r["p12" if p == "WR" else "p2"], hit=int((r["sc6"][hi] or 0) >= 1))
        out[p] = R
    return out


@functools.lru_cache(None)
def dp_files():
    """every saved file of expert dynasty ranks: {date: DataFrame(key, pos, r1, r2)}; r = place among everyone in it, 1QB and superflex"""
    out = {}
    for f in sorted(glob.glob(f"{H}/scout_lab/dp_vals/*.csv")):
        q = pd.read_csv(f, encoding="utf-8-sig").rename(columns={"mergename": "player", "dyno2QBECR": "ecr_2qb", "dynoECR": "ecr_1qb"})
        if "ecr_1qb" not in q or "ecr_2qb" not in q: continue
        q = q[q.pos.isin(POS)].copy(); q["key"] = q.player.map(norm); q = q.drop_duplicates(["key", "pos"])
        for a, b in (("ecr_1qb", "r1"), ("ecr_2qb", "r2")): q[b] = pd.to_numeric(q[a], errors="coerce").rank(method="first")
        out[day(os.path.basename(f)[:10])] = q[["key", "pos", "r1", "r2"]]
    return out


@functools.lru_cache(None)
def scale():
    """KeepTradeCut's values in order, superflex and 1QB (the site puts other sources on this scale by place too, N79): {'r2': [...], 'r1': [...]}"""
    p = [x for x in json.load(open(f"{WORK}/site/ktc.json"))["players"] if x["position"] in POS]
    return {k: np.array(sorted(((x.get(f) or {}).get("value") or 0 for x in p), reverse=True), float) for k, f in (("r2", "superflexValues"), ("r1", "oneQBValues"))}


def value(rank, s): return np.array([s[int(r) - 1] if r == r and r <= len(s) else 0.0 for r in np.asarray(rank, float)])


@functools.lru_cache(None)
def picks():
    d = pd.read_csv(f"{H}/draft_lab/raw/draft_picks.csv", usecols=["season", "pick", "pfr_player_name", "position", "gsis_id"]); d = d[(d.season >= 2019) & d.position.isin(POS)].copy(); d["key"] = d.pfr_player_name.map(norm); return d


def first_after(files, d, within):
    c = [x for x in sorted(files) if d <= x <= d + dt.timedelta(days=within)]; return c[0] if c else None


def last_before(files, d, within=99):
    c = [x for x in sorted(files) if d - dt.timedelta(days=within) <= x <= d]; return c[-1] if c else None


def near(files, d, off):
    c = [x for x in files if abs((x - d).days) <= off]; return min(c, key=lambda x: (abs((x - d).days), x)) if c else None


# ---------- 1. statistical comps, and "of the 10 closest"
def part1(mode, seed=0):
    M = models(); tail = 5 / LOOKS["1"]; rows = []; jobs = []; at = []
    for p in POS:
        R = M[p]
        for how, pool in (("before", lambda a, b: b < a), ("done", lambda a, b: b <= a - 3), ("others", lambda a, b: b != a)):
            asks = [(i, [j for j, x in enumerate(R) if pool(r["yr"], x["yr"])]) for i, r in enumerate(R) if r["odds"] is not None and r["b2s"] is not None]
            asks = [(i, q) for i, q in asks if len({R[j]["yr"] for j in q if R[j]["b2s"] is not None}) >= 3]   # three classes behind him at least
            jobs.append(dict(pos=p, rows=R, asks=asks)); at.append((p, how, asks))
    A = node(dict(comps=jobs))["comps"]
    for (p, how, asks), res in zip(at, A):
        R = M[p]
        for (i, pool), c in zip(asks, res):
            r = R[i]; assert len(c) == 3 and i not in c and set(c) <= set(pool) and (how == "others" or all(R[j]["yr"] < r["yr"] for j in c))
            rows.append(dict(how=how, pos=p, yr=r["yr"], n=r["n"], lo=lgt(r["odds"]), lp=-math.log(r["pk"]), p=r["odds"] / 100, share=np.mean([R[j]["hit"] for j in c]), b2=np.mean([R[j]["b2s"] for j in c]) / HEAD[p], y=r["hit"], b=r["b2s"] / HEAD[p], w=1.0, pick=r["pk"], up=r["up"]))
    D = pd.DataFrame(rows)
    B = D[D.how == "before"]; P(f"  Drafted men of classes {B.yr.min()}-{B.yr.max()} with three comps from classes before theirs: {len(B)} ({', '.join(f'{p} {(B.pos == p).sum()}' for p in POS)})")
    if mode == "counts": return
    if mode == "fake": D["y"] = fake(sig(-3 + .9 * (D.lo - D.lo.mean()) + seed_plant * (D.b2 - D.b2.mean()) / D.b2.std()), seed); D["b"] = D.b2.sample(frac=1, random_state=seed).values
    if mode == "power": return D
    P(f"  Hits (a season at his position's mark): {int(D[D.how == 'before'].y.sum())}")
    for how, t in (("before", "classes before his"), ("done", "classes three seasons done by his draft (printed only)"), ("others", "every other class, as today's cards have (printed only)")):
        d = D[D.how == how].reset_index(drop=True); P(f" Comps from {t}: {len(d)} men, {d.yr.nunique()} classes, {int(d.y.sum())} hits. Right order of a hit and a miss, by position (his odds / slot / comps): " + "; ".join(f"{p} {auc(q.lo, q.y):.2f} / {auc(q.lp, q.y):.2f} / {auc(q.b2, q.y):.2f}" for p, q in d.groupby("pos")))
        adds(d, ["lo"], "b2", tail, say="comps' best two seasons on top of his odds"); adds(d, ["lp"], "b2", tail, say="comps' best two seasons on top of his NFL draft slot")
        adds(d, ["lo"], "share", tail, say="(printed) share of the three who hit, on top of his odds"); adds(d, ["lp"], "share", tail, say="(printed) share of the three who hit, on top of his slot")
        if how == "before":
            for k in (0, 1, 2, 3): q = d[(d.share * 3).round() == k]; P(f"    {k} of his 3 comps hit: {len(q)} men, {int(q.y.sum())} hit ({100 * q.y.mean():.0f}%), his own odds said {100 * q.p.mean():.0f}%") if len(q) else None
    Z = oh_draft(); K = {(r.pos, r.yr, int(r.pick)): (r.p_head, r.best_two) for r in Z.itertuples()}   # after January: the 2.0 draft-day odds and their own hit
    d = D[D.how == "others"].copy(); q = [K.get((a, b, int(c))) for a, b, c in zip(d.pos, d.yr, d.pick)]; d = d[[x is not None and x[0] == x[0] for x in q]]; q = [x for x in q if x is not None and x[0] == x[0]]
    d["lo"] = lgt([x[0] for x in q]); d["y"] = [hit2(p, x[1], u) for x, p, u in zip(q, d.pos, d.up)] if mode == "real" else fake(sig(-3 + .9 * (d.lo - d.lo.mean())), seed)
    adds(d.reset_index(drop=True), ["lo"], "b2", tail, say=f"(printed) on top of the 2.0 draft-day odds, their own hit, {len(d)} men")
    F = frame(); F = F[F.c10.notna()].copy()
    if mode == "fake": F["hit"] = fake(F.p / 100, seed)
    P(' The page\'s claim: the count of hits among his ten closest is "no better than the odds themselves" as a ranking. After his season / Games 4, 8 and 12:')
    for name, q in (("his season", F[F.fin]), ("Games 4, 8, 12", F[F.k.isin([4, 8, 12])])):
        for p, d in q.groupby("pos"): P(f"    {name}, {p}: {d.gid.nunique()} men, {d.drop_duplicates('gid').hit.sum()} hit; the odds {auc(d.p, d.hit):.3f}, the ten closest {auc(d.c10, d.hit):.3f}, the three named {auc(d.c3, d.hit):.3f}")
    d = F[F.fin].copy(); d["y"] = d.hit; d["w"] = 1.0; d["lo"] = lgt(d.p); d["ten"] = d.c10 / 10; adds(d.reset_index(drop=True), ["lo"], "ten", 5, say="(printed) the ten closest on top of the odds, season's end")
    u = d.yr.unique(); f = lambda q: np.mean([auc(x.c10, x.hit) - auc(x.p, x.hit) for _, x in q.groupby("pos") if 0 < x.hit.sum() < len(x)]); g = RNG(2); v = [f(pd.concat([d[d.yr == c] for c in g.choice(u, len(u))])) for _ in range(400)]
    P(f"    Ten closest less the odds, the four positions alike, season's end: {f(d):+.3f} [95% {np.percentile(v, 2.5):+.3f}, {np.percentile(v, 97.5):+.3f}]: the claim {'holds' if np.percentile(v, 2.5) <= 0 else 'is wrong'}")


@functools.lru_cache(None)
def frame():
    F = pd.read_pickle(f"{WORK}/frame.pkl"); assert F.yr.max() <= 2023 and F.yr.min() >= 2011; return F
def hit2(p, two, up): return int(up == 1) if p == "QB" else int((two if two == two else 0) >= HEAD2[p])   # the 2.0 draft-day hit. QB from the prospect file's own flag since Dec 30, after the run; the same 30 men, the same line
def oh_draft():
    Z = pd.read_csv(f"{WORK}/oh/live_on_b2s.csv", low_memory=False); return Z[(Z.yr >= 2011) & (Z.yr <= 2023) & Z["pick"].notna()].copy()


# ---------- 2. tier runout and what waiting costs, on real rookie drafts
def boards():
    files, S, PK, M = dp_files(), scale(), picks(), models()
    ids = pd.read_csv(f"{H}/draft_lab/raw/db_playerids.csv", usecols=["sleeper_id", "name", "position", "draft_year"], dtype=str); I = {a: (norm(b), c) for a, b, c in zip(ids.sleeper_id, ids.name, ids.position) if isinstance(a, str)}
    cls = {y: {(k, p) for k, p in zip(d.key, d.position)} for y, d in PK.groupby("season")}; tier = {(r["yr"], norm(r["n"]), p): r["tier"] for p in POS for r in M[p]}
    raw = json.load(open(f"{H}/draft_lab/drafts.json"))["drafts"]; D = []
    for d in raw:
        y = d["season"]; q = sorted((a, I.get(b)) for a, b, _, _ in d["picks"])
        if y not in cls or (d["teams"] or 0) < 8 or len(q) < 24 or d["day"] is None or d["day"] < 0 or np.mean([x in cls[y] for _, x in q]) < .9: continue
        D.append(dict(yr=y, sf=d["sf"], N=d["teams"], day=d["day"], lg=d["lg"], take=[x for _, x in q], when=day(END[y]) + dt.timedelta(days=1 + int(d["day"]))))
    out = {}; lost = 0
    for y, sf in sorted({(d["yr"], d["sf"]) for d in D}):
        G = [d for d in D if d["yr"] == y and d["sf"] == sf]
        for d in G:
            f = last_before(files, d["when"], 21)
            if f is None or f <= day(END[y]): lost += 1; continue
            prior = [x for x in G if d["day"] - 28 <= x["day"] <= d["day"] - 7]; key = (y, sf, f, int(d["day"]) if len(prior) >= 3 else -1, d["N"])
            if key not in out:
                q = files[f]; r = "r2" if sf else "r1"; q = q[np.array([k in cls[y] for k in zip(q.key, q.pos)]) & q[r].notna().values].sort_values(r); v = value(q[r], S[r])
                ents = [dict(k=f"{p}|{k}", pos=p, name=k, val=float(x) if x > 0 else None, ord=i + 1, tier=tier.get((y, k, p)), top=i < 24) for i, (k, p, x) in enumerate(zip(q.key, q.pos, v))]
                radp = None
                if key[3] >= 0:   # the averages file as the site makes it (rookie_adp.py): finished drafts, a man not taken counts as 1.25 x the length
                    T = [{x: i + 1 for i, x in enumerate(z["take"])} for z in prior]; L = [len(z["take"]) for z in prior]; took = {}
                    for t in T:
                        for x, n in t.items(): took[x] = took.get(x, 0) + 1
                    m = {f"{x[1]}|{x[0]}": [math.exp(np.mean([math.log(t.get(x, 1.25 * l)) for t, l in zip(T, L)])), len(T)] for x, n in took.items() if x and n >= max(2, .05 * len(T))}
                    radp = dict(n=len(T), live=0, len=float(np.median(L)), m=m)
                out[key] = dict(season=y, sf=sf, N=d["N"], ents=ents, radp=radp, drafts=[])
            out[key]["drafts"].append(d)
    return out, lost, len(D)


def part2(mode, seed=0):
    B, lost, had = boards(); n = {}
    for (y, sf, *_), b in B.items(): n[y] = n.get(y, 0) + len(b["drafts"])
    P(f"  Real rookie drafts, 8+ teams, 24+ picks, nine in ten picks rookies: {had}; {lost} left out for want of a list saved after that NFL draft and at most 21 days old. Used, by class: " + ", ".join(f"{y} {k}" for y, k in sorted(n.items())) + f". With averages from real drafts mixed in: {sum(len(b['drafts']) for b in B.values() if b['radp'])}")
    if mode == "counts": return
    CS, g = (0, 3, 6, 9, 12, 18, 24), RNG(seed); job, back = [], []
    for b in B.values():
        st, bk = [], []
        for d in b["drafts"]:
            take = list(d["take"])
            if mode in ("fake", "power", "chalk"):   # a made-up draft: each man's place on the list jumbled (not at all in "chalk"), no real pick read
                e = b["ents"]; x = [math.log(i + 6) + {"power": .14, "fake": .5, "chalk": 0}[mode] * v for i, v in enumerate(g.logistic(size=len(e)))]; take = [(e[i]["name"], e[i]["pos"]) for i in np.argsort(x)][:len(take)]
            keys = [f"{x[1]}|{x[0]}" if x else None for x in take]; here = {e["k"] for e in b["ents"]}
            for c in CS:
                ms = [m for m in (4, 8, d["N"]) if c + m < len(keys)]
                if c + d["N"] >= len(keys): continue
                st.append(dict(c=c, gone=[k for k in keys[:c] if k in here], ms=ms, wait=d["N"])); bk.append((d, keys, c, ms))
        job.append(dict(season=b["season"], sf=b["sf"], N=b["N"], ents=b["ents"], radp=b["radp"], states=st)); back.append((b, bk))
    A = node(dict(boards=job))["boards"]; R, W = [], []
    for (b, bk), res in zip(back, A):
        E = b["ents"]; val = {e["k"]: e["val"] or 0 for e in E}; tr = {e["k"] for e in E if e["tier"] in ("Blue Chip", "Cornerstone", "Contributor")}; tp = {e["k"] for e in E if e["top"]}
        for (d, keys, c, ms), a in zip(bk, res):
            for i, m in enumerate(ms):
                off = set(keys[:c + m])
                for s, set_ in (("tier", tr), ("top", tp)):
                    if s == "tier" and b["season"] > 2023: continue        # a tier is the model's word: classes through 2023 only
                    for j, p in enumerate(("QB", "RB", "WR", "TE")):
                        now, exp, cross = a[s][i][j]
                        if now: R.append((s, b["season"], p, c, m, now, exp, cross, sum(k not in off and k.startswith(p + "|") for k in set_), d["lg"], bool(b["radp"])))
            o1, o2 = set(keys[:c]), set(keys[:c + d["N"]]); bst = lambda p, o: max([val[k] for k in val if k.startswith(p + "|") and k not in o] or [0])
            real = [bst(p, o1) - bst(p, o2) for p in ("QB", "RB", "WR", "TE")]; W.append((b["season"], c, a["wait"], real, bool(b["radp"])))
    R = pd.DataFrame(R, columns="set yr pos c m now exp cross left lg adp".split()); V = {}
    for s, t in (("tier", "Contributor-or-better (TE and QB Cornerstone-or-better), the model's tiers, classes 2021-2023"), ("top", "the same with the board's first 24 names in place of the tiers, no model, classes 2021-2026 (printed only)")):
        q = R[(R.set == s) & (R.exp <= SHOWN)].copy(); P(f" {t}: {len(q)} moments when the chip shows, {q.lg.nunique()} leagues"); q["shown"] = np.where(q.exp < 1, q.exp.round(1), np.floor(q.exp + .5))
        for lo, hi, w in ((-1, .249, "under 0.3"), (.249, .749, "0.3 to 0.7"), (.749, 1.4999, "about 1"), (1.4999, 2.51, "about 2")):
            z = q[(q.exp > lo) & (q.exp <= hi)]
            if len(z): P(f"    says {w:>11}: {len(z):6d} moments, {z.now.mean():.1f} there now; really left {z.left.mean():.2f} on average (none {100 * (z.left == 0).mean():.0f}%, one {100 * (z.left == 1).mean():.0f}%, two or more {100 * (z.left > 1).mean():.0f}%); crossing off the next names says {z.cross.mean():.2f}")
        e, k = (q.exp - q.left).abs(), (q.cross - q.left).abs(); u = q.groupby("yr").apply(lambda z: pd.Series(dict(n=len(z), page=(z.exp - z.left).abs().mean(), cross=(z.cross - z.left).abs().mean(), sq=((z.cross - z.left) ** 2).mean() - ((z.exp - z.left) ** 2).mean(), bias=(z.exp - z.left).mean())))
        for y, z in u.iterrows(): P(f"    {y}: off by {z.page:.2f} men, crossing off {z.cross:.2f}; squared, the page lower by {z.sq:+.3f}; the page less what was left {z.bias:+.2f}")
        up = int((u.sq > 0).sum()); ok = up == len(u) if s == "tier" else up >= len(u) - 1; V[s] = ok; P(f"    classes alike: off by {u.page.mean():.2f} against {u.cross.mean():.2f}; closer (squared) in {up} of {len(u)} classes -> {'CLOSER' if ok else 'not closer'} than crossing off the next names")
    y = np.array([w[0] for w in W]); pg = np.array([[x[0] if x[0] is not None else 0 for x in w[2]] for w in W], float); cr = np.array([[x[1] for x in w[2]] for w in W], float); rl = np.array([w[3] for w in W], float)
    P(f" If you wait a round: {len(W)} moments. Value lost at each position by the board's own prices; the page's number, crossing off the next names, and what happened"); T = []
    for c in np.unique(y):
        i = y == c; a, b, r = pg[i], cr[i], rl[i]; top = lambda z: z.argmax(1); best = r.max(1) > 0; h1, h2 = (r[np.arange(len(r)), top(a)] >= r.max(1) - 1e-9)[best].mean(), (r[np.arange(len(r)), top(b)] >= r.max(1) - 1e-9)[best].mean()
        T.append((np.abs(a - r).mean(), np.abs(b - r).mean(), h1, h2, a.mean() - r.mean(), r[np.arange(len(r)), top(a)].mean(), r[np.arange(len(r)), top(b)].mean(), r.mean(), r.max(1).mean())); t = T[-1]
        P(f"    {c}: {i.sum():5d} moments; off by {t[0]:4.0f} against {t[1]:4.0f}; 'costs most' was the one that cost most {100 * h1:.0f}% against {100 * h2:.0f}%; it cost {t[5]:.0f} (crossing off {t[6]:.0f}, any position {t[7]:.0f}, the dearest {t[8]:.0f}); the page less what happened {t[4]:+.0f}")
    T = np.array(T); up = int((T[:, 0] < T[:, 1]).sum()); u2 = int((T[:, 2] >= T[:, 3]).sum()); ok = up >= len(T) - 1; best = int((T[:, 2] > T[:, 3]).sum()) >= len(T) - 1; P(f"    classes alike: off by {T[:, 0].mean():.0f} against {T[:, 1].mean():.0f}, closer in {up} of {len(T)}; right about the dearest {100 * T[:, 2].mean():.0f}% against {100 * T[:, 3].mean():.0f}% (as good or better in {u2}) -> {'CLOSER' if ok else 'not closer'} than crossing off the next names; 'costs most' {'PICKS BETTER' if best else 'picks no better'}")
    return V, ok, best


# ---------- 3. the "~ value" for a rookie with no price
def part3(mode, seed=0):
    files, S, PK = dp_files(), scale(), picks(); g = RNG(seed); jobs, meta = [], []
    vals = lambda f: {f"{p}|{k}": [a or None, b or None] for k, p, a, b in zip(files[f].key, files[f].pos, value(files[f].r2, S["r2"]), value(files[f].r1, S["r1"]))}
    first = {y: first_after(files, day(END[y]) + dt.timedelta(days=1), 45) for y in END}; C = {y: d for y, d in PK.groupby("season") if y in END}; V1 = {y: vals(first[y]) for y in END}
    floors = {k: S[k][S[k] > 0] for k in S}; fl = [np.sort(floors["r2"])[int(.02 * (len(floors["r2"]) - 1))], np.sort(floors["r1"])[int(.02 * (len(floors["r1"]) - 1))]]
    for y in range(2020, 2027):
        t = last_before(files, day(END[y]) - dt.timedelta(days=2), 99); asks = list(zip(C[y].position, C[y]["pick"].astype(int)))
        a = C[y - 1]; v = vals(t); d1 = dict(season=y - 1, picks={f"{k}|{p}": dict(pick=int(n)) for k, p, n in zip(a.key, a.position, a["pick"])})
        jobs.append(dict(draft=d1, vals=v, asks=asks)); meta.append((y, "used", [(p, int(n), v.get(f"{p}|{k}") or [None, None]) for k, p, n in zip(a.key, a.position, a["pick"])], t))
        d2, v2, rows = {}, {}, []       # every other class at its own first price
        for z in END:
            if z == y: continue
            for k, p, n in zip(C[z].key, C[z].position, C[z]["pick"]): w = V1[z].get(f"{p}|{k}") or [None, None]; d2[f"{k}{z}|{p}"] = dict(pick=int(n)); v2[f"{p}|{k}{z}"] = w; rows.append((p, int(n), w))
        jobs.append(dict(draft=dict(season=0, picks=d2), vals=v2, asks=asks)); meta.append((y, "others", rows, None))
    P("  First price after the NFL draft (expert ranks on KeepTradeCut's scale), classes 2020-2026: " + ", ".join(f"{y} {sum((V1[y].get(f'{p}|{k}') or [None])[0] is not None for k, p in zip(C[y].key, C[y].position))} of {len(C[y])} listed on {first[y]}" for y in range(2020, 2027)))
    P("  Last class's prices are read on " + ", ".join(f"{m[0]}: {m[3]}" for m in meta if m[1] == "used"))
    if mode == "counts": return
    A = node(dict(est=jobs))["est"]; out = []
    for (y, how, tr, _), est in zip(meta, A):
        for f in (0, 1):
            real = np.array([(V1[y].get(f"{p}|{k}") or [None, None])[f] or 0 for k, p in zip(C[y].key, C[y].position)], float); pk = C[y]["pick"].values.astype(float); pos = C[y].position.values; e = np.array([x if x is not None else np.nan for x in est[f]], float)
            x = np.log([r[1] for r in tr]); v = np.log([max(1, r[2][f] or fl[f]) for r in tr]); b, a0 = np.polyfit(x, v, 1); top = max((r[2][f] or 0) for r in tr); line = np.minimum(top, np.exp(a0 + b * np.log(pk)))   # one line for every position: the price of that slot
            if mode in ("fake", "power"): real = np.minimum(9999, (np.where(np.isnan(e), line, e) if mode == "power" else line) * np.exp(g.normal(0, .5, len(pk))))
            if how == "used": lad = np.sort([r[2][f] or fl[f] for r in tr])[::-1]; o = np.argsort(np.argsort(pk)); nth = np.array([lad[min(i, len(lad) - 1)] for i in o])
            else: nth = np.full(len(pk), np.nan)
            out.append(pd.DataFrame(dict(yr=y, how=how, fmt=("sf", "1qb")[f], pos=pos, pick=pk, real=np.maximum(real, fl[f]), listed=real > 0, est=np.maximum(e, 1), line=line, nth=nth)))
    D = pd.concat(out); D = D[D.est.notna()]; tail = 5 / LOOKS["3"]
    for how, t in (("used", "As the page does it: fitted on last class at its prices just before the NFL draft"), ("others", "Fitted on every other class at its own first price")):
        P(f" {t}:"); q = D[D.how == how].copy()
        for m in ("est", "line", "nth"): q["e_" + m] = np.abs(np.log(q[m] / q.real)); q["v_" + m] = np.abs(q[m] - q.real)
        U = q.groupby(["yr", "fmt"])[["e_est", "e_line", "e_nth", "v_est", "v_line", "v_nth"]].mean().groupby("yr").mean()
        def pairs(z, m):
            a, b, w = z[m].values, z.real.values, z.listed.values; i, j = np.triu_indices(len(z), 1); ok = (np.abs(np.log(b[i] / b[j])) > .1) & (w[i] | w[j]); i, j = i[ok], j[ok]; s = np.sign(a[i] - a[j]) * np.sign(b[i] - b[j]); return 100 * ((s > 0).mean() + .5 * (s == 0).mean())
        O = pd.DataFrame({m: q.groupby(["yr", "fmt"]).apply(lambda z: pairs(z, m)).groupby("yr").mean() for m in ("est", "line")})
        for y in U.index: u = U.loc[y]; P(f"    {y}: the typical miss is x{math.exp(u.e_est):.2f} ({u.v_est:.0f}); the slot's price x{math.exp(u.e_line):.2f} ({u.v_line:.0f})" + (f", the Nth rookie's x{math.exp(u.e_nth):.2f} ({u.v_nth:.0f})" if how == "used" else "") + f"; pairs in the right order {O.est[y]:.1f}% against {O.line[y]:.1f}%")
        d = (U.e_line - U.e_est).values; lo, hi = rng_of(d, np.ones(len(d)), tail); lv = q[q.listed & (q["pick"] <= 105)]; ok = lo > 0 and (d > 0).sum() >= 2 / 3 * len(d)
        if how == "used": d2 = (U.e_nth - U.e_est).values; ok = ok and d2.mean() > 0
        P(f"    seven classes alike: x{math.exp(U.e_est.mean()):.2f} against x{math.exp(U.e_line.mean()):.2f}" + (f" and x{math.exp(U.e_nth.mean()):.2f}" if how == "used" else "") + f"; closer by {d.mean():+.3f} on the log scale [{lo:+.3f}, {hi:+.3f}], in {(d > 0).sum()} of {len(d)}; pairs {O.est.mean():.1f}% against {O.line.mean():.1f}%, better in {(O.est > O.line).sum()} -> {'CLOSER' if ok else 'not closer'} than the slot's price")
        P("    Rounds 1-3, listed, superflex, typical value / estimate / slot's price: " + "; ".join(f"{p} {z.real.median():.0f} / {z.est.median():.0f} / {z.line.median():.0f}" for p, z in lv[lv.fmt == "sf"].groupby("pos")))
    return ok


# ---------- 4. "cheap for his odds" and "PPG ahead of odds"
def tuesday18(y):
    d = dt.date(y, 9, 1)
    while d.weekday(): d += dt.timedelta(days=1)
    return d + dt.timedelta(days=3 + 7 * (17 if y >= 2021 else 16) + 5)


def cheap(mode, seed=0):
    files, S, M, F = dp_files(), scale(), models(), frame(); s = S["r2"]; R = []
    for y in range(2020, 2024):
        for when in ("draft", "end"):
            f = first_after(files, day(END[y]) + dt.timedelta(days=1), 45) if when == "draft" else first_after(files, tuesday18(y), 45); l = near(files, f + dt.timedelta(days=364), 28); a = files[f]; b = files[l]
            r0 = dict(zip(zip(a.key, a.pos), a.r2)); r1 = dict(zip(zip(b.key, b.pos), b.r2)); E = {(r.pos, r.pk): (r.p12, r.hit) for r in F[(F.yr == y) & F.fin].itertuples()}
            for p in POS:
                for r in M[p]:
                    k = (norm(r["n"]), p)
                    if r["yr"] != y or k not in r0 or r0[k] != r0[k]: continue
                    o = r["odds2"] if when == "draft" else E.get((p, r["pk"]), (None,))[0]; v = value([r0[k]], s)[0]
                    if o is None or v <= 0: continue
                    R.append(dict(yr=y, when=when, pos=p, n=r["n"], o=o, r=r0[k], v=v, later=value([r1.get(k, np.nan)], s)[0], hit=r["hit"], id=f"{p}{y}{r['pk']}"))
    R = pd.DataFrame(R)
    if mode in ("fake", "power"):
        g = RNG(seed); e = R.groupby(["when", "pos"]).o.transform(lambda z: (z - z.mean()) / (z.std() + 1e-9)) * (planted if mode == "power" else 0); R["later"] = R.v * np.exp(e + g.normal(0, .8, len(R))); R["hit"] = fake(R.o / 100, seed)
    Q = []
    for (y, when, p), z in R.sort_values("r").groupby(["yr", "when", "pos"]):
        i, j = np.triu_indices(len(z), 1); r, o, v, l, h, k = (z[c].values for c in ("r", "o", "v", "later", "hit", "id")); ok = (r[j] - r[i] <= 30) & (o[i] != o[j]); i, j = i[ok], j[ok]     # j is the cheaper one
        Q.append(pd.DataFrame(dict(yr=y, when=when, pos=p, a=k[i], b=k[j], tag=o[j] > o[i], gap=np.abs(o[j] - o[i]), dear=np.log(v[i] / v[j]), level=np.log(v[j]), over=np.sign(l[j] - l[i]) / 2 + .5, hit=h[j] - h[i])))
    return R, pd.concat(Q, ignore_index=True)


def tagged(Q, tail, draws=1000, seed=3):
    """is the cheaper man of a pair worth more a year later oftener when he is tagged? A straight line on the tag, the gap in price, the price and the position, so that tagged
    pairs, which are closer in price, aren't flattered. Whole men drawn again"""
    ids = pd.unique(np.r_[Q.a, Q.b]); ix = {k: i for i, k in enumerate(ids)}; a, b = Q.a.map(ix).values, Q.b.map(ix).values; y = Q.over.values
    X = np.c_[Q.tag.values * 1.0, Q.dear.values, Q.level.values - Q.level.mean(), np.array([[float(q == p) for p in POS] for q in Q.pos])]
    f = lambda w: np.linalg.solve((X * w[:, None]).T @ X + 1e-6 * np.eye(X.shape[1]), X.T @ (w * y))[0]
    g = RNG(seed); v = []
    for _ in range(draws): c = np.bincount(g.integers(0, len(ids), len(ids)), minlength=len(ids)).astype(float); v.append(f(c[a] * c[b]))
    return f(np.ones(len(Q))), *np.percentile(v, [tail, 100 - tail]), len(ids)


def part4(mode, seed=0):
    tail = 5 / LOOKS["4"]; R, Q = cheap(mode, seed); P(f"  Priced drafted rookies of classes 2020-2023 with odds: {R.id.nunique()} men ({', '.join(f'{y} {k}' for y, k in R.groupby('yr').id.nunique().items())}); pairs of one class and position within 30 places: {len(Q)}, tagged {int(Q.tag.sum())}")
    if mode != "counts":
        for when, t in (("both", "both moments together"), ("draft", "(printed) just after the NFL draft, on his draft-day odds"), ("end", "(printed) after his rookie season, on his Year 2-3 odds")):
            q = Q if when == "both" else Q[Q.when == when]; d, lo, hi, n = tagged(q, tail); up = [(z[z.tag].over.mean() - z[~z.tag].over.mean()) > 0 for _, z in q.groupby("yr")]; ok = lo > 0 and sum(up) >= 3
            P(f"  Two men at about one price, {t}: {n} men, {len(q)} pairs, {int(q.tag.sum())} tagged"); P(f"    a year later the cheaper man was worth more: tagged 'cheap for his odds' {100 * q[q.tag].over.mean():.0f}%, not tagged {100 * q[~q.tag].over.mean():.0f}%; at the same gap in price {100 * d:+.0f} points [{100 * lo:+.0f}, {100 * hi:+.0f}], tagged ahead in {sum(up)} of 4 classes{'' if when != 'both' else ' -> HOLDS' if ok else ' -> not shown'}")
            P("    by class (tagged / not): " + "; ".join(f"{y} {100 * z[z.tag].over.mean():.0f} / {100 * z[~z.tag].over.mean():.0f}% ({int(z.tag.sum())} tagged)" for y, z in q.groupby("yr")))
            P("    by the gap in odds, tagged: " + "; ".join(f"{a}: {100 * z.over.mean():.0f}% of {len(z)}, hit rate of the cheap one less the other {100 * z.hit.mean():+.0f}" for a, z in (("under 10 points", q[q.tag & (q.gap < 10)]), ("10 or more", q[q.tag & (q.gap >= 10)])) if len(z)))
    F = frame().sort_values(["gid", "k"]); A = node(dict(ahead=[dict(s2on=False, settled=False, ppg=round(float(r.ppg), 1), now=round(float(r.p), 1), thin=bool(r.gp <= 5), mark=int(r.mark)) for r in F.itertuples()]))["ahead"]; F["flag"] = A
    T = F[F.flag].drop_duplicates("gid"); L = F[F.fin & F.flag]
    P(f"  'PPG ahead of odds', rookies of classes 2011-2023: flagged at some point of the season {len(T)} men ({', '.join(f'{p} {(T.pos == p).sum()}' for p in POS)}), {T.yr.nunique()} classes; still flagged at the season's end {len(L)}")
    if mode == "counts": return
    if len(T) < 20: P("    under 20 men: too few to tell, stopped here"); return
    if mode in ("fake", "power"): h = dict(zip(F.gid, fake(F.groupby("gid").p.transform("last") / 100, seed))); F["hit"] = F.gid.map(h); T = F[F.flag].drop_duplicates("gid")
    never = F[~F.gid.isin(F[F.flag].gid) & (F.gp > 5)]; X = []
    for r in T.itertuples():     # men never flagged, his position, the same number of team games, the eight nearest odds
        z = never[(never.pos == r.pos) & (never.k == r.k)]; z = z.iloc[np.argsort(np.abs(lgt(z.p) - lgt(r.p)))[:8]]; X.append((r.yr, r.hit, r.p / 100, z.hit.mean(), z.p.mean() / 100))
    X = np.array(X, float); u, n, d = by_class(X[:, 1] - X[:, 3], np.ones(len(X)), X[:, 0]); lo, hi = rng_of(n, d, tail); ok = lo > 0 and (n > 0).sum() >= 2 / 3 * len(u)
    P(f"    flagged men hit {int(X[:, 1].sum())} of {len(X)} ({100 * X[:, 1].mean():.0f}%); their odds said {100 * X[:, 2].mean():.0f}%; the eight men nearest in odds, never flagged, hit {100 * X[:, 3].mean():.0f}% (odds {100 * X[:, 4].mean():.0f}%): {100 * n.sum() / len(X):+.0f} points [{100 * lo:+.0f}, {100 * hi:+.0f}], ahead in {(n > 0).sum()} of {len(u)} classes -> {'HOLDS' if ok else 'not shown'}")


# ---------- 5. the change since his last game
def hits2():
    """the 2.0 rookie hit, WR and RB: the best two of Years 2-4, averaged, at 14+ (44 receivers and 32 backs of 2011-2022, rookies_v2/ahead.txt). Mended Dec 30 after the run: it read
    year4.csv by itself, which is the fourth season alone. Only printed lines used it"""
    Z = pd.read_csv(f"{WORK}/oh/year4.csv"); out = {}
    for p in ("WR", "RB"):
        q = pd.read_csv(f"{WORK}/oh/{p.lower()}_rookies.csv"); q = q[(q.yr >= 2011) & (q.yr <= 2022)].merge(Z[Z.pos == p][["yr", "pick", "y4"]], on=["yr", "pick"], validate="1:1")
        for r in q.itertuples(): a = sorted(0 if x != x else x for x in (r.y2, r.y3, r.y4)); out[(p, r.yr, r.pick)] = int((a[1] + a[2]) / 2 >= 14)
    return out


def moves(src):
    if src == "live":
        F = frame().sort_values(["gid", "k"]).copy(); F["last"] = F.groupby("gid").p.shift(1); F["next"] = F.groupby("gid").p.shift(-1); F["y"] = F.hit; F = F[F["last"].notna() & (F.gp > 5)]      # tiered men only: 6+ games (the page's rule)
        return F[["pos", "yr", "gid", "k", "p", "last", "next", "y"]].reset_index(drop=True)
    R = []; Y = hits2()
    for p in ("WR", "RB"):                 # 2.0: tight ends stand still all season and quarterbacks until Game 12
        z = pd.read_csv(f"{WORK}/oh/{p.lower()}_ahead.csv"); z = z[(z.yr >= 2011) & (z.yr <= 2022)]
        for i, r in z.iterrows():
            v = [r[f"{k}_14"] for k in range(4, 16)] + [r["e_14"]]
            for j in range(1, len(v)): R.append((p, r.yr, f"{p}{r.yr}{r['pick']}", 4 + j, v[j], v[j - 1], v[j + 1] if j + 1 < len(v) else np.nan, Y[(p, r.yr, r["pick"])]))
    return pd.DataFrame(R, columns="pos yr gid k p last next y".split()).dropna(subset=["p", "last"]).reset_index(drop=True)


def part5(mode, seed=0):
    tail = 5 / LOOKS["5"]
    for src, t in (("live", "Today's Year 2-3 odds, classes 2011-2023, 6+ games played"), ("2.0", "Rookies 2.0's odds, WR and RB, classes 2011-2022")):
        D = moves(src); D["w"] = 1 / D.groupby("gid").gid.transform("size"); D["lo"] = lgt(D.p); D["d"] = (D.p - D["last"]) / 10; D["dn"] = (D.next - D.p) / 10
        P(f"  {t}: {D.gid.nunique()} men, {len(D)} games, {D.yr.nunique()} classes; the typical move is {10 * D.d.abs().mean():.1f} points, one in ten is {10 * D.d.abs().quantile(.9):.0f} or more")
        if mode == "counts": continue
        if mode == "fake": h = dict(zip(D.gid, fake(D.groupby("gid").p.transform("last") / 100, seed))); D["y"] = D.gid.map(h); D["dn"] = RNG(seed).permutation(D.dn.values)
        adds(D, ["lo"], "d", tail, say="(printed) does he hit: the last move on top of his odds now")
        q = D[D.dn.notna()].copy(); q["z"] = q.d * q.dn; q["zz"] = q.d ** 2; u, n, _ = by_class(q.z, np.ones(len(q)), q.yr.values); _, m, _ = by_class(q.zz, np.ones(len(q)), q.yr.values); lo, hi = rng_of(n, m, tail); s = n.sum() / m.sum()
        P(f"    his next move: for each 10 points up last game, {10 * s:+.1f} next game [{10 * lo:+.1f}, {10 * hi:+.1f}] -> {'KEEPS GOING' if lo > 0 else 'COMES BACK' if hi < 0 else 'says nothing'}")
        for side, w in ((1, "Biggest rise"), (-1, "Biggest drop")):
            b = D[(D.d * side) > .05].copy(); b["a"] = b.d.abs(); b = b.sort_values("a", ascending=False).drop_duplicates(["yr", "k", "pos"]); nx = b[b.dn.notna()]
            P(f"    {w} of a week, class and position: {len(b)} men-weeks ({b.gid.nunique()} men), moved {10 * b.d.mean():+.0f} to {b.p.mean():.0f}%; {100 * b.y.mean():.0f}% hit; next game {10 * nx.dn.mean():+.1f}")


# ---------- 6. the quarterback label and the tier's "best 2 yrs avg"
def part6(mode, seed=0):
    M = models(); tail = 5 / LOOKS["6"]; Q = pd.DataFrame([dict(pos="QB", yr=r["yr"], lp=-math.log(r["pk"]), lo=lgt(r["odds"]), p=r["odds"] / 100, ty=r["ty"], tier=r["tier"], y=r["hit"], w=1.0) for r in M["QB"] if r["ty"] and r["tier"] and r["up"] is not None])
    P(f"  Drafted QBs of classes 2011-2023 with a label and odds: {len(Q)} ({', '.join(f'{k} {v}' for k, v in Q.ty.value_counts().items())})")
    A = pd.DataFrame([dict(pos=p, yr=r["yr"], lp=-math.log(r["pk"]), odds=lgt(r["odds"]), tier=r["tier"], b=r["b2s"]) for p in POS for r in M[p] if r["b2s"] is not None and r["tier"]]); P(f"  Drafted men of all four positions with a tier and a best-two average: {len(A)}")
    if mode == "counts": return
    if mode in ("fake", "power"): Q["y"] = fake(sig(-2 + .9 * (Q.lp - Q.lp.mean()) + (planted if mode == "power" else 0) * Q.ty.map({"Pocket": 0.0, "Scramble": .5, "Konami": 1.0})), seed); A["b"] = np.maximum(0, 9 + 2 * (A.lp - A.lp.mean()) + RNG(seed).normal(0, 4, len(A)))
    Q["runs"] = Q.ty.map({"Pocket": 0.0, "Scramble": 1.0, "Konami": 2.0})
    a = adds(Q, ["lp"], "runs", tail, say="a 20+ season: his label (Pocket 0, Scramble 1, Konami 2) on top of his NFL draft slot")
    if mode == "power": return a["ok"]
    P("    by label: " + "; ".join(f"{t} {int(z.y.sum())} of {len(z)}, typical pick {math.exp(-z.lp.median()):.0f}" for t, z in Q.groupby("ty")))
    g = np.zeros(len(Q)); pt, pk = g.copy(), g.copy(); lp = held(np.c_[np.ones(len(Q)), Q.lp.values], Q.y.values.astype(float), Q.w.values, Q.yr.values)
    for i, r in enumerate(Q.itertuples()): o = Q[Q.yr != r.yr]; t = o[o.tier == r.tier]; k = t[t.ty == r.ty]; pt[i] = t.y.mean() if len(t) else o.y.mean(); pk[i] = k.y.mean() if len(k) else pt[i]
    e = (pt - Q.y) ** 2 - (pk - Q.y) ** 2; u, n, d = by_class(e.values, np.ones(len(Q)), Q.yr.values); lo, hi = rng_of(n, d, tail); ok = lo > 0 and (n > 0).sum() >= 2 / 3 * len(u)
    P(f"  'Konami QBs in Blue Chip: x of y had a 20+ season' read as his chance, against his tier's own rate, other classes only: squared error {((pk - Q.y) ** 2).mean():.4f} against {((pt - Q.y) ** 2).mean():.4f} (slot alone {((lp - Q.y) ** 2).mean():.4f}, his odds {((Q.p - Q.y) ** 2).mean():.4f}); lower by {n.sum() / d.sum():+.4f} [{lo:+.4f}, {hi:+.4f}], {(n > 0).sum()} of {len(u)} classes -> {'ADDS' if ok else 'does not add'}")
    P("  'Best 2 yrs avg (tier)' read as his own best two seasons, against a line on his draft slot, other classes only:"); D = []
    for p in POS:
        z = A[A.pos == p]; t, l, o_ = [], [], []
        for r in z.itertuples():
            o = z[z.yr != r.yr]; k = o[o.tier == r.tier]; t.append(k.b.mean() if len(k) else o.b.mean())
        for c in z.yr.unique():
            o = z[z.yr != c]; i = z.yr == c; l += [(ix, v) for ix, v in zip(z.index[i], np.polyval(np.polyfit(o.lp, o.b, 1), z.lp[i]))]; o_ += [(ix, v) for ix, v in zip(z.index[i], np.polyval(np.polyfit(o.odds, o.b, 1), z.odds[i]))]
        z = z.assign(t=t, l=pd.Series(dict(l)), o=pd.Series(dict(o_))); D.append(z); P(f"    {p}: {len(z)} men; off by {(z.t - z.b).abs().mean():.2f} points a game, the slot line {(z.l - z.b).abs().mean():.2f}, a line on his odds {(z.o - z.b).abs().mean():.2f}")
    D = pd.concat(D); e = ((D.l - D.b).abs() - (D.t - D.b).abs()).values; u, n, d = by_class(e, np.ones(len(D)), D.yr.values); lo, hi = rng_of(n, d, tail); ok = lo > 0 and (n > 0).sum() >= 2 / 3 * len(u)
    P(f"    all four: closer than the slot line by {n.sum() / d.sum():+.2f} [{lo:+.2f}, {hi:+.2f}], {(n > 0).sum()} of {len(u)} classes -> {'CLOSER' if ok else 'not closer'}")


PARTS = {"1": part1, "2": part2, "3": part3, "4": part4, "5": part5, "6": part6}; seed_plant = 0.0; planted = 0.0
if __name__ == "__main__":
    WORK, mode = sys.argv[1], sys.argv[2].lstrip("-"); rest = sys.argv[3:]; seed = int(rest.pop(0)) if mode == "fake" else 0; want = rest or list(PARTS)
    if mode not in ("counts", "fake", "real"): sys.exit("--counts, --fake SEED or --real (checks: check.py)")
    if mode == "real":
        git = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip()
        if git("status", "--porcelain", "--", HERE) or not git("log", "-1", "--format=%h", "--", f"{HERE}/lab.py"): sys.exit("commit the plan and the code first")
        head = git("rev-parse", "--short", "HEAD")
    for k in want:
        f = f"{HERE}/out/part{k}.txt"
        if mode == "real":
            if os.path.exists(f): sys.exit(f"part {k} has run already")
            fh = open(f, "w"); P = lambda *a, _f=fh: (print(*a), print(*a, file=_f))
        P(f"== {k}. {mode}" + (f", code {head}, site {SITE}, 2.0 odds {OH}, {dt.date.today()}; full-sample differences, ranges {100 - 10 / LOOKS[k]:.1f}% from leaving out each class in turn (part 4: whole men drawn again)" if mode == "real" else " (made-up results)" if mode == "fake" else "")); PARTS[k](mode, seed)
