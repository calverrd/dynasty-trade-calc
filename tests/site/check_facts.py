#!/usr/bin/env python3
"""One place for what the model numbers mean (model-facts.js; owner, Dec 30 2026: "It seems silly that we should have to be updating them in so many places").

    python3 tests/site/check_facts.py [--list]

1. The file reads the same in Python (scripts/model_facts.py) as in a browser.
2. The data files the pages load carry the marks and tier lines of the set "use" names; the 2.0 files carry set "two"'s.
3. No page types in a hit mark, a tier line, a tier's name as a word of code, or "Year 2–3" of its own. What may is in KEEP, each with its reason; a row whose words are gone fails too.
4. Every fact a page asks for by path exists, in both sets, so the switch can't leave a hole in a sentence.
5. The builders take their marks from the file, not from a line of their own.
6. Planted faults: each kind of copy, a data file off by one, a path that isn't there, a row in KEEP with nothing behind it.
"""
import copy
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import model_facts as MF  # noqa: E402

PAGES = ["index.html", "prospects.html", "draft-board.html", "bucket-explorer.html", "report.html", "rookies-beta.html", "trades.html", "beta-odds.js", "beta-classes.js", "draft-picks.js", "draft-feed.js", "tidy.js", "tidy-frames.js", "newlook.js"]
BUILDERS = {"scripts/predraft/wr_model.py": "TIERS", "scripts/predraft/rbte_model.py": "CFG", "scripts/predraft/qb_model.py": "HEAD", "scripts/y2/y2_model.py": "HIT", "scripts/y2/y2_stage2.py": "HIT", "scripts/build_pick_odds.py": "HIT", "scripts/predraft/build.py": "UP", "scripts/predraft/b2s_proj.py": "head"}
NUM, POS, TIER = r"(?:10|12|14|15|16|17|18|20|24)", r"(?:WR|RB|TE|QB)", r"(?:Blue Chip|Cornerstone|Contributor|Upside|Longshot)"
KINDS = {
    "a mark beside a position": re.compile(rf"\b{POS}s?(?: / {POS}s?)* (?:at |over )?{NUM}\+"),
    "a mark for a season": re.compile(r"\b(?:14|15|17|24)\+ adds|\b(?:counts|added|adds) for (?:14|15|17|24)\+|\bP\((?:12|14|15|16|17|20|24)\+\)|\bppg\)? ?(?:>=|<) ?(?:14|15|16|17|20|24)\b|\b(?:14|15|20|24)\+ (?:PPG )?(?:season|PPG)|\b(?:12|16|17)\+ (?:starter|season|odds)|\b(?:12|16|17)\+ PPG(?! again| next)"),
    "marks by position in code": re.compile(rf"\{{[^{{}}]*\b{POS}['\"]?: ?['\"]?{NUM}\b[^{{}}]*\b{POS}['\"]?: ?['\"]?{NUM}\b[^{{}}]*\}}|\b(?:head|second|hit|starter|mark)(?:: |: ?d\.\w+ \|\| | (?:\|\||\?\?) ){NUM}\b|=== ?['\"]{POS}['\"] ?\? ?['\"`]?{NUM}\b"),
    "a tier line": re.compile(rf"\b{TIER}(?: starts at| under|: under)? \d"),
    "a letter's line": re.compile(r"\b(?:A|B|C) (?:50|25|10)(?:%|[–-]\d)|\bD under 10|\bA['\"]?: ?50\b[^{}]*\bB['\"]?: ?25\b"),
    "a tier's name in code": re.compile(rf"'{TIER}'|\"{TIER}\""),
    "the years": re.compile(r"\bYears? 2(?:–|-|&ndash;)[34]\b|\bYr 2(?:–|-)[34]|\bY2(?:–|-)[34]|\bYear 2 or (?:Year )?3|\bYears 2 and 3\b"),
}
# (page, words on the line, why it stays)
KEEP = [
    ("index.html", "WR seasons of 12+ PPG, ${x.M.seasons}", "the next-year odds' own mark (NUMBERS.md N72, N93): veterans, not prospects or rookies"),
    ("index.html", "WR seasons of 12+ PPG, ${si.M.seasons}", "the next-year odds' own mark (NUMBERS.md N72, N93): veterans, not prospects or rookies"),
    ("index.html", "% of similar players repeat 12+ PPG", "the next-year odds' own mark (NUMBERS.md N72, N93): veterans, not prospects or rookies"),
    ("index.html", "next-year odds of 12+ PPG, value-weighted", "the next-year odds' own mark (NUMBERS.md N72, N93): veterans, not prospects or rookies"),
    ("index.html", "0 of 9 reached 15+ in Years 2–3", "a tested record: what those nine men did, on the marks and years it was counted with"),
    ("index.html", "const STRAT_PRE_TIERS = {", "the young BUY's own rule (N85): which tiers it was tested on; 2.0's needs its own test, not a new name"),
    ("index.html", "<b>Retired Dec 9:</b> the older Game 4 rookie odds", "what the retired odds were"),
    ("index.html", "r.q6 < (M.mark || 16)", "a veteran quarterback's next-year odds, their own mark (NUMBERS.md N72, N93): the table's, and 16 for a table without one"),
    ("index.html", "x.kind === 'qb' ? x.M.mark || 16 : 12", "a veteran quarterback's next-year odds, their own mark (NUMBERS.md N72, N93)"),
    ("index.html", "players projected 6+ (QB 12+)", "projected points in a week, not a season at a mark"),
    ("index.html", "shown when 20+ seasons take that path", "simulated seasons, a count"),
    ("index.html", "boom weeks QB 25+, RB / WR 20+, TE 15+", "one week's points"),
    ("index.html", "const UV_BOOM = {", "one week's points"),
    ("index.html", "UV.pos === 'QB' ? '15+ pass attempts a game'", "how much a man has to be used to be listed"),
    ("index.html", "const HEAT_N = {", "how many players the colours are set on (N91)"),
    ("bucket-explorer.html", "TE: 12+ only (too few 17+ seasons to model)", "the older usage model in Compare, on its own marks"),
    ("bucket-explorer.html", "2011-24 TEs at 20%+: 11% reached 17+ PPG", "a tested record, on the mark it was counted with"),
    ("bucket-explorer.html", "Every 17+ PPG TE since 2011 had 17%+", "a tested record, on the mark it was counted with"),
    ("index.html", "10 of 27 Konami QBs had a 20+ season", "a tested record (J160, NUMBERS.md N348), on the marks it was counted with"),
    ("bucket-explorer.html", "13 of 27 Konami QBs had a 16+ season", "a tested record (J160, NUMBERS.md N348), on the marks it was counted with"),
    ("report.html", "const SM_SAT = {", "how many backups were counted"),
    ("bucket-explorer.html", "const ELITE_LBL = {", "the older usage model in Compare, on its own marks"),
    ("bucket-explorer.html", "const ELT = {", "draft-slot history in Compare: counts made on these marks"),
    ("bucket-explorer.html", "cmpStrip('Early usage & model odds'", "the older usage model in Compare, on its own marks"),
]


