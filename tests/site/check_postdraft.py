"""After the NFL draft: self-test of scripts/snapshot_class.py (the monthly class snapshot) and of the daily data check's
draft-name alarm (tests/site/check_data.py), from Gemini's reviews of the Prospects page (Dec 14). Both only act once a
draft file for the class exists, so they are tested on made-up drafts here.
A. The snapshot, on a scratch copy holding only what it reads, with the post-draft fixture (tests/site/fixtures/postdraft/:
the real builders' files right after a made-up draft) and one made-up KTC value under a board nickname, it checks:
  1. every board player the hand list doesn't carry is in the snapshot, after the list, with no board order or type
     (read from the board files, so they stay after the draft)
  2. the board nickname is matched in every source: his draft pick (the draft file), his model tier (the model files
     name him as the draft does) and his KTC value (KTC listed by the nickname), in the class snapshot and in the
     drafted-class snapshot
  3. the snapshot says the draft is done, and the hand list's order and types are kept; after the draft the consensus
     ranks come from the board files (the model files drop them, so every snapshot from then on stopped)
  4. before the draft (the repo's own model files), every consensus rank is the model files' own; the real sequence
     (a snapshot before the draft, the board moved, the models regraded): after the draft every rank and the board date
     are the pre-draft snapshot's, and with one model not regraded that position keeps its model ranks
B. The alarm, on a scratch copy of the repo with a made-up draft file for the class: a pick under a board nickname that
   ALIAS holds passes; a first-name form of a listed prospect fails, naming both; a nickname with another first initial
   that ALIAS lacks fails too (Gemini: no first-initial gate); the same pair in NOT_SAME passes
Stdlib only. usage: python3 tests/site/check_postdraft.py [repo root]"""
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
FIX = os.path.join(ROOT, "tests", "site", "fixtures", "postdraft")
checks = []
ok = lambda name, cond, detail="": checks.append((name, bool(cond), detail))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import sync_boards as SB  # noqa: E402

html = open(os.path.join(ROOT, "prospects.html"), encoding="utf-8").read()
pros = json.loads(re.search(r"const D = (\{.*?\});\n", html, re.S).group(1))["pros"]
cls = max(p["yr"] for p in pros)
draft = json.load(open(os.path.join(FIX, "draft_latest.json")))
inv = {v: k for k, v in SB.ALIAS.items()}
nick_key = next((k for k in draft["picks"] if k.split("|")[0] in SB.ALIAS), None)   # the made-up pick under a nickname
listed = {(SB.norm(p["n"]), p["pos"]) for p in pros}
added, board_ranked = [], []
for pos in ("wr", "rb", "te", "qb"):
    b = json.load(open(os.path.join(ROOT, "data", f"{pos}-board.json")))
    added += [(x["name"], pos.upper()) for x in (b.get(pos) or b.get("players")) if (SB.norm(x["name"]), pos.upper()) not in listed]
    board_ranked += [x["name"] for x in (b.get(pos) or b.get("players")) if x.get("rank")]

