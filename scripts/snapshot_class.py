#!/usr/bin/env python3
"""Dated snapshot of the upcoming rookie class, so next year's Draft Board estimate and ghost picks can be tested
against what was known before the NFL draft and at rookie-draft time.

Reads only files already in the repo (no network): prospects.html (the prospect list), data/predraft-*.json
(consensus ranks and the board date)
(Prospect Model tier and odds), ktc.json (player values and rookie pick values), draft_latest.json (real NFL picks
once the class is drafted). Writes data/snapshots/class-<year>-<period>.json, where period is the month (YYYY-MM), or
the ISO week (YYYY-Www) from April to June when values move fastest. A snapshot that already exists is never
overwritten, and nothing is written if the inputs look incomplete.
Since Dec 14, board players the models graded who aren't in the hand list follow it with board_order and board_type
null (the page adds them the same way), and the draft file's nicknames are matched (sync_boards.py ALIAS).

usage: python scripts/snapshot_class.py <repo root> [YYYY-MM-DD]
"""
import json, os, re, sys, unicodedata
from datetime import date

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
TODAY = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date.today()
MIN_PROSPECTS = 100   # the board lists 200+; far fewer means prospects.html changed shape
MIN_KTC = 300         # same floor as update-ktc.mjs


def key(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = re.sub("[̀-ͯ]", "", s).lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s, flags=re.A)
    return re.sub("[^a-z]", "", s)


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def main():
    html = open(os.path.join(ROOT, "prospects.html"), encoding="utf-8").read()
    m = re.search(r"const D = (\{.*?\});\n", html, re.S)
    if not m:
        sys.exit("prospects.html: prospect list not found; no snapshot written")
    pros = json.loads(m.group(1)).get("pros") or []
    year = max((p.get("yr") or 0) for p in pros) if pros else 0
    pros = [p for p in pros if p.get("yr") == year]
    if len(pros) < MIN_PROSPECTS:
        sys.exit(f"only {len(pros)} prospects for {year}; no snapshot written")

    ktc = load("ktc.json")
    kp = ktc.get("players") or []
    if len(kp) < MIN_KTC:
        sys.exit(f"ktc.json has only {len(kp)} assets; no snapshot written")
    val = {}
    for p in kp:
        if p.get("position") != "RDP":
            val[(p["position"], key(p["playerName"]))] = [(p.get("superflexValues") or {}).get("value"), (p.get("oneQBValues") or {}).get("value")]
    picks = [[p["playerName"], (p.get("superflexValues") or {}).get("value"), (p.get("oneQBValues") or {}).get("value")]
             for p in kp if p.get("position") == "RDP" and str(p.get("playerName", "")).startswith(str(year))]

    # the models are the one source for the consensus rank and the date of the board they were graded at;
    # a snapshot is what next year's estimates get tested against, so a wrong or missing date is worse than none
    model, board, board_date = {}, {}, None
    for pos in ("WR", "RB", "TE", "QB"):
        try:
            d = load(f"data/predraft-{pos.lower()}.json")
        except (OSError, ValueError):
            continue
        F = d["fields"]
        oc = "p14" if pos == "WR" else "ph"
        board_date = board_date or ((d.get("current") or {}).get("board") or None)
        for a in d["rows"]:
            if a[F.index("yr")] == year:
                k = (pos, key(a[F.index("n")]))
                model[k] = [a[F.index("tier")], a[F.index(oc)]]
                if a[F.index("bd")] is not None:
                    board[k] = a[F.index("bd")]
    if not board_date:
        sys.exit("no board date in data/predraft-*.json (current.board); no snapshot written")
    if not board:
        sys.exit("no consensus ranks in data/predraft-*.json; no snapshot written")

    # (Dec 14, Gemini's Prospects review) the draft file's nicknames go under the name the list uses (sync_boards.py
    # ALIAS, the list the Prospects page copies), so a nicknamed prospect isn't recorded as undrafted
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "predraft"))
    from sync_boards import ALIAS   # noqa: E402 (plain-library module; its main() runs only as a script)
    nick = {key(a): key(b) for a, b in ALIAS.items()}
    drafted = {}
    try:
        dl = load("draft_latest.json")
        if dl.get("season") == year:
            for k, v in (dl.get("picks") or {}).items():
                n, pos = k.rsplit("|", 1)
                kk = (pos, nick.get(key(n), key(n)))
                if kk not in drafted or key(n) == kk[1]:
                    drafted[kk] = [v.get("pick"), v.get("rd")]
    except (OSError, ValueError):
        pass

    # (Dec 14, Gemini's Prospects review) a board player the models graded who isn't in the hand-typed list: the page
    # adds him at load (prospects.html, R15-02), so the snapshot records him too, after the list, with no board order
    # or type (those come from the owner's list, and none was given). Justin Bowick and Chris Corbo on Dec 14.
    listed = {(p["pos"], key(p["n"])) for p in pros}
    extra = []
    for pos in ("WR", "RB", "TE", "QB"):
        try:
            d = load(f"data/predraft-{pos.lower()}.json")
        except (OSError, ValueError):
            continue
        F = d["fields"]
        for a in d["rows"]:
            k = (pos, key(a[F.index("n")]))
            if a[F.index("yr")] == year and a[F.index("st")] == "proj" and a[F.index("bd")] is not None and k not in listed:
                extra.append({"n": a[F.index("n")], "pos": pos, "board_added": True})
                listed.add(k)
    rows = []
    for i, p in enumerate(pros + extra):
        k = (p["pos"], key(p["n"]))
        mt, mo = model.get(k, [None, None])
        sf, one = val.get(k, [None, None])
        pk, rd = drafted.get(k, [None, None])
        rows.append([p["n"], p["pos"], None if p.get("board_added") else i + 1, p.get("tier"), p.get("type"), board.get(k), mt, mo, sf, one, pk, rd])

    period = f"{TODAY.isocalendar()[0]}-W{TODAY.isocalendar()[1]:02d}" if 4 <= TODAY.month <= 6 else TODAY.strftime("%Y-%m")
    out_dir = os.path.join(ROOT, "data", "snapshots")
    path = os.path.join(out_dir, f"class-{year}-{period}.json")
    drafted_snapshot(val, ktc, period)
    if os.path.exists(path):
        print(f"{path} already exists; nothing to do")
        return
    doc = {"class": year, "date": TODAY.isoformat(), "period": period, "board_date": board_date,
           "ktc_updated": ktc.get("updatedAt"), "nfl_draft_done": bool(drafted),
           "fields": ["name", "pos", "board_order", "board_tier", "board_type", "consensus_rank", "model_tier", "model_odds",
                      "ktc_sf", "ktc_1qb", "nfl_pick", "nfl_round"],
           "rows": rows, "pick_fields": ["pick", "ktc_sf", "ktc_1qb"], "picks": picks}
    os.makedirs(out_dir, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(doc, f, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    json.load(open(tmp, encoding="utf-8"))
    os.replace(tmp, path)
    print(f"wrote {path}: {len(rows)} prospects ({sum(r[5] is not None for r in rows)} with a consensus rank, "
          f"{sum(r[6] is not None for r in rows)} with a model tier, {sum(r[8] is not None for r in rows)} with a KTC value, "
          f"{sum(r[10] is not None for r in rows)} drafted), {len(picks)} {year} pick values")


def drafted_snapshot(val, ktc, period):
    """The latest drafted class with its NFL picks and today's values: what the Draft Board's estimate is fitted on.
    Saved on the same schedule, so the fit can later be made on values from rookie-draft time instead of December."""
    try:
        dl = load("draft_latest.json")
    except (OSError, ValueError):
        print("draft_latest.json not readable; no drafted-class snapshot")
        return
    rows = []
    for k, v in (dl.get("picks") or {}).items():
        n, pos = k.rsplit("|", 1)
        sf, one = val.get((pos, key(n)), [None, None])
        rows.append([n, pos, v.get("pick"), v.get("rd"), sf, one])
    if len(rows) < 40:
        print(f"draft_latest.json has only {len(rows)} picks; no drafted-class snapshot")
        return
    rows.sort(key=lambda r: (r[2] is None, r[2] or 0))
    path = os.path.join(ROOT, "data", "snapshots", f"drafted-{dl.get('season')}-{period}.json")
    if os.path.exists(path):
        print(f"{path} already exists; nothing to do")
        return
    doc = {"season": dl.get("season"), "date": TODAY.isoformat(), "period": period, "ktc_updated": ktc.get("updatedAt"),
           "fields": ["name", "pos", "nfl_pick", "nfl_round", "ktc_sf", "ktc_1qb"], "rows": rows}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(doc, f, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    json.load(open(tmp, encoding="utf-8"))
    os.replace(tmp, path)
    print(f"wrote {path}: {len(rows)} drafted players, {sum(r[4] is not None for r in rows)} with a KTC value")


if __name__ == "__main__":
    main()
