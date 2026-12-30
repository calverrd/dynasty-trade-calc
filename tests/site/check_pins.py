#!/usr/bin/env python3
"""Every Python library an automated job installs has its version named (Dec 24 2026: a job took whatever was newest that day, so a library's release could move a number or
stop a Sunday build). Reads .github/workflows: each `pip install` uses scripts/requirements.txt or name==version, and a job that uses the file checks the repo out first.
usage: python3 tests/site/check_pins.py [repo] [--selftest]"""
import os, re, sys
root = next((a for a in sys.argv[1:] if not a.startswith("-")), "."); fails = []; seen = 0


def problems(text, req):
    """[(line number, what is wrong)] for one workflow file"""
    out, checked = [], False
    for n, line in enumerate(text.splitlines(), 1):
        if re.match(r"  \w[\w-]*:\s*$", line): checked = False      # the next job starts with an empty folder
        if "actions/checkout" in line: checked = True
        m = re.search(r"pip3? install (.*)$", line.split(" #")[0])
        if not m or line.strip().startswith("#"): continue
        words = m[1].strip().strip("'\"").split(); i = 0
        while i < len(words):
            w = words[i]
            if w in ("-r", "--requirement"):
                if words[i + 1:i + 2] != ["scripts/requirements.txt"]: out.append((n, "another requirements file"))
                elif not checked: out.append((n, "the version file is read before the repo is checked out"))
                i += 2; continue
            if not w.startswith("-") and "==" not in w: out.append((n, f"{w} has no version"))
            i += 1
    return out


req = [l.strip() for l in open(os.path.join(root, "scripts/requirements.txt")) if l.strip() and not l.startswith("#")]
if not req or any("==" not in l for l in req): fails.append("scripts/requirements.txt: a line without a version")
if "--selftest" in sys.argv:
    job = "jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v6\n      - run: "
    bad = {"pip install pandas numpy": 2, "pip install -q pandas==3.1.2 numpy": 1, "pip install -r other.txt": 1, "pip install -r scripts/requirements.txt pyarrow": 1}
    ok = ["pip install -r scripts/requirements.txt", "pip install -q -r scripts/requirements.txt", "pip install numpy==2.5.3 pandas==3.0.5", "# pip install pandas"]
    assert all(len(problems(job + k, req)) == v for k, v in bad.items()) and not any(problems(job + k, req) for k in ok), "selftest"
    assert len(problems("jobs:\n  a:\n    steps:\n      - run: pip install -r scripts/requirements.txt\n", req)) == 1, "selftest: no checkout"
d = os.path.join(root, ".github/workflows")
for f in sorted(os.listdir(d)):
    t = open(os.path.join(d, f)).read(); seen += len(re.findall(r"^[^#\n]*pip3? install ", t, re.M)); fails += [f"{f} line {n}: {w}" for n, w in problems(t, req)]
if seen < 10: fails.append(f"only {seen} install steps found: has the wording changed?")
print("\n".join("FAIL " + x for x in fails)); print(f"{seen} install steps, {len(fails)} problems"); sys.exit(bool(fails))
