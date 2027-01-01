"""The live prospect models retrained on B2S -> data/prospects-beta.json, the file behind the Prospects page's "Prospects 2.0 Beta" tab (prospects.html). Nothing else reads it.

    python3 scripts/backtests/prospects_v3/live_on_b2s.py [repo root]      # first: the fits (live_on_b2s.csv, .json)
    python3 scripts/backtests/prospects_v3/make_beta_json.py [repo root]

No fitting here: odds, tiers and projections are copied; the matrix is counted from the rows. Results are written only for classes whose three years are over (through 2023).
The 2024 class is left out of everything here, the tier counts too: the January list still has to grade it.
"""
import hashlib, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", ".."); sys.argv = sys.argv[:1] + [ROOT]; sys.path.insert(0, HERE); from live_on_b2s import SPEC
import seasons; DONE, HELD, SEASON = seasons.THREE, list(seasons.HELD), seasons.NOW + 1
down = lambda x, k: None if pd.isna(x) else float(np.floor((float(x) + 1e-9) * k) / k); ppg, odds = lambda x: down(x, 100), lambda x: down(x, 10)      # rounded down, as the page shows them: a 13.98 isn't a 14, a 34.96% isn't a 35% (Blue Chip)
num = lambda x, d=1: None if pd.isna(x) else (int(round(float(x))) if d == 0 else round(float(x), d)); word = lambda x: x if isinstance(x, str) else None
MARKS = {"QB": [16, 18, 20, 22, 24, 26], "RB": [10, 12, 14, 16, 18, 20], "WR": [10, 12, 14, 16, 18, 20], "TE": [8, 10, 12, 14, 16, 18]}      # the matrix's columns, as on the live Tier matrix
BASE = ["n", "yr", "pk", "rd", "sc", "tier", "h", "s", "t", "any", "pb", "pl", "pi", "slot", "now", "nt", "b2s", "bs", "bsy", "x", "us", "dk", "b6", "c6"]      # x: the order the tab opens on (plans/order.md); us, dk: his place in his class at the position by x, and by pick. odds at the tier mark, the second mark, the top mark, any year at the tier mark; projected points (the middle of his outcomes), his chance of a season that counts, the middle if he has one (J130); draft slot alone; the live board's odds and tier; result, best season, its year; b6, c6: his card's two strips, B2S and any year at the six marks, whole percents rounded down
FACTS = {"QB": dict(ru=1, ty=word), "RB": dict(rs=1, nf=0), "WR": dict(rk=0, ed=0, bo=1), "TE": dict(ms=1, wt=0)}      # the live model's own inputs
T, G, ORD = pd.read_csv(os.path.join(HERE, "live_on_b2s.csv")), *(json.load(open(os.path.join(HERE, f"{n}.json"))) for n in ("live_on_b2s", "order")); assert ORD["opens"] == "x", "order.py sends the order back to the owner"
T["us"] = T.sort_values(["points", "p_head", "pick"], ascending=[False, False, True]).groupby(["pos", "yr"]).cumcount() + 1; T["dk"] = T.sort_values("pick", kind="stable").groupby(["pos", "yr"]).cumcount() + 1
versus = lambda p: dict(ours=ORD[p]["draft"]["now"], draft=ORD[p]["draft"]["was"], lo=ORD[p]["draft"]["lo"], hi=ORD[p]["draft"]["hi"], better=ORD[p]["draft"]["better"], classes=ORD[p]["draft"]["classes"], **({} if p == "all" else dict(hits=ORD[p]["hits"], top=ORD[p]["top"]["ours"], first=ORD[p]["top"]["first"])))