tmp = tempfile.mkdtemp(prefix="snapcheck-")
try:
    for rel in ["prospects.html", "scripts/snapshot_class.py", "scripts/predraft/sync_boards.py"] + [f"data/{p}-board.json" for p in ("wr", "rb", "te", "qb")]:
        os.makedirs(os.path.dirname(os.path.join(tmp, rel)) or tmp, exist_ok=True)
        shutil.copy(os.path.join(ROOT, rel), os.path.join(tmp, rel))
    for f in ("predraft-wr.json", "predraft-rb.json", "predraft-te.json", "predraft-qb.json"):
        shutil.copy(os.path.join(FIX, f), os.path.join(tmp, "data", f))
    shutil.copy(os.path.join(FIX, "draft_latest.json"), os.path.join(tmp, "draft_latest.json"))
    ktc = json.load(open(os.path.join(ROOT, "ktc.json")))
    nick_name, nick_pos = (nick_key.split("|") if nick_key else (None, None))
    if nick_key:   # KTC lists the rookie by his nickname (made up)
        ktc["players"].append({"playerName": nick_name.title(), "position": nick_pos, "superflexValues": {"value": 4321}, "oneQBValues": {"value": 1234}})
    json.dump(ktc, open(os.path.join(tmp, "ktc.json"), "w"))
    r = subprocess.run([sys.executable, "-I", os.path.join(tmp, "scripts", "snapshot_class.py"), tmp, f"{cls}-05-10"], capture_output=True, text=True)
    ok("the snapshot runs", r.returncode == 0, (r.stdout + r.stderr)[-300:])
    snaps = os.listdir(os.path.join(tmp, "data", "snapshots")) if os.path.isdir(os.path.join(tmp, "data", "snapshots")) else []
    cs = [f for f in snaps if f.startswith(f"class-{cls}-")]
    ds = [f for f in snaps if f.startswith(f"drafted-{cls}-")]
    if cs:
        d = json.load(open(os.path.join(tmp, "data", "snapshots", cs[0]))); F = d["fields"]; ix = {k: i for i, k in enumerate(F)}
        by = {(SB.norm(x[0]), x[1]): x for x in d["rows"]}
        rows_added = [by.get((SB.norm(n), pos)) for n, pos in added]
        ok(f"every board-added player is in the snapshot ({', '.join(n for n, _ in added) or 'none'})", added and all(rows_added))
        ok("they follow the list, with no board order or type", all(x and x[ix["board_order"]] is None and x[ix["board_type"]] is None for x in rows_added)
           and [x[0] for x in d["rows"][-len(added):]] == [x[0] for x in rows_added])
        hand = [x for x in d["rows"] if x[ix["board_order"]] is not None]
        # (Dec 14) the hand list carries no types now (the sheet's labels went with the legacy buckets): board_type is null
        ok(f"the hand list's order is kept, and no row carries a legacy type ({len(hand)} rows)", [x[0] for x in hand] == [p["n"] for p in pros if p["yr"] == cls]
           and all(x[ix["board_type"]] is None for x in d["rows"]) and not any("type" in p for p in pros))
        drafted_added = [x for x in rows_added if x and x[ix["nfl_pick"]] is not None]
        ok(f"board-added players drafted in the made-up draft keep their pick and model tier ({len(drafted_added)})", drafted_added and all(x[ix["model_tier"]] for x in drafted_added))
        if nick_key:
            nm = SB.ALIAS[nick_name]
            x = next((y for y in d["rows"] if SB.norm(y[0]) == nm), None)
            want = draft["picks"][nick_key]["pick"]
            ok(f"the nickname '{nick_name}' lands on '{x and x[0]}': pick {x and x[ix['nfl_pick']]}, tier {x and x[ix['model_tier']]}, KTC {x and x[ix['ktc_sf']]}",
               x and x[ix["nfl_pick"]] == want and x[ix["model_tier"]] and x[ix["ktc_sf"]] == 4321)
        ok("the snapshot says the draft is done", d.get("nfl_draft_done") is True)
        nr = sum(1 for x in d["rows"] if x[ix["consensus_rank"]] is not None)
        ok(f"after the draft the consensus ranks come from the board files ({nr} of {len(board_ranked)})", nr == len(board_ranked) > 0)
    else:
        ok("a class snapshot was written", False, str(snaps))
    if ds and nick_key:
        dd = json.load(open(os.path.join(tmp, "data", "snapshots", ds[0])))
        x = next((y for y in dd["rows"] if y[0] == nick_name), None)
        ok("the drafted-class snapshot finds the nickname's KTC value", x and x[4] == 4321, str(x))
    else:
        ok("a drafted-class snapshot was written", bool(ds), str(snaps))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

