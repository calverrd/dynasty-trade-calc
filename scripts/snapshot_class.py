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
null (the page adds them the same way, from the board files), and the board's nicknames are matched in every source
(sync_boards.py ALIAS). board_type is null for everyone from Dec 14: the hand list's types were the owner's
Hit Rates sheet labels, retired with the legacy profile buckets (the field stays so older snapshots read the same).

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


# (Dec 14, Gemini's reviews) the board's nicknames (scripts/predraft/sync_boards.py ALIAS, which the Prospects page copies)
# under the name the prospect list uses, for every source this joins: KTC may list a rookie by his nickname, and after
# the draft the model files and the draft file spell him as the draft does
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "predraft"))
from sync_boards import ALIAS  # noqa: E402 (plain-library module; its main() runs only as a script)
NICK = {key(a): key(b) for a, b in ALIAS.items()}
ckey = lambda s: NICK.get(key(s), key(s))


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
            val[(p["position"], ckey(p["playerName"]))] = [(p.get("superflexValues") or {}).get("value"), (p.get("oneQBValues") or {}).get("value")]
    picks = [[p["playerName"], (p.get("superflexValues") or {}).get("value"), (p.get("oneQBValues") or {}).get("value")]
             for p in kp if p.get("position") == "RDP" and str(p.get("playerName", "")).startswith(str(year))]

    # the models are the one source for the consensus rank and the date of the board they were graded at;
    # a snapshot is what next year's estimates get tested against, so a wrong or missing date is worse than none
    model, board, board_date, ranked = {}, {}, None, set()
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
                k = (pos, ckey(a[F.index("n")]))
                model[k] = [a[F.index("tier")], a[F.index(oc)]]
                if a[F.index("bd")] is not None:
                    board[k] = a[F.index("bd")]
                    ranked.add(pos)
    if not board_date:
        sys.exit("no board date in data/predraft-*.json (current.board); no snapshot written")
    # (Dec 14, found with the post-draft fixture; Gemini's v3 review) after the draft a model file carries no board rank
    # (a drafted row has his real pick instead), so every snapshot from then on (the April-June weekly ones, at
    # rookie-draft time) stopped here. Per position, a model file with no board rank for the class takes the ranks the
    # models were graded at from the newest snapshot written before the draft (the class snapshot with nfl_draft_done
    # false), with that snapshot's board date; with none, from the board files (data/{pos}-board.json, which the models
    # read and sync_boards.py keeps; the Monday board refresh can move them after the draft). Per position, so a run where
    # one model regraded after the draft and another failed (wr-model.yml lets RB / TE / QB fail) blanks no one.
    # rank_from in the snapshot says where each position's ranks came from.
    rank_from = {pos: "model files" for pos in ranked}
    missing = [pos for pos in ("WR", "RB", "TE", "QB") if pos not in ranked]
    if missing:
        pre = None
        sdir = os.path.join(ROOT, "data", "snapshots")
        for f in sorted(os.listdir(sdir)) if os.path.isdir(sdir) else []:
            if f.startswith(f"class-{year}-") and f.endswith(".json"):
                try:
                    c = json.load(open(os.path.join(sdir, f), encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                if not c.get("nfl_draft_done") and (pre is None or str(c.get("date")) > str(pre[1].get("date"))):
                    pre = (f, c)
        for pos in missing:
            if pre:
                F = pre[1]["fields"]
                got = {(pos, ckey(r[F.index("name")])): r[F.index("consensus_rank")] for r in pre[1]["rows"] if r[F.index("pos")] == pos and r[F.index("consensus_rank")] is not None}
                if got:
                    board.update(got); rank_from[pos] = f"snapshot {pre[0]}"
                    continue
            try:
                b = load(f"data/{pos.lower()}-board.json")
            except (OSError, ValueError):
                continue
            if int(b.get("season") or 0) == year:
                got = {(pos, ckey(x["name"])): x["rank"] for x in b.get(pos.lower()) or b.get("players") or [] if x.get("name") and x.get("rank")}
                if got:
                    board.update(got); rank_from[pos] = f"board file (updated {b.get('updated')})"
        # (Dec 14, Gemini's v4 review: was any(), so one position from a board file still took the snapshot's date)
        if pre and rank_from and all(v.startswith("snapshot") for v in rank_from.values()) and not ranked:
            board_date = pre[1].get("board_date") or board_date   # every position's ranks from that snapshot: its date too
    if not board:
        sys.exit("no consensus ranks in data/predraft-*.json, a pre-draft snapshot or the board files; no snapshot written")

    drafted = {}
    try:
        dl = load("draft_latest.json")
        if dl.get("season") == year:
            for k, v in (dl.get("picks") or {}).items():
                n, pos = k.rsplit("|", 1)
                kk = (pos, ckey(n))
                if kk not in drafted or key(n) == kk[1]:
                    drafted[kk] = [v.get("pick"), v.get("rd")]
    except (OSError, ValueError):
        pass

    # (Dec 14, Gemini's Prospects reviews) a board player who isn't in the hand-typed list: the page adds him at load
    # (prospects.html, R15-02), so the snapshot records him too, after the list, with no board order or type (those come
    # from the owner's list, and none was given). Justin Bowick and Chris Corbo on Dec 14. Read from the board files
    # (data/{pos}-board.json), which keep every name sync_boards.py added: the model files drop a drafted player's board
    # rank and every undrafted player after the draft, so they can't say who was on the board by then.
    listed = {(p["pos"], ckey(p["n"])) for p in pros}
    extra = []
    for pos in ("WR", "RB", "TE", "QB"):
        try:
            b = load(f"data/{pos.lower()}-board.json")
        except (OSError, ValueError):
            continue
        if int(b.get("season") or 0) != year:
            continue
        for x in b.get(pos.lower()) or b.get("players") or []:
            k = (pos, ckey(x.get("name")))
            if x.get("name") and k not in listed:
                extra.append({"n": x["name"], "pos": pos, "board_added": True})
                listed.add(k)
    rows = []
    for i, p in enumerate(pros + extra):
        k = (p["pos"], ckey(p["n"]))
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
    doc = {"class": year, "date": TODAY.isoformat(), "period": period, "board_date": board_date, "rank_from": rank_from,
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
        sf, one = val.get((pos, ckey(n)), [None, None])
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
