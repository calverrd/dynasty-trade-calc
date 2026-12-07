#!/usr/bin/env python3
"""Fill the QB / RB / TE / WR prospect boards' consensus ranks from the shared consensus big board.

Source: data/board-consensus.json, refreshed weekly by scripts/predraft/fetch_board.py. If that file is not
there this falls back to the board hand-typed into prospects.html, which is where the ranks came from before.
Names that the big board carries but our board files do not are listed, not added: a new name needs a row with
his college production before the models can score him, and a nickname the board uses ("Hollywood Smothers"
for Daylan Smothers) would otherwise look like a new player. ALIAS holds the ones already sorted out.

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

ALIAS = {   # what the big board calls him -> what our board files call him
    "hollywood smothers": "daylan smothers",
    "quintrevion wisner": "tre wisner",
}
# The models read a consensus rank as a projected pick, and no player they were trained on was picked later than
# 262. A board that runs to 498 would push them well outside that, so anything deeper is left unranked (Pending),
# which is how every one of those players is treated today anyway.
MAX_RANK = 262

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."


def norm(s):   # prospects.html BOARD keys: lowercase names with spaces
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"['’.]", "", s)
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s)).strip()


def load_board():
    """data/board-consensus.json if it is there, otherwise the board typed into prospects.html."""
    f = os.path.join(ROOT, "data", "board-consensus.json")
    if os.path.exists(f):
        d = json.load(open(f))
        board = {norm(p["n"]): p["rank"] for p in d.get("players", []) if p.get("rank") and p["rank"] <= MAX_RANK}
        deep = sum(1 for p in d.get("players", []) if (p.get("rank") or 0) > MAX_RANK)
        if deep:
            print(f"{deep} names ranked past {MAX_RANK} left unranked: deeper than any pick the models were trained on")
        if board:
            return board, f"{d.get('source', 'consensus big board')}, {d.get('board_date', '')}".strip(", "), d
    html = open(os.path.join(ROOT, "prospects.html"), encoding="utf-8").read()
    m = re.search(r"const BOARD = (\{.*?\});", html, re.S)
    d = re.search(r"const BOARD_DATE = '([^']*)'", html)
    if not m:
        return {}, "", None
    return {norm(k): v for k, v in json.loads(m.group(1)).items()}, f"NFL Mock Draft Database consensus big board (top 100, via the Prospects tab, {d.group(1) if d else ''})", None


def main():
    board, src, raw = load_board()
    if not board:
        print("no consensus board found in data/board-consensus.json or prospects.html; nothing to sync")
        return
    board.update({a: board[b] for a, b in ALIAS.items() if b in board})       # let our name find the board's nickname
    board.update({b: board[a] for a, b in ALIAS.items() if a in board and b not in board})
    print(f"board: {len(board)} ranked names from {src}")
    date = (raw or {}).get("board_date", "")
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
            b["source"] = f"{src}; {pos.upper()}s not on it are Pending in the Prospect Models (no odds until ranked)"
            json.dump(b, open(path, "w"), indent=1, ensure_ascii=False, allow_nan=False)
            open(path, "a").write("\n")
        print(f"{pos}: {len(added)} ranks added / updated, {len(cleared)} cleared ({ranked} ranked of {len(lst)})" + (": " + ", ".join(added[:8]) if added else ""))
        if raw:   # names the big board has that our file does not: a human call, never added automatically
            ours = {norm(x.get("name")) for x in lst}
            new = [x["n"] for x in raw.get("players", []) if x["pos"] == pos.upper() and norm(x["n"]) not in ours and norm(x["n"]) not in ALIAS]
            if new:
                print(f"     {len(new)} on the big board but not in {pos}-board.json: " + ", ".join(new[:10]) + (f" (+{len(new) - 10} more)" if len(new) > 10 else ""))


if __name__ == "__main__":
    main()
