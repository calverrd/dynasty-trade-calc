"""J64's 2024 class, once: lab.py --jan RAW [DRAFTS.json]. PLAN.md has the rule. The lists were locked on Dec 24 2026 (locked_2024.csv), so nothing about 2024 is chosen here."""
import hashlib, json, os

import numpy as np
import pandas as pd


def lock(lab, raw, out):
    """the 2024 lists, from classes 2011-2023 only (no 2024 result is read)"""
    A = lab.Lab(raw, 2025); r = []
    for k, (l, fmt, _) in lab.LEAGUES.items():
        O = A.orders(fmt); y = A.worth(l, lab.YEARS, range(2011, 2024)); b = A.curve(y, {c: o for c, o in O.items() if c <= 2023}); T = {p: A.tier_worth(y, p) for p in lab.POS}; o = O[2024]; e = np.array([A.P[i] @ T[A.D.pos[i]] for i in o]); v = lab.value(b, np.arange(1, len(o) + 1), e)
        r += [(k, n + 1, A.D.name[i], A.D.pos[i], int(A.D.pick[i]), round(float(v[n]), 3), int((v > v[n]).sum()) + 1) for n, i in enumerate(o)]
    pd.DataFrame(r, columns=["league", "market_place", "name", "pos", "pick", "value", "list_place"]).to_csv(out, index=False); return hashlib.sha256(open(out, "rb").read()).hexdigest()


def verdict(main, all_, floor):
    """main = the 2024 class, four leagues together; all_ = 2011-2024 by class; floor = the worst one class in twenty should be (PLAN.md)"""
    from lab import boot
    lo = boot(all_)[0]
    if lo <= 0 or main < floor: return "DON'T SHIP"
    return "SHIP" if main > 0 else "SHIP, LABELED IN TESTING"


def run(lab, raw, drafts, say):
    here = lab.HERE; f = os.path.join(here, "locked_2024.csv"); sha = hashlib.sha256(open(f, "rb").read()).hexdigest(); assert sha in open(os.path.join(here, "PLAN.md")).read(), "locked_2024.csv isn't the file the plan locked"
    A = lab.Lab(raw, 2026); Q = pd.read_csv(f); H = json.load(open(os.path.join(here, "out", "history.json"))); at = {(p, k): i for i, y, p, k in zip(A.D.index, A.D.yr, A.D.pos, A.D.pick) if y == 2024}; g = {}
    say(f"The 2024 class, Years 1-3 (2024-2026). Lists locked Dec 24 2026, sha256 {sha[:12]}")
    for k, (l, fmt, R) in lab.LEAGUES.items():
        q = Q[Q.league == k].sort_values("market_place"); y = A.worth(l, 3, [2024]); w = np.array([y[at[(p, n)]] for p, n in zip(q.pos, q.pick)]); m, x = lab.sim(-q.market_place.values.astype(float), q.value.values, w, l["teams"], R); g[k] = 100 * (x - m) / H["base"][k]; say(f"  League {k}: market {m:.0f}, list {x:.0f} ({g[k]:+.1f}% of the usual market haul)")
    main = float(np.mean(list(g.values()))); all_ = list(H["by_class"].values()) + [main]; say(f"  MAIN, four together: {main:+.1f}%"); say(f"  With 2024 in, 14 classes: {lab.line(all_)}"); say(f"VERDICT: {verdict(main, all_, H['floor'])}  (floor {H['floor']:+.1f}%)")
    if drafts:
        lab.load_ids(A, raw); d = json.load(open(drafts))["drafts"]
        for n, t, days in (("+0.5, first 3 days", .5, 3), ("+0.5, all", .5, None), ("no premium, all", 0, None)):
            r = lab.replay(A, d, [2024], days, True, t)
            if len(r): say(f"  reported, real superflex drafts {n}: {len(r)} drafts, list {r.list.mean():.0f} against the managers' own {r.real.mean():.0f} ({100 * (r.list.mean() / r.real.mean() - 1):+.0f}%); better from {100 * r.win.mean():.0f}% of seats, worse from {100 * r.lose.mean():.0f}%")
