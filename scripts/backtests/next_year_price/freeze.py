"""J113's form, frozen for January (PLAN.md, "For January"). No scoring here.
  python freeze.py RAW PRICES.csv DP_DIR REPO            writes form.json: the line of each look, fitted on every season it has
  python freeze.py RAW PRICES.csv DP_DIR REPO --jan      the one read: base season 2025, outcome 2026, RB and TE; refuses until every 2026 regular-season game is final
  REHEARSE=1 ... --jan                                   the same steps a year earlier (base 2024, already scored in out/run.txt), fitted without it"""
import json, os, sys
import numpy as np, pandas as pd
import lab as L
from sklearn.linear_model import LogisticRegression
HERE = os.path.dirname(os.path.abspath(__file__))
X = lambda q, p0: np.column_stack([L.lg(p0), np.log(q.place)] + [(q.pos == p).astype(float) for p in L.POS[1:]])

def form(D, seasons):
    R = D[D.season.isin(seasons)]; p0 = pd.Series(np.nan, R.index)
    for pos in L.POS:
        for q in seasons: a = D[D.pos == pos]; v = a[a.season == q]; p0[v.index] = L.page(a[a.season != q], v, pos)
    x = X(R, p0.values); mu, sd = x.mean(0), x.std(0) + 1e-9; m = LogisticRegression(C=1.0, max_iter=4000).fit((x - mu) / sd, R.y); b = m.coef_[0] / sd
    return dict(start=float(m.intercept_[0] - (b * mu).sum()), page=float(b[0]), place=float(b[1]), WR=float(b[2]), TE=float(b[3]), rows=len(R), seasons=[min(seasons), max(seasons)])

def use(f, q, p0): z = f["start"] + f["page"] * L.lg(p0) + f["place"] * np.log(q.place) + q.pos.map({"RB": 0, "WR": f["WR"], "TE": f["TE"]}); return 1 / (1 + np.exp(-z))

def with_place(D, i): pl, _ = L.places(i); return D.assign(place=[min(pl.get((a, s), L.NOT_ON), L.NOT_ON) for a, s in zip(D.player_id, D.season)])

if __name__ == "__main__":
    jan, reh = "--jan" in sys.argv, bool(os.environ.get("REHEARSE")); SE = {1: range(2019, 2025), 2: range(2014, 2025)}
    if not jan:
        D = L.base(); F = {str(i): form(with_place(D, i), SE[i]) for i in (1, 2)}; json.dump(F, open(f"{HERE}/form.json", "w"), indent=1); print(json.dumps(F, indent=1)); sys.exit()
    Y = 2024 if reh else 2025; said, TXT = [], f"{HERE}/out/jan.txt"; sys.path.insert(0, os.path.join(HERE, "..")); from season_final import read_once, tell
    if not reh:
        read_once(TXT, L.RAW)
        g = pd.read_csv(f"{L.RAW}/games.csv", low_memory=False); g = g[(g.season == 2026) & (g.game_type == "REG")]
        if not len(g) or g.home_score.isna().any(): sys.exit("2026 isn't final: nothing read")
    F = json.load(open(f"{HERE}/form.json"))
    wk = pd.concat([pd.read_csv(f"{L.RAW}/stats_{y}.csv", low_memory=False, usecols=lambda c: c in L.NL.WEEK_COLS) for y in range(L.FIRST - 1, Y + 2)])
    r = L.P.dropna(subset=["gsis_id"]).drop_duplicates("gsis_id").set_index("gsis_id").rookie_season
    D = pd.concat([L.ST.base(L.NL.season_table(wk, L.P, p), p, L.FIRST, Y).assign(pos=p) for p in L.POS], ignore_index=True); D = D[D.player_id.map(r) < Y].reset_index(drop=True)      # a rookie of the base season has no price from before it; the class of 2024 may be read by then (JANUARY_PLAN.md)
    for i, win in ((1, (f"{Y}-12-20", f"{Y + 1}-02-10")), (2, (f"{Y + 1}-08-10", f"{Y + 1}-09-04"))):
        f = form(with_place(D[D.season < Y], i), [s for s in SE[i] if s < Y]) if reh else F[str(i)]; day, k = L.dp(*win); T = D[(D.season == Y) & (D.pos != "WR")]; T = T.assign(place=[min(k.get(a, L.NOT_ON), L.NOT_ON) for a in T.player_id]); p0 = pd.Series(np.nan, T.index)
        for pos in ("RB", "TE"): t = T[T.pos == pos]; p0[t.index] = L.page(D[(D.pos == pos) & (D.season < Y)], t, pos)
        n = use(f, T, p0.values); a, b = L.ll(p0.values, T.y).mean(), L.ll(n.values, T.y).mean(); A = [100 * L.auc(v.values, T.y.values) for v in (p0, n)]
        said.append(f"{'REHEARSAL ' if reh else ''}look {i} ({day}): {len(T)} backs and tight ends of {Y}, {int(T.y.sum())} repeated; log loss {a:.4f} -> {b:.4f}; right order {A[0]:.1f} -> {A[1]:.1f} in 100: {'holds' if b < a and A[1] > A[0] else 'does not hold'}")
    print("\n".join(said)) if reh else tell(TXT, said)
