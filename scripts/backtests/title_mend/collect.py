#!/usr/bin/env python3
"""J161 (PLAN.md): finished seasons of public Sleeper dynasty leagues whose titles weren't read yet. SEED_LEAGUES=<id,id,...> [KNOWN=title.json.gz] python3 collect.py OUT.json.gz {same|other} [leagues a season]
same: title_odds/collect.py's own kind (10 to 14 teams, no divisions), found with another seed; a league season that is in KNOWN is left out by its scores, since no id was ever kept. other: big_leagues/collect.py's two kinds (15 to 32 teams; 10 to 14 in divisions), now with their champion.
OUT belongs outside the repo. No league, manager or team id or name is kept. 12 calls a second; 2026 isn't read."""
import gzip, importlib.util, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, folder):
    sp = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", folder, "collect.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def mark(L): return (L["season"], L["n"], *(tuple(sorted(t[2] for t in w)) for w in L["weeks"][:3]))      # the scores of its first three weeks: no two leagues share them


def main(out, which, want):
    os.environ["SEED"] = "161"; sys.argv = ["x", out, str(want)]; T = load("title", "title_odds")
    if which == "same":
        known = {mark(L) for L in json.load(gzip.open(os.environ["KNOWN"], "rt"))}; again = [0]; inner = T.read

        def read(a):
            r = inner(a)
            if r is not None and mark(r) in known: again[0] += 1; return None
            return r
        T.O.read = read; T.O.main(); print(f"{again[0]} of those left out were read before (of {len(known)})")
    else:
        B = load("big", "big_leagues"); plain = B.read

        def read(a):
            lid, g, seed = a; r = plain(a)
            if r is None: return None
            ids = sorted(t["roster_id"] for t in B.get(f"/league/{lid}/matchups/1") or []); new = list(range(len(ids))); random.Random(seed).shuffle(new); w = T.won(B.get(f"/league/{lid}/winners_bracket") or [], dict(zip(ids, new))); s = g["settings"]      # the numbers plain() gave them
            return None if w is None else dict(r, type=int(s.get("playoff_round_type") or 0), reseed=int(s.get("playoff_seed_type") or 0) == 1, **w)
        B.read = read; B.main(out, want)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[2] not in ("same", "other"): sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else {"same": 250, "other": 110}[sys.argv[2]])
