"""J72, January, one QB, once: half and half against today's list on the class of 2024. PLAN.md, "After Fable's check", 3, has the rule; the lists were locked Dec 29 2026 (locked_2024_v2.csv).
  python jan_oneqb.py RAW          -> out/jan_oneqb.txt. Refuses until the 2026 regular season is final in RAW/games.csv
  python jan_oneqb.py --dry RAW    the same scoring on the class of 2023, whose result is on record (out/run.json); it reads the 2023-2025 seasons, as the filed run did, and no result of the classes of 2024-2026.
  Both first check that the thirteen classes' usual haul (USUAL) hasn't moved: the 2026 season must not change it"""
import hashlib, json, os, sys

import relist as Q
import numpy as np
import pandas as pd
J, HERE, DRAWS = Q.J, Q.HERE, 2000
USUAL = dict(C=167.70, D=157.03)   # the price's usual haul, 2011-2023, from the dry run of Dec 29 2026: a check, not a setting
sys.path.insert(0, os.path.join(HERE, "..")); from season_final import read_once, require_final  # noqa: E402


def lead(L, y, lists, base):
    """half and half less today's list, per cent of the price's usual haul, leagues C and D averaged. lists[(k, form)] = values in the order of the market's places; y[k] = the men's worth, same order"""
    d = {k: 100 * (Q.haul(J.LEAGUES[k][0], J.LEAGUES[k][2], lists[(k, "half")], y[k], n=DRAWS) - Q.haul(J.LEAGUES[k][0], J.LEAGUES[k][2], lists[(k, "today")], y[k], n=DRAWS)) / base[k] for k in "CD"}
    return float(np.mean(list(d.values()))), d


def usual(L):
    """the price's own haul, the mean of the thirteen classes: what the per cents are of, as in out/run.json"""
    r = {}
    for k in "CD": l, fmt, R = J.LEAGUES[k]; y = L.worth(l, 3, Q.C13).values; O = L.orders(fmt); r[k] = np.mean([Q.haul(l, R, -np.arange(1., len(O[c]) + 1), y[O[c]], n=DRAWS) for c in Q.C13])
    return r


def verdict(new, thirteen):
    a = np.array([*thirteen, new]); return "replaces today's list in one-QB leagues" if new > 0 and a.mean() > 0 and (a > 0).sum() >= 10 else "today's list stays"


def main(raw, dry):
    G = json.load(open(os.path.join(HERE, "out", "run.json")))["by_class"]; g = {k: json.loads(v) if isinstance(v, str) else v for k, v in G.items()}; old = np.array(g["oneqb|0|H"]) - np.array(g["oneqb|0|now"]); assert (old > 0).sum() == 9 and round(old.mean(), 1) == 10.5
    assert verdict(.1, old) != verdict(-.1, old) and verdict(0., old) == "today's list stays"
    if not dry: read_once(os.path.join(HERE, "out", "jan_oneqb.txt"), raw); require_final(os.path.join(raw, "games.csv"), ("stats_player_week|nfl_week",))
    L = J.Lab(raw, 2025 if dry else 2026); L.orders = lambda f: Q.orders(L, f); base = usual(L); lists, y = {}, {}
    assert all(abs(base[k] / USUAL[k] - 1) < .002 for k in "CD"), f"the thirteen classes' usual haul moved: {base} against {USUAL}. Find out why before reading 2024"
    if dry:
        for k in "CD": W = Q.League(L, k, L.P); o = W.O[2023]; y[k] = L.worth(W.l, 3, [2023]).values[o]; lists.update({(k, f): W.parts(2023, "now", w)[0][o] for f, w in (("today", .75), ("half", .5))})
        m, d = lead(L, y, lists, base); print(f"class of 2023: half and half {m:+.1f} over today's list ({', '.join(f'{k} {x:+.1f}' for k, x in d.items())}); on record {old[-1]:+.1f} (fewer draws)"); assert abs(m - old[-1]) < 3; print(verdict(m, old[:-1]), "(a dry run: means nothing)"); return
    f = os.path.join(HERE, "locked_2024_v2.csv"); sha = hashlib.sha256(open(f, "rb").read()).hexdigest(); assert sha in open(os.path.join(HERE, "PLAN.md")).read(), "locked_2024_v2.csv isn't the file the plan locked"
    F = pd.read_csv(f); at = {(p, k): i for i, c, p, k in zip(L.D.index, L.D.yr, L.D.pos, L.D.pick) if c == 2024}
    for k in "CD":
        q = {n: F[(F.league == k) & (F.form == n)].sort_values("market_place") for n in ("today", "half")}; assert list(zip(q["today"].pos, q["today"].pick)) == list(zip(q["half"].pos, q["half"].pick))
        w = L.worth(J.LEAGUES[k][0], 3, [2024]); y[k] = np.array([w[at[(p, n)]] for p, n in zip(q["today"].pos, q["today"].pick)]); lists.update({(k, n): v.value.values for n, v in q.items()})
    m, d = lead(L, y, lists, base); a = np.append(old, m); t = f"The class of 2024, one QB, Years 1-3 (2024-2026), {DRAWS} draws: half and half {m:+.1f} over today's list ({', '.join(f'{k} {x:+.1f}' for k, x in d.items())}). Fourteen classes: {a.mean():+.1f}, ahead in {(a > 0).sum()}. VERDICT: {verdict(m, old)}"
    print(t); open(os.path.join(HERE, "out", "jan_oneqb.txt"), "w").write(t + "\n")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3) != (sys.argv[1] == "--dry"): sys.exit(__doc__)
    main(sys.argv[-1], sys.argv[1] == "--dry")
