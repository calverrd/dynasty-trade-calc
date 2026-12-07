#!/usr/bin/env python3
"""Fill the QB / RB / TE / WR prospect boards' consensus ranks from the shared consensus big board.

Source: data/board-consensus.json, refreshed weekly by scripts/predraft/fetch_board.py. If that file is not
there this falls back to the board hand-typed into prospects.html, which is where the ranks came from before.
Names that the big board carries but our board files do not are listed, not added: a new name needs a row with
his college production before the models can score him, and a nickname the board uses ("Hollywood Smothers"
for Daylan Smothers) would otherwise look like a new player. ALIAS holds the ones already sorted out.

This copies the overall rank into each board file's `rank` where it is empty. A rank someone typed in by hand is
never overwritten. Ranks this script copied are tagged "rank_src": "consensus" and follow the board: updated when
the consensus rank moves, cleared back to unranked (Pending) when a player drops off it. Each file's `updated` is
set to the board's date, because the models publish it as current.board and the pages show it as the board date.

The Prospects tab and the Draft Board read every consensus rank out of data/predraft-*.json, which is graded from
these files, so there is one source for a rank and nothing to keep in step by hand. The Prospect Models workflow
runs this before grading, so a newly fetched board reaches the models the same day.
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
    """data/board-consensus.json: the one consensus board, refreshed weekly by fetch_board.py and committed."""
    f = os.path.join(ROOT, "data", "board-consensus.json")
    if not os.path.exists(f):
        return {}, "", None
    d = json.load(open(f))
    board = {norm(p["n"]): p["rank"] for p in d.get("players", []) if p.get("rank") and p["rank"] <= MAX_RANK}
    deep = sum(1 for p in d.get("players", []) if (p.get("rank") or 0) > MAX_RANK)
    if deep:
        print(f"{deep} names ranked past {MAX_RANK} left unranked: deeper than any pick the models were trained on")
    if not board:
        return {}, "", None
    return board, f"{d.get('source', 'consensus big board')}, {d.get('board_date', '')}".strip(", "), d


def main():
    board, src, raw = load_board()
    if not board:
        print("no usable board in data/board-consensus.json; nothing to sync")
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
        # "updated" is what the models publish as current.board and the page shows as the board date, so it has to
        # move when the board does, even on a week when no rank changed
        if added or cleared or (date and b.get("updated") != date):
            if date:
                b["updated"] = date
            b["source"] = f"{src}; {pos.upper()}s not on it are Pending in the Prospect Models (no odds until ranked)"
            json.dump(b, open(path, "w"), indent=1, ensure_ascii=False, allow_nan=False)
            open(path, "a").write("\n")
        print(f"{pos}: {len(added)} ranks added / updated, {len(cleared)} cleared, dated {b.get('updated')} ({ranked} ranked of {len(lst)})" + (": " + ", ".join(added[:8]) if added else ""))
        if raw:   # names the big board has that our file does not: a human call, never added automatically
            ours = {norm(x.get("name")) for x in lst}
            new = [x["n"] for x in raw.get("players", []) if x["pos"] == pos.upper() and norm(x["n"]) not in ours and norm(x["n"]) not in ALIAS]
            if new:
                print(f"     {len(new)} on the big board but not in {pos}-board.json: " + ", ".join(new[:10]) + (f" (+{len(new) - 10} more)" if len(new) > 10 else ""))


if __name__ == "__main__":
    main()
