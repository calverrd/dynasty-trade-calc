#!/usr/bin/env python3
"""Every place that reads the original rookie and prospect models, held against SWITCH_LIST.md, so that the January switch to 2.0 misses none (owner, Dec 30 2026: "there will be a lot of things that need
to be switched over from the new models (player cards, draft board, etc)").

    python3 scripts/backtests/swap_check/readers.py [repo root]             # fails on a reader the list doesn't have, or a row whose reader is gone
    python3 scripts/backtests/swap_check/readers.py words                   # the lines of index.html that name the old models (What changed left out)
    python3 scripts/backtests/swap_check/readers.py --self                  # the script against itself: a made-up reader is caught, a deleted one is caught

A reader is (1) a page, script, workflow or test that names one of the original models' files or scripts (FILES), or (2) in index.html, a function that calls one of the ways the page gets at those odds (WAYS).
Labs (scripts/backtests) are records and aren't listed, except refresh code the live jobs run. It can't see a number typed into words; `readers.py words` prints the lines of index.html that name the old models, for reading. Reads only, no network."""
import collections, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIST = os.path.join(HERE, "SWITCH_LIST.md")
FILES = r"predraft-(?:b2s|wr|rb|te|qb|\$\{|\{|\*|\()|rookie-y2|predraft_dataset|predraft_models|prospects-2028|pick-odds\.json|scripts/predraft/|scripts/y2/"
WAYS = ("youngOdds modelRow lifeStage y2By Y2IDX MODEL MODEL_MARKS MODEL_DY MODEL_NEXT MODEL_LCS youngScore pickYoungScore pickHitOdds pickOddsTable bucketBadge bucketBar modelBadge modelBar careerBadge y2Badge "
        "y2Ahead y2AheadChip ensureYoungCache y2Load pmnModel sideModelStats priceTag posValuePct modelTierStats peerRank").split()
SKIP = ("scripts/backtests/", "node_modules/", ".git/", "data/", "reviews/")
KIND = (".html", ".js", ".mjs", ".py", ".yml")


def places(html):
    """index.html's top-level functions that call one of WAYS: {function: {way: [lines]}}"""
    fn, out = "(top)", collections.OrderedDict()
    way = re.compile(r"\b(" + "|".join(WAYS) + r")\b(?=\s*[(\[.),;&|?]|$)")
    for i, l in enumerate(html.split("\n"), 1):
        m = re.match(r"^    (?:async )?function (\w+)\s*\(", l) or re.match(r"^    (?:const|let|var) (\w+)\s*=", l)
        if m: fn = m[1]
        elif re.match(r"^    [^\s}\])/]", l): fn = "(top) " + re.sub(r"[|`]", " ", l.strip())[:44].strip()
        for w in sorted(set(way.findall(re.sub(r"(^|\s)//.*$", "", l)))):
            if w != fn: out.setdefault(fn, collections.OrderedDict()).setdefault(w, []).append(i)
    return out


def readers(root):
    R = {}
    for d, ds, fs in os.walk(root):
        rel = os.path.relpath(d, root).replace(os.sep, "/") + "/"; rel = "" if rel == "./" else rel
        ds[:] = [x for x in ds if not any((rel + x + "/").startswith(s) for s in SKIP)]
        for f in fs:
            if not f.endswith(KIND): continue
            t = open(os.path.join(d, f), encoding="utf-8", errors="replace").read(); hit = sorted(set(re.findall(FILES, t)))
            if hit: R[rel + f] = ", ".join(hit)
    p = os.path.join(root, "index.html")
    if os.path.exists(p):
        for fn, w in places(open(p, encoding="utf-8").read()).items(): R["index.html · " + fn] = ", ".join(f"{k} {'/'.join(map(str, v[:3]))}" for k, v in w.items())
    return R


def listed(md):
    """rows `| `reader` | what it is | what it needs | group |`"""
    return {m[1]: [c.strip() for c in l.split("|")[2:-1]] for l in md.split("\n") for m in [re.match(r"^\| `([^`]+)` \|", l)] if m}


def check(R, L):
    return [f"not on the list: {k} ({v})" for k, v in R.items() if k not in L] + [f"on the list, no longer a reader: {k}" for k in L if k not in R]


def words(root):
    t = open(os.path.join(root, "index.html"), encoding="utf-8").read(); a = t.find("const ABOUT_CHANGES = ["); b = t.find("\n    ];", a)
    for i, l in enumerate(t.split("\n"), 1):
        at = t.find(l) if l.strip() else -1
        if re.search(r"Years? 2[–-]3|Prospect Models?|prospect[- ]model|RB 15\+|15\+ PPG", l) and not a < at < b: print(i, l.strip()[:170])


if __name__ == "__main__":
    if "--self" in sys.argv:
        R, L = {"a.py": "rookie-y2", "index.html · f": "youngOdds 3"}, {"a.py": ["x", "stays"], "index.html · f": ["y", "2.0"]}
        assert not check(R, L) and check({**R, "b.py": "rookie-y2"}, L) == ["not on the list: b.py (rookie-y2)"] and check({"a.py": ""}, L) == ["on the list, no longer a reader: index.html · f"]
        P = places("    function one(p) {\n      const y = youngOdds(p);\n    }\n    // youngOdds(p) in a note\n    const two = q => modelRow(q);\n    fetch('./x').then(d => { Y2IDX.season = 1; });\n    function none() { return 1; }")
        assert [(k, list(v)) for k, v in P.items()] == [("one", ["youngOdds"]), ("two", ["modelRow"]), ("(top) fetch('./x').then(d => { Y2IDX.season = 1; });"[:50].strip(), ["Y2IDX"])], P
        assert listed("| `a.py` | what | stays | jobs |\n| none | x |") == {"a.py": ["what", "stays", "jobs"]}
        print("self-test: 4 passed"); sys.exit()
    root = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith("--") and a != "words"), os.path.join(HERE, "..", "..", "..")))
    if "words" in sys.argv: words(root); sys.exit()
    R = readers(root)
    if "--print" in sys.argv: [print(f"{k} | {v}") for k, v in R.items()]; sys.exit()
    bad = check(R, listed(open(LIST, encoding="utf-8").read()))
    print("\n".join(bad) if bad else ""); print(f"## {len(R)} readers, {len(bad)} to settle"); sys.exit(1 if bad else 0)
