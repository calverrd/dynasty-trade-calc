#!/usr/bin/env python3
"""QB college-input lab (NOTES J21; the plan, PLAN.md beside this file, was committed in 13981e1 before any candidate was
computed). Read-only: reads data/predraft-qb.json and the college files qb_model.py reads (.cache/cfb; carry_share, run
first, fetches a missing sack season as the model does); writes nothing in the repo outside this folder. Fit, scoring, pass rule and candidates are PLAN.md's.

The college rows are read the way qb_model.py carry_share reads them (the same files, name match, athlete choice,
6+-game seasons and sack handling), extended to every season and to the passing columns; self-check 1 confirms the
final-season rushing share equals carry_share's own output for every QB.
Usage: python3 scripts/backtests/qb_lab/qb_lab.py   (from the repo root; output: qb_lab_out.txt beside it)
"""
import json, os, random, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import qb_model as Q  # noqa: E402  (imports only; main() isn't run)

CACHE = Q.CACHE
d = json.load(open(os.path.join(ROOT, "data", "predraft-qb.json"))); F = d["fields"]
S = [r for r in (dict(zip(F, a)) for a in d["rows"]) if r["up"] is not None]
assert len(S) == 150 and all(r["st"] == "oof" for r in S), len(S)
yrs = np.array([r["yr"] for r in S]); up = np.array([r["up"] for r in S], float); sf = np.array([r["safe"] for r in S], float)
pk = np.array([r["pk"] for r in S], float); lp = np.log(np.array([r["ep"] for r in S], float))
cs_file = np.array([np.nan if r["cs"] is None else r["cs"] for r in S], float)
ph_ship = np.array([r["ph"] for r in S], float)
print(f"POPULATION {len(S)} settled drafted QBs, classes {yrs.min()}-{yrs.max()} ({len(set(yrs))} classes); 20+ hits {int(up.sum())}, 16+ hits {int(sf.sum())}")
print(f"SNAPSHOT data/predraft-qb.json {d.get('version')}; college files: {CACHE} (the lab reads cached files only; qb_model.carry_share,\n"
      "run first, fetches any sack season it needs that isn't cached, as the model does: on Dec 14 it fetched 2009)\n")


# ---------------------------------------------------------------- college rows (carry_share's reading, extended)
_PB, _TB = {}, {}
def box(y):
    if y not in _PB:
        f1, f2 = os.path.join(CACHE, f"player_box_{y}.csv"), os.path.join(CACHE, f"team_box_{y}.csv")
        if not (os.path.exists(f1) and os.path.exists(f2)): _PB[y] = _TB[y] = None
        else:
            p = pd.read_csv(f1, low_memory=False)
            _PB[y] = p[p.category.isin(["passing", "rushing"])][["athlete_id", "athlete_name", "team_id", "game_id", "season", "completions/passingAttempts",
                                                                  "rushingAttempts", "rushingYards", "passingYards", "passingTouchdowns", "interceptions"]]
            _TB[y] = pd.read_csv(f2, low_memory=False)[["completionAttempts", "rushingAttempts", "rushingYards", "team_id", "game_id", "season"]]
    return _PB[y], _TB[y]
_SK = {}
def sacks(y):   # qb_model.pbp_sacks on the cached file only (no download): None when missing or not marked (2013)
    if y not in _SK:
        _SK[y] = Q.pbp_sacks(y) if os.path.exists(os.path.join(CACHE, f"sacks_{y}.csv")) else None
    return _SK[y]


