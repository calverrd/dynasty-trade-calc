#!/usr/bin/env python3
"""Fill the QB / RB / TE / WR prospect boards' consensus ranks from the shared consensus big board.

Source: data/board-consensus.json, refreshed weekly by scripts/predraft/fetch_board.py. If that file is not
there this falls back to the board hand-typed into prospects.html, which is where the ranks came from before.
Names that the big board carries inside MAX_RANK but our board files do not are added at the end of the file
(Dec 10 audit R15-02: a refreshed board kept reopening the gap patch 90 closed by hand) with "added" set to the board
date, and printed. The models find his college numbers by name like everyone else's (missing numbers are imputed, as
for any row). A nickname the board uses ("Hollywood Smothers" for Daylan Smothers) would look like a new player, so
check the printed names: ALIAS holds the ones already sorted out, and a wrong addition is fixed by an ALIAS entry and
deleting the row.

Each ranked row also gets the board's own rank within his position ("posrank", Dec 9 audit PD-01). The models use it
as the class rank, so a board player missing from our file no longer moves everyone behind him up one place.

Every player follows the board unless he is pinned: give him "pin": true and his rank is left exactly as typed,
and the run prints who is pinned so a frozen rank is never a surprise. Everyone else is updated when the
consensus rank moves and cleared back to unranked (Pending) when he drops off the board. Before Dec 2026 a bare
rank with no "rank_src" was treated as a hand pin, which silently froze 13 WRs at ranks typed in November; a pin
is now something you ask for rather than something you get by having edited the file once. Each file's `updated` is
set to the board's date, because the models publish it as current.board and the pages show it as the board date.

The Prospects tab and the Draft Board read every consensus rank out of data/predraft-*.json, which is graded from
these files, so there is one source for a rank and nothing to keep in step by hand. The Prospect Models workflow
runs this before grading, so a newly fetched board reaches the models the same day.
Usage: python3 scripts/predraft/sync_boards.py [repo root]
"""
import json, os, re, sys, unicodedata

ALIAS = {   # what the big board calls him -> what our board files call him (copied in index.html BOARD_ALIAS, prospects.html
            # PROS_ALIAS, draft-board.html and bucket-explorer.html BOARD_ALIAS; check_prospects.mjs, check_draft_board.mjs and
            # check_buckets.mjs fail if one drifts)
    "hollywood smothers": "daylan smothers",
    "quintrevion wisner": "tre wisner",
}
# The models read a consensus rank as a projected pick, and no player they were trained on was picked later than
# 262. A board that runs to 498 would push them well outside that, so anything deeper is left unranked (Pending),
# which is how every one of those players is treated today anyway.
MAX_RANK = 262

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
POSRANK = {}
POS = ("QB", "RB", "TE", "WR")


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
    # (Jan 2 2027) by position and name: two men of one name at two positions used to get one rank, the later one's
    board = {(p.get("pos"), norm(p["n"])): p["rank"] for p in d.get("players", []) if p.get("rank") and p["rank"] <= MAX_RANK}
    # (Dec 9 Prospects audit PD-01) the board's own rank within the position ("posrank"), so a class rank never moves
    # up because a board player is missing from our file (the WR model's main input is that rank)
    global POSRANK
    POSRANK = {(p.get("pos"), norm(p["n"])): p["posrank"] for p in d.get("players", []) if p.get("rank") and p["rank"] <= MAX_RANK and p.get("posrank")}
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
    for t in (board, POSRANK):       # let our name find the board's nickname, at his own position
        for a, b in ALIAS.items():
            for q in POS:
                if (q, b) in t: t[(q, a)] = t[(q, b)]
                elif (q, a) in t: t[(q, b)] = t[(q, a)]
    print(f"board: {len(board)} ranked names from {src}")
    date = (raw or {}).get("board_date", "")
    for pos in ["qb", "rb", "te", "wr"]:   # (Dec 2026 audit) WR too: two consensus WRs (#36, #91) sat unranked
        path = os.path.join(ROOT, "data", f"{pos}-board.json")
        b = json.load(open(path))
        lst = b.get("players") if "players" in b else b.get("wr", [])   # wr-board.json keeps its list under "wr"
        added, cleared, pinned, moved, appended = [], [], [], [], []
        for p in lst:
            r = board.get((pos.upper(), norm(p.get("name"))))
            if p.get("pin"):          # pinned by hand: the board never touches him, and the pin is printed so it is never silent
                pinned.append(f"{p['name']} #{p.get('rank')}")
                continue
            if r:
                if int(r) != p.get("rank"):
                    p["rank"] = int(r); added.append(f"{p['name']} #{r}")
                p["rank_src"] = "consensus"
                pr = POSRANK.get((pos.upper(), norm(p.get("name"))))
                if pr and pr != p.get("posrank"):
                    p["posrank"] = int(pr); moved.append(f"{p['name']} {pos.upper()}{pr}")
                elif not pr and "posrank" in p:
                    p.pop("posrank"); moved.append(f"{p['name']} (no position rank)")
            elif p.get("rank") is not None:          # off the board now: back to unranked (Pending)
                p["rank"] = None; p.pop("rank_src", None); p.pop("posrank", None); cleared.append(p["name"])
        if raw:   # (R15-02) a board name inside MAX_RANK that our file lacks: add him (ranked), and say so
            ours = {norm(x.get("name")) for x in lst} | set(ALIAS)
            for x in raw.get("players", []):
                k = norm(x["n"])
                if x.get("pos") == pos.upper() and k not in ours and board.get((pos.upper(), k)):
                    row = {"name": x["n"], "rank": int(board[(pos.upper(), k)]), "rank_src": "consensus"}
                    if POSRANK.get((pos.upper(), k)):
                        row["posrank"] = int(POSRANK[(pos.upper(), k)])
                    row["added"] = date or "board"
                    lst.append(row); ours.add(k); appended.append(f"{x['n']} #{board[(pos.upper(), k)]}")
        ranked = sum(1 for p in lst if p.get("rank"))
        # "updated" is what the models publish as current.board and the page shows as the board date, so it has to
        # move when the board does, even on a week when no rank changed
        if added or cleared or moved or appended or (date and b.get("updated") != date):
            if date:
                b["updated"] = date
            b["source"] = f"{src}; {pos.upper()}s not on it are Pending in the Prospect Models (no odds until ranked)"
            json.dump(b, open(path, "w"), indent=1, ensure_ascii=False, allow_nan=False)
            open(path, "a").write("\n")
        print(f"{pos}: {len(added)} ranks added / updated, {len(cleared)} cleared, dated {b.get('updated')} ({ranked} ranked of {len(lst)})" + (": " + ", ".join(added[:8]) if added else ""))
        if moved:
            print(f"     {len(moved)} position ranks set from the board: " + ", ".join(moved[:8]) + (f" (+{len(moved) - 8} more)" if len(moved) > 8 else ""))
        if pinned:
            print(f"     {len(pinned)} pinned by hand, left alone: " + ", ".join(pinned[:10]) + (f" (+{len(pinned) - 10} more)" if len(pinned) > 10 else ""))
        if appended:
            print(f"     {len(appended)} ADDED from the big board (check for nicknames): " + ", ".join(appended))


if __name__ == "__main__":
    main()