BEFORE = pd.read_csv(os.path.join(HERE, "..", "before_draft", "out", "rows.csv"))
def position(p):
    c, M, D = SPEC[p], MARKS[p], T[T.pos == p]; h = c["head"]; assert D[D.yr > DONE][["best_two", "best_any"]].isna().all().all(), f"a result after {DONE} is in the file"
    rows = [[r["name"], int(r["yr"]), int(r["pick"]), num(r["rd"], 0), word(r["school"]) or "", r["tier"], odds(r["p_head"]), odds(r["p_second"]), odds(r["p_top"]), odds(r["p_any"]), num(r["projected"]), odds(r["plays"]), num(r["if_plays"]), odds(r["slot"]), num(r["now"]), word(r["now_tier"]), ppg(r["best_two"]), ppg(r["best_any"]), num(r["best_any_year"], 0), num(r["points"], 2), int(r["us"]), int(r["dk"]), *([int(np.floor(r[f"{q}{i}"] + 1e-9)) for i in range(1, 7)] for q in "bc")]
            + [d(r[k]) if callable(d) else num(r[k], d) for k, d in FACTS[p].items()] for r in D[~D.yr.isin(HELD)].sort_values(["yr", "p_head", "pick"], ascending=[False, False, True]).to_dict("records")]
    i, j = M.index(h), len(BASE) - 2; assert all(r[j][i] == int(r[6]) and r[j + 1][i] == int(r[9]) and min(a - b for a, b in zip(r[j + 1], r[j])) >= 0 for r in rows), f"{p}: a strip doesn't say what the odds say"
    F, tiers, fields, matrix = D[D.yr <= DONE], list(c["tiers"].items()), BASE + list(FACTS[p]), []
    for n, _ in tiers:
        g = F[F.tier == n]; at = lambda col: [int((g[col] >= k - 1e-9).sum()) for k in M]; m = dict(tier=n, n=len(g), b2s=at("best_two"), any=at("best_any"), now={str(y): int(((D.yr == y) & (D.tier == n)).sum()) for y in sorted(D.yr[(D.yr > DONE) & ~D.yr.isin(HELD)].unique())}); matrix.append(m)
        q = [dict(zip(fields, r)) for r in rows if r[1] <= DONE and r[5] == n]; assert m["b2s"] == [sum(r["b2s"] >= k for r in q) for k in M] and m["any"] == [sum((r["bs"] or 0) >= k for r in q) for k in M], (p, n)      # the rows the page shows recount to the matrix
    # how far off his projected points usually are, each class held out (the owner, Dec 31: "is that something we've back tested?"; then "We should probably figure out a way to optimize that": J130). play, for quarterbacks: those given 0-25%, 25-50%, 50-75% and
    # 75% or more to have a season that counts: [from, men, how many had one]; off: how far the points were from it for the men who did
    q = [dict(zip(fields, r)) for r in rows if r[1] <= DONE]; off = [abs(r["pb"] - r["b2s"]) for r in q]; miss = dict(n=len(q), avg=round(float(np.mean(off)), 1), in3=int(round(100 * np.mean([x <= 3 for x in off]))))
    if p == "QB": some = [r for r in q if r["b2s"] > 0]; miss.update(none=len(q) - len(some), off=round(float(np.mean([abs(r["pi"] - r["b2s"]) for r in some])), 1), play=[[lo, len(w), sum(r["b2s"] > 0 for r in w)] for lo in (0, 25, 50, 75) for w in [[r for r in q if lo <= r["pl"] < lo + 25 + (lo == 75)]]])
    w = BEFORE[(BEFORE.pos == p) & ((p != "QB") | (BEFORE.y > 0))]; miss["early"] = dict(n=len(w), avg=round(float((w["ip_b" if p == "QB" else "mid_b"] - w.y).abs().mean()), 1), classes=[int(w.yr.min()), int(w.yr.max())])      # the same with a board's rank in place of his pick (before_draft/PLAN.md; a quarterback's: points if he plays, those who did)
    g = G[p]; print(f"{p}: {len(rows)} rows, classes {D.yr.min()}-{D.yr.max()} without {HELD}; tiers through {DONE} ({h}+): " + ", ".join(f"{m['tier']} {m['b2s'][M.index(h)]}/{m['n']}" for m in matrix))
    return dict(marks=M, head=h, second=c["second"], top=c["top"], tiers=[dict(name=n, min=x, max=tiers[i - 1][1] if i else 100) for i, (n, x) in enumerate(tiers)], fields=fields, rows=rows, matrix=matrix, grade=dict(classes=[int(F.yr.min()), int(F.yr.max())], n=len(F), auc=g["auc"], older=g["older"], order=versus(p), miss=miss), live=g["live"])


pos = {p: position(p) for p in ("WR", "RB", "TE", "QB")}; board = {g["board"] for g in G.values()}; assert len(board) == 1, board
# (Dec 31) the version is worked out from what is in the file. It was a date typed in, and the add-a-prospect box (beta-odds.js) goes by it: with new rows and the old weights the two would have looked like one build
out = dict(version=f"live-on-b2s {seasons.FLOOR}-{DONE} {hashlib.sha256(json.dumps(pos, sort_keys=True).encode()).hexdigest()[:10]}", board=board.pop(), season=SEASON, done=DONE, held=HELD, order=versus("all"), pos=pos); f = os.path.join(ROOT, "data", "prospects-beta.json")
json.dump(out, open(f, "w"), ensure_ascii=False, separators=(",", ":"), allow_nan=False); print("wrote", os.path.normpath(f), os.path.getsize(f) // 1024, "KB")
