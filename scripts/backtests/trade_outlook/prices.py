"""J73, step 0: what each man cost in dynasty leagues at the start of each season, 2011-2023. Where men were TAKEN, no result of any season. -> TRADE_LAB/prices.csv, out/prices.txt
  python prices.py RAW MFL_DIR FFC_DIR FPECR.parquet KTC.json TRADE_LAB
FFC_DIR: Fantasy Football Calculator's dynasty startup averages, 12 teams, one QB (fantasyfootballcalculator.com's free ADP feed: dynasty_YYYY.json; it has them from 2015). MFL_DIR: MyFantasyLeague's public averages of redraft leagues (YYYY_N_ALL.json,
less YYYY_N_START.json, drafts begun after the season's start) and keeper / dynasty leagues (YYYY_K_ALL / _START). FPECR: the experts' lists DynastyProcess keeps. KTC.json: today's values, for the shape of the curve only.
2015-2023 are real dynasty prices. 2011-2014 have none, so they are estimated from the redraft and keeper averages, age and position by a fit on 2015-2023; how far such an estimate misses is printed, each year from a fit on the others."""
import csv, json, os, re, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); POS = ["QB", "RB", "WR", "TE"]; YEARS = range(2011, 2024); REAL = range(2015, 2024); DEEP = 320; out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
nm = lambda s: re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", str(s).lower()))
ALIAS = {"hollywoodbrown": "marquisebrown"}      # the one name of 2015-2023 the ids file spells another way and that belongs to someone with a price worth having


def people(raw):
    p = pd.read_csv(f"{raw}/players.csv", low_memory=False); p["position"] = p.position.replace({"FB": "RB", "HB": "RB"}); p = p[p.position.isin(POS) & p.gsis_id.notna()].copy(); by = {}
    for r in p.itertuples():
        for n in {r.display_name, f"{r.common_first_name} {r.last_name}", f"{r.football_name} {r.last_name}", f"{r.first_name} {r.last_name}"}: by.setdefault(nm(n), []).append(r)
    return p.drop_duplicates("gsis_id").set_index("gsis_id"), by


def find(by, name, pos, y):
    k = nm(name); c = [r for r in by.get(ALIAS.get(k, k), []) if r.rookie_season == r.rookie_season and r.rookie_season <= y and (r.last_season if r.last_season == r.last_season else 0) >= y - 1]; c = [r for r in c if r.position == pos] or c
    return max(c, key=lambda r: r.last_season).gsis_id if c else None      # two men of one name: the one who was still playing later (Michael Thomas)


def ffc(d, by, y):
    p = [x for x in json.load(open(f"{d}/dynasty_{y}.json"))["players"] if x["position"] in POS]; r, miss = {}, []
    for x in sorted(p, key=lambda x: x["adp"]):
        i = find(by, x["name"], x["position"], y)
        if i is None: miss.append(x["name"])
        elif i not in r: r[i] = len(r) + 1
    return r, miss


def mfl(d, y, kind, ids):
    """average pick, drafts begun after the season's start taken out -> {id: place among QB/RB/WR/TE}"""
    def rd(f): a = json.load(open(f"{d}/{y}_{kind}_{f}.json")).get("adp", {}); return {x["id"]: (float(x["averagePick"]), int(x["draftsSelectedIn"])) for x in a.get("player", [])}
    A, B = rd("ALL"), rd("START"); r = []
    for x, (a, c) in A.items():
        a2, c2 = B.get(x, (0., 0)); c3 = c - c2
        if x in ids and c3 >= 10: r.append(((a * c - a2 * c2) / c3, ids[x]))
    return {i: k + 1 for k, (_, i) in enumerate(sorted(r))}


def experts(fp, raw, by):
    """the 1QB list and the superflex list of the last Friday of August: {year: ({id: place}, {id: place})}"""
    d = pd.read_parquet(fp, columns=["page_type", "player", "pos", "ecr", "scrape_date", "id"], filters=[("page_type", "in", ["dynasty-overall", "dynasty-op"])]); d["day"] = pd.to_datetime(d.scrape_date); q = pd.read_csv(f"{raw}/db_playerids.csv", low_memory=False)
    g = {str(int(a)): b for a, b in zip(q.fantasypros_id, q.gsis_id) if a == a and isinstance(b, str)}; E = {}
    for y in (2021, 2022, 2023):
        r = []
        for page in ("dynasty-overall", "dynasty-op"):
            e = d[(d.page_type == page) & (d.day <= f"{y}-09-02") & (d.day > f"{y}-08-15") & d.pos.isin(POS)]; e = e[e.day == e.day.max()].sort_values("ecr"); k = {}
            for i, n, p in zip(e.id, e.player, e.pos):
                j = g.get(str(i).split(".")[0]) or find(by, n, p, y)
                if j and j not in k: k[j] = len(k) + 1
            r.append(k)
        E[y] = tuple(r)
    return E


