"""J65's 2024 class, once: lab.py --jan RAW [DRAFTS.json]. PLAN.md has the rule. The lists were locked on Dec 24 2026 (locked_2024.csv), so nothing about 2024 is chosen here."""
import hashlib, json, os

import numpy as np
import pandas as pd


def lock(lab, raw, out, w=None):
    """the 2024 lists, from classes 2011-2023 only (no 2024 result is read). w: another weight on the market, for second.py's reported list; None = the frozen list"""
    A = lab.Lab(raw, 2025); r = []
    for k, (l, fmt, _) in lab.LEAGUES.items():
        O = A.orders(fmt); y = A.worth(l, lab.YEARS, range(2011, 2024)); b = A.curve(y, {c: o for c, o in O.items() if c <= 2023}); T = {p: A.tier_worth(y, p) for p in lab.POS}; o = O[2024]; e = np.array([A.P[i] @ T[A.D.pos[i]] for i in o]); v = lab.value(b, np.arange(1, len(o) + 1), e) if w is None else lab.value(b, np.arange(1, len(o) + 1), e, w)
        r += [(k, n + 1, A.D.name[i], A.D.pos[i], int(A.D.pick[i]), round(float(v[n]), 3), int((v > v[n]).sum()) + 1) for n, i in enumerate(o)]
    pd.DataFrame(r, columns=["league", "market_place", "name", "pos", "pick", "value", "list_place"]).to_csv(out, index=False); return hashlib.sha256(open(out, "rb").read()).hexdigest()


def verdict(main, floor):
    """one kind of league (superflex or one QB): main = the 2024 class, its two leagues together; floor = the worst one class in twenty should be (PLAN.md)"""
    if main < floor: return "DON'T SHIP"
    return "SHIP, LABELED IN TESTING" + ("" if main > 0 else "; the page says it was behind the market on 2024")


def run(lab, raw, drafts, say):
    here = lab.HERE; f = os.path.join(here, "locked_2024.csv"); sha = hashlib.sha256(open(f, "rb").read()).hexdigest(); assert sha in open(os.path.join(here, "PLAN.md")).read(), "locked_2024.csv isn't the file the plan locked"
    A = lab.Lab(raw, 2026); Q = pd.read_csv(f); H = json.load(open(os.path.join(here, "out", "history.json"))); at = {(p, k): i for i, y, p, k in zip(A.D.index, A.D.yr, A.D.pos, A.D.pick) if y == 2024}; g = {}
    say(f"The 2024 class, Years 1-3 (2024-2026). Lists locked Dec 24 2026, sha256 {sha[:12]}")
    for k, (l, fmt, R) in lab.LEAGUES.items():
        q = Q[Q.league == k].sort_values("market_place"); y = A.worth(l, 3, [2024]); w = np.array([y[at[(p, n)]] for p, n in zip(q.pos, q.pick)]); m, x = lab.sim(-q.market_place.values.astype(float), q.value.values, w, l["teams"], R); g[k] = 100 * (x - m) / H["base"][k]; say(f"  League {k}: market {m:.0f}, list {x:.0f} ({g[k]:+.1f}% of the usual market haul)")
    res = {}
    for p, ks in lab.PAIRS.items(): main = float(np.mean([g[k] for k in ks])); fl = H["pairs"][p]["floor"]; res[p] = dict(main=main, floor=fl, verdict=verdict(main, fl)); say(f"MAIN, {p} (League {' and '.join(ks)}): {main:+.1f}%. VERDICT: {verdict(main, fl)}  (floor {fl:+.1f}%)"); say(f"  reported, with 2024 in, 14 classes: {lab.line(list(H['pairs'][p]['by_class'].values()) + [main])}")
    json.dump(dict(cls=2024, pairs=res), open(os.path.join(here, "out", "jan.json"), "w"), indent=1)      # lab.py --build puts it in the page's file (tested()); the page's words for each outcome were written Dec 24
    if drafts:
        lab.load_ids(A, raw); d = json.load(open(drafts))["drafts"]
        r = lab.replay(A, d, [2024], None, True, .5)      # one cut, named in PLAN.md before the look
        if len(r): say(f"  reported, real drafts, superflex, TE +0.5: {lab.replay_line(r)}")
