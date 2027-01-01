#!/usr/bin/env python3
"""Which of J143's leagues were really played, and J143, J146, J147 and J148 again on those. usage: python3 played.py LEAGUES.json.gz ODDS.jsonl SLOTS.jsonl[,...] MOVES.jsonl
Written after the four runs (Jan 1 2027): Fable found 12 leagues whose weeks are all zeros with empty player lists; two of them made half of J143's gap. So these are corrections, not new looks; out/played.txt"""
import contextlib, gzip, importlib.util, io, json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); from stamp import stamp
SHARE, TOP = .25, 400      # N337: a week counts when at most a quarter of the teams scored nothing or listed nobody, and no team scored more than this


def played(g):
    """every week of the regular season was played by (nearly) everybody, at scores of ordinary scoring"""
    return all(sum(not t[2] or not t[3] for t in w) <= SHARE * len(w) and max(t[2] for t in w) <= TOP for w in g["weeks"])


def lab(d):
    sp = importlib.util.spec_from_file_location("lab_" + d, os.path.join(HERE, "..", d, "lab.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def main(a):
    L = json.load(gzip.open(a[0], "rt")); ok = {i for i, g in enumerate(L) if played(g)}; zero = {i for i, g in enumerate(L) if any(all(not t[2] for t in w) for w in g["weeks"])}
    print(f"{len(L)} leagues; {len(ok)} were played right through; left out {len(L) - len(ok)}: {len(zero)} with a week where nobody scored, {sum(any(t[2] > TOP for w in g['weeks'] for t in w) for g in L)} with a score over {TOP}")
    import tempfile; T = tempfile.mkdtemp()
    for nm, d, f in (("J143", "one_odds", a[1]), ("J146", "slot_ahead", a[2]), ("J147", "trade_swing", a[1]), ("J148", "move_worth", a[3])):
        x = pd.concat([pd.read_json(p, lines=True) for p in f.split(",")], ignore_index=True); p = os.path.join(T, nm + ".jsonl"); x[x.lg.isin(ok)].to_json(p, orient="records", lines=True); print(f"\n===== {nm} ({d}/lab.py) on the leagues that were played"); lab(d).main(p, True)


if __name__ == "__main__":
    b = io.StringIO()
    with contextlib.redirect_stdout(b): print(stamp(__file__)); main(sys.argv[1:])
    open(os.path.join(HERE, "out", "played.txt"), "w").write(b.getvalue()); print(b.getvalue())
