"""Live win chance (PLAN.md). python3 -W ignore lab.py REPO GAMES_CSV LEAGUES_JSON [--dry]   LEAGUES_JSON (kept outside the repo): [[season, league_id, teams], ...]"""
import json, math, os, sys, urllib.request
import numpy as np, pandas as pd
ROOT, GAMES, LG = sys.argv[1:4]; DRY = "--dry" in sys.argv; rng = np.random.default_rng(1225); TM = {"LAR": "LA", "WSH": "WAS", "JAC": "JAX"}
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "lab"}), timeout=60)); Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
g = pd.read_csv(GAMES, low_memory=False); g = g[(g.game_type == "REG") & g.season.between(2022, 2025)]; g["ko"] = pd.to_datetime(g.gameday + " " + g.gametime)
KO = {(int(r.season), int(r.week), t): r.ko for r in g.itertuples() for t in (r.home_team, r.away_team)}
def moments(s, w):
    k = sorted(set(v for (a, b, _), v in KO.items() if a == s and b == w)); sun = [x for x in k if x.weekday() == 6]
    if not sun: return {}
    d = sun[0].normalize(); return {"after Saturday": d, "after Sunday 1 p.m. games": d + pd.Timedelta(hours=15, minutes=45), "after Sunday 4 p.m. games": d + pd.Timedelta(hours=19, minutes=30), "before Monday night": d + pd.Timedelta(hours=24)}
rows, n_l = [], 0
for season, lid, teams in json.load(open(LG)):
    if not 2022 <= int(season) <= 2025: continue
    s = int(season); f = f"{ROOT}/data/archive/sleeper-proj-{s}.csv.gz"; pr = pd.read_csv(f, dtype={"sleeper_id": str}); L = get(f"https://api.sleeper.app/v1/league/{lid}"); rec = float((L.get("scoring_settings") or {}).get("rec") or 0); n_l += 1
    col = "pts_ppr" if rec >= .75 else "pts_half_ppr" if rec >= .25 else "pts_std"; tep = float((L.get("scoring_settings") or {}).get("bonus_rec_te") or 0)
    pr["v"] = pr[col] + np.where(pr.pos == "TE", tep * pr.rec.fillna(0), 0); P = {(r.sleeper_id, int(r.week)): (r.v, TM.get(r.team, r.team) if isinstance(r.team, str) else None) for r in pr.itertuples()}
    end = int(L["settings"].get("playoff_week_start") or 15) - 1; W = {w: get(f"https://api.sleeper.app/v1/league/{lid}/matchups/{w}") for w in range(1, min(18, end + 3) + 1)}
    sc = {}
    for w in range(1, end + 1):
        for m in W[w]: sc.setdefault(m["roster_id"], []).append(m.get("points") or 0)
    sd = math.sqrt(sum(((np.array(v) - np.mean(v)) ** 2).sum() for v in sc.values()) / (sum(map(len, sc.values())) - len(sc)))
    for w, ms in W.items():
        by = {}
        for m in ms:
            if m.get("matchup_id") and m.get("starters") and (m.get("points") or 0) > 0: by.setdefault(m["matchup_id"], []).append(m)
        T = moments(s, w)
        for pair in by.values():
            if len(pair) != 2: continue
            a, b = pair; fa, fb = a["points"], b["points"]
            if fa == fb: continue
            def side(m, t):
                now = left = tot = 0
                for i, pid in enumerate(m["starters"]):
                    v, tm = P.get((str(pid), w), (0.0, None)); tm = tm or (TM.get(pid, pid) if str(pid).isalpha() else None); k = KO.get((s, w, tm)); tot += v; pts = (m.get("starters_points") or [0] * 99)[i] or 0
                    if t is not None and k is not None and k >= t: left += v
                    else: now += pts
                return now, left, tot
            _, _, ta = side(a, None); _, _, tb = side(b, None)
            if ta < 20 or tb < 20: continue
            y = float(fa > fb) if not DRY else float(rng.random() < .5); p0 = Phi((ta - tb) / (sd * math.sqrt(2)))
            for nm, t in T.items():
                na, la, _ = side(a, t); nb, lb, _ = side(b, t); var = sd * sd * (la / ta + lb / tb); d = na + la - nb - lb
                rows.append((s, lid, w, nm, y, p0, Phi(d / math.sqrt(var)) if var > 1e-6 else (1.0 if d > 0 else 0.0), la + lb, sd))
D = pd.DataFrame(rows, columns=["s", "l", "w", "t", "y", "p0", "p", "left", "sd"]); c = lambda p: p.clip(.005, .995); ll = lambda p, y: -(y * np.log(c(p)) + (1 - y) * np.log(1 - c(p))); D["d"] = ll(D.p0, D.y) - ll(D.p, D.y)
print(f"{'DRY RUN, RANDOM WINNERS' + chr(10) if DRY else ''}{n_l} league-seasons {D.s.min()}-{D.s.max()}, {len(D) // D.t.nunique()} games; weekly spread {D.sd.min():.0f} to {D.sd.max():.0f} points"); oks = []
for t in D.t.unique():
    q = D[(D.t == t) & (D.left > 0)]; k = q.groupby(["l", "w"]).d.agg(["sum", "size"]).values; bs = [(lambda z: z[:, 0].sum() / z[:, 1].sum())(k[rng.integers(0, len(k), len(k))]) for _ in range(5000)]; lo, hi = np.percentile(bs, [5, 95]); oks.append(lo > 0)
    print(f"  {t} ({len(q)} games with points still to come): log loss {ll(q.p0, q.y).mean():.3f} pre-game -> {ll(q.p, q.y).mean():.3f} live ({q.d.mean():+.3f}, 90% {lo:+.3f} to {hi:+.3f}); the favorite won {((q.p0 > .5) == q.y).mean():.0%} -> {((q.p > .5) == q.y).mean():.0%}")
q = D[D.left > 0]; print("  calibration, all moments, both sides of each game (said, got, n):"); pp, yy = np.r_[q.p, 1 - q.p], np.r_[q.y, 1 - q.y]; gap = []
for lo in (0, .2, .4, .6, .8):
    z = (pp >= lo) & (pp < lo + .2 + (lo == .8) * .01); gap.append((abs(pp[z].mean() - yy[z].mean()), z.sum())); print(f"    {lo:.0%}-{lo + .2:.0%}: {pp[z].mean():.0%}, {yy[z].mean():.0%}, {z.sum()}")
z = pp >= .95; print(f"    95%+: {pp[z].mean():.1%}, {yy[z].mean():.1%}, {z.sum()}"); cal = all(a <= .06 for a, n in gap if n >= 100); print(f"  {'PASS' if all(oks) and cal else 'fail'} (log loss {'better at every moment' if all(oks) else 'not better at every moment'}; calibration {'within 6 points' if cal else 'off by more than 6 points somewhere'})")
