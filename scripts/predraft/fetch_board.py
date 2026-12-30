#!/usr/bin/env python3
"""Fetch the consensus big board for the upcoming class into data/board-consensus.json.

Source: bigboard.cc, which aggregates public analyst boards and whose robots.txt allows the HTML pages
(it disallows only *.json, which this script never requests). One page per skill position:
  https://bigboard.cc/positions/<year>-{quarterback,running-back,wide-receiver,tight-end}-rankings.html
Each row carries the overall big-board rank, the position rank, the player and his school; the models want
the overall rank, which is their estimate of draft capital before the draft.

The parse is deliberately tag-blind: the page is stripped to text and read with a regex, so a change to the
markup does not break it. Nothing is written unless the result passes every check below, so a bad fetch or a
changed layout leaves the committed board in place and the job prints why.

  python scripts/predraft/fetch_board.py [repo root] [--year 2027] [--from-dir DIR] [--check]

  --from-dir  read <pos>.html out of DIR instead of the network (for testing a saved copy)
  --check     parse and report, write nothing
"""
import json
import os
import re
import sys
import unicodedata
import urllib.request
from datetime import datetime, timezone

POS = {"QB": "quarterback", "RB": "running-back", "WR": "wide-receiver", "TE": "tight-end"}
URL = "https://bigboard.cc/positions/{year}-{slug}-rankings.html"
MIN_TOTAL, MIN_POS, KEEP_KNOWN = 100, 15, 0.6       # the checks: total, per position, and overlap with the file on disk


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"['’.]", "", s)
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s)).strip()


def text_of(html):
    """Tag-blind: drop script and style, turn every tag into a line break, unescape, collapse blank lines."""
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", html)
    h = re.sub(r"(?s)<[^>]+>", "\n", h)
    for a, b in (("&amp;", "&"), ("&#39;", "'"), ("&rsquo;", "’"), ("&nbsp;", " "), ("&quot;", '"'), ("&lt;", "<"), ("&gt;", ">")):
        h = h.replace(a, b)
    return [ln.strip() for ln in h.split("\n") if ln.strip()]


