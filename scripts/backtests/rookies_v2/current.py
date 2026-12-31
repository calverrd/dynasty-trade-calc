"""The 2024-2026 rookies' odds, trained on classes 2011-2023. python3 current.py  ->  <pos>_current.csv (2025 and 2026, for the tab), locked_2024_2026.csv and its hash

    python3 current.py --season      # this season's class alone, its rows replaced in <pos>_current.csv (the Tuesday job)

2024 and 2025: at the end of their rookie years. 2026: after each game so far. No later season of these classes is read (build.py leaves them blank). The locked file is for the record only (PLAN.md): whatever it shows, no model changes because of it.
Four decimals are kept (Dec 22 2026, confirmation pass): the page rounds down, and with two a 19.3986 read 19.40 and then 19.4.
This season's class (Dec 22 2026, for the weekly run):
  Each rookie stands at his own team's game. Before, all of them stood at the lowest count, so one who had changed teams and so missed his bye was a game behind (Justin Joly, Week 15).
  The fits are the ones that were graded, Games 4-15 and the season's end. A quarterback's season has a 17th game, so after his 16th the converted live model, one fit over the whole season, is read at game 16 without fitting on it.
  The first weeks of a season (Dec 31 2026): the Years 1-3 odds and the career number were graded from a team's 4th game on, so before it they're blank. His Years 2-4 odds, what the tab shows, start with the draft. Until then this file stopped in Weeks 1 to 3.
  Once the weeks his hit counts are over, season.py has filled in his Year 1, and he is scored the way the past classes are at the end of the rookie year. Until then a rookie a game ahead of the others stays one game short of the end.
y24_10, y24_12...: his odds of each mark over Years 2-4, what the tab shows since Dec 28 (ahead.py, PLAN.md Amendments 6 and 7); y24_d the draft-day ones at the hit mark (since Amendment 8 his draft-day odds with nothing else in them, ahead.plain), y24_g1... after each game, y24_proj the projection.
proj and c10, c12...: his projection and his career odds at each mark, for the opened row (ladder.py).
"""
import sys; ONE = "--season" in sys.argv      # read here: grade.py clears the command line
import hashlib, os, warnings
import numpy as np, pandas as pd
import ahead as H, forms as F, grade as G
from career import career, moves, states
from nextup import future
from ladder import GRIDS, SHOWS, careers, curve
from season import NOW, put
from seasons import HELD
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore"); HERE = G.HERE; LOCK = []


def converted(A, S, tr, label="hit", more=()):
    """the live rookie model converted (forms.pooled), fit once on every class to G.LAST over the games in A: {game: odds for the rows not in tr}. more: other games to read off the same fit"""
    P = pd.concat([A[k].assign(i=range(len(A[k]))) for k in A]); X = lambda d: (lambda x, t: np.hstack([x, x * t, t, t * t]))(d[S["live"]].values.astype(float), d.t.values[:, None]); T = P[P.i.isin(np.where(tr)[0]) & (P.gP >= 2) & (P.yr >= S["first"])]; z = F.z_(X(T)); out = {}
    M = [(lambda y: LogisticRegression(C=S["C"], max_iter=4000).fit(z(X(T)), y) if y.nunique() > 1 else float(y.mean()))((T[label] >= r - 1e-9).astype(int)) for r in S["rungs"]]      # a mark nobody has reached (the projection asks up to 30) is a plain 0
    for k, D in {**A, **dict(more)}.items(): Q = D[~tr]; p = np.minimum.accumulate(np.column_stack([np.full(len(Q), m) if isinstance(m, float) else m.predict_proba(z(X(Q)))[:, 1] for m in M]), 1); p[Q.gP.values < 2] = np.nan; out[k] = p
    return out


