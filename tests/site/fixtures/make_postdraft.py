"""Make tests/site/fixtures/postdraft/: the Prospect Model files as the real builders write them right after the NFL
draft, for tests/site/check_prospects.mjs's post-draft checks (Dec 14, Gemini's v2.1 review: the page's after-the-draft
state had only been tested against the pre-draft files).

On a scratch copy of the repo it writes a made-up draft_latest.json for the Prospects page's class, then runs
wr_model.py, rbte_model.py, qb_model.py and b2s_proj.py, and copies their outputs here. The made-up draft:
- the first 60 board players with a board rank, in board order, picks 1-60;
- every board player the hand list doesn't carry (sync_boards.py added them; the page adds them from the board files);
- one board nickname: an ALIAS player (the first whose list name is on the board) is always picked, under the nickname
  (Dec 14, Gemini's v3 review: he was pick 60, so one board move could have left the fixture without one);
- one made-up WR who isn't on the board at all, at pick 3 (a real draft has some; they move the class ranks of the
  listed WRs picked after them, prospects.html computeDC).
Everyone else is undrafted. Rebuild it when the class on the page changes (the self-test fails until then) or when
the builders change what they write after the draft.

Needs the builders' libraries (pandas, numpy, scikit-learn) and their downloads: network, or a filled .cache/cfb.
usage: python3 tests/site/fixtures/make_postdraft.py [repo root]
"""
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT = os.path.join(ROOT, "tests", "site", "fixtures", "postdraft")
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import sync_boards as SB  # noqa: E402

html = open(os.path.join(ROOT, "prospects.html"), encoding="utf-8").read()
pros = json.loads(re.search(r"const D = (\{.*?\});\n", html, re.S).group(1))["pros"]
cls = max(p["yr"] for p in pros)
listed = {(SB.norm(p["n"]), p["pos"]) for p in pros}

ranked, added = [], []
for pos in ("wr", "rb", "te", "qb"):
    b = json.load(open(os.path.join(ROOT, "data", f"{pos}-board.json")))
    assert int(b["season"]) == cls, f"{pos}-board.json is for {b['season']}, the page for {cls}"
    for x in b.get(pos) or b.get("players"):
        if x.get("rank"):
            ranked.append((x["rank"], x["name"], pos.upper()))
        if (SB.norm(x["name"]), pos.upper()) not in listed:
            added.append((x.get("rank") or 999, x["name"], pos.upper()))
ranked.sort()
order = ranked[:60] + [a for a in sorted(added) if a not in ranked[:60]]
inv = {v: k for k, v in SB.ALIAS.items()}   # list name -> board nickname
alias_row = next((a for a in ranked if SB.norm(a[1]) in inv), None)
if alias_row and alias_row not in order:
    order.append(alias_row)
nick = alias_row and alias_row[1]
assert nick, "no ALIAS player on the board: add one by hand to the made-up draft"
OFF_BOARD = (0, "Made Up Receiver", "WR")   # not on any board; a real draft takes a few like him
order.insert(2, OFF_BOARD)
picks = {}
for i, (_, n, pos) in enumerate(order):
    nm = inv[SB.norm(n)] if n == nick else n
    picks[f"{SB.norm(nm)}|{pos}"] = {"pick": i + 1, "rd": i // 32 + 1}
draft = {"season": cls, "updatedAt": "made up by tests/site/fixtures/make_postdraft.py", "picks": picks}

tmp = tempfile.mkdtemp(prefix="postdraft-")
try:
    subprocess.run(f"tar --exclude=.git -cf - . | tar -xf - -C {tmp}", shell=True, check=True, cwd=ROOT)
    json.dump(draft, open(os.path.join(tmp, "draft_latest.json"), "w"))
    comb = os.path.join(tmp, ".cache", "cfb", "combine.csv")
    if os.path.exists(comb):
        os.utime(comb)   # use the cached Combine file rather than fetch it again
    for s in ("wr_model.py", "rbte_model.py", "qb_model.py"):
        subprocess.run([sys.executable, os.path.join("scripts", "predraft", s)], check=True, cwd=tmp)
    subprocess.run([sys.executable, os.path.join("scripts", "predraft", "b2s_proj.py"), "."], check=True, cwd=tmp)
    os.makedirs(OUT, exist_ok=True)
    for f in ("predraft-wr.json", "predraft-rb.json", "predraft-te.json", "predraft-qb.json", "predraft-b2s.json"):
        shutil.copy(os.path.join(tmp, "data", f), os.path.join(OUT, f))
    json.dump(draft, open(os.path.join(OUT, "draft_latest.json"), "w"), indent=0)
    print(f"{OUT}: class {cls}, {len(picks)} made-up picks ({len(added)} board-added players, nickname {nick!r}, one off-board WR at pick 3)")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
