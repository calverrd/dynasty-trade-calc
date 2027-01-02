#!/usr/bin/env python3
"""Every check GitHub's Site checks run without a browser, in one go. Run it before a push.

    python3 tests/site/quick.py [--list]

(Dec 29 2026) Five lines went live on How it works without their rows in check_data.py. GitHub's run said so inside a
minute, but the next push cancelled each run and nobody read it. This reads the steps from site-checks.yml itself, so a
check added there is run here too. (Dec 31 2026) The ones it runs on saved prices (`node tests/site/prices.mjs run ....py`)
were skipped without a word, and two of them went red after a push: they are read too.
"""
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def steps(text):
    """The `python3 tests/...` commands of the workflow, in order, once each; comments left out."""
    out = []
    for line in text.split("\n"):
        line = re.sub(r"(^|\s)#.*$", "", line)
        for m in re.finditer(r"(?:python3 |node (?=tests/site/prices\.mjs run tests/\S+\.py))((?:-W ignore )?tests/[^&|;\n]+)", line):
            cmd = m.group(1).strip()
            if cmd not in out:
                out.append(cmd)
    return out


def main():
    with open(os.path.join(ROOT, ".github", "workflows", "site-checks.yml"), encoding="utf-8") as fh:
        text = fh.read()
    todo = steps(text)
    plain = [x for x in text.split("\n") if ("python3" in x or re.search(r"prices\.mjs run \S+\.py", x)) and "tests/" in x and not x.strip().startswith("#")]
    if not todo or len(todo) < len(plain):
        sys.exit(f"{len(plain)} python checks in site-checks.yml, {len(todo)} read: the way it lists them has changed")
    if "--list" in sys.argv:
        print("\n".join(todo))
        return
    bad = 0
    for cmd in todo:
        t = time.time()
        r = subprocess.run(["node" if cmd.startswith("tests/site/prices.mjs") else sys.executable, *cmd.split()], cwd=ROOT, capture_output=True, text=True)
        print(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {cmd} ({time.time() - t:.0f}s)")
        if r.returncode:
            bad += 1
            lines = [x for x in (r.stdout + r.stderr).split("\n") if re.search(r"FAIL|^- \*\*|Error", x)]
            print("\n".join("       " + x[:600] for x in lines[:12]))
    print(f"\n## Quick checks: {len(todo) - bad} of {len(todo)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    # (Jan 2 2027) the checks' made-up folders go when this ends: 14,000 of them, 5.4 GB in four days, were left in the computer's temp folder
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        os.environ["TMPDIR"] = tmp
        main()