tmp = tempfile.mkdtemp(prefix="snapcheck-pre-")
try:
    for rel in ["prospects.html", "ktc.json", "scripts/snapshot_class.py", "scripts/predraft/sync_boards.py"] + [f"data/{p}-board.json" for p in ("wr", "rb", "te", "qb")] + [f"data/predraft-{p}.json" for p in ("wr", "rb", "te", "qb")]:
        os.makedirs(os.path.dirname(os.path.join(tmp, rel)) or tmp, exist_ok=True)
        shutil.copy(os.path.join(ROOT, rel), os.path.join(tmp, rel))
    json.dump({"season": cls - 1, "picks": {}}, open(os.path.join(tmp, "draft_latest.json"), "w"))   # last year's draft: not this class
    r = subprocess.run([sys.executable, "-I", os.path.join(tmp, "scripts", "snapshot_class.py"), tmp, f"{cls - 1}-12-20"], capture_output=True, text=True)
    cs = [f for f in os.listdir(os.path.join(tmp, "data", "snapshots"))] if os.path.isdir(os.path.join(tmp, "data", "snapshots")) else []
    cs = [f for f in cs if f.startswith(f"class-{cls}-")]
    if r.returncode == 0 and cs:
        d = json.load(open(os.path.join(tmp, "data", "snapshots", cs[0]))); ix = {k: i for i, k in enumerate(d["fields"])}
        bd = {}
        for p in ("wr", "rb", "te", "qb"):
            m = json.load(open(os.path.join(ROOT, "data", f"predraft-{p}.json"))); F = m["fields"]
            bd.update({(SB.norm(a[F.index("n")]), p.upper()): a[F.index("bd")] for a in m["rows"] if a[F.index("yr")] == cls})
        diff = [x[0] for x in d["rows"] if x[ix["consensus_rank"]] != bd.get((SB.norm(x[0]), x[1]))]
        ok(f"before the draft: {len(d['rows'])} rows, every consensus rank the model files' own, board-added players included", not diff and len(d["rows"]) == len(pros) + len(added), ", ".join(diff[:5]))
    else:
        ok("a pre-draft snapshot was written", False, (r.stdout + r.stderr)[-300:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# ---------------------------------------------------------------- A2. the real sequence: a snapshot before the draft, then after it
# (Dec 14, Gemini's v3 review) after the draft each position's ranks come from the newest pre-draft snapshot, with its
# board date, so a Monday board refresh after the draft can't move them; and a run where one model failed to regrade
# (wr-model.yml lets RB / TE / QB fail) keeps that position's model ranks and blanks no one
tmp = tempfile.mkdtemp(prefix="snapcheck-seq-")
try:
    for rel in ["prospects.html", "ktc.json", "scripts/snapshot_class.py", "scripts/predraft/sync_boards.py"] + [f"data/{p}-board.json" for p in ("wr", "rb", "te", "qb")] + [f"data/predraft-{p}.json" for p in ("wr", "rb", "te", "qb")]:
        os.makedirs(os.path.dirname(os.path.join(tmp, rel)) or tmp, exist_ok=True)
        shutil.copy(os.path.join(ROOT, rel), os.path.join(tmp, rel))
    snap = lambda when: subprocess.run([sys.executable, "-I", os.path.join(tmp, "scripts", "snapshot_class.py"), tmp, when], capture_output=True, text=True)
    sd = os.path.join(tmp, "data", "snapshots")
    json.dump({"season": cls - 1, "picks": {}}, open(os.path.join(tmp, "draft_latest.json"), "w"))
    r1 = snap(f"{cls}-04-20")                                                       # before the draft (an ISO week)
    pre = [f for f in os.listdir(sd) if f.startswith(f"class-{cls}-")] if os.path.isdir(sd) else []
    pre_doc = json.load(open(os.path.join(sd, pre[0]))) if pre else None
    # the board moves after the draft (a Monday refresh): every board file's ranks shuffled, and a new date
    for p in ("wr", "rb", "te", "qb"):
        f = os.path.join(tmp, "data", f"{p}-board.json"); b = json.load(open(f)); lst = b.get(p) or b.get("players")
        for x in lst:
            if x.get("rank"): x["rank"] += 1
        b["updated"] = f"{cls}-05-04"; json.dump(b, open(f, "w"))
    for f in ("predraft-wr.json", "predraft-rb.json", "predraft-te.json", "predraft-qb.json"):
        shutil.copy(os.path.join(FIX, f), os.path.join(tmp, "data", f))
    shutil.copy(os.path.join(FIX, "draft_latest.json"), os.path.join(tmp, "draft_latest.json"))
    r2 = snap(f"{cls}-05-10")
    post = [f for f in os.listdir(sd) if f.startswith(f"class-{cls}-") and f not in pre]
    if pre_doc and post and r2.returncode == 0:
        d = json.load(open(os.path.join(sd, post[0]))); ix = {k: i for i, k in enumerate(d["fields"])}
        want = {(SB.norm(x[0]), x[1]): x[pre_doc["fields"].index("consensus_rank")] for x in pre_doc["rows"]}
        got = {(SB.norm(x[0]), x[1]): x[ix["consensus_rank"]] for x in d["rows"]}
        ok(f"after the draft, every consensus rank is the pre-draft snapshot's ({sum(v is not None for v in got.values())} ranked), not the moved board's", got == want and any(v is not None for v in got.values()))
        ok(f"after the draft, the board date is the pre-draft snapshot's ({d.get('board_date')}), and rank_from says so", d.get("board_date") == pre_doc.get("board_date") and all(v.startswith("snapshot") for v in (d.get("rank_from") or {}).values()) and len(d.get("rank_from") or {}) == 4, str(d.get("rank_from")))
    else:
        ok("a snapshot before and after the draft", False, (r1.stdout + r1.stderr + r2.stdout + r2.stderr)[-400:])
    # a run where the TE model failed after the draft: its file is still the pre-draft one
    for f in os.listdir(sd):
        if f.startswith(f"class-{cls}-") and f not in pre: os.remove(os.path.join(sd, f))
    shutil.copy(os.path.join(ROOT, "data", "predraft-te.json"), os.path.join(tmp, "data", "predraft-te.json"))
    r3 = snap(f"{cls}-05-17")
    post = [f for f in os.listdir(sd) if f.startswith(f"class-{cls}-") and f not in pre]
    if post and r3.returncode == 0:
        d = json.load(open(os.path.join(sd, post[0]))); ix = {k: i for i, k in enumerate(d["fields"])}
        rf = d.get("rank_from") or {}
        blank = [x[0] for x in d["rows"] if x[ix["consensus_rank"]] is None and pre_doc and (SB.norm(x[0]), x[1]) in {(SB.norm(y[0]), y[1]) for y in pre_doc["rows"] if y[pre_doc["fields"].index("consensus_rank")] is not None}]
        ok(f"one model not regraded (TE): TE ranks from the model file, the others from the snapshot, none blank ({rf})", rf.get("TE") == "model files" and all(rf.get(p, "").startswith("snapshot") for p in ("WR", "RB", "QB")) and not blank, ", ".join(blank[:5]))
    else:
        ok("a snapshot with one model not regraded", False, (r3.stdout + r3.stderr)[-300:])
    # (Dec 14, Gemini's v4 review) a pre-draft snapshot with no QB ranks: QB takes the board file's, so the snapshot's
    # board date no longer covers every position, and the snapshot keeps the model files' date
    for f in os.listdir(sd):
        if f.startswith(f"class-{cls}-") and f not in pre: os.remove(os.path.join(sd, f))
    shutil.copy(os.path.join(FIX, "predraft-te.json"), os.path.join(tmp, "data", "predraft-te.json"))
    if pre_doc:
        q = json.loads(json.dumps(pre_doc)); fi = q["fields"]
        for x in q["rows"]:
            if x[fi.index("pos")] == "QB": x[fi.index("consensus_rank")] = None
        q["board_date"] = f"{cls - 1}-04-18"   # a date the model files can't have, so the two can be told apart
        json.dump(q, open(os.path.join(sd, pre[0]), "w"))
    own = json.load(open(os.path.join(tmp, "data", "predraft-wr.json"))).get("current", {}).get("board")
    r4 = snap(f"{cls}-05-24")
    post = [f for f in os.listdir(sd) if f.startswith(f"class-{cls}-") and f not in pre]
    if pre_doc and post and r4.returncode == 0:
        d = json.load(open(os.path.join(sd, post[0]))); rf = d.get("rank_from") or {}
        ok(f"the test can tell the two dates apart (snapshot {q['board_date']}, model files {own})", own and own != q["board_date"])
        ok(f"pre-draft snapshot without QB ranks: QB from the board file, the others from the snapshot, and the board date is the model files' ({d.get('board_date')}), not the snapshot's",
           rf.get("QB", "").startswith("board file") and all(rf.get(p, "").startswith("snapshot") for p in ("WR", "RB", "TE")) and d.get("board_date") == own, str(rf))
    else:
        ok("a snapshot whose pre-draft snapshot has no QB ranks", False, (r4.stdout + r4.stderr)[-300:])
    if pre_doc: json.dump(pre_doc, open(os.path.join(sd, pre[0]), "w"))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# ---------------------------------------------------------------- B. the draft-name alarm in check_data.py
tmp = tempfile.mkdtemp(prefix="alarmcheck-")
try:
    shutil.copytree(ROOT, os.path.join(tmp, "r"), ignore=shutil.ignore_patterns(".git", ".cache", "node_modules", "__pycache__"))
    R = os.path.join(tmp, "r")
    hand = [p for p in pros if p["yr"] == cls]
    picks = {f"{SB.norm(p['n'])}|{p['pos']}": {"pick": i + 1, "rd": 1} for i, p in enumerate(hand[:60])}
    nick = next((k for k, v in SB.ALIAS.items() if any(SB.norm(p["n"]) == v for p in hand[60:])), None)
    if nick:
        picks[f"{nick}|{next(p['pos'] for p in hand[60:] if SB.norm(p['n']) == SB.ALIAS[nick])}"] = {"pick": 61, "rd": 2}
    # (Dec 14, Gemini) only prospects whose last name no other unpicked prospect at his position shares, so a made-up
    # name can only look like him
    same = lambda p: [q for q in hand[60:] if q["pos"] == p["pos"] and SB.norm(q["n"]).split()[-1:] == SB.norm(p["n"]).split()[-1:]]
    rest = [p for p in hand[60:] if SB.norm(p["n"]) not in SB.ALIAS.values() and len(p["n"].split()) == 2 and len(same(p)) == 1]
    t1, t2 = rest[0], rest[1]   # two listed prospects nobody picked: a first-name form of one, an unaliased nickname of the other
    form = f"{t1['n'].split()[0][0].lower()}x {SB.norm(t1['n']).split()[-1]}|{t1['pos']}"
    other = f"zed {SB.norm(t2['n']).split()[-1]}|{t2['pos']}" if not SB.norm(t2["n"]).startswith("z") else f"quill {SB.norm(t2['n']).split()[-1]}|{t2['pos']}"
    src_cd = open(os.path.join(ROOT, "tests", "site", "check_data.py")).read()
    ok("check_data.py has the NOT_SAME line this test swaps", re.search(r"^NOT_SAME = ", src_cd, re.M))   # (Dec 14, Gemini) else the swap below does nothing
    run = lambda extra, not_same="set()": (json.dump({"season": cls, "picks": {**picks, **extra}}, open(os.path.join(R, "draft_latest.json"), "w")),
        open(os.path.join(R, "tests", "site", "check_data.py"), "w").write(re.sub(r"^NOT_SAME = .*$", f"NOT_SAME = {not_same}", open(os.path.join(ROOT, "tests", "site", "check_data.py")).read(), count=1, flags=re.M)),
        subprocess.run([sys.executable, "-I", os.path.join(R, "tests", "site", "check_data.py"), R], capture_output=True, text=True, env=dict(os.environ, SKIP_FRESH="1")))[-1]
    alarm = lambda r: [l for l in r.stdout.splitlines() if "draft names vs the prospect list" in l]
    r0 = run({})
    ok(f"alarm: {len(picks)} made-up picks{' (one under the nickname ' + repr(nick) + ')' if nick else ''} all match the list: no alarm", nick and not alarm(r0) and "picks matched to the prospect list" in r0.stdout, "\n".join(alarm(r0))[:300])
    r1 = run({form: {"pick": 62, "rd": 2}})
    ok(f"alarm: a first-name form ('{form}') of {t1['n']} fails and names him", any(t1["n"] in l for l in alarm(r1)), r1.stdout[-300:])
    r2 = run({other: {"pick": 63, "rd": 2}})
    ok(f"alarm: a nickname with another first initial ('{other}') of {t2['n']}, not in ALIAS, fails too", any(t2["n"] in l for l in alarm(r2)), r2.stdout[-300:])
    r3 = run({form: {"pick": 62, "rd": 2}}, not_same=repr({(form, t1["n"])}))
    ok("alarm: the same pair marked as two players (NOT_SAME) passes", not alarm(r3) and r3.returncode == 0, "\n".join(alarm(r3))[:300])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

failed = [c for c in checks if not c[1]]
for name, good, detail in checks:
    print(f"{'ok  ' if good else 'FAIL'} {name}" + (f"\n       {detail}" if not good and detail else ""))
print(f"\n## After the draft (class snapshot, draft-name alarm): {len(checks) - len(failed)} of {len(checks)} passed")
sys.exit(1 if failed else 0)
