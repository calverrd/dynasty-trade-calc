#!/usr/bin/env python3
"""Every check GitHub's Site checks run without a browser, in one go. Run it before a push.

    python3 tests/site/quick.py [--list] [--labs]     --labs: the labs' and builders' own tests instead (lab-tests.yml; about 2 minutes, four at a time; needs pandas and scikit-learn)

(Dec 29 2026) Five lines went live on How it works without their rows in check_data.py. GitHub's run said so inside a
minute, but the next push cancelled each run and nobody read it. This reads the steps from site-checks.yml itself, so a
check added there is run here too. (Dec 31 2026) The ones it runs on saved prices (`node tests/site/prices.mjs run ....py`)
were skipped without a word, and two of them went red after a push: they are read too.
"""
import glob
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


# checks no job runs, and why
BY_HAND = {
    "check_review_zip.py": "needs the zip being handed over",
    "check_props_match.py": "needs a week of props and the player-id file: run it when the matching changes",
    "check_combine_join.py": "downloads the source's draft, combine and players files",
    "check_missing_season.py": "needs fetch_nflverse.py's download folder",
    "check_late_game.py": "needs the projections' download folder",
    "check_rookies_weekly.py": "needs last season's weekly files",
    "test_feb_challengers.py": "the February plan for the old models, dropped Dec 30 2026",
}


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
    with open(os.path.join(ROOT, ".github", "workflows", "lab-tests.yml" if "--labs" in sys.argv else "site-checks.yml"), encoding="utf-8") as fh:
        text = fh.read()
    todo = steps(text)
    plain = [x for x in text.split("\n") if ("python3" in x or re.search(r"prices\.mjs run \S+\.py", x)) and "tests/" in x and not x.strip().startswith("#")]
    if not todo or len(todo) < len(plain):
        sys.exit(f"{len(plain)} python checks in the workflow, {len(todo)} read: the way it lists them has changed")
    # (Dec 31) a check no job runs can fail for weeks unseen (four were found, one of them failing); one kept for use by hand goes in BY_HAND with its reason
    jobs = "\n".join(re.sub(r"(^|\s)#.*", "", x) for f in glob.glob(os.path.join(ROOT, ".github", "workflows", "*.yml")) for x in open(f, encoding="utf-8").read().split("\n"))
    idle = sorted(os.path.basename(f) for f in glob.glob(os.path.join(ROOT, "tests", "**", "*"), recursive=True) if re.match(r"(check|test)_.+\.(mjs|py)$", os.path.basename(f)) and os.path.basename(f) not in jobs)
    if [f for f in idle if f not in BY_HAND]:
        sys.exit("no job runs: " + ", ".join(f for f in idle if f not in BY_HAND))
    if "--list" in sys.argv:
        print("\n".join(todo))
        return
    bad = 0

    def one(cmd):
        t = time.time()
        return cmd, subprocess.run(["node" if cmd.startswith("tests/site/prices.mjs") else sys.executable, *cmd.split()], cwd=ROOT, capture_output=True, text=True), time.time() - t
    with ThreadPoolExecutor(4 if "--labs" in sys.argv else 1) as pool:
        for cmd, r, took in pool.map(one, todo):
            print(f"{'ok  ' if r.returncode == 0 else 'FAIL'} {cmd} ({took:.0f}s)")
            if r.returncode:
                bad += 1
                lines = [x for x in (r.stdout + r.stderr).split("\n") if re.search(r"FAIL|^- \*\*|Error", x)]
                print("\n".join("       " + x[:600] for x in lines[:12]))
    print(f"\n## Quick checks: {len(todo) - bad} of {len(todo)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
