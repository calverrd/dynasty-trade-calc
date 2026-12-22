"""K2 where there is no posted line yet (Schedule Edge, 1-3 weeks ahead): the spread is then the estimate from each team's last 6 lines (kdst_log.lines_index), own pace as of today. Printed as PLAN.md says, no verdict filed.
Weights for season S from the closing-line fit on earlier seasons, as on the page."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forms import *
R = pd.read_pickle(f"{LAB}/kd/rows.pkl")["k"]; G = pd.read_csv(f"{RAW}/games.csv", low_memory=False); G = G[(G.game_type == "REG") & (G.season >= 2004)]; T = pd.read_pickle(f"{LAB}/kd/table.pkl"); L = []; say = lambda t="": (print(t, flush=True), L.append(str(t))); f = lambda v: None if pd.isna(v) else float(v); out = []
for y in range(2004, 2027):
    ok = T.k.notna() & T.live_k.notna() & T.season.between(FIRST, y - 1); w, c = fit(design(T[ok], "k"), (T[ok].k - T[ok].lg_k).values); g = G[G.season == y].sort_values(["week", "gameday", "gametime"]); K = R[R.season == y]; pts = {(r["tm"], r["w"]): KL.k_points(r) for r in K.to_dict("records")}
    roof = {(KL.tk(t), int(r.week)): r.roof for r in g.itertuples() for t in (r.home_team, r.away_team)}; last = 15 if y == 2026 else int(g.week.max())
    for now in range(3, last):
        rows = [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), f(r.spread_line) if r.week <= now else None, f(r.total_line) if r.week <= now else None, "dome" if r.roof == "dome" else "outdoors", None, None] for r in g.itertuples()]
        by, lgi = KL.lines_index({"g": rows}); h = [(t, v) for (t, ww), v in pts.items() if ww < now]; lk = np.mean([v for _, v in h]); own = pd.DataFrame(h, columns=["t", "p"]).groupby("t").p.agg(["sum", "size"]); own = (own["sum"] + 8 * lk) / (own["size"] + 8) - lk; s = lk / 7.81
        for (t, ww), ln in by.items():
            if not now < ww <= min(now + 3, last) or t not in own.index: continue
            r = roof[(t, ww)]; o = own[t]; dome, cold = float(r == "dome"), float(r == "outdoors" and ww >= 13)
            out.append((y, ww, ww - now, t, lk + .396 * o + s * (.155 * (ln["imp"] - lgi) + .573 * dome - .28), lk + float(np.dot(w, [ln["imp"] - lgi, ln["imp"] - ln["opp"], dome, o, cold])) + c, pts.get((t, ww), 0.0)))
D = pd.DataFrame(out, columns=["season", "week", "h", "tm", "live", "new", "k"]); say("# K2 against the live formula with estimated lines (weeks ahead); ranges 95%")
for h in (1, 2, 3):
    for lab, a, b in (("2004-2025", 2004, 2025), ("2018-2025", 2018, 2025), ("2026", 2026, 2026)): say(line(f"{h} week{'s' if h > 1 else ''} ahead, {lab}", compare(D[(D.h == h) & D.season.between(a, b)], "new", "live", "k")).split("\n")[0])
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "ahead.txt"), "w").write("\n".join(L) + "\n")