def college(pairs):
    need, out = {}, {}
    for nm, s in pairs: need.setdefault(int(s), []).append(nm)
    for s, names in need.items():
        got = [box(y) for y in range(s - 6, s)]; got = [x for x in got if x[0] is not None]
        if not got: continue
        PB = pd.concat([x[0] for x in got]); TB = pd.concat([x[1] for x in got])
        PB = PB.assign(att=pd.to_numeric(PB["completions/passingAttempts"].astype(str).str.split("/").str[1], errors="coerce"),
                       ra=pd.to_numeric(PB.rushingAttempts, errors="coerce"), ry=pd.to_numeric(PB.rushingYards, errors="coerce"),
                       pyd=pd.to_numeric(PB.passingYards, errors="coerce"), ptd=pd.to_numeric(PB.passingTouchdowns, errors="coerce"),
                       pint=pd.to_numeric(PB.interceptions, errors="coerce"))
        TB = TB.assign(tra=pd.to_numeric(TB.rushingAttempts, errors="coerce"), **{"try": pd.to_numeric(TB.rushingYards, errors="coerce")})
        TB = TB[TB.tra.notna()]
        g = PB.groupby(["season", "athlete_id", "team_id", "game_id"]).agg(att=("att", "sum"), ra=("ra", "sum"), ry=("ry", "sum"), pyd=("pyd", "sum"),
                                                                          ptd=("ptd", "sum"), pint=("pint", "sum")).reset_index()
        g["athlete_id"] = g.athlete_id.astype(int)
        # carry_share loads sacks for seasons s-2 on only (ok_cs); the lab's own columns use every season that marks them (ok_all)
        SKs, ok_all = [], set()
        for y in sorted(g.season.unique()):
            k = sacks(int(y))
            if k is not None: SKs.append(k); ok_all.add(int(y))
        ok_cs = {y for y in ok_all if y >= s - 2}
        SKd = pd.concat(SKs) if SKs else pd.DataFrame(columns=["game_id", "athlete_id", "sk", "sky"])
        SKd = SKd.assign(athlete_id=SKd.athlete_id.astype(int))
        g = g.merge(SKd, on=["game_id", "athlete_id"], how="left").fillna({"sk": 0, "sky": 0})
        tsk = g.groupby(["game_id", "team_id"], as_index=False)[["sk", "sky"]].sum().rename(columns={"sk": "tsk", "sky": "tsky"})
        TB = TB.merge(tsk, on=["game_id", "team_id"], how="left").fillna({"tsk": 0, "tsky": 0})
        tg = TB.groupby(["season", "team_id"]).agg(tg=("game_id", "nunique"), tra=("tra", "sum"), tryd=("try", "sum"), tsky=("tsky", "sum")).reset_index()
        ps = g.groupby(["season", "athlete_id", "team_id"]).agg(games=("game_id", "nunique"), att=("att", "sum"), ra=("ra", "sum"), ry=("ry", "sum"),
                                                               sky=("sky", "sum"), sk=("sk", "sum"), pyd=("pyd", "sum"), ptd=("ptd", "sum"),
                                                               pint=("pint", "sum")).reset_index().merge(tg, on=["season", "team_id"])
        ps["nk"] = ps.athlete_id.map(PB.groupby("athlete_id").athlete_name.last().map(Q.norm))
        for nm in names:
            q = ps[(ps.nk == Q.norm(nm)) & (ps.att > 0)]
            if q.empty: continue
            rec = q
            for y in (s - 1, s - 2):
                if (q.season == y).any(): rec = q[q.season == y]; break
            aid = q[q.athlete_id.isin(rec.athlete_id)].groupby("athlete_id").att.sum().idxmax()
            q6 = q[(q.athlete_id == aid) & (q.games >= 6)].sort_values("season")
            gg = g[g.athlete_id == aid]
            o = dict(career_att=float(gg.att.sum()), g15=int((gg.att >= 15).sum()), seasons_played=int(gg.season.nunique()), seasons6=int(len(q6)))
            if q6.empty: out[(nm, s)] = o; continue
            def share(f, ok):
                if int(f.season) in ok:
                    ty = f.tryd - f.tsky
                    return float((f.ry - f.sky) / f.games / (ty / f.tg)) if ty > 0 else None
                return float(0.795 * (f.ry / f.games / (f.tryd / f.tg)) + 0.079) if f.tryd > 0 else None
            f = q6.iloc[-1]
            sh = [(share(r, ok_all), r.games) for r in q6.itertuples()]; sh = [(a, b) for a, b in sh if a is not None]
            o.update(final_cs=share(f, ok_cs), best=max(a for a, _ in sh) if sh else None,
                     career=sum(a * b for a, b in sh) / sum(b for _, b in sh) if sh else None, fin_season=int(f.season))
            marked = int(f.season) in ok_all
            o.update(sack_rate=f.sk / (f.att + f.sk) if marked else None, ypa=f.pyd / f.att, tdr=f.ptd / f.att, intr=f.pint / f.att,
                     anya=(f.pyd + 20 * f.ptd - 45 * f.pint + f.sky) / (f.att + f.sk) if marked else None)
            out[(nm, s)] = o
    return out