def design(f):
    """log(place in dynasty drafts) from this season's price, the keeper leagues' order, age and position"""
    c = [np.ones(len(f)), f.ln, f.lk, f.ln * f.lk]
    for p in POS: h = (f.pos == p).values.astype(float); c += [h * (f.age - 26), h * (f.age - 26) ** 2, h * f.rookie] + ([h] if p != "WR" else [])
    return np.column_stack(c)


def main(raw, md, fd, fp, ktc, lab):
    P, by = people(raw); q = pd.read_csv(f"{raw}/db_playerids.csv", low_memory=False); ids = {str(m).split(".")[0].zfill(4): g for m, g in zip(q.mfl_id, q.gsis_id) if m == m and isinstance(g, str) and g in P.index}; rows = []
    M = {y: json.load(open(f"{fd}/dynasty_{y}.json"))["meta"] for y in REAL}; opener = {2015: "09-10", 2016: "09-08", 2017: "09-07", 2018: "09-06", 2019: "09-05", 2020: "09-10", 2021: "09-09", 2022: "09-08", 2023: "09-07", 2024: "09-05"}; assert all(M[y]["end_date"] < f"{y}-{opener[y]}" for y in REAL)      # every average closes before the season's first game
    say("Drafts behind each summer's average, and their days: " + "; ".join(f"{y} {M[y]['total_drafts']}, {M[y]['start_date'][5:]} to {M[y]['end_date'][5:]}" for y in REAL))
    say("Real dynasty startup drafts (one QB, 12 teams), men matched / not matched: " + "; ".join(f"{y} {len(ffc(fd, by, y)[0])}" + (f" / {', '.join(ffc(fd, by, y)[1])}" if ffc(fd, by, y)[1] else "") for y in REAL))
    for y in YEARS:
        N, K = mfl(md, y, "N", ids), mfl(md, y, "K", ids); F = ffc(fd, by, y)[0] if y in REAL else {}
        for i in set(N) | set(K) | set(F):
            b = P.birth_date[i]; age = (pd.Timestamp(f"{y}-09-01") - pd.Timestamp(b)).days / 365.25 if isinstance(b, str) else np.nan
            rows.append(dict(yr=y, id=i, name=P.display_name[i], pos=P.position[i], age=age, exp=y - int(P.rookie_season[i]), n=N.get(i), k=K.get(i), f=F.get(i)))
    d = pd.DataFrame(rows); d = d[d.exp >= 0].reset_index(drop=True); nob = d.age.isna().sum(); d["age"] = d.age.fillna(d.groupby("exp").age.transform("median")); d["rookie"] = (d.exp == 0).astype(float)
    mx = lambda c: d.groupby("yr")[c].transform("max") + 20; d["ln"], d["lk"] = np.log(d.n.fillna(mx("n"))), np.log(d.k.fillna(mx("k"))); say(f"{len(d)} men-seasons, {nob} with no birth date (given the usual age of their year)")

    fit = d[d.f.notna()]; est = pd.Series(np.nan, index=d.index); say("\nThe estimate where there is no dynasty draft, each year from a fit on the others (places missed over the first 100 real ones; the same for the redraft order, the keeper order):"); G = []
    for y in REAL:
        t, v = fit[fit.yr != y], d[d.yr == y]; b = np.linalg.lstsq(design(t), np.log(t.f), rcond=None)[0]; e = pd.Series(design(v) @ b, v.index).rank(); top = v.index[v.f <= 100]
        m = [float((s[top] - v.f[top]).abs().mean()) for s in (e, v.ln.rank(), v.lk.rank())]; c = float(np.corrcoef(np.log(e[top]), np.log(v.f[top]))[0, 1]); G.append((*m, c)); say(f"  {y}: {m[0]:.1f}; {m[1]:.1f}, {m[2]:.1f} (match in log places {c:.2f})")
    g = np.mean(G, axis=0); say(f"  average {g[0]:.1f}; {g[1]:.1f}, {g[2]:.1f} ({g[3]:.2f}); the estimate is closest in {sum(x[0] < min(x[1], x[2]) for x in G)} of {len(G)}"); assert g[0] < g[1] and g[0] < g[2]
    b = np.linalg.lstsq(design(fit), np.log(fit.f), rcond=None)[0]; d["est"] = design(d) @ b
    d["key"] = np.where(d.f.notna(), d.f, 1e4 + d.est); d["p1"] = d.groupby("yr").key.rank(method="first").astype(int)      # a man no dynasty draft lists comes after those they do, by the estimate

    # superflex from one QB: the experts keep both lists; a QB's superflex place from his one-QB place, everyone else keeps his order behind the QBs who pass him
    E = experts(fp, raw, by); r = [(y, a[i], s[i]) for y, (a, s) in E.items() for i in a if i in s and P.position[i] == "QB" and a[i] <= 250]; t = pd.DataFrame(r, columns=["yr", "one", "sf"]); X = lambda v: np.column_stack([np.ones(len(v)), np.log(v), np.log(v) ** 2])
    fs = lambda z: np.linalg.lstsq(X(z.one), np.log(z.sf), rcond=None)[0]; miss = [np.mean(np.abs(np.exp(X(t.one[t.yr == y]) @ fs(t[t.yr != y])) - t.sf[t.yr == y])) for y in E]; same = [np.mean(np.abs(t.one[t.yr == y] - t.sf[t.yr == y])) for y in E]
    say(f"\nSuperflex: a QB's place from his one-QB place, learned on the experts' two lists of late August 2021-2023 ({len(t)} QBs), each year from the other two: misses by {np.mean(miss):.1f} places; left at his one-QB place he'd miss by {np.mean(same):.1f}"); assert np.mean(miss) < np.mean(same); c = fs(t)
    qb = d.pos == "QB"; d["key2"] = np.where(qb, np.exp(X(d.p1) @ c), np.nan)
    for y, v in d.groupby("yr"):
        o = v[v.pos != "QB"].sort_values("p1"); taken = np.sort(v.key2[v.pos == "QB"].values); place = np.arange(1, len(o) + 1, dtype=float)
        for j in range(len(o)):      # his place is his order among the others plus the QBs who go before it
            p = place[j]
            while True:
                z = place[j] + (taken < p + .5).sum()
                if z == p: break
                p = z
            place[j] = p
        d.loc[o.index, "key2"] = place
    d["p2"] = d.groupby("yr").key2.rank(method="first").astype(int)

    # today's value curve by place: the shape only
    k = json.load(open(ktc))["players"]; C = {f: np.sort([v for p in k if p["position"] in POS and (v := (p.get(a) or {}).get("value"))])[::-1] for f, a in (("v1", "oneQBValues"), ("v2", "superflexValues"))}
    for f, p in (("v1", "p1"), ("v2", "p2")): d[f] = [float(C[f][i - 1]) if i <= len(C[f]) else 0. for i in d[p]]
    # tight end premium: the page takes KeepTradeCut's own lifted value for a tight end (ktcFormatValue in index.html: "tep" at 0.5 a catch, "tepp" at 1.0). Their lift is a smooth line in his value, read off today's tight ends; his place is counted again after it
    for f, a in (("1", "oneQBValues"), ("2", "superflexValues")):
        z = sorted((p[a]["value"], p[a]["tep"]["value"] / p[a]["value"], p[a]["tepp"]["value"] / p[a]["value"]) for p in k if p["position"] == "TE" and (p.get(a) or {}).get("value") and p[a].get("tep") and p[a].get("tepp")); x = np.array(z); assert len(z) > 40 and (np.diff(x[:, 1]) <= .02).all()
        for kind, j in (("t", 1), ("T", 2)):
            te = (d.pos == "TE").values; base = d[f"v{f}"].values; d[f"v{f}{kind}"] = np.where(te & (base > 0), np.round(base * np.interp(base, x[:, 0], x[:, j])), base); o = d.assign(neg=-d[f"v{f}{kind}"]).sort_values(["yr", "neg", f"p{f}"]); d[f"p{f}{kind}"] = (o.groupby("yr").cumcount() + 1).reindex(d.index)
    say("Tight end premium, how many places a tight end moves up on average (first 200 places): " + "; ".join(f"{n} {float((d[a] - d[b])[(d.pos == 'TE') & (d[a] <= 200)].mean()):.1f}" for n, a, b in (("one QB +0.5", "p1", "p1t"), ("+1.0", "p1", "p1T"), ("superflex +0.5", "p2", "p2t"), ("+1.0", "p2", "p2T"))))
    say("\nToday's KeepTradeCut value at places 1, 12, 24, 48, 100, 150, 200, 300: one QB " + ", ".join(str(int(C["v1"][i - 1])) for i in (1, 12, 24, 48, 100, 150, 200, 300)) + "; superflex " + ", ".join(str(int(C["v2"][i - 1])) for i in (1, 12, 24, 48, 100, 150, 200, 300)))
    for y in (2011, 2014, 2015, 2019, 2023): v = d[d.yr == y]; say(f"{y}{'' if y in REAL else ' (estimated)'}, one QB: " + ", ".join(v.sort_values("p1").name[:14])); say(f"{y}, superflex: " + ", ".join(v.sort_values("p2").name[:14]))
    d = d[(d.p1 <= DEEP) | (d.p2 <= DEEP)]; d["real"] = d.yr.isin(REAL).astype(int); say(f"\nKept: the first {DEEP} each year, {len(d)} rows; by year " + ", ".join(f"{y} {n}" for y, n in d.yr.value_counts().sort_index().items()))
    d[["yr", "id", "name", "pos", "age", "exp", "n", "k", "f", "real", "p1", "p2", "v1", "v2", *[f"{a}{f}{t}" for t in "tT" for f in "12" for a in "pv"]]].sort_values(["yr", "p1"]).to_csv(f"{lab}/prices.csv", index=False); open(os.path.join(HERE, "out", "prices.txt"), "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main(*sys.argv[1:]) if len(sys.argv) == 7 else sys.exit(__doc__)