for pos, S in F.SPEC.items():
    R, W = G.load(pos); W = W.copy(); R["prior"] = G.draft_day(pos, R)[0]; R["nx"] = R[["y2", "y3"]].max(axis=1) if S["kind"] == "one" else (R.y2 + R.y3) / 2; tr = (R.yr <= G.LAST).values; j = S["rungs"].index(S["head"]); assert R[R.yr > G.LAST][["y2", "y3", "hit", "best_any"]].isna().all().all()
    me = W.yr == NOW; over = bool(R[R.yr == NOW].y1.notna().all())
    if not over: W.loc[me, "k"] = W.k[me].clip(upper=16 if S["kind"] == "one" else 15)      # the last game before the end
    own = W[me].groupby("pick").k.max()
    A = states(R, W, S, G.KS); low, more = ({} if over else states(R, W, S, sorted({int(k) for k in own.unique() if k not in A and (k < min(G.KS)) == b})) for b in (True, False)); B = {**A, **more}; f, c = F.paths(S, ("main", "next")), career(S, moves(W[W.yr <= G.LAST])); live, ln = (converted(A, S, tr, label, more) for label in ("hit", "nx")); rows = []
    D = H.season(R, W, S, H.KS + ([16] if S["kind"] == "one" else [])); first = H.draft_day(pos, R)[0]; go, how, _ = H.ship(D, first, H.spread(W, R, S), future(pos, R)[1], R.yr.values, S); v24 = future(pos, R)[1]; flat, wide = (H.plain(first, v24, ~np.isnan(v24), g)(first) for g in (S["rungs"], H.GRID)); flat_mid = H.middle(wide, H.GRID); print(f"{pos}: Years 2-4 by the form '{how[0]}'{', stretched' if how[1] else ''}")
    def ahead(i, last):
        """his odds over Years 2-4 at the draft, after each game to his last one, and where he stands now"""
        q = D[(D.i == i) & (D.k <= last if last != F.FINAL else D.k < 16) | (D.i == i) & (D.k == last)].sort_values("k"); p, mid = go(q, first, True); k = q.k.values; o = {f"y24_{g}": round(100 * p[-1, a], 4) for a, g in enumerate(S["rungs"])}; o.update({f"y24_d{g}": round(100 * flat[i, a], 4) for a, g in enumerate(S["rungs"])}); o.update(y24_d=round(100 * flat[i, j], 4), y24_dproj=round(flat_mid[i], 4), y24_proj=round(mid[-1], 4), **{f"y24_g{x}": round(100 * p[k == x][0, j], 4) for x in range(1, 17) if (k == x).any()}); return o
    fine = {**S, "rungs": GRIDS[SHOWS[pos]]}; ff, lf, cm = (F.paths(fine, ("main",)), None, careers(S, moves(W[W.yr <= G.LAST]))) if SHOWS[pos] == "new" else (None, converted(A, fine, tr, "hit", more), careers(S, moves(W[W.yr <= G.LAST])))
    for y in (NOW,) if ONE else range(G.LAST + 1, NOW + 1):
        q = (R.yr == y).values; wait = y == NOW and not over; ks = sorted(k for k in B if k <= own.max()) if wait else G.KS; new = {k: f(B[k][tr], B[k][q]) for k in ks}; car = {k: c(B[k][tr], B[k][q])["career"][:, 0] for k in ks}; w = np.where(q[~tr])[0]; E = {k: list(D_[q].itertuples()) for k, D_ in {**({k: B[k] for k in ks}), **(low if wait else {})}.items()}      # low: his games, before the older odds start
        at = sorted(int(k) for k in own.unique() if k >= min(G.KS)) if wait else [F.FINAL]; floor = 0.0 if wait else R.y1.values[q].astype(float) * (1 if S["kind"] == "one" else .5); PJ = {k: curve(ff(B[k][tr], B[k][q])["main"] if ff else lf[k][w], floor, fine["rungs"]) for k in at}; CM = {k: cm(B[k][tr], B[k][q])["c"] for k in at}
        for i, r in enumerate(E[max(E, key=lambda k: (k in B, k))]):
            e = int(own[r.pick]) if wait else F.FINAL; x = E[e][i]; ok = e in at; n = lambda f: round(f(), 4) if ok else np.nan      # ok: from his team's 4th game on. Until then he has no Years 1-3 odds and no career number, and the page doesn't ask for them
            o = dict(name=r.name, yr=r.yr, rd=r.rd, pick=r.pick, rank=r.rank, team_games=int(x.tg), y1=r.y1, games=int(x.gP), hurt=int(x.gH), benched=int(x.gB), ppg=round(x.ppg, 4), draft_day=round(100 * F.sig(r.prior), 4), next=n(lambda: 100 * new[e]["next"][i, j]), livenext=n(lambda: 100 * ln[e][w[i], j]), career=n(lambda: 100 * car[e][i]), proj=n(lambda: PJ[e][i]), **{f"c{g}": n(lambda: 100 * CM[e][i, a]) for a, g in enumerate(S["rungs"])})
            for a, g in enumerate(S["rungs"]): o[f"new{g}"], o[f"live{g}"] = n(lambda: 100 * new[e]["main"][i, a]), n(lambda: 100 * live[e][w[i], a])
            for k in [k for k in ks if k <= e] if wait else ks[:-1]: o[f"new_g{k}"], o[f"live_g{k}"], o[f"career_g{k}"], o[f"gp_g{k}"] = round(100 * new[k]["main"][i, j], 4), round(100 * live[k][w[i], j], 4), round(100 * car[k][i], 4), int(E[k][i].gP)
            o.update(ahead(np.where(q)[0][i], e)); rows.append(o)
    O = pd.DataFrame(rows); O = O.astype({n: "Int64" for n in O if n.startswith("gp_g")}); p = os.path.join(HERE, f"{pos.lower()}_current.csv")
    if ONE: put(p, O)
    else: O[~O.yr.isin(HELD)].to_csv(p, index=False); LOCK.append(O[["name", "yr", "pick", "team_games", "games", "draft_day", "next", "career"] + [f"{m}{g}" for m in ("new", "live") for g in S["rungs"]]].rename(columns={f"{m}{g}": f"{m}_mark{a + 1}" for m in ("new", "live") for a, g in enumerate(S["rungs"])}).assign(pos=pos))
    print(f"{pos}: {NOW} rookies {'at the end of the rookie year' if over else f'after {own.mode().max()} team games'}"); print(O[O.yr == NOW].sort_values(f"new{S['head']}", ascending=False)[["name", "pick", "games", "hurt", "ppg", "draft_day", f"new{S['head']}", f"live{S['head']}", "next", "career"]].head(10).to_string(index=False))
if ONE: sys.exit()
p = os.path.join(HERE, "locked_2024_2026.csv"); now = pd.concat(LOCK, ignore_index=True)
if not os.path.exists(p): now.to_csv(p, index=False); h = hashlib.sha256(open(p, "rb").read()).hexdigest(); open(os.path.join(HERE, "locked.sha256"), "w").write(f"{h}  locked_2024_2026.csv\n"); print("locked", h)
else:      # a lock is written once. A rerun only says how far today's odds are from it
    old = pd.read_csv(p); m = old.merge(now, on=["pos", "yr", "pick"], suffixes=("_o", "_n")); d = (m.new_mark3_o - m.new_mark3_n).abs(); shut = old.yr > G.LAST; assert len(m) == shut.sum() == len(now), (len(m), len(old), len(now)); print(f"the lock stands ({hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8]}): {(d > .05).sum()} of the {len(m)} rookies still shut at the hit mark have moved since, by {d.max():.1f} points at most")
