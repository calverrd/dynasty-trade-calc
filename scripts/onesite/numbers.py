#!/usr/bin/env python3
"""The redraft folder's hand-set numbers, for their rows in NUMBERS.md (ONE_SITE_PLAN.md, "What step 1 has to bring along"): every named constant with a digit in it, in the pages' code and in the
scripts the jobs run, with the words written at that line or right above it. It finds what has a name; a number typed straight into a formula isn't here, and has to be read for.

    python3 scripts/onesite/numbers.py            the table
    python3 scripts/onesite/numbers.py --bare     only those without a word beside them: a comment first, then a row, or the rework list"""
import os
import re
import sys

BOX = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "redraft"))
SKIP = re.compile(r"node_modules|__pycache__|/tests/|/backtests/|/ui/|/legacy/")
JS = re.compile(r"^\s*(?:export )?(?:const|let) ([A-Z][A-Z0-9_]{2,}) ?= ?(.+)$")
PY = re.compile(r"^([A-Z][A-Z0-9_]{2,}) ?= ?(.+)$")
# names that hold words, keys, colours or addresses, not a choice that moves a number
NOT = re.compile(r"(_URL|_KEY|_CLS|_TEXT|_BADGE|_CSS)$|^(ROOT|HERE|UA|API|PAGE|BOX|MUTED|GOOD|BAD|ACC|CELL|HEAT|WORDS|NAMES|PLAIN|SIGNAL|MONTHS|DAYS?|TEAMS?|POS|BENCH|IR|SCHEMA_VERSION|TYPES)$")


def said(lines, i, mark):
    """the comment on the line, or the block right above it"""
    m = re.search((r"//" if mark == "//" else r"#") + r"\s*(.+)$", lines[i].split("http")[0] if "http" in lines[i] else lines[i])
    if m: return m[1].strip()
    out, k = [], i - 1
    while k >= 0 and lines[k].strip().startswith((mark, "*", "/*")): out.insert(0, re.sub(r"^\s*(//|#|/?\*+/?)\s*", "", lines[k]).rstrip("*/ ")); k -= 1
    return " ".join(x for x in out if x).strip()


def rows():
    for d, ds, fs in os.walk(BOX):
        ds.sort()
        for f in sorted(fs):
            p = os.path.join(d, f); js = f.endswith((".js", ".mjs", ".html"))
            if SKIP.search(p) or not (js or f.endswith(".py")) or f in ("move_in.py",): continue
            L = open(p, encoding="utf-8").read().split("\n")
            for i, l in enumerate(L):
                m = (JS if js else PY).match(l)
                if not m or NOT.search(m[1]): continue
                val = re.split(r"\s+(?://|#)\s", m[2])[0].strip()
                if re.search(r"\d", re.sub(r"'[^']*'|\"[^\"]*\"|`[^`]*`|#[0-9a-fA-F]{3,8}\b", "", val)): yield os.path.relpath(p, BOX), i + 1, m[1], val.rstrip(";, "), said(L, i, "//" if js else "#")


if __name__ == "__main__":
    R = list(rows()); bare = [r for r in R if len(r[4]) < 15]
    if len(R) < 60: sys.exit(f"only {len(R)} found: the pattern has lost the code's way of writing them")
    print("| Where | Name | Value | What the code says |\n| --- | --- | --- | --- |")
    for f, i, n, v, c in bare if "--bare" in sys.argv else R: print(f"| `redraft/{f}:{i}` | `{n}` | `{v[:110].replace('|', '/')}` | {c[:260].replace('|', '/') or '**nothing**'} |")
    print(f"\n{len(R)} named numbers, {len(bare)} without a word beside them")
