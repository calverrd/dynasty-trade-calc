#!/usr/bin/env python3
"""J159 (PLAN.md): finished seasons of public Sleeper dynasty leagues, one_odds/collect.py's own kind and its way in, with the way the playoffs are played and who won them.
SEED_LEAGUES=<id,id,...> python3 collect.py OUT.json.gz [leagues a season, default 160]      OUT belongs outside the repo. No league, manager or team id or name is kept. 12 calls a second; 2026 isn't read."""
import importlib.util, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("SEED", "159")
if len(sys.argv) < 3: sys.argv = [*sys.argv[:1], *(sys.argv[1:] or [""]), "160"]
sp = importlib.util.spec_from_file_location("one", os.path.join(HERE, "..", "one_odds", "collect.py")); O = importlib.util.module_from_spec(sp); sp.loader.exec_module(O); plain = O.read


def won(b, ix):
    """the winners' bracket in the league's running numbers: its teams, those with no game in round 1, and the champion (the game for 1st place). None: no champion there"""
    last = [m for m in b if m.get("p") == 1]; field = {ix.get(t) for m in b for t in (m.get("t1"), m.get("t2")) if t is not None}; first = {ix.get(t) for m in b if m.get("r") == 1 for t in (m.get("t1"), m.get("t2")) if t is not None}
    if len(last) != 1 or last[0].get("w") is None or None in field or ix.get(last[0]["w"]) not in field: return None
    return dict(field=sorted(field), byes=sorted(field - first), champ=ix[last[0]["w"]])


def read(a):
    lid, g, seed = a; out = plain(a)
    if out is None: return None
    ids = sorted(t["roster_id"] for t in O.get(f"/league/{lid}/matchups/1") or []); new = list(range(len(ids))); random.Random(seed).shuffle(new); w = won(O.get(f"/league/{lid}/winners_bracket") or [], dict(zip(ids, new))); s = g["settings"]      # the numbers plain() gave them: same seed, same order
    return None if w is None else dict(out, type=int(s.get("playoff_round_type") or 0), reseed=int(s.get("playoff_seed_type") or 0) == 1, **w)


if __name__ == "__main__":
    if not sys.argv[1]: sys.exit(__doc__)
    O.read = read; O.main()
