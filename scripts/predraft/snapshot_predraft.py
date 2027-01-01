#!/usr/bin/env python3
"""Weekly snapshot of the upcoming class's pre-draft odds (Dec 20 2026, owner: "start archiving the 2027 pre-draft
snapshot now"). Pre-draft odds move with the consensus board and are overwritten at the draft, so without this the
Prospects page can't show a player's pre-draft number next to his post-draft one. Past classes were never saved.

usage: python3 snapshot_predraft.py REPO [--force]
Writes data/archive/predraft-snapshots/<class>/<YYYY-MM-DD>.json when the files are still pre-draft
(current.phase == "projected") and the newest snapshot for that class is 7+ days old (hand-set: weekly, the board's own
refresh cadence; NUMBERS N155). One row per upcoming-class player with odds: name, pos, board rank, class rank, tier,
the two odds each file carries (WR p14 / p12; RB ph 15+ / p2 12+; TE ph 12+ / p2 17+; QB ph / p2) and the projected
best-two-seasons PPG. Since Dec 31 also `two`: the same class as Prospects 2.0 has it (data/prospects-beta.json, what the
pages show from the switch on), so 2027 can be graded on what the page said: pick, tier, the odds at his position's three
marks, any year, the projection, draft slot alone, the two strips, his place in our order. A failed read of one position file skips that position and says so; it never writes a partial
file for a class whose phase isn't "projected".
"""
import datetime, glob, json, os, sys
REPO = sys.argv[1]; FORCE = "--force" in sys.argv
EVERY_DAYS = 7   # NUMBERS N155
D = os.path.join(REPO, "data")
proj = {}
try:
    B = json.load(open(os.path.join(D, "predraft-b2s.json")))["pos"]
    proj = {(pos, r[0], r[1]): r[2] for pos, b in B.items() for r in b.get("rows", [])}
except Exception as e:
    print(f"best-two projection not read ({e}); snapshot goes on without it")
rows, cls, board = [], None, None
for pos, f in [("WR", "wr"), ("RB", "rb"), ("TE", "te"), ("QB", "qb")]:
    try:
        d = json.load(open(os.path.join(D, f"predraft-{f}.json")))
    except Exception as e:
        print(f"{pos}: not read ({e}); skipped"); continue
    cur = d.get("current") or {}
    if cur.get("phase") != "projected":
        print(f"{pos}: phase is {cur.get('phase')!r}, not pre-draft; skipped"); continue
    c = int(cur["season"])
    if cls is not None and c != cls:
        print(f"{pos}: class {c} differs from {cls}; skipped"); continue
    cls, board = c, cur.get("board")
    F = d["fields"]; a, b = ("p14", "p12") if pos == "WR" else ("ph", "p2")
    for r in d["rows"]:
        x = dict(zip(F, r))
        if x.get("yr") != c or x.get(a) is None: continue
        rows.append({"n": x["n"], "pos": pos, "bd": x.get("bd"), "rk": x.get("rk"), "tier": x.get("tier"),
                     a: x.get(a), b: x.get(b), "proj": proj.get((pos, x["n"], c))})
if cls is None or not rows:
    print("No pre-draft class with odds: nothing written."); sys.exit(0)
out = os.path.join(D, "archive", "predraft-snapshots", str(cls)); os.makedirs(out, exist_ok=True)
today = datetime.datetime.now(datetime.timezone.utc).date()
have = sorted(glob.glob(os.path.join(out, "*.json")))
if have and not FORCE:
    last = datetime.date.fromisoformat(os.path.basename(have[-1])[:-5])
    if (today - last).days < EVERY_DAYS:
        print(f"Newest {cls} snapshot is {last} ({(today - last).days} days old): not due."); sys.exit(0)
path = os.path.join(out, f"{today.isoformat()}.json")
two = None
try:
    P = json.load(open(os.path.join(D, "prospects-beta.json"))); KEEP = ["n", "pk", "tier", "h", "s", "t", "any", "pb", "pl", "pi", "slot", "b6", "c6", "us"]
    L = [{"pos": p, **{k: r[v["fields"].index(k)] for k in KEEP}} for p, v in P["pos"].items() for r in v["rows"] if r[v["fields"].index("yr")] == cls and r[v["fields"].index("rd")] is None]
    if P["season"] == cls and L: two = {"version": P["version"], "board": P["board"], "marks": {p: [v["second"], v["head"], v["top"]] for p, v in P["pos"].items()}, "rows": L}
    print(f"Prospects 2.0: {len(L)} players of {cls} on the board of {P['board']}" if two else f"Prospects 2.0 is on the class of {P['season']}: not in this snapshot")
except Exception as e:
    print(f"Prospects 2.0 not read ({e!r}); snapshot goes on without it")
json.dump({"class": cls, "taken": today.isoformat(), "board": board, "rows": rows, "two": two}, open(path, "w"), separators=(",", ":"))
print(f"Wrote {path}: {len(rows)} players (" + ", ".join(f"{p} {sum(r['pos'] == p for r in rows)}" for p in ["WR", "RB", "TE", "QB"]) + ")")
