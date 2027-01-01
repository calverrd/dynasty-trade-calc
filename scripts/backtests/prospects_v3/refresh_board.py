"""Prospects 2.0 for the class on the boards, brought up to date by itself: the big board moved, or the class has been drafted. Written Dec 31 2026 for the switch to 2.0 (JANUARY_PLAN step 5, item 7).

    python3 scripts/backtests/prospects_v3/refresh_board.py [repo root] [--check]      # --check: says what would change and writes nothing

Runs in wr-model.yml after the live models have graded the class. Reads their files (data/predraft-*.json: who is in the class, his pick or his place on the big board, his college numbers) and writes that class anew in
data/prospects-beta.json, data/prospects-beta-fit.json and tests/site/fixtures/beta_odds.json. Until now only the whole rebuild (live_on_b2s.py, make_beta_json.py, export_fit.py) could, and that one stops the day the class is drafted, because the lab's inputs file still has it as a board.

Nothing is fit here. The odds are `export_fit.work`, the written weights, which the page also uses for a typed pick (beta-odds.js): on a moved board they come out as the whole rebuild's do (tests/predraft/test_refresh_board.py).
What it won't touch: every other class's rows, the tiers, the track record, the weights.
It stops, with nothing written, when: the page's file and the weights aren't one build; the weights don't give the class's numbers as they stand; the four live files aren't one class and one board; a name is there twice; a position has nobody with a pick.
A draft that's under way: the live files take real picks from 40 on and drop everybody who hasn't gone yet. The rows stay as they are until draft_latest.json is whole (Round 7 in and settled, update-ktc.mjs `draftWhole`); until then the page puts the real picks in itself.
"""
import hashlib, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, HERE)
import export_fit as E
sys.argv = [sys.argv[0], *ARG]; mended = E.L.mended; POS = ("WR", "RB", "TE", "QB"); FIT, PAGE, CASES = "data/prospects-beta-fit.json", "data/prospects-beta.json", "tests/site/fixtures/beta_odds.json"
down = lambda v, k: float(np.floor((float(v) + 1e-9) * k) / k); whole = lambda L: [int(np.floor(v + 1e-9)) for v in L]; r6 = lambda v: round(float(v), 6)      # as make_beta_json.py writes them, from numbers kept to six places
class Stop(Exception): pass


def need(ok, why):
    if not ok: raise Stop(why)


def shown(o):
    """`work`'s numbers as the page's file keeps them"""
    return dict(h=down(r6(o["h"]), 10), s=down(r6(o["s"]), 10), t=down(r6(o["t"]), 10), any=down(r6(o["any"]), 10), pb=round(float(o["pb"]), 1), pl=down(r6(o["pl"]), 10), pi=round(float(o["pi"]), 1), slot=down(r6(o["slot"]), 10), x=round(r6(o["x"]), 2), b6=whole(map(r6, o["b6"])), c6=whole(map(r6, o["c6"])))


def drafted(root):
    """is this class's draft all there?"""
    try: d = json.load(open(os.path.join(root, "draft_latest.json")))
    except (OSError, ValueError): return None, False
    return int(d.get("season") or 0), bool(d["whole"]) if "whole" in d else any((v or {}).get("rd", 0) and v["rd"] >= 7 for v in (d.get("picks") or {}).values())


def old_numbers(page, fit):
    """do these weights belong to this file? As the page asks it (betaOdds.fits): every man of the class, at the pick the file has him on, comes out at the file's own numbers"""
    need(fit["of"] == page["version"] and fit["board"] == page["board"] and fit["season"] == page["season"], "the page's file and the weights aren't one build: run make_beta_json.py and export_fit.py")
    for p in POS:
        v, P = page["pos"][p], fit["pos"][p]; f = v["fields"]
        for r in (dict(zip(f, x)) for x in v["rows"] if x[1] == page["season"]):
            need(r["n"] in P["who"], f"{p} {r['n']}: on the page, not in the weights' file"); o = shown(E.work(P, P["who"][r["n"]], r["pk"], r.get("rk"), r["rd"] is not None)); off = [k for k in o if np.abs(np.subtract(o[k], r[k])).max() > (1 if k in ("b6", "c6") else .051 if k in ("pb", "pi") else .011 if k == "x" else .11)]
            need(not off, f"{p} {r['n']}: the weights don't give the file's {off}")


