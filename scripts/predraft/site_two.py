"""Prospects 2.0's and Rookies 2.0's odds in the files every page reads: data/two/wr.json, rb.json, te.json, qb.json and rookies.json.

    python3 scripts/predraft/site_two.py [repo root] [--check]      # --check writes nothing and fails when the files on disk aren't what it would write

The player card, the Trade Chart, League, Scout, the trade cards, Profile Buckets, the weekly report and the logs read two kinds of file: data/predraft-<pos>.json (every drafted man and the class on the boards: his odds, tier,
facts and seasons at each mark) and data/rookie-y2.json (odds that move with the games). 2.0's own files have the odds and not all of the facts. So the two are joined here, once, in the old files' shape, and model-facts.js says
which of them the pages load ("use", "files"). Nothing is fit or worked out again here: odds, tiers, marks and points a game are copied.

What a number means changes with the file: the mark is for his best TWO seasons of Years 1-3, averaged (a rookie: Years 2-4; a quarterback: his best one). "hit" and "starter" in a row say whether he reached it, blank until his
three seasons are over. Seasons at each mark ("3x 14+") stay counts of single seasons: "sc6" at this file's marks, "sc1" at the original models' (a second- or third-year man's odds are still about one season at those: lab J88).
Left without odds or a tier: a prospect on no board yet, a fullback (out of the 2.0 models, J109), and a class seasons.py still holds back.
"""
import json, os, sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."), os.path.dirname(os.path.abspath(__file__))]
import mended
import model_facts

POS, ODDS = ("WR", "RB", "TE", "QB"), {"WR": ("p14", "p12"), "RB": ("ph", "p2"), "TE": ("ph", "p2"), "QB": ("ph", "p2")}
LABEL = {"WR": ("up", "safe"), "RB": ("up", "safe"), "TE": ("safe", "up"), "QB": ("up", "safe")}      # which of the old file's two flags is the headline mark (rbte_model.py CFG: the tight ends' is "safe")
OUT = [f"data/two/{p.lower()}.json" for p in POS] + ["data/two/rookies.json"]


def load(root, f):
    with open(os.path.join(root, f), encoding="utf-8") as fh: return json.load(fh)