pairs = [(r["n"], r["yr"]) for r in S]
# the real helper first: it may fetch a sack season the cache lacks (Dec 14: 2009, for the 2011 class), and the lab's
# own reading must see the same files (the first run read them before it and estimated 2009's sacks; README)
CS = Q.carry_share(pairs)
CO = college(pairs)
# ---------------------------------------------------------------- self-check 1: the real helper's final-season share
mine = np.array([np.nan if (CO.get(p) or {}).get("final_cs") is None else CO[p]["final_cs"] for p in pairs])
real = np.array([np.nan if CS.get(p) is None else CS[p] for p in pairs])
same_missing = np.array_equal(np.isnan(mine), np.isnan(real)); m = ~np.isnan(real)
diff = float(np.max(np.abs(mine[m] - real[m]))) if m.any() else 0.0
print(f"SELF-CHECK 1 final-season share = qb_model.carry_share for every QB: max diff {diff:.2e}, same missing QBs {same_missing} "
      f"({int(np.isnan(real).sum())} missing)")
assert same_missing and diff < 1e-9
vf = ~np.isnan(real) & ~np.isnan(cs_file)
print(f"   (info) carry_share against the file's cs (data/qb-cs.csv history): {int(np.sum(np.abs(100 * real[vf] - cs_file[vf]) < 0.05))} of {int(vf.sum())} within 0.05 pts"
      if np.nanmax(real) < 2 else f"   (info) carry_share against the file's cs: {int(np.sum(np.abs(real[vf] - cs_file[vf]) < 0.05))} of {int(vf.sum())} within 0.05")

# ---------------------------------------------------------------- draft age, Combine size
dp = pd.read_csv(os.path.join(CACHE, "draft_picks.csv")); dq = dp[dp.position == "QB"].set_index(["season", "pick"])
cb = pd.read_csv(os.path.join(CACHE, "combine.csv"))
def inches(h):
    try: a, b = str(h).split("-"); return int(a) * 12 + int(b)
    except Exception: return None
CBi = {r.pfr_id: (inches(r.ht), r.wt) for r in cb.itertuples() if isinstance(r.pfr_id, str)}
age, ht, wt = [], [], []
for r in S:
    x = dq.loc[(r["yr"], r["pk"])] if (r["yr"], r["pk"]) in dq.index else None
    age.append(float(x.age) if x is not None and pd.notna(x.age) else np.nan)
    c = CBi.get(x.pfr_player_id) if x is not None else None
    ht.append(np.nan if not c or c[0] is None else float(c[0])); wt.append(np.nan if not c or pd.isna(c[1]) else float(c[1]))
age, ht, wt = np.array(age), np.array(ht), np.array(wt)
col = lambda k: np.array([np.nan if (CO.get(p) or {}).get(k) is None else float(CO[p][k]) for p in pairs])
sp = col("seasons_played")
CAND = {
    "C1a best-season rushing share (replaces final)": ("rep", col("best")),
    "C1b career rushing share (replaces final)": ("rep", col("career")),
    "C2a log(career pass attempts)": ("add", np.log1p(col("career_att"))),
    "C2b college games with 15+ attempts": ("add", col("g15")),
    "C2c 6+-game seasons": ("add", col("seasons6")),
    "C3a final-season sack rate": ("add", col("sack_rate")),
    "C3b final-season yards / attempt": ("add", col("ypa")),
    "C3c final-season adj. net yards / attempt": ("add", col("anya")),
    "C3d final-season TD rate": ("add", col("tdr")),
    "C3e final-season INT rate": ("add", col("intr")),
    "C4a age at draft": ("add", age),
    "C4b early declare (3 or fewer seasons or age < 21.5)": ("add", np.where(np.isnan(sp) & np.isnan(age), np.nan, ((np.nan_to_num(sp, nan=9) <= 3) | (np.nan_to_num(age, nan=99) < 21.5)).astype(float))),
    "C5a height (Combine)": ("add", ht),
    "C5b weight (Combine)": ("add", wt),
    "C5c weight under 210 (Combine)": ("add", np.where(np.isnan(wt), np.nan, (wt < 210).astype(float))),
}
assert len(CAND) == 15

# ---------------------------------------------------------------- self-checks 2-3
fs = col("fin_season")
y13 = np.where(fs == 2013)[0]
bad13 = [pairs[i][0] for i in y13 if not np.isnan(CAND["C3a final-season sack rate"][1][i]) or not np.isnan(CAND["C3c final-season adj. net yards / attempt"][1][i])]
print(f"SELF-CHECK 3 final season 2013 (sacks not marked): {len(y13)} QBs ({', '.join(pairs[i][0] for i in y13[:6])}{'...' if len(y13) > 6 else ''}); sack rate / ANY/A missing for all: {not bad13}")
assert len(y13) > 0 and not bad13
print("SELF-CHECK 2 spread and coverage:")
for k, (_, v) in CAND.items():
    n = int(np.sum(~np.isnan(v))); u = len(set(v[~np.isnan(v)].round(6)))
    assert u > 1, f"{k} is constant"
    print(f"   {k:<54} {n:>3} of 150 non-missing, {u} distinct values{'  THIN (under 100)' if n < 100 else ''}")


