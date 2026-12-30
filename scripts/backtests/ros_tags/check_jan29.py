#!/usr/bin/env python3
"""python3 check_jan29.py: PLAN_3.md's rule on made-up men, and that it won't run before Week 18."""
import os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); src = open(f"{H}/leftover_count.py").read(); ns = {}; exec(src[src.index("def verdict"):src.index("share = lambda")], ns); v = ns["verdict"]; n = bad = 0


def ok(name, x, why=""):
    global n, bad; n += 1; bad += not x; print(("ok   " if x else "FAIL ") + name + ("" if x else f" :: {why}"))


men = lambda old, new, a, b: [(14, 10, 10 * a)] * old + [(17, 10, 10 * b)] * new
ok("full when both the whole and the unseen weeks are at three quarters or more", v(men(20, 20, .9, .8)).endswith("FULL in both places"), v(men(20, 20, .9, .8)))
ok("half when both are under it", v(men(20, 20, .5, .6)).endswith("HALF in both places"))
ok("three quarters itself is full", v(men(20, 20, .75, .75)).endswith("FULL in both places"))
ok("they disagree: nothing moves", "stay as they are" in v(men(20, 20, .3, .9)) and "stay as they are" in v(men(40, 10, .9, .5)), v(men(40, 10, .9, .5)))
ok("29 men are too few, 30 aren't", "too few" in v(men(10, 19, .5, .5)) and "HALF" in v(men(10, 20, .5, .5)))
ok("Week 16 has been read: it doesn't count as unseen", "too few" in v([(16, 10, 5)] * 40))
ok("none from the unseen weeks: too few", "too few" in v(men(40, 0, .5, .5)))
ok("nine from them are too few to agree or not, ten aren't", "too few" in v(men(40, 9, .5, .5)) and "HALF" in v(men(40, 10, .5, .5)))
ok("men under 3 points don't count", "too few" in v([(17, 2.9, 0)] * 50) and "HALF" in v([(17, 3, 0)] * 30))
ok("shares go by points, not by men", "33%" in v([(17, 20, 0)] * 15 + [(17, 10, 10)] * 15), v([(17, 20, 0)] * 15 + [(17, 10, 10)] * 15))
p = subprocess.run([sys.executable, f"{H}/leftover_count.py", "--jan"], capture_output=True, text=True); done = re.search(r"stats end at Week (\d+)", p.stderr); ok("before Week 18 is in, it stops", p.returncode and done and int(done.group(1)) < 18 and "%" not in p.stdout, (p.stdout, p.stderr[-200:]))
print(f"{n - bad} of {n} passed"); sys.exit(bool(bad))