def prospects(old, new, pos, done, version, held=()):
    """The old file's men and facts with 2.0's odds, tiers and results."""
    assert old["lcs"] >= done + 2, f"{pos}: 2.0's results go through the class of {done}, whose third season was {done + 2}, and predraft-{pos.lower()}.json stops at the season of {old['lcs']}: run the model builders before this"
    F, G = old["fields"], new["fields"]; i, j = F.index, G.index; by = {(r[j("yr")], r[j("n")]): r for r in new["rows"]}; assert len(by) == len(new["rows"]), f"{pos}: a man twice in 2.0's file"
    head, second = new["head"], new["second"]; h, s = ODDS[pos]; lh, ls = LABEL[pos]; counts = "sc6" if pos == "WR" else "sc2"; assert counts in F, f"{pos}: no season counts at 2.0's marks (sc2): run the model builder first"
    facts = [k for k in ("rk", "ed", "bo", "rs", "nf", "ty") if k in F and k in G]      # mended in 2.0's file: seasons in college, the forty flag, blank catch shares. Not "ms": a share here, a percent there, the same number
    fields = [k for k in F if k not in ("sc", "sc2", "oof")] + [k for k in ("pe",) if k not in F] + ["oof", "sc1"]; rows, seen, left = [], set(), []      # left: who has odds in the old file and none in 2.0's. pe: his odds at the top mark (the old file has it for quarterbacks)
    for r in old["rows"]:
        o = dict(zip(F, r)); t = by.get((o["yr"], o["n"])); o["sc1"], o["sc6"] = o["sc6"], o[counts]; o.pop("sc", None); o.pop("sc2", None); o["pe"] = None
        if t is None:
            if o["tier"] is not None and o["yr"] not in held and (o["n"], o["yr"]) not in mended.FULLBACKS: left.append(f"{o['n']} {o['yr']}")
            o.update({h: None, s: None, "tier": None, "b2s": None, "up": None, "safe": None, "oof": 0}); o["st"] = "final" if o["st"] == "oof" else o["st"]
        else:
            seen.add((o["yr"], o["n"])); g = dict(zip(G, t)); over = o["yr"] <= done; want = o["pk"] if o["pk"] is not None else o.get("ep"); assert want is None or want == g["pk"], f"{pos} {o['n']}: pick {want} in one file, {g['pk']} in the other"      # before the draft, his place on the boards
            assert o["pk"] is not None or "ep" in o or o["rk"] == g["rk"], f"{pos} {o['n']}: {pos}{o['rk']} in one file, {pos}{g['rk']} in the other"      # the receivers' file has his place among them
            assert over == (g["b2s"] is not None), f"{pos} {o['n']} {o['yr']}: results and {done} don't agree"
            assert "ms" not in F or "ms" not in G or None in (o["ms"], g["ms"]) or abs(100 * o["ms"] - g["ms"]) < .06, f"{pos} {o['n']}: yard share {o['ms']} and {g['ms']}"
            o.update({h: g["h"], s: g["s"], "pe": g["t"], "tier": g["tier"], "b2s": g["b2s"], lh: int(g["b2s"] >= head) if over else None, ls: int(g["b2s"] >= second) if over else None, "oof": int(over), "st": "oof" if over else "proj" if o["st"] == "proj" else "final"}, **{k: g[k] for k in facts if g[k] is not None})
            if "cs" in o and o["cs"] is None: o["cs"] = g["ru"]      # a small-school quarterback's rushing share, put in by hand (mended.py RUSH_SHARE)
        rows.append([o[k] for k in fields])
    lost = sorted(set(by) - seen); assert not lost, f"{pos}: in 2.0's file and not in predraft-{pos.lower()}.json: {lost[:5]}"
    assert not left, f"{pos}: {len(left)} men with odds in predraft-{pos.lower()}.json aren't in 2.0's file and would lose theirs without a word ({', '.join(left[:5])}): only the fullbacks (J109) and a class held back may"
    i6, blank = fields.index("sc6"), lambda last: [r[fields.index("n")] for r in rows if r[fields.index("yr")] <= last and r[i6] is None]
    assert not blank(done), f"{pos}: no season counts at 2.0's marks for {len(blank(done))} men whose three seasons are over ({blank(done)[0]} first): run the model builder (rbte_model.py, qb_model.py) before this"
    if blank(old["lcs"]): print(f"{pos}: no season counts at 2.0's marks yet for {len(blank(old['lcs']))} younger men; the model builder's next run writes them")
    f = fields.index; old_hands = [r for r in rows if r[f("b2s")] is not None and r[f("tier")]]      # the page counts hits from these rows; 2.0's own table of them must say the same
    for t in new["matrix"]:
        mine = [r for r in old_hands if r[f("tier")] == t["tier"]]; got = [[sum(r[f("b2s")] >= m for r in mine) for m in new["marks"]], [sum(r[f("sc6")][i] > 0 for r in mine) for i in range(6)]]
        assert len(mine) == t["n"] and got[0] == t["b2s"], f"{pos} {t['tier']}: {len(mine)} men and {got[0]} here, {t['n']} and {t['b2s']} in 2.0's file"
        if got[1] != t["any"]: print(f"{pos} {t['tier']}: a season at a mark in any year, {got[1]} here and {t['any']} in 2.0's file")
    return dict(version=version, live=old["version"], pos=pos, head=head, second=second, top=new["top"], marks=new["marks"], b2m=new["marks"], tep=pos == "TE", last_b2s=done, lcs=old["lcs"], window="Years 1-3", current=old["current"], miss=new["grade"]["miss"], tiers=new["tiers"], fields=fields, rows=rows)


def rookies(old, new, pros, two, where="data/rookies-beta.json"):
    """The old file with this season's rookies on Rookies 2.0. Second- and third-year men keep their own odds (lab J88)."""
    S = old["season"]; assert new["season"] == S, f"{where} is about {new['season']}'s rookies and data/rookie-y2.json about {S}'s: run rookies_v2/refresh.py first"
    out = {k: v for k, v in old.items() if k != "pos"}; out["two"] = dict(version=new["version"], through=new["through"], start={}); out["pos"] = {}
    for p in POS:
        O, N = old["pos"][p], new["pos"][p]; G = N["fields"]; mark, st = N["head"], N["second"]; assert (mark, st) == (two[p]["hit"], two[p]["starter"]), p
        mine = {r[G.index("pk")]: dict(zip(G, r)) for r in N["rows"] if r[G.index("yr")] == S}; f = pros[p]["fields"].index; tier = {(r[f("yr")], r[f("n")]): r[f("tier")] for r in pros[p]["rows"]}; L = []
        for x in O["players"]:
            if x["yr"] != S: L.append({**{k: v for k, v in x.items() if k != "bl"}, "ptier": tier.get((x["yr"], x["n"]))}); continue
            g = mine.pop(x["pk"], None); assert g and g["n"] == x["n"], f"{p} {x['n']}: not in {where}"
            L.append(dict(n=x["n"], yr=S, pk=x["pk"], gid=x.get("gid"), two=1, mark=mark, starter=st, pd=g["dd"], ptier=g["tier"] and tier.get((S, x["n"])), v=g["v"], now=g["h"], now12=g["s"], any=g["c"], proj=g["p"], k=g["k"], gp=g["g"], ppg=g["pg"], fin=x["fin"], thin=False, tier=g["tier"], best=None, y2=None, settled=False))
        assert not mine, f"{p}: in {where} and not in data/rookie-y2.json: {[g['n'] for g in mine.values()][:5]}"
        i = N["marks"].index(mark); track = [dict(lo=t["min"], hi=t["max"], n=m["n"], hit=round(100 * m["hit"][i] / m["n"], 1) if m["n"] else None) for t, m in zip(N["tiers"], N["matrix"])]
        out["two"]["start"][p] = N["start"]; out["pos"][p] = {**{k: v for k, v in O.items() if k != "players"}, "two": dict(mark=mark, starter=st, classes=N["span"], track=track, miss=N["miss"], grade={k: N["grade"][k] for k in ("n", "hits", "auc")}), "players": L}
    return out


