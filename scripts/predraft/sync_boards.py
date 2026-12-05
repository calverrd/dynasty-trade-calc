#!/usr/bin/env python3
"""Fill the QB / RB / TE / WR prospect boards' consensus ranks from the shared consensus big board.

The Prospects tab (prospects.html) and the Draft Board read one consensus big board (NFL Mock Draft Database, overall
rank, top 100): `const BOARD = {...}` and `BOARD_DATE` in prospects.html. data/wr-board.json already carries those
ranks by hand (two were missing in Dec 2026); data/qb-board.json, rb-board.json and te-board.json didn't, so every 2027
QB / RB / TE stayed "Pending" in the Prospect Models. All four are synced: this copies the overall rank into each
player's `rank` where it is empty. A rank someone typed into the board file by hand is never overwritten. Ranks this script copied are tagged "rank_src": "consensus" and follow the board:
updated when the consensus rank moves, cleared back to unranked (Pending) when a player drops out of the top 100.

prospects.html is only read (it stays frozen until the Jan 11 audit). The Prospect Models workflow runs this before
grading, so a new consensus board on the Prospects tab reaches the models the same day.
Usage: python3 scripts/predraft/sync_boards.py [repo root]
"""
import json, os, re, sys, unicodedata

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."


def norm(s):   # prospects.html BOARD keys: lowercase names with spaces
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"['’.]", "", s)
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s)).strip()


def main():
    html = open(os.path.join(ROOT, "prospects.html"), encoding="utf-8").read()
    m = re.search(r"const BOARD = (\{.*?\});", html, re.S)
    d = re.search(r"const BOARD_DATE = '([^']*)'", html)
    if not m:
        print("no consensus board in prospects.html; nothing to sync")
        return
    board = {norm(k): v for k, v in json.loads(m.group(1)).items()}
    date = d.group(1) if d else ""
    for pos in ["qb", "rb", "te", "wr"]:   # (Dec 2026 audit) WR too: two consensus WRs (#36, #91) sat unranked
        path = os.path.join(ROOT, "data", f"{pos}-board.json")
        b = json.load(open(path))
        lst = b.get("players") if "players" in b else b.get("wr", [])   # wr-board.json keeps its list under "wr"
        added = []
        cleared = []
        for p in lst:
            r = board.get(norm(p.get("name")))
            if p.get("rank_src") == "consensus":   # a rank this script copied earlier: follow the board, or clear it
                if r and int(r) != p.get("rank"):
                    p["rank"] = int(r); added.append(f"{p['name']} #{r}")
                elif not r:
                    p["rank"] = None; p.pop("rank_src", None); cleared.append(p["name"])
            elif r and not p.get("rank"):            # empty: copy it and mark it as synced (hand-typed ranks have no rank_src)
                p["rank"] = int(r); p["rank_src"] = "consensus"
                added.append(f"{p['name']} #{r}")
        ranked = sum(1 for p in lst if p.get("rank"))
        if added or cleared:
            b["source"] = (f"NFL Mock Draft Database consensus big board (top 100, via the Prospects tab, {date}); "
                           f"{pos.upper()}s not on it are Pending in the Prospect Models (no odds until ranked)")
            json.dump(b, open(path, "w"), indent=1, ensure_ascii=False, allow_nan=False)
            open(path, "a").write("\n")
        print(f"{pos}: {len(added)} ranks added / updated, {len(cleared)} cleared ({ranked} ranked of {len(lst)})" + (": " + ", ".join(added[:8]) if added else ""))


if __name__ == "__main__":
    main()
