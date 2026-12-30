#!/usr/bin/env python3
"""J64: is the shown projection still off when our half and Sleeper's number are far apart? PLAN.md has the rule. A check of the number as it is: no new form is scored, nothing live is written.
  python3 -I check.py --step0 LAB        the rebuilt rows against Dec 24's printout
  python3 -I check.py --run LAB RAW      after the season is final: the bands and the verdict
LAB = the working folder of dec24_day/README.md (swarm/dec-updates), after wk_page.py (wk_page.pkl). RAW = its downloads (games.csv)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np
import pandas as pd

POS = ["QB", "RB", "WR", "TE"]
TEST = [2022, 2023, 2024, 2025]
CUT, FLOOR, BAR = 3.0, 5.0, 0.5        # points: how far apart, how good one of the two has to say he is, the smallest lean that matters (PLAN.md, "Hand-set")
WINS, DRAWS, ALPHA = 3, 3000, 0.025    # seasons with the same sign; draws; two bands are read, so 97.5% ranges
FAR = ["ours 3+ above", "ours 3+ below"]; NEAR = "within 3"
DEC24 = dict(n=23144, now=5.836, sl=5.891)   # dec24_day/out/wk_page.txt, 2022-2025


def step0(lab):
    z = pd.read_pickle(os.path.join(lab, "wk_page.pkl")); t = z[z.season.isin(TEST)]; r = {c: float(((t[c] - t.ppr) ** 2).mean() ** 0.5) for c in ("now", "sl")}
    print(f"2022-2025: {len(t)} player-games (Dec 24: {DEC24['n']}); RMSE shown {r['now']:.3f} ({DEC24['now']}), Sleeper {r['sl']:.3f} ({DEC24['sl']})")
    if abs(len(t) / DEC24["n"] - 1) > 0.01 or any(abs(r[c] - DEC24[c]) > 0.02 for c in r): sys.exit("these aren't the rows the plan was written for: find out why first")
    return z


def banded(z, floor=FLOOR):
    """The rows with a number of our own and one of the two at `floor` or more, and the band each is in."""
    q = z[(z.has_ours > 0) & (z[["oursf", "sl"]].max(axis=1) >= floor)].reset_index(drop=True); g = q.oursf - q.sl
    return q.assign(band=np.select([g >= CUT, g <= -CUT], FAR, NEAR))


def lean(q, col="now"):
    """Projected minus actual, less the average of the within-3 band at the same position."""
    e = q[col] - q.ppr; near = e[q.band == NEAR].groupby(q.position).mean()
    return e - q.position.map(near)


def span(d, q, rng):
    """The range of the average of d, drawing whole players or whole season-weeks: the wider of the two."""
    best = None
    for k in (q.player_id.astype(str), q.season * 100 + q.week):
        t = pd.DataFrame(dict(k=k.to_numpy(), d=d.to_numpy())).groupby("k").d.agg(["sum", "count"]).to_numpy(); x = t[rng.integers(0, len(t), (DRAWS, len(t)))].sum(1); v = np.quantile(x[:, 0] / x[:, 1], [ALPHA / 2, 1 - ALPHA / 2])
        if best is None or v[1] - v[0] > best[1] - best[0]: best = v
    return best


def read(q, title, seed=64):
    """Every band printed; the far ones returned with what the rule needs."""
    rng = np.random.default_rng(seed); q = q.assign(d=lean(q)); out = {}; print(f"\n## {title}: {len(q)} player-games")
    for b in [NEAR] + FAR:
        t = q[q.band == b]
        if t.empty: print(f"{b}: none"); continue
        e = {c: t[c] - t.ppr for c in ("now", "sl", "oursf")}; closer = int((e["sl"].abs() < e["now"].abs()).sum())
        print(f"{b}: n {len(t)}, {t.player_id.nunique()} players | projected - actual: shown {e['now'].mean():+.2f}, Sleeper {e['sl'].mean():+.2f}, ours {e['oursf'].mean():+.2f} | squared error, shown against Sleeper {(e['now'] ** 2 - e['sl'] ** 2).mean():+.2f} | Sleeper closer than shown {closer}")
        if b == NEAR: continue
        lo, hi = span(t.d, t, rng); by = t.d.groupby(t.season).mean(); m = t.d.mean(); out[b] = dict(n=len(t), lean=m, lo=lo, hi=hi, same=int((np.sign(by) == np.sign(m)).sum()))
        print(f"   lean {m:+.2f} [97.5% {lo:+.2f}, {hi:+.2f}] | by season " + ", ".join(f"{s} {v:+.2f}" for s, v in by.items()) + " | by position " + ", ".join(f"{p} {t.d[t.position == p].mean():+.2f} ({(t.position == p).sum()})" for p in POS if (t.position == p).any()))
    return out


def fires(v):
    return {f"lean at least {BAR} either way": abs(v["lean"]) >= BAR, "range leaves out 0": v["lo"] > 0 or v["hi"] < 0, f"same sign in {WINS} of {len(TEST)} seasons": v["same"] >= WINS}


def decide(res):
    hit = [f"{b} ({'too high' if v['lean'] > 0 else 'too low'})" for b, v in res.items() if all(fires(v).values())]
    return "FIRES: " + "; ".join(hit) + ". PLAN.md has the one form, and it needs the owner's word" if hit else "NOTHING LEFT: J64 is closed"


def run(lab, raw):
    from season_final import require_final, thin
    from stamp import stamp
    g = require_final(os.path.join(raw, "games.csv"), ()); print(stamp(__file__)); z = step0(lab); t = z[z.season.isin(TEST)]; res = read(banded(t), "2022-2025, one of the two at 5+ (decides)")
    if set(res) != set(FAR): sys.exit("a far band is empty: not a test")
    read(banded(t, 0.0), "2022-2025, everybody (report only)"); n = z[z.season == 2026]
    if len(n) and thin(n, "wk_page.pkl", g): print("\n" + thin(n, "wk_page.pkl", g))      # report only: said, not stopped
    if len(n): read(banded(n), f"2026 Weeks {int(n.week.min())}-{int(n.week.max())}, one of the two at 5+ (report only; Weeks 1-15 aren't fresh)")
    print()
    for b, v in res.items(): print(f"{b}: " + "; ".join(f"{k} {'yes' if ok else 'NO'}" for k, ok in fires(v).items()))
    print("\nVERDICT: " + decide(res)); return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--step0"] and len(a) == 2: step0(a[1])
    elif a[:1] == ["--run"] and len(a) == 3: run(*a[1:])
    else: sys.exit(__doc__)