def build(root):
    P, R, Y = load(root, "data/prospects-beta.json"), load(root, "data/rookies-beta.json"), load(root, "data/rookie-y2.json"); facts = model_facts.load(os.path.join(root, "model-facts.js")); F, out = facts["two"], {}
    use = {k: facts["use"][k] for k in ("prospect", "rookie", "pick", "season")}; assert len(set(use.values())) == 1, f"model-facts.js: these turn together: {use}"
    assert use["prospect"] == "one" or not P["held"], f"model-facts.js says 2.0, and the class of {P['held']} is still held back (scripts/predraft/seasons.py HELD): every man in it would lose his odds and his card"
    for p in POS:
        K, N = F["prospect"][p], P["pos"][p]; assert (N["head"], N["second"], N["marks"]) == (K["hit"], K["second"], K["marks"]) and [(t["name"], t["min"]) for t in N["tiers"]] == list(K["tiers"].items()), f"{p}: 2.0's file and model-facts.js don't say the same marks or tier lines"
        out[p] = prospects(load(root, f"data/predraft-{p.lower()}.json"), N, p, P["done"], P["version"], P["held"] or ())
    return {**{f"data/two/{p.lower()}.json": out[p] for p in POS}, "data/two/rookies.json": rookies(Y, R, out, F["rookie"])}


def drafted(root):
    """the season of the picks on file, and whether that draft is all there (also refresh_board.py's own question)"""
    try: d = load(root, "draft_latest.json")
    except (OSError, ValueError): return None, False
    return int(d.get("season") or 0), bool(d["whole"]) if "whole" in d else any((v or {}).get("rd", 0) and v["rd"] >= 7 for v in (d.get("picks") or {}).values())


def real(P, C):
    """does 2.0's own file already hold that class's real picks? Then it doesn't go back to waiting, whatever draft_latest.json says later (Neon, Jan 2 2027)"""
    return any(r[v["fields"].index("yr")] == C and r[v["fields"].index("rd")] for v in P["pos"].values() for r in v["rows"])


def waits(root):
    """Two stretches with nothing to join; the files that are up stay up. Opening weekend: data/rookie-y2.json turns to the new season with its first game, Rookies 2.0 with its first finished week (refresh.py `begun`).
    Draft weekend (Jan 2 2027): the old models take real picks from the 40th skill pick on, 2.0's own file only once the draft is whole (refresh_board.py), so a man's pick differs between them for a day or two; the pages put the real picks in themselves"""
    a, b = load(root, "data/rookie-y2.json")["season"], load(root, "data/rookies-beta.json")["season"]
    if a != b: return f"data/rookie-y2.json is about {a}'s rookies and data/rookies-beta.json about {b}'s"
    P = load(root, "data/prospects-beta.json"); C = P["season"]; now = [load(root, f"data/predraft-{p.lower()}.json")["current"] for p in POS]
    if any(x["season"] == C and x["phase"] == "final" for x in now) and drafted(root) != (C, True) and not real(P, C): return f"the draft of {C} isn't all in yet"
    return ""


def main(root, check=False):
    if waits(root): print(f"::warning::{waits(root)}: data/two stays as it is until it can be joined"); return 0
    text = {f: json.dumps(d, ensure_ascii=False, separators=(",", ":"), allow_nan=False) for f, d in build(root).items()}; assert list(text) == OUT      # all five or none
    if check:
        old = [f for f in OUT if not os.path.exists(os.path.join(root, f)) or open(os.path.join(root, f), encoding="utf-8").read() != text[f]]; print(f"not what site_two.py would write: {', '.join(old)}" if old else "data/two: as it would be written"); return 1 if old else 0
    os.makedirs(os.path.join(root, "data", "two"), exist_ok=True)
    for f, t in text.items():
        with open(os.path.join(root, f) + ".new", "w", encoding="utf-8") as fh: fh.write(t)
    for f in OUT: os.replace(os.path.join(root, f) + ".new", os.path.join(root, f))
    print("wrote " + ", ".join(f"{f} ({len(t) // 1024} KB)" for f, t in text.items())); return 0


if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if not a.startswith("--")]; sys.exit(main(A[0] if A else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."), "--check" in sys.argv))