def position(p, d, page, P, school):
    """one position's class -> its rows for the page's file, the inputs for the weights' file, and the men no board lists"""
    v, C = page["pos"][p], d["current"]["season"]; f = v["fields"]; had = {r[0]: dict(zip(f, r)) for r in v["rows"] if r[1] == C}; now = [r for r in (dict(zip(d["fields"], x)) for x in d["rows"]) if r["yr"] == C and (r["n"], C) not in mended.FULLBACKS]
    need(len({r["n"] for r in now}) == len(now), f"{p}: a name is in the class twice"); pick = lambda r: r["pk"] if r["pk"] is not None else r["bd"]; on, off = [r for r in now if pick(r) is not None], [r for r in now if pick(r) is None]; need(on, f"{p}: nobody in the class of {C} has a pick")
    who, more, out = {}, {}, []; odd = "p14" if p == "WR" else "ph"
    for r in on:
        x, facts = E.raw(p, r); who[r["n"]] = x = {k: E.num(a) for k, a in x.items()}; o = E.work(P, x, pick(r), r["rk"] if p == "WR" else None, r["st"] != "proj"); need(all(np.isfinite(o[k]) for k in ("h", "s", "t", "any", "x", "pb", "pl", "pi", "slot")), f"{p} {r['n']}: no odds came out")
        out.append((r6(o["x"]), r6(o["h"]), dict(n=r["n"], yr=C, pk=int(pick(r)), rd=None if r["rd"] is None else int(r["rd"]), sc=(had.get(r["n"]) or {}).get("sc") or school.get((p, mended.norm(r["n"])), ""), tier=next(n for n, c in P["tiers"].items() if r6(o["h"]) >= c), now=r[odd], nt=r["tier"], b2s=None, bs=None, bsy=None, **shown(o), **{**({"rk": int(r["rk"])} if p == "WR" else {}), **facts})))
    for r in off: who[r["n"]], more[r["n"]] = E.raw(p, r)
    for i, j in enumerate(sorted(range(len(out)), key=lambda j: (-out[j][0], -out[j][1], out[j][2]["pk"]))): out[j][2]["us"] = i + 1
    for i, j in enumerate(sorted(range(len(out)), key=lambda j: out[j][2]["pk"])): out[j][2]["dk"] = i + 1
    out.sort(key=lambda q: (-q[1], q[2]["pk"])); need(all(set(q[2]) == set(f) for q in out), f"{p}: a column is missing"); return [[q[2][k] for k in f] for q in out], who, more


def build(root):
    """the three files as they should be, and what changed in words; (None, why) when there's nothing to do"""
    J = lambda f: json.load(open(os.path.join(root, f))); page, fit = J(PAGE), J(FIT); live = {p: J(f"data/predraft-{p.lower()}.json") for p in POS}; old_numbers(page, fit)
    now = {(d["current"]["season"], d["current"]["phase"], d["current"]["board"]) for d in live.values()}; need(len(now) == 1, f"the four live files aren't one class on one board: {sorted(map(str, now))}"); (C, phase, board), = now; need(C >= page["season"], f"the live files are on {C}, the page's file is past it")
    if phase == "final":
        y, over = drafted(root)
        if y != C or not over: return None, f"the draft of {C} isn't all in yet: the rows stay as they are, the page puts the real picks in itself"
    school = {(x["pos"], mended.norm(x["n"])): x.get("school") or "" for x in J("data/board-consensus.json")["players"]}; new, W = json.loads(json.dumps(page)), json.loads(json.dumps(fit)); say = []
    for p in POS:
        rows, who, more = position(p, live[p], page, fit["pos"][p], school); v = new["pos"][p]; was = {r[0]: r for r in v["rows"] if r[1] == C}; rest = [r for r in v["rows"] if r[1] != C]; v["rows"] = rows + rest; v["live"] = live[p]["version"]; W["pos"][p].update(who=who, more=more); need(all(r[1] < C for r in rest), f"{p}: a class after {C} is in the page's file")
        t = v["fields"].index("tier")
        for m in v["matrix"]: m["now"][str(C)] = sum(r[t] == m["tier"] for r in rows)
        moved = [r[0] for r in rows if r[0] in was and r != was[r[0]]]; here = {r[0] for r in rows}; say.append(f"{p}: {len(rows)} men, {len(moved)} changed" + "".join(f", {w}: {', '.join(L[:6])}{' ...' if len(L) > 6 else ''}" for w, L in (("new", [r[0] for r in rows if r[0] not in was]), ("gone", [n for n in was if n not in here])) if L))
    new["board"] = W["board"] = board; new["season"] = W["season"] = C; new["version"] = W["of"] = f"{page['version'].rsplit(' ', 1)[0]} {hashlib.sha256(json.dumps(new['pos'], sort_keys=True).encode()).hexdigest()[:10]}"
    if new == page and W == fit: return None, f"nothing moved: {len(say)} positions as they were"
    old_numbers(new, W); keep = lambda d: {p: [r for r in d["pos"][p]["rows"] if r[1] != C] for p in POS}; need(keep(new) == keep(page) and all({k: a for k, a in new["pos"][p].items() if k not in ("rows", "matrix", "live")} == {k: a for k, a in page["pos"][p].items() if k not in ("rows", "matrix", "live")} for p in POS), "something outside the class moved")
    cases = J(CASES); cases.update(of=new["version"], pos={p: E.answers(W["pos"][p]) for p in POS}); return {PAGE: new, FIT: W, CASES: cases}, "; ".join(say)


def write(root, files):
    """all three or none: each to a side file first"""
    side = []
    for f, d in files.items():
        q = os.path.join(root, f"{f}.next"); side.append((q, os.path.join(root, f)))
        with open(q, "w") as h: json.dump(d, h, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    for q, f in side: os.replace(q, f)


if __name__ == "__main__":
    ROOT = os.path.abspath(next((a for a in ARG if not a.startswith("--")), os.path.join(HERE, "..", "..", "..")))
    try: files, why = build(ROOT)
    except Stop as e: sys.exit(f"::error::Prospects 2.0 stays on its last board: {e}")
    print(("Prospects 2.0, " if files else "Nothing written: ") + why)
    if files and "--check" not in ARG: write(ROOT, files); print("wrote " + ", ".join(files), files[PAGE]["version"], files[PAGE]["board"])