def strip(text, page):
    """The page's lines without its notes, and without the Updates list on How it works (what a day's change said stays as it was)."""
    text = re.sub(r"<!--.*?-->|(?<![\w/'\"`(*])/\*(?!\*/).*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    out, skip = [], False
    for line in text.split("\n"):
        if "const ABOUT_CHANGES = [" in line:
            skip = True
        out.append("" if skip or re.match(r"\s*(//|\*|/\*)", line) else re.sub(r"(?<![:\"'\w/])//\s.*$", "", line))
        if skip and re.match(r"    \];", line):
            skip = False
    if skip:
        raise SystemExit(f"{page}: the Updates list has no end")
    return out


def copies(page, text):
    return [(page, i, kind, m.group(0), line) for i, line in enumerate(strip(text, page), 1) for kind, rx in KINDS.items() for m in rx.finditer(line)]


def scan(pages, keep=None):
    """What each page types in for itself and isn't in KEEP; and the rows of KEEP nothing stands behind."""
    keep = KEEP if keep is None else keep
    used, bad = set(), []
    for page, text in pages.items():
        for c in copies(page, text):
            row = next((k for k in keep if k[0] == page and k[1] in c[4]), None)
            used.add(row) if row else bad.append(f"{c[0]}:{c[1]} types in {c[2]}: {c[3]}")
    return bad + [f"KEEP: nothing in {k[0]} says \"{k[1][:60]}\" any more" for k in keep if k not in used]


def data(F, read):
    """Every file the pages can load against the facts of its own set, whichever of the two is switched on, and 2.0's own pages' files against set "two". And the switch is one: odds, picks and finished seasons of different sets on one card would add up
    things that mean different things. Only the second- and third-year men's ("young") may stay behind (lab J88)."""
    bad = []

    def same(what, got, want):
        if got != want:
            bad.append(f"{what}: the file has {got}, model-facts.js {want}")
    cut = lambda ts: [(t["name"], t["min"]) for t in ts]
    turned = {k: F["use"][k] for k in ("prospect", "rookie", "pick", "season")}
    if len(set(turned.values())) > 1:
        bad.append(f'"use" is turned for some and not for others: {turned}')
    held = read("data/prospects-beta.json").get("held")
    if F["use"]["prospect"] == "two" and held:      # site_two.py refuses it, its test fails in site-checks.yml after the push, and this check, the one run before a push, said nothing (Fable, Jan 1 2027)
        bad.append(f'"use" says 2.0, and the class of {held} is still held back (scripts/predraft/seasons.py HELD)')
    for s in ("one", "two"):
        where = lambda kind, pos="": F["files"][s][kind].replace("{pos}", pos.lower())
        for pos in MF.POS:
            f = where("prospect", pos)
            d, K = read(f), MF.facts(s, "prospect", F)[pos]
            same(f"{f} tiers", cut(d["tiers"]), list(K["tiers"].items()))
            if f"p{d.get('head')}" not in d["fields"] and pos == "WR":      # the receivers' file named no marks before Dec 31: its odds columns do
                same(f"{f} odds columns", [k for k in d["fields"] if re.fullmatch(r"p\d\d", k)], [f"p{K['hit']}", f"p{K['second']}"])
            if "window" in d:
                same(f"{f} years", [int(x) for x in re.findall(r"\d", d["window"])], K.get("years") or MF.facts(s, "prospect", F).get("years"))
            for k, mine in (("head", "hit"), ("second", "second"), ("marks", "marks"), ("b2m", "b2m"), ("elite", "top"), ("top", "top")):
                if k in d:
                    same(f"{f} {k}", d[k], K.get(mine))
        f = where("rookie")
        y, R, old = read(f), MF.facts(s, "rookie", F), MF.facts(F["use"]["young"], "young", F)
        same(f"{f} tiers", [(t, lo) for t, lo, _ in y["tiers"]], list(R["tiers"].items()))
        for pos in MF.POS:
            same(f"{f} {pos}", (y["pos"][pos]["mark"], y["pos"][pos]["starter"]), (old[pos]["hit"], old[pos]["starter"]) if s == "two" else (R[pos]["hit"], R[pos]["starter"]))
            if s == "two":      # this season's rookies carry their own marks; the older men keep the file's
                men = y["pos"][pos]["players"]
                same(f"{f} {pos}, this season's rookies", {(x.get("mark"), x.get("starter")) for x in men if x["yr"] == y["season"]}, {(R[pos]["hit"], R[pos]["starter"])})
                same(f"{f} {pos}, the men before them", {x["n"] for x in men if x["yr"] != y["season"] and ("mark" in x or x.get("two"))}, set())
        f = where("pick")
        p, PK = read(f)["definitions"], MF.facts(s, "pick", F)
        for pos in MF.POS:
            same(f"{f} {pos}", (p["hit"][pos], p["starter"][pos]), (PK[pos]["hit"], PK[pos]["starter"]))
    for name, kind, second in (("prospects-beta", "prospect", "second"), ("rookies-beta", "rookie", "starter")):
        d, K = read(f"data/{name}.json"), F["two"][kind]
        for pos in MF.POS:
            v, k = d["pos"][pos], K[pos]
            same(f"{name} {pos}", (v["head"], v["second"], v["top"], cut(v["tiers"])), (k["hit"], k[second], k["top"], list((k.get("tiers") or K["tiers"]).items())))
            if "marks" in k:
                same(f"{name} {pos} marks", v["marks"], k["marks"])
    return bad


def spare(F, read, page):
    """The pick odds index.html keeps for when the file doesn't come, one table a set: each within 10 points of its own file, so neither can be the other set's (they are up to 21 apart) or years old."""
    m = re.search(r"let PICK_ODDS = TWO \? (\[\[.*?\]\]) : (\[\[.*?\]\]);", page)
    if not m:
        return ["index.html's spare pick odds aren't where they were"]
    bad = []
    for s, t in zip(("two", "one"), m.groups()):
        mine, his = json.loads(t), read(F["files"][s]["pick"])["sf"]
        if [r[:2] for r in mine] != [r[:2] for r in his] or max(abs(a - b) for x, y in zip(mine, his) for a, b in zip(x[2:], y[2:])) > 10:
            bad.append(f"index.html's spare pick odds for set {s} aren't {F['files'][s]['pick']}'s")
    return bad


def agree(F):
    """What has to be the same number in one set, however often it is written: a hit in his odds, a rookie's, the pick table and a finished season; the starter mark in the last three. And 2.0's years, the owner's words of Dec 28 2026: a prospect's Years 1-3, a rookie's 2-4, his best two seasons (a quarterback's best one)."""
    bad = []
    for s in ("one", "two"):
        for pos in MF.POS:
            for key, kinds in (("hit", ("prospect", "rookie", "pick", "season")), ("starter", ("rookie", "pick", "season"))):
                v = {k: F[s][k][pos][key] for k in kinds}
                if len(set(v.values())) > 1:
                    bad.append(f"set {s}, {pos} {key}: {v}")
    T = F["two"]
    for k, y in (("prospect", [1, 3]), ("rookie", [2, 4]), ("pick", [1, 3])):
        if (T[k]["years"], T[k]["best"], T[k]["QB"].get("best")) != (y, 2, 1):
            bad.append(f"2.0's {k}: years {T[k]['years']}, best {T[k]['best']}, a quarterback's best {T[k]['QB'].get('best')}")
    for pos in MF.POS:      # no file carries these two, so they are held to the ones a file does (Fable's check 8): 2.0 asks one question, so its two lists of marks are one list, and "Elite" is its top mark
        K = T["prospect"][pos]
        if K["b2m"] != K["marks"]:
            bad.append(f"2.0's {pos}: b2m {K['b2m']} isn't its marks {K['marks']}")
        if "elite" in K and K["elite"] != K["top"]:
            bad.append(f"2.0's {pos}: elite {K['elite']} isn't its top mark {K['top']}")
    return bad


def gaps(F):
    """What one set has and the other lacks: the page reads either by the same path, so a hole breaks it on the day of the switch (Dec 30: 2.0 had no "b2m", and the player card's tier panel stopped). "top" may be 2.0's alone, a position may have its own "best" or "years" beside its set's, and the tiers have their own names."""
    bad = []

    def walk(a, b, at, who):
        for k in a:
            if k not in b:
                if not (k == "top" and who == "two" or k in ("best", "years") or at.endswith(".tiers")):
                    bad.append(f"{at}.{k}: only set {who} has it")
            elif isinstance(a[k], dict) and isinstance(b[k], dict):
                walk(a[k], b[k], f"{at}.{k}", who)
    walk(F["one"], F["two"], "", "one")
    walk(F["two"], F["one"], "", "two")
    return bad


def asked(pages):
    """Every path a page asks for: mf('...'), v('...'), {...} in marked-up text; yw(y, 'word') for both kinds; a path with ${pos} in it for every position."""
    out = set()
    for text in pages.values():
        out |= set(re.findall(r"\bmf\('([^']+)'\)", text)) | set(re.findall(r"\{((?:one:|two:)?(?:prospect|rookie|young|pick|season)\.[^{}$'\"`(]+)\}", re.sub(r"<script>.*?</script>", "", text, flags=re.S)))
        for p in re.findall(r"\bmf\(`([^`]+)`\)", text):
            if p.endswith(".${w}"):
                out |= {f"{k}.{w}" for k in ("rookie", "young") for w in re.findall(r"\byw\([^()]*?, '(\w+)'\)", text)}
            else:
                out |= {re.sub(r"\$\{[^}]*\}", q, p) for q in MF.POS}
    return out


NODE = r"""
const [paths, text] = JSON.parse(require('fs').readFileSync(0, 'utf8')); const vm = require('vm'), out = { bad: [], facts: null, said: {} };
const at = t => { const w = {}; vm.runInNewContext(t, { window: w }); return w.modelFacts; };
const two = text.replace(/("use": \{)([^}]*)(\})/, (_, a, b, c) => a + b.replace(/"one"/g, '"two"') + c);
[['one', at(text)], ['two', at(two)]].forEach(([n, f]) => { if (n === 'one') out.facts = f.F; paths.forEach(p => { try { const v = f.ask(p); if (n === 'one') out.said[p] = v; if (v === '' && !/^(one:)?prospect\.yrs?\./.test(p)) throw new Error('says nothing: ' + p); } catch (e) { out.bad.push(`set ${n}: ${e.message}`); } }); });
process.stdout.write(JSON.stringify(out));
"""


def node(paths, text):
    r = subprocess.run(["node", "-e", NODE], input=json.dumps([sorted(paths), text]), capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        raise SystemExit("node: " + r.stderr[-600:])
    return json.loads(r.stdout)


def builders(read_text):
    bad = []
    for f, name in BUILDERS.items():
        s = read_text(f)
        if not re.search(r"^(?:import model_facts\b|from \w+ import .*\bmodel_facts\b)", s, re.M) or "model_facts." not in s:
            bad.append(f"{f} doesn't import and read model-facts.js ({name})")
        for m in re.finditer(rf"dict\([^()\n]*\b{POS}={NUM}\b[^()\n]*\b{POS}={NUM}\b[^()\n]*\)|^\s*(?:HIT|START(?:ER)?|TIERS|\w+_TIERS|HEAD, SECOND|ELITE|UP|SAFE) = [^#\n]*\b{NUM}\b.*$|^\s*\w+(?:\[['\"]\w+['\"]\])*\[['\"]{POS}['\"]\](?:\[['\"]\w+['\"]\])* = {NUM}\b.*$|\bif [\w.]+(?:\[[^\]\n]*\])? (?:>=|<) {NUM} else\b|\b(?:head|second)=\([^)]*\b{NUM}\b.*$|\bhead = {NUM}\b.*$", s, re.M):
            bad.append(f"{f} has numbers of its own: {m.group(0).strip()[:80]}")
    return bad


def loads(pages):
    """The file's tag stands before its first use. It may carry a version ("?v=20270115", the switch's own step: a phone then can't read new pages with yesterday's facts), the same on every page."""
    tag, bad, seen = re.compile(r'<script src="\./model-facts\.js(\?v=\d+)?"></script>'), [], {}
    for p, t in pages.items():
        if p.endswith(".html") and "modelFacts" in t:
            m = tag.search(t.split("modelFacts")[0])
            seen[p] = m.group(1) or "no version" if m else bad.append(f"{p} doesn't load it before it asks")
    return bad + ([f"the pages ask for different versions: {seen}"] if len({v for v in seen.values() if v}) > 1 else [])


def main():
    text = lambda f: open(os.path.join(ROOT, f), encoding="utf-8").read()
    read = lambda f: json.loads(text(f))
    js, F, pages = text("model-facts.js"), MF.load(), {p: text(p) for p in PAGES}
    if "--list" in sys.argv:
        for p, t in pages.items():
            for c in copies(p, t):
                print(f"{c[0]}:{c[1]} | {c[2]} | {c[3]} | {'KEEP' if any(k[0] == p and k[1] in c[4] for k in KEEP) else '-----'}")
        return
    fails, n = [], 0

    def ok(what, bad):
        nonlocal n
        n += 1
        print(f"{'FAIL' if bad else 'ok  '} {what}" + "".join(f"\n       {b}" for b in bad[:20]))
        fails.extend(bad)
    paths = asked(pages)
    N = node(paths, js)
    ok("Python reads the facts a browser does", [] if N["facts"] == json.loads(json.dumps(F)) else ["the two readings differ"])
    ok("the data files carry the marks and tier lines in model-facts.js", data(F, read))
    ok("the pick odds index.html keeps in case the file doesn't come are the file's, for both sets", spare(F, read, pages["index.html"]))
    ok(f"no page types in its own marks, tier lines or years ({len(KEEP)} lines may, with a reason)", scan(pages))
    ok(f"every fact the pages ask for exists in both sets ({len(paths)} of them)", N["bad"] + ([] if len(paths) > 60 else [f"only {len(paths)} paths found: the way the pages ask has changed"]))
    ok("both sets have the same entries", gaps(F))
    ok("inside a set one thing has one number, and 2.0's years are the owner's", agree(F))
    ok("each page that asks loads the file first, every page the same version of it", loads(pages))
    stubs = {p: (re.findall(r"const MF = window\.modelFacts \|\| .*?, mf = MF\.v;", t) or ["none"])[0] for p, t in pages.items() if "modelFacts" in t}
    ok("every page falls back the same way if the file doesn't come", [] if len(set(stubs.values())) == 1 and "none" not in stubs.values() else [f"{p}: {x[:90]}" for p, x in stubs.items()])
    ok("the builders read their marks from the file", builders(text))
    # planted faults
    P = lambda s: scan({"x.html": s}, [])
    plants = {
        "a mark in a sentence": P("<p>WR 14+, RB 15+ PPR</p>"), "positions together": P("<p>WR / RB 12+</p>"), "a season at a mark": P("`a 15+ PPG season`"), "a table of marks": P("const HIT_MARK = { WR: 14, RB: 15, QB: 20, TE: 12 };"),
        "a fallback mark": P("const m = { head: d.head || 14 };"), "a tier line": P("'Cornerstone 40–70, Contributor 20–40'"), "a tier list": P("const T = ['Blue Chip', 'Cornerstone'];"), "the years": P("'Year 2–3 odds'"), "the short years": P(">Y2–3 best<"), "2.0's years": P("Years 2–4"),
        "a row of KEEP with nothing behind it": scan({"x.html": "nothing"}, [("x.html", "gone words", "why")]),
        "a page that asks for a fact that isn't there": node({"prospect.hit.XX"}, js)["bad"], "a builder with its own marks": [b for b in builders(lambda f: 'import model_facts\nHIT = {"WR": 14, "RB": 15}\n')],
    }
    plants["a builder that uses the facts without importing them"] = builders(lambda f: 'HIT = model_facts.marks("one", "pick", "hit")\n')
    clean = {"a note": P("// WR 14+ is the mark\nx();   // Year 2–3 odds"), "an age": P("a WR / TE 28+ ranking"), "next year's 12+": P("post 12+ PPG again next season"), "a fact asked for": P("`${mf('rookie.name')}: WR ${mf('rookie.hit.WR')}+`")}
    off = copy.deepcopy(F)
    off["one"]["prospect"]["TE"]["tiers"]["Upside"] = 11
    plants["a tier line off by one"] = data(off, read)
    off = copy.deepcopy(F)
    del off["two"]["prospect"]["WR"]["b2m"]
    plants["an entry 2.0's set lacks"] = gaps(off)
    off = copy.deepcopy(F)
    off["two"]["rookie"]["RB"]["hit"] = 15
    plants["2.0's mark for backs off by one"] = data(off, read)
    plants |= {"marks in quotes": P("const L = { WR: '14+', RB: '15+' };"), "a comparison with a mark": P("rows.filter(r => r.ppg >= 15)"), "an odds column's name": P("['pe', 'P(24+)']"), "what a mark adds": P("weight (17+ adds his share)"), "what counts for a mark": P("his share (counts for 14+)"),
               "marks in a builder's dict": [b for b in builders(lambda f: 'import model_facts\nmodel_facts.load()\nM = dict(WR=14, RB=15)\n')]}
    for what, path, v in (("the receivers' mark", "one prospect WR hit", 16), ("a finished season's mark for backs", "one season RB hit", 14), ("the pick table's mark on 2.0", "two pick RB hit", 15), ("a finished season's on 2.0", "two season RB hit", 15), ("2.0's rookie years", "two rookie years", [2, 3]), ("2.0's prospect years", "two prospect years", None)):
        off = copy.deepcopy(F); at = off; *way, last = path.split()
        for k in way: at = at[k]
        at[last] = v; plants[f"{what} changed"] = data(off, read) + agree(off)
    for k in ("prospect", "rookie", "pick"):
        off = copy.deepcopy(F); off["use"][k] = "two" if off["use"][k] == "one" else "one"; plants[f'"use" turned for {k} alone'] = data(off, read)
    for k in ("rookie", "pick"):
        off = copy.deepcopy(F)
        off["one"][k]["RB"]["hit"] = 14
        plants[f"the {k} mark moved without its file"] = data(off, read)
    plants |= {"a letter's line in a sentence": P("<p>season-end cuts (A 50%+, B 25–50%, C 10–25%, D under 10%)</p>"), "the letters' lines in code": P("const CUT = { A: 50, B: 25, C: 10 };"), "a letter on a chart": P("[[50, 'A 50%'], [25, 'B 25%']]"),
               "a fallback with ??": P("`${y.mark ?? 12}+ PPG`"), "a mark by position in a choice": P("const m = pos === 'RB' ? 15 : 14;"), "a builder that sets one mark after it read them": builders(lambda f: 'import model_facts\nHIT = model_facts.marks("one", "pick", "hit")\nHIT["RB"] = 14\n'),
               "a builder's typed comparison": builders(lambda f: 'import model_facts\nmodel_facts.load()\nsafe.append(1 if b >= 12 else 0)\n'), "two versions of the file": loads({"a.html": '<script src="./model-facts.js?v=1"></script> modelFacts', "b.html": '<script src="./model-facts.js"></script> modelFacts'}),
               "a page that asks before it loads": loads({"a.html": 'modelFacts <script src="./model-facts.js"></script>'})}
    clean |= {"a version on every page": loads({p: '<script src="./model-facts.js?v=20270115"></script> modelFacts' for p in ("a.html", "b.html")})}
    for what, path, v in (("2.0's best-two marks", "two prospect WR b2m", [10, 12, 14, 16, 18, 22]), ("2.0's Elite for tight ends", "two prospect TE elite", 10)):
        off = copy.deepcopy(F); at = off; *way, last = path.split()
        for k in way: at = at[k]
        at[last] = v; plants[f"{what} changed"] = agree(off)
    old_row = lambda f: (lambda d: [d["pos"]["RB"]["players"][0].update(mark=15, yr=d["season"]), d][1] if f == F["files"]["two"]["rookie"] else d)(read(f))
    sw = re.sub(r"(let PICK_ODDS = TWO \? )(\[\[.*?\]\])( : )(\[\[.*?\]\]);", r"\1\4\3\2;", pages["index.html"])
    plants["the two spare pick tables the wrong way round"] = spare(F, read, sw)
    plants["a rookie of 2.0's with the old mark on his row"] = data(F, old_row)
    ok(f"{len(plants)} planted faults are caught", [k for k, v in plants.items() if not v])
    ok(f"{len(clean)} harmless lines aren't", [f"{k}: {v}" for k, v in clean.items() if v])
    print(f"\n## Model facts: {n - sum(1 for _ in [0] if fails)} of {n} passed" if not fails else f"\n## Model facts: {len(fails)} problems")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