# ---------------------------------------------------------------- fit and scoring (qb_model.py fitp, leave one class out)
def loso(X, y):
    p = np.full(len(y), np.nan)
    for c in sorted(set(yrs)):
        te = yrs == c; tr = ~te
        med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
        p[te] = LogisticRegression(C=0.3, max_iter=2000).fit((Xf[tr] - mu) / sd, y[tr].astype(int)).predict_proba((Xf[te] - mu) / sd)[:, 1]
    return p
lossv = lambda p, y: -(y * np.log(np.clip(p, 1e-9, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-9, 1)))
rd1, top = pk <= 32, ph_ship >= 40
base = np.c_[lp, real * (100 if np.nanmax(real) < 2 else 1)]
pb, pb16 = loso(base, up), loso(base, sf)
LB, LB16 = lossv(pb, up), lossv(pb16, sf)
print(f"\nSELF-CHECK 4 baseline (log pick + carry_share's final share): 20+ log loss {LB.mean():.4f} (0.3296), 16+ {LB16.mean():.4f} (0.3407)")
assert round(LB.mean(), 4) == 0.3296 and round(LB16.mean(), 4) == 0.3407
cls = sorted(set(yrs)); ci = {c: np.where(yrs == c)[0] for c in cls}
rb = random.Random(7); BOOT = [[rb.choice(cls) for _ in cls] for _ in range(3000)]
def bstat(dl):
    sm = {c: dl[ci[c]].sum() for c in cls}; nn = {c: len(ci[c]) for c in cls}
    v = np.sort([sum(sm[c] for c in b) / sum(nn[c] for c in b) for b in BOOT]); return v[150], v[2849], float(np.mean(v < 0))
auc = lambda p, y, mk: roc_auc_score(y[mk], p[mk])
b_rd1 = auc(pb, up, rd1)
print(f"baseline AUC all {auc(pb, up, rd1 | ~rd1):.3f}, Round 1 {b_rd1:.3f} ({rd1.sum()} QBs), top 27 {auc(pb, up, top):.3f}\n")
rs = np.random.default_rng(11)
def shuffled(v):
    w = v.copy()
    for c in cls:
        i = ci[c]; w[i] = v[i][rs.permutation(len(i))]
    return w
rows = []
for k, (kind, v) in CAND.items():
    X = np.c_[lp, v] if kind == "rep" else np.c_[base, v]
    p, p16 = loso(X, up), loso(X, sf)
    dl = lossv(p, up) - LB; lo, hi, win = bstat(dl)
    noise, moved = [], 0
    for _ in range(200):
        w = shuffled(v); moved += not np.array_equal(np.nan_to_num(w, nan=-1e9), np.nan_to_num(v, nan=-1e9))
        Xn = np.c_[lp, w] if kind == "rep" else np.c_[base, w]
        noise.append(lossv(loso(Xn, up), up).mean() - LB.mean())
    assert moved == 200, f"{k}: {200 - moved} shuffles moved no value"
    beat = float(np.mean(np.array(noise) > dl.mean()))
    r1 = auc(p, up, rd1)
    ok = hi < 0 and r1 > b_rd1 and beat >= 0.95
    rows.append((k, int(np.sum(~np.isnan(v))), dl.mean(), lo, hi, win, auc(p, up, rd1 | ~rd1), r1, auc(p, up, top), (lossv(p16, sf) - LB16).mean(), beat, ok))
    print(f"{k:<54} n {rows[-1][1]:>3} | 20+ LL {lossv(p, up).mean():.4f} change {dl.mean():+.4f} (90% {lo:+.4f} to {hi:+.4f}; beats base in {100 * win:4.1f}%)"
          f" | AUC all {rows[-1][6]:.3f} Rd1 {r1:.3f} top27 {rows[-1][8]:.3f} | 16+ change {rows[-1][9]:+.4f} | beats {100 * beat:5.1f}% of shuffles | {'PASS' if ok else 'fail'}", flush=True)
print(f"\nPASS RULE (PLAN.md): 90% range below 0, Round 1 AUC above {b_rd1:.3f}, beats 95% of 200 within-class shuffles.")
print(f"Passed: {sum(r[-1] for r in rows)} of {len(rows)}: {', '.join(r[0] for r in rows if r[-1]) or 'none'}")
print("Note: for C1 (a replacement for the real share) the shuffle floor is trivially beaten; rules 1 and 2 decide C1.")
