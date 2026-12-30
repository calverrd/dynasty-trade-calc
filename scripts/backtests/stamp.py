"""One line for the top of a verdict printout: which plan it was run under, when that plan was committed, whether the file has changed since, and the time of this run. Added Dec 22 2026: a reviewer
pointed out that commit times alone can't show a form was frozen before it was scored. A run whose plan isn't committed, or was edited after its commit, says so in capitals.
usage in a lab script: from stamp import stamp; print(stamp(__file__))"""
import hashlib, os, subprocess
from datetime import datetime, timezone


def stamp(script, plan="PLAN.md"):
    here = os.path.dirname(os.path.abspath(script)); p = os.path.join(here, plan); git = lambda *a: subprocess.run(["git", *a], cwd=here, capture_output=True, text=True).stdout.strip()
    f = lambda q: hashlib.sha256(open(q, "rb").read()).hexdigest()[:12]; c = git("log", "-1", "--format=%h", "--", plan); t = git("log", "-1", "--format=%cI", "--", plan); dirty = git("status", "--porcelain", "--", plan)
    s = git("status", "--porcelain", "--", os.path.basename(script)); now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    return (f"stamp: plan {os.path.basename(here)}/{plan} sha256 {f(p)}, " + (f"commit {c} at {t}" if c else "NOT COMMITTED") + (", EDITED SINCE THAT COMMIT" if c and dirty else "")
            + f"; script sha256 {f(script)}{' (not committed as run)' if s else ''}; run started {now}")
