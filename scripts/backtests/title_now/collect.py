#!/usr/bin/env python3
"""J163, part 2 (PLAN.md): finished seasons of public Sleeper leagues, title_odds/collect.py's own kind (10 to 14 teams, no divisions), found with another seed; TYPES=0,1 for redraft and keeper leagues instead of dynasty ones. A league season in KNOWN (the sets read before, comma between) is left out by its scores, since no id was ever kept.
SEED_LEAGUES=<id,id,...> KNOWN=a.json.gz,b.json.gz python3 collect.py OUT.json.gz [leagues a season]      OUT belongs outside the repo. No league, manager or team id or name is kept. 12 calls a second; 2026 isn't read."""
import gzip, importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 2: sys.exit(__doc__)
os.environ["SEED"] = "163"; sys.argv = ["x", sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "250"]
sp = importlib.util.spec_from_file_location("title", os.path.join(HERE, "..", "title_odds", "collect.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
mark = lambda L: (L["season"], L["n"], *(tuple(sorted(t[2] for t in w)) for w in L["weeks"][:3]))      # the scores of its first three weeks: no two leagues share them
known = {mark(L) for a in os.environ["KNOWN"].split(",") for L in json.load(gzip.open(a, "rt"))}; again = [0]; inner = T.read


def read(a):
    r = inner(a)
    if r is not None and mark(r) in known: again[0] += 1; return None
    return r


KIND = {int(x) for x in os.environ.get("TYPES", "2").split(",")}; whole = T.O.fits      # Sleeper's league types: 0 redraft, 1 keeper, 2 dynasty. fits() asks for dynasty; everything else it asks stays
T.O.fits = lambda g: (g.get("settings") or {}).get("type") in KIND and whole({**g, "settings": {**g["settings"], "type": 2}})
T.O.read = read; T.O.main(); print(f"{again[0]} of those left out were read before (of {len(known)})")
