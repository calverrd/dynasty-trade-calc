"""The 2024-2026 rookies' odds, trained on classes 2011-2023. python3 current.py  ->  <pos>_current.csv (2025 and 2026, for the tab), locked_2024_2026.csv and its hash

2024 and 2025: at the end of their rookie years. 2026: after each game so far. No later season of these classes is read (build.py leaves them blank). The locked file is for the record only (PLAN.md): whatever it shows, no model changes because of it.
Four decimals are kept (Dec 22 2026, confirmation pass): the page rounds down, and with two a 19.3986 read 19.40 and then 19.4.
"""
import hashlib, os, warnings
import numpy as np, pandas as pd
import forms as F, grade as G
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore"); HERE = G.HERE; LOCK = []


def converted(A, S, tr, label="hit"):
    """the live rookie model converted (forms.pooled), fit once on every class to 2023: {game: odds for the rows not in tr}"""
    P = pd.concat([A[k].assign(i=range(len(A[k]))) for k in A]); X = lambda d: (lambda x, t: np.hstack([x, x * t, t, t * t]))(d[S["live"]].values.astype(float), d.t.values[:, None]); T = P[P.i.isin(np.where(tr)[0]) & (P.gP >= 2) & (P.yr >= S["first"])]; z = F.z_(X(T)); out = {}
    M = [LogisticRegression(C=S["C"], max_iter=4000).fit(z(X(T)), (T[label] >= r - 1e-9).astype(int)) for r in S["rungs"]]
    for k in A: Q = A[k][~tr]; p = np.minimum.accumulate(np.column_stack([m.predict_proba(z(X(Q)))[:, 1] for m in M]), 1); p[Q.gP.values < 2] = np.nan; out[k] = p
    return out


for pos, S in F.SPEC.items():
    R, W = G.load(pos); R["prior"] = G.draft_day(pos, R)[0]; R["nx"] = R[["y2", "y3"]].max(axis=1) if S["kind"] == "one" else (R.y2 + R.y3) / 2; tr = (R.yr <= G.LAST).values; j = S["rungs"].index(S["head"]); assert R[R.yr > G.LAST][["y2", "y3", "hit", "best_any"]].isna().all().all(); now = int(W[W.yr == 2026].groupby("pick").k.max().min()); A = {k: F.after(R, W, k, S) for k in G.KS}
    f, c, live = F.paths(S, ("main", "next")), G.career(S), converted(A, S, tr); ln = converted(A, S, tr, "nx"); rows = []
    for y in (2024, 2025, 2026):
        q = (R.yr == y).values; ks = [k for k in G.KS if (k <= now if y == 2026 else True)]; new = {k: f(A[k][tr], A[k][q]) for k in ks}; car = {k: c(A[k][tr], A[k][q])["career"][:, 0] for k in ks}; e = ks[-1]; E = A[e][q].reset_index(drop=True); w = np.where(q[~tr])[0]
        for i, r in enumerate(E.itertuples()):
            o = dict(name=r.name, yr=r.yr, rd=r.rd, pick=r.pick, rank=r.rank, team_games=now if y == 2026 else int(r.tg), y1=r.y1 if y < 2026 else None, games=int(r.gP), hurt=int(r.gH), benched=int(r.gB), ppg=round(r.ppg, 4), draft_day=round(100 * F.sig(r.prior), 4), next=round(100 * new[e]["next"][i, j], 4), livenext=round(100 * ln[e][w[i], j], 4), career=round(100 * car[e][i], 4))
            for a, g in enumerate(S["rungs"]): o[f"new{g}"], o[f"live{g}"] = round(100 * new[e]["main"][i, a], 4), round(100 * live[e][w[i], a], 4)
            for k in ks[:-1] if y < 2026 else ks: o[f"new_g{k}"], o[f"live_g{k}"], o[f"career_g{k}"], o[f"gp_g{k}"] = round(100 * new[k]["main"][i, j], 4), round(100 * live[k][w[i], j], 4), round(100 * car[k][i], 4), int(A[k][q].gP.values[i])
            rows.append(o)
    O = pd.DataFrame(rows); O[O.yr > 2024].to_csv(os.path.join(HERE, f"{pos.lower()}_current.csv"), index=False); LOCK.append(O[["name", "yr", "pick", "team_games", "games", "draft_day", "next", "career"] + [f"{m}{g}" for m in ("new", "live") for g in S["rungs"]]].rename(columns={f"{m}{g}": f"{m}_mark{a + 1}" for m in ("new", "live") for a, g in enumerate(S["rungs"])}).assign(pos=pos))
    print(f"{pos}: 2026 rookies after {now} team games"); print(O[O.yr == 2026].sort_values(f"new{S['head']}", ascending=False)[["name", "pick", "games", "hurt", "ppg", "draft_day", f"new{S['head']}", f"live{S['head']}", "next", "career"]].head(10).to_string(index=False))
p = os.path.join(HERE, "locked_2024_2026.csv"); now = pd.concat(LOCK, ignore_index=True)
if not os.path.exists(p): now.to_csv(p, index=False); h = hashlib.sha256(open(p, "rb").read()).hexdigest(); open(os.path.join(HERE, "locked.sha256"), "w").write(f"{h}  locked_2024_2026.csv\n"); print("locked", h)
else:      # a lock is written once. A rerun only says how far today's odds are from it
    old = pd.read_csv(p); m = old.merge(now, on=["pos", "name", "yr", "pick"], suffixes=("_o", "_n")); d = (m.new_mark3_o - m.new_mark3_n).abs(); assert len(m) == len(old) == len(now); print(f"the lock stands ({hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8]}): {(d > .05).sum()} of {len(m)} rookies' odds at the hit mark have moved since, by {d.max():.1f} points at most")
