#!/usr/bin/env python3
"""J149 (PLAN.md): J143, J146 and J148 on leagues none of them has read. usage: python3 fresh.py new NEW.json.gz OLD.json.gz OUT.json.gz | python3 fresh.py run ODDS.jsonl SLOTS.jsonl[,...] MOVES.jsonl
new: leaves out the leagues of the first set (known by their scores: no id is kept) and any that weren't played right through (one_odds/played.py). run: once; out/run.txt"""
import collections, gzip, importlib.util, json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.join(HERE, ".."); sys.path[:0] = [BT, os.path.join(BT, "one_odds")]; from stamp import stamp; from season_final import once; from played import played
LEAST, WORTH = 400, .785      # N337: leagues needed; half way from 0.57 to 1


def lab(d):
    sp = importlib.util.spec_from_file_location("lab_" + d, os.path.join(BT, d, "lab.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


mark = lambda g: (g["season"], g["n"], tuple(tuple(sorted(round(t[2], 2) for t in w)) for w in g["weeks"][:3]))


def new(a, b, out):
    A, B = (json.load(gzip.open(f, "rt")) for f in (a, b)); old = {mark(g) for g in B}; keep, seen, n = [], set(), collections.Counter()
    for g in A:
        m = mark(g); why = "in the first set" if m in old else "twice" if m in seen else "not played right through" if not played(g) else ""; seen.add(m); n[why or "kept"] += 1
        if not why: keep.append(g)
    json.dump(keep, gzip.open(out, "wt")); print(dict(n), dict(sorted(collections.Counter(g["season"] for g in keep).items())))


def run(odds, slots, moves):
    O, S, W = lab("one_odds"), lab("slot_ahead"), lab("move_worth"); d = pd.read_json(odds, lines=True); assert d.lg.nunique() >= LEAST, "too few leagues"
    print("\n===== J143 again"); O.main(odds, True); o = O.look(d); a = [o["g"][2] < 0, *o["rules"][1:]]; print(f"  here (a) is the range under 0 alone: {a} -> {'HOLDS' if all(a) else 'does not hold'}")
    print("\n===== J146 again"); S.main(slots, True); D = S.load(slots); b = [S.look(D[D.k.between(*w)].copy())["ok"] for w in S.LOOKS.values()]; print(f"  both looks: {b} -> {'HOLDS' if all(b) else 'does not hold'}")
    print("\n===== J148 again"); W.main(moves, True); m = pd.read_json(moves, lines=True); w, ci = W.ranged(m, "trade"); c = [ci[0] > W.NOW, w[3] >= WORTH]; print(f"  a trade's projected point brings {w[3]:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]: above 0.57 {c[0]}, nearer to 1 {c[1]} -> {'COUNTS IN FULL' if all(c) else 'not settled'}")


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("new", "run"): sys.exit(__doc__)
    if sys.argv[1] == "new": new(*sys.argv[2:])
    else:
        with once(os.path.join(HERE, "out", "run.txt")): print(stamp(__file__)); run(*sys.argv[2:])