def parse(html, pos):
    """A row reads: overall rank, the name, then either POSn and the school (to Dec 14, 2026) or the school and POSn
    (since Dec 21, 2026), then the measurements. POSn anchors it.

    The rank is the nearest number before POSn. The name is the first cell after the rank, past the initials the new page
    puts there in place of a photo; a cell left between the name and POSn is the school, otherwise it follows POSn.
    (Dec 24, 2026) The name used to be read as the cell just before POSn. When the site moved the school there, every
    name came back as a school; the overlap check in main() refused it, so the board stayed at Dec 14 instead of going
    wrong.
    """
    L = r"[^\W\d_]"                                                      # any letter, accents included
    lines, out, seen = text_of(html), [], set()
    for i, ln in enumerate(lines):
        m = re.fullmatch(rf"{pos}(\d{{1,3}})", ln)                      # the position-rank cell, e.g. WR12
        if not m:
            continue
        at = next((i - b for b in range(2, 6) if i - b >= 0 and re.fullmatch(r"\d{1,3}", lines[i - b])), None)
        if at is None:                                                  # the overall rank: the nearest number before it
            continue
        between = lines[at + 1:i]                                       # [initials], the name, and the school when it comes first
        if len(between) > 1 and re.fullmatch(rf"{L}{{1,3}}", between[0]) and between[0].isupper():
            between = between[1:]                                       # the initials that stand in for his photo ("TG")
        name = between[0]
        if not re.fullmatch(rf"{L}(?:{L}|['’.\- ]){{2,40}}", name) or norm(name) in seen:
            continue
        seen.add(norm(name))
        after = between[1:2] or [x for x in lines[i + 1:i + 3] if not re.fullmatch(r"[\d.%'\"\s-]*", x)]
        out.append(dict(n=name, pos=pos, rank=int(lines[at]), posrank=int(m.group(1)),
                        school=after[0] if after and re.fullmatch(rf"{L}(?:{L}|['’.&\- ()]){{1,30}}", after[0]) else ""))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else True) for a in sys.argv[1:] if a.startswith("--")}
    root = args[0] if args else "."
    out_path = os.path.join(root, "data", "board-consensus.json")
    prev = json.load(open(out_path)) if os.path.exists(out_path) else {"players": []}
    year = int(flags.get("--year") or (prev.get("draft_class") or datetime.now(timezone.utc).year + 1))

    players, failed = [], []
    for pos, slug in POS.items():
        try:
            if flags.get("--from-dir"):
                html = open(os.path.join(flags["--from-dir"], f"{pos.lower()}.html"), encoding="utf-8", errors="replace").read()
            else:
                req = urllib.request.Request(URL.format(year=year, slug=slug), headers={"User-Agent": "dynasty-trade-calc board sync (github.com/calverrd/dynasty-trade-calc)"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    html = r.read().decode("utf-8", "replace")
            got = parse(html, pos)
            print(f"  {pos}: parsed {len(got)}" + (f" (ranks {min(p['rank'] for p in got)}-{max(p['rank'] for p in got)}, e.g. {got[0]['n']} #{got[0]['rank']})" if got else ""))
            if len(got) < MIN_POS:
                failed.append(f"{pos}: only {len(got)} parsed, expected at least {MIN_POS}")
            players += got
        except Exception as e:                                           # noqa: BLE001
            failed.append(f"{pos}: {e}")

    if len(players) < MIN_TOTAL:
        failed.append(f"only {len(players)} players in all, expected at least {MIN_TOTAL}")
    known = {norm(p["n"]) for p in prev.get("players", [])}
    if known:
        kept = len(known & {norm(p["n"]) for p in players}) / len(known)
        print(f"  overlap with the board on disk: {kept:.0%} of {len(known)} names")
        if kept < KEEP_KNOWN:
            failed.append(f"only {kept:.0%} of the names on disk came back, expected at least {KEEP_KNOWN:.0%}")
    if failed:
        print("not written, the board on disk stands:\n  " + "\n  ".join(failed))
        print(f"::warning::the consensus board was not refreshed ({failed[0]})")
        return
    if flags.get("--check"):
        print(f"--check: {len(players)} players parsed cleanly, nothing written")
        return

    players.sort(key=lambda p: p["rank"])
    was = {norm(p["n"]): p["rank"] for p in prev.get("players", [])}
    moved = [f"{p['n']} {was[norm(p['n'])]}->{p['rank']}" for p in players if norm(p["n"]) in was and was[norm(p["n"])] != p["rank"]]
    new = [p["n"] for p in players if norm(p["n"]) not in was]
    gone = [p["n"] for p in prev.get("players", []) if norm(p["n"]) not in {norm(x["n"]) for x in players}]
    out = dict(source="bigboard.cc 2027 consensus big board, position pages (aggregates public analyst boards)".replace("2027", str(year)),
               url=URL.format(year=year, slug="{quarterback,running-back,wide-receiver,tight-end}"),
               note="Skill positions only. Overall rank is the big board's own; posrank is its position rank. "
                    "Written by scripts/predraft/fetch_board.py; data/*-board.json ranks are synced from here by sync_boards.py.",
               draft_class=year, board_date=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
               fetched=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
               counts={p: sum(1 for x in players if x["pos"] == p) for p in POS}, players=players)
    if {k: v for k, v in out.items() if k not in ("fetched", "board_date")} == {k: v for k, v in prev.items() if k not in ("fetched", "board_date")}:
        print(f"no change: {len(players)} players, same ranks as the file on disk")
        return
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, allow_nan=False); f.write("\n")
    json.load(open(tmp)); os.replace(tmp, out_path)
    print(f"wrote data/board-consensus.json: {len(players)} players {out['counts']}; {len(moved)} moved, {len(new)} new, {len(gone)} dropped off")
    for lab, xs in (("moved", moved), ("new", new), ("dropped off", gone)):
        if xs:
            print(f"  {lab}: " + ", ".join(xs[:12]) + (f" (+{len(xs) - 12} more)" if len(xs) > 12 else ""))


if __name__ == "__main__":
    main()
