#!/usr/bin/env python3
"""Check a review zip before it goes to an outside reviewer (CLAUDE.md rule 4: bundle completeness).

1. Every file REDACTIONS.json lists (sha256_of_originals) is in the zip.
2. Every file the brief names in backticks is in the zip. The brief is FOR_GEMINI.md, or FABLE_BRIEF.md when the zip's
   name starts with "fable" (CLAUDE.md rule 11). A partial path like `lab61/PLAN.md` matches the end of a
   path; a pattern like `*_out.txt` must match at least one file.
3. No compiled files (__pycache__, .pyc): a review zip holds sources only.
4. Nothing identifying is in any file:
   - built in: real-looking 17-20 digit ids and trade codes ("h" + 15 hex). Placeholders pass: 8 then 18 digits (the
     bundle builder's) and ids starting 9000000 (made-up fixture and self-test leagues).
   - from --terms: the names that must not appear (league names, usernames, outside analysts). That list is kept
     outside the repo on purpose, since writing the names here would publish them. One regex per line; # comments.

usage: python3 tests/check_review_zip.py <review.zip> --terms <local terms file>     exit 1 on any problem
       (without --terms it refuses to pass the zip: exit 2)
"""
import fnmatch, json, os, re, sys, zipfile

args = sys.argv[1:]
if "--terms" not in args or args.index("--terms") + 1 >= len(args):
    print("check_review_zip: give --terms <file> (the local list of names to keep out); the name check can't be skipped", file=sys.stderr); sys.exit(2)
zpath = [a for i, a in enumerate(args) if a != "--terms" and (i == 0 or args[i - 1] != "--terms")][0]
terms = [l.strip() for l in open(args[args.index("--terms") + 1], encoding="utf-8") if l.strip() and not l.lstrip().startswith("#")]
if not terms: print("check_review_zip: the terms file is empty", file=sys.stderr); sys.exit(2)

z = zipfile.ZipFile(zpath)
files = [n for n in z.namelist() if not n.endswith("/")]
fails, named = [], set()
BRIEF = "FABLE_BRIEF.md" if os.path.basename(zpath).lower().startswith("fable") else "FOR_GEMINI.md"   # (Dec 25) rule 11
if "REDACTIONS.json" not in files: fails.append("REDACTIONS.json is missing")
else:
    for f in json.loads(z.read("REDACTIONS.json"))["sha256_of_originals"]:
        if f not in files: fails.append(f"listed in REDACTIONS.json but not in the zip: {f}")
if BRIEF not in files: fails.append(f"{BRIEF} is missing")
else:
    brief = z.read(BRIEF).decode("utf-8")
    named = set(re.findall(r"`([\w.*/-]+\.(?:md|mjs|py|yml|json|txt|html|csv))`", brief))
    for f in sorted(named):
        hit = any(fnmatch.fnmatch(n, f) or fnmatch.fnmatch(n, "*/" + f) for n in files) if "*" in f else any(n == f or n.endswith("/" + f) for n in files)
        if not hit: fails.append(f"named in {BRIEF} but not in the zip: {f}")
for n in files:
    if "__pycache__/" in n or n.endswith(".pyc"): fails.append(f"compiled file in the zip: {n}")
# (Dec 13) a 17-20 digit run that is part of a decimal (the prospect dataset's 0.00980392156862745) is not an id
IDS = re.compile(r"(?<![\d.])\d{17,20}(?![\d.])|\bh[0-9a-f]{15}\b")
NAMES = re.compile("|".join(f"(?:{t})" for t in terms), re.I)
for n in files:
    text = z.read(n).decode("utf-8", "replace")
    hexes = [h.span() for h in re.finditer(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", text)]   # (Dec 14) a run inside a sha256 is not an id
    for m in IDS.finditer(text):
        if any(a <= m.start() and m.end() <= b for a, b in hexes): continue
        if not re.fullmatch(r"8\d{18}|9000000\d+", m.group(0)): fails.append(f"id or trade code in {n}")
    for m in NAMES.finditer(text):   # which term matched (its number in the file's list), never the name itself
        k = next((i for i, t in enumerate(terms) if re.fullmatch(t, m.group(0), re.I)), None)
        fails.append(f"a listed name in {n} (term {k + 1 if k is not None else '?'})")
print(f"{zpath}: {len(files)} files; {len(named)} named in the brief; {len(terms)} name terms; {len(fails)} problems")
for f in fails[:20]: print("  " + f)   # names themselves are never printed, only the term's line number
sys.exit(1 if fails else 0)
