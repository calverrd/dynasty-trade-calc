#!/usr/bin/env python3
"""The clock: starts the site's scheduled jobs close to their planned times. Plan, pass rule and results: scripts/clock/README.md.

Since Dec 24 2026 GitHub has started most of our scheduled jobs 4 to 11 hours late. Every line of clock.yml is a start of its own, so those
starts, late as they are, come spread over the day. Each one runs `tick`: it reads the jobs' own cron lines and starts, by GitHub's
"Run workflow" call, each job whose planned time has passed and that hasn't begun since. The jobs keep their own lines as a backup; when such
a late start comes for work already done, `gate` ends it in seconds.

    clock.py tick [--dry]             clock.yml: start what is due (--dry: only say it)
    clock.py gate                     a job's first step, SLOT = the cron line: go=false when this planned time's work is done
    clock.py values <file> <line>     update-ktc.yml's own gate: skip=true when the values were saved since that line's last planned time, or when
                                      a run for the same cron line (SLOT) has already tried
    clock.py report [days]            the pass rule on the last full days (3), from GitHub's public pages, no login

A job started for a cron line has that line in its run's title, in [brackets]: that is how a start is matched to a planned time.

(Jan 2 2027, the owner: "Work on game day projections refresh") `tick` also starts the projections before each kickoff that none of their own lines comes
shortly before: the night games, Saturdays, holidays, games abroad. The kickoffs are the schedule's (data/venues.json); the title says [kickoff <time>].
"""
import datetime as D
import http.client
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zoneinfo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
UTC = D.timezone.utc
MINUTE = D.timedelta(minutes=1)

# The jobs the clock starts. Left out, because a late start costs them nothing: site-checks, backup, snapshot-class, build-predraft-data.
JOBS = ["update-ktc", "trade-log", "wr-model", "stats-refresh", "proj-refresh", "propslog", "weather-shadow", "pred-log",
        "injury-daily", "rookie-adp", "news"]
# A planned time older than this is left to the job's own late line. Picked by hand, no test: well over the longest wait between two ticks in
# the plan's trial (63 minutes), and shorter than the time between two runs of a daily job.
LOOKBACK = D.timedelta(hours=6)
BRAKE = 3                         # should GitHub ever stop showing our titles, a job is pressed three times at the most, not at every tick for six hours
DAY = D.timedelta(hours=24)       # a late line's own planned time is looked for this far back (the latest so far was 10.8 hours late)
WAIT = 10                         # seconds for one answer: 24 calls at the most in a tick (one more for a cancelled run), inside clock.yml's 5 minutes
# The steps whose success means a job's work was done (the start of their names; the first step that has it). Not the run's own colour: a run its gate ended is green too, and one
# that ends red on purpose (stats-refresh with a game missing) has saved everything. The values job commits whatever it has, so there the read counts too.
# The projections before a kickoff. Teams name their inactives 90 minutes before it; a build takes 4 to 6 minutes (Jan 1 and 2 2027) and the page's files are kept for 10. Judgement, no test: NUMBERS.md N361
KICK_JOB = "proj-refresh"
KICK_FROM = 85 * MINUTE           # start from here on: five minutes after the lists are out
KICK_TO = 20 * MINUTE             # later than this it wouldn't be on the page by kickoff
KICK_OWN = (55 * MINUTE, 95 * MINUTE)      # one of the job's own lines this long before a kickoff does for it (Sunday's 11:41 and 3:05 Eastern, for the 1:00, 4:05 and 4:25 games)
# The job's first step lets these four lines through only on their own half of the year (hours from UTC in New York), so on the other half they do for no kickoff. The same four as in proj-refresh.yml; the test compares them
KICK_HALF = {"41 15 * 1,9-12 0": -4, "5 19 * 1,9-12 0": -4, "41 16 * 1,9-12 0": -5, "5 20 * 1,9-12 0": -5}
NY = zoneinfo.ZoneInfo("America/New_York")
DONE = {"update-ktc": ("Scrape KeepTradeCut", "Commit"), "stats-refresh": ("Commit if anything changed",)}


# ---- cron lines
def _field(text, lo, hi):
    out = set()
    for part in text.split(","):
        part, _, step = part.partition("/")
        a, b = (lo, hi) if part == "*" else (int(x) for x in part.split("-")) if "-" in part else (int(part), hi if step else int(part))
        if not lo <= a <= b <= hi:
            raise ValueError(f"cron field {text!r}")
        out |= set(range(a, b + 1, int(step or 1)))
    return out


def parse(line):
    """(minutes, hours, days, months, weekdays) of a cron line; a line this can't read is an error, never a guess"""
    f = line.split()
    if len(f) != 5:
        raise ValueError(f"cron line {line!r}")
    if f[2] != "*" and f[4] != "*":
        raise ValueError(f"cron line {line!r}: with a day of the month and a weekday both set, cron takes either")
    return (_field(f[0], 0, 59), _field(f[1], 0, 23), _field(f[2], 1, 31), _field(f[3], 1, 12), {x % 7 for x in _field(f[4], 0, 7)})


def last(line, now, back):
    """the line's latest planned time up to now, or None when it has none in the time looked back"""
    mi, ho, da, mo, wd = parse(line)
    t = now.astimezone(UTC).replace(second=0, microsecond=0)
    while t >= now - back:
        if t.minute in mi and t.hour in ho and t.day in da and t.month in mo and t.isoweekday() % 7 in wd:
            return t
        t -= MINUTE
    return None


def lines(job, root=ROOT):
    """the job's cron lines, from its workflow file"""
    with open(os.path.join(root, ".github", "workflows", f"{job}.yml"), encoding="utf-8") as fh:
        text = "\n".join(x for x in fh.read().split("\n") if not x.lstrip().startswith("#"))
    out = re.findall(r'^\s*- cron: "([^"]+)"', text, re.M)
    if not out or len(out) != len(re.findall(r"\bcron:", text)):
        raise ValueError(f"{job}.yml: {len(re.findall(r'cron:', text))} cron lines, {len(out)} read")
    return out


def kickoffs(root=ROOT):
    """this season's kickoffs, each time once"""
    with open(os.path.join(root, "data", "venues.json"), encoding="utf-8") as fh:
        doc = json.load(fh)
    i = doc["cols"].index("ko")
    return sorted({D.datetime.fromisoformat(g[i].replace("Z", "+00:00")) for g in doc["g"] if g[i]})


def own_line(ko, own):
    """does one of the job's own lines come shortly before this kickoff?"""
    near, far = KICK_OWN
    half = ko.astimezone(NY).utcoffset() / D.timedelta(hours=1)
    return any(t and t <= ko - near for x in own if KICK_HALF.get(x, half) == half for t in [last(x, ko - near, far - near)])


def before_kickoff(ko):
    return f"kickoff {ko:%Y-%m-%dT%H:%MZ}"


def kicks(now, own, root=ROOT):
    """[(planned time, title)] of the kickoffs the projections are due for now"""
    return [(ko - KICK_FROM, before_kickoff(ko)) for ko in kickoffs(root) if ko - KICK_FROM <= now < ko - KICK_TO and not own_line(ko, own)]


# ---- GitHub
class Refused(Exception):
    """GitHub answered no (a key without the permission, a job without the slot box): it won't mend itself"""


class Off(Exception):
    """the owner switched the job off (Actions -> the job -> "..." -> Disable workflow)"""


class Away(Exception):
    """no answer, or GitHub's own trouble: the next tick tries again"""


class GitHub:
    def __init__(self, repo, token="", base=""):
        self.base = f"{base or 'https://api.github.com'}/repos/{repo}/actions"
        self.head = {"Accept": "application/vnd.github+json", "User-Agent": "Mozilla/5.0", **({"Authorization": f"Bearer {token}"} if token else {})}

    def _call(self, url, body=None):
        req = urllib.request.Request(self.base + url, headers=self.head, data=None if body is None else json.dumps(body).encode())
        try:
            with urllib.request.urlopen(req, timeout=WAIT) as r:
                text = r.read().decode("utf-8")
            got = json.loads(text, strict=False) if text.strip() else {}
        except urllib.error.HTTPError as e:
            try:
                said = e.read().decode("utf-8", "replace")[:300]
            except (OSError, http.client.HTTPException):
                said = "(cut off)"
            away = e.code >= 500 or e.code == 429 or "rate limit" in said.lower()
            raise (Away if away else Off if "disabled" in said.lower() else Refused)(f"HTTP {e.code} {said}") from None
        except (OSError, ValueError, http.client.HTTPException) as e:       # URLError and timeouts are OSErrors; ValueError: an answer that isn't JSON; HTTPException: one cut off half way
            raise Away(f"{type(e).__name__}: {e}") from None
        if not isinstance(got, dict):
            raise Away("an answer of another shape")
        return got

    def runs(self, job, since):
        """the job's runs since then, newest first; GitHub gives 100 a page, 1,000 at the most (rookie-adp on draft days makes over 100 in the report's three)"""
        out = {}
        for page in range(1, 11):
            q = urllib.parse.urlencode({"per_page": 100, "created": ">=" + since.strftime("%Y-%m-%dT%H:%M:%SZ"), **({"page": page} if page > 1 else {})})
            got = self._call(f"/workflows/{job}.yml/runs?{q}").get("workflow_runs")
            if not isinstance(got, list):
                raise Away("an answer without a list of runs")
            try:
                out.update((r["id"], r) for r in map(run, got))      # by number: a run that begins between two pages moves the last one of the first page onto the second
            except (KeyError, TypeError, AttributeError, ValueError):
                raise Away("a run in a form this doesn't know") from None
            if len(got) < 100:
                break
        return list(out.values())

    def start(self, job, slot):
        self._call(f"/workflows/{job}.yml/dispatches", {"ref": "main", "inputs": {"slot": slot}})

    def before(self, job, t):
        """had the job run by then?"""
        return bool(self._call(f"/workflows/{job}.yml/runs?{urllib.parse.urlencode({'per_page': 1, 'created': '<=' + t.strftime('%Y-%m-%dT%H:%M:%SZ')})}").get("workflow_runs"))

    def steps(self, id):
        """[(step, how it ended)] of one run, over all its jobs"""
        got = self._call(f"/runs/{id}/jobs?per_page=100").get("jobs")
        if not isinstance(got, list):
            raise Away("an answer without a list of jobs")
        try:
            return [(s.get("name") or "", s.get("conclusion")) for j in got for s in j.get("steps") or []]
        except (TypeError, AttributeError):
            raise Away("a job in a form this doesn't know") from None


def run(x):
    m = re.search(r"\[([^\]]+)\]$", x.get("display_title") or "")
    return dict(id=x["id"], at=D.datetime.fromisoformat(x["created_at"].replace("Z", "+00:00")), slot=m[1] if m else "",
                event=x.get("event"), over=x.get("status") == "completed", end=x.get("conclusion"), go=x.get("run_attempt") or 1, person=(x.get("actor") or {}).get("type") == "User")


# ---- the two decisions
def dropped(gh, r):
    """cancelled before it did anything: GitHub drops a waiting run when a third of the same job comes. A run that was stopped at work, by its time limit or by
    hand, is "cancelled" too, but it has steps (Gemini Neon, Dec 30: taken for a dropped one, it was started again half an hour later)"""
    return r["end"] == "cancelled" and not gh.steps(r["id"])


def begun(gh, rs, line, t):
    """did a run for this line begin at or after its planned time t? A scheduled run without a title of ours is from before the clock: it
    counts. One dropped run doesn't. A second one does (someone means it)"""
    mine = [r for r in rs if r["at"] >= t and (r["slot"] == line or (not r["slot"] and r["event"] == "schedule"))]
    if line.startswith("kickoff "):      # no line of GitHub's own comes later for a second try, so one that failed is tried once more
        mine = [r for r in mine if r["slot"] == line]
        return len(mine) > 1 or any(r["end"] not in ("failure", "timed_out") and not dropped(gh, r) for r in mine)
    return len(mine) > 1 or any(not dropped(gh, r) for r in mine)


def tick(gh, now, dry=False, root=ROOT, say=print):
    """starts what is due: one start a job, the oldest planned time first. Returns (what was started, the jobs that couldn't be)"""
    started, refused = [], []
    for job in JOBS:
        try:
            own = lines(job, root)
            due = sorted((t, x) for x in own for t in [last(x, now, LOOKBACK)] if t)
            if job == KICK_JOB:
                try:
                    due = kicks(now, own, root) + due      # first: a kickoff doesn't wait
                except (OSError, ValueError, LookupError, TypeError, AttributeError) as e:
                    say(f"::warning::{job}: can't read the kickoffs ({type(e).__name__}: {e}); only its own lines this time")
            if not due:
                continue
            rs = gh.runs(job, min(t for t, _ in due))
            left = [(t, x) for t, x in due if not begun(gh, rs, x, t)]
            if not left:
                continue
            busy = sum(not r["over"] for r in rs)      # a second would only wait for it, and GitHub drops a waiting run when a third comes. A kickoff's run may wait: the next tick can be too late for it
            if busy > (1 if left[0][1].startswith("kickoff ") else 0):
                say(f"{job}: [{left[0][1]}] is due, but the job is at work now; the next tick looks again")
                continue
            t, line = left[0]
            if sum(not r["slot"] and r["event"] == "workflow_dispatch" and not r.get("person") for r in rs) >= BRAKE:      # a person's own starts have no cron line either
                raise ValueError(f"{BRAKE} started by button since {min(t for t, _ in due):%H:%M} without a cron line in the title: are the clock's own starts losing theirs?")
            if not dry:
                gh.start(job, line)
            started.append((job, line, t))
            say(f"{job}: {'would start' if dry else 'started'} [{line}], planned {t:%a %H:%M} UTC, {(now - t).total_seconds() / 60:.0f} minutes ago")
        except Away as e:
            say(f"::warning::{job}: no answer from GitHub ({e}); the next tick tries again")
        except Off:
            say(f"{job}: switched off on GitHub, left alone")
        except Exception as e:      # refused, or the job's file is missing or can't be read, or anything else: the others go on
            refused.append(job)
            say(f"::error::{job}: not started ({type(e).__name__}: {e}); its own cron line still runs, late")
    return started, refused


def gate(gh, job, line, now, own):
    """(go?, why). No go only when another run for the same planned time has already ended well"""
    if line.startswith("kickoff "):
        return True, f"before the {line}"
    t = last(line, now, DAY)
    if t is None:
        return True, f"[{line}] has no planned time in the last day"
    good = [r for r in gh.runs(job, t) if r["slot"] == line and r["id"] != own and r["at"] >= t and r["end"] == "success"]
    if good:
        return False, f"the work planned for {t:%a %H:%M} UTC was done by the run of {min(r['at'] for r in good):%a %H:%M}"
    return True, f"nothing has done the work planned for {t:%a %H:%M} UTC yet"


def saved_since(path, line, now):
    """(skip?, why): were the file's values (updatedAt) saved since the line's last planned time?"""
    try:
        with open(path, encoding="utf-8") as fh:
            at = D.datetime.fromisoformat(json.load(fh)["updatedAt"].replace("Z", "+00:00"))
        t = last(line, now, DAY)
        return bool(t and at >= t), f"values saved {at:%a %H:%M} UTC, planned {t:%a %H:%M} UTC" if t else "no planned time"
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return False, f"can't read when the values were saved ({type(e).__name__})"


def tried(gh, job, line, now, own):
    """(skip?, why): has another run for this line's last planned time already ended, well or badly? For the values: a day has two tries, one a line, not
    four (Fable, Dec 30: on a day KeepTradeCut fails, GitHub's own late start of each line came on top of the clock's)"""
    t = last(line, now, DAY)
    mine = [r for r in gh.runs(job, t) if r["slot"] == line and r["id"] != own and r["at"] >= t and r["over"] and not dropped(gh, r)] if t else []
    return bool(mine), f"[{line}], planned {t:%a %H:%M} UTC, was tried at {min(r['at'] for r in mine):%a %H:%M} ({mine[-1]['end']})" if mine else f"[{line}] hasn't been tried since its planned time"


# ---- the pass rule
def fires(line, a, b):
    mi, ho, da, mo, wd = parse(line)
    t = a.replace(second=0, microsecond=0)
    out = []
    while t < b:
        if t >= a and t.minute in mi and t.hour in ho and t.day in da and t.month in mo and t.isoweekday() % 7 in wd:
            out.append(t)
        t += MINUTE
    return out


def worked(job, steps):
    """did a run with these steps do the job's work?"""
    return all(any(name.startswith(x) and end == "success" for name, end in steps) for x in DONE.get(job, ("Commit",)))


def lateness(rs, line, a, b, did, gone=lambda r: r["end"] == "cancelled"):
    """[(planned, minutes, times the work was done, note)] of one line, for planned times from a to b. Minutes: from the planned time to the start of the
    first run that did the work; when none did, of the first run (the note says whether it had nothing to do or failed); None when none came. The work
    counts again only when a run did it after another had done it and ended well: that one the gate should have stopped. A run that saves its work and ends red is
    built once more by GitHub's late start on purpose (Fable, Dec 30: 4 of stats-refresh's last 18 ended red); the note says so"""
    times = fires(line, a, b + DAY)
    out = []
    for t, nxt in zip(times, times[1:] + [b + 2 * DAY]):
        if t < b:
            mine = sorted((r for r in rs if r["slot"] == line and t <= r["at"] < nxt and not gone(r)), key=lambda r: r["at"])
            done = [r for r in mine if r["over"] and did(r)]
            first = (done or mine or [None])[0]
            well = next((i for i, r in enumerate(done) if r["end"] == "success"), len(done))
            again = len(done[well + 1:])
            note = "never started" if not first else ("" if first["end"] == "success" else "saved, but ended red") if done else "nothing to do" if first["end"] == "success" else "tried, not done"
            out.append((t, (first["at"] - t).total_seconds() / 60 if first else None, 1 + again if done else 0, note))
    return out


def kick_report(gh, a, b, root, say):
    """beside the pass rule: how long before each kickoff without a line of its own the projections began"""
    own = lines(KICK_JOB, root)
    kos = [ko for ko in kickoffs(root) if a <= ko < b and not own_line(ko, own)]
    rs = gh.runs(KICK_JOB, a - DAY) if kos else []
    say(f"Before kickoffs (not part of the rule): {len(kos)} without one of the projections' own lines shortly before")
    for ko in kos:
        mine = sorted((r for r in rs if r["slot"] == before_kickoff(ko)), key=lambda r: r["at"])
        say(f"  {ko:%a %d %H:%M}  " + (", ".join(f"{(ko - r['at']).total_seconds() / 60:.0f} minutes before ({r['end'] or 'at work'})" for r in mine) or "never started"))


def report(gh, now, days, root=ROOT, say=print, keep=None):
    """prints the pass rule's three parts; True when all three pass, False when not, None when it can't be said yet"""
    b = (now - D.timedelta(hours=12)).replace(hour=0, minute=0, second=0, microsecond=0)       # GitHub's own late starts for a day come up to 11 hours after it
    a = b - D.timedelta(days=days)
    try:
        there = gh.before("clock", a)
    except Refused:                      # no such file on main yet
        there = False
    except Away as e:
        say(f"No answer from GitHub ({e}). Run it again in an hour")
        return None
    if not there:
        say(f"The clock hadn't run yet by {a:%a %b %d}, 00:00 UTC: too early for a report on {days} full days")
        return None
    keep = os.path.join(tempfile.gettempdir(), "clock-report.json") if keep is None else keep      # what was read of a finished run stays true: 60 answers an hour without a login
    try:
        with open(keep, encoding="utf-8") as fh:
            seen = json.load(fh)
    except (OSError, ValueError):
        seen = {}

    def did(job, r):
        k = f"{r['id']}/{r.get('go', 1)}"          # a run pressed again by "Re-run jobs" keeps its number and gets a new try
        if k not in seen:
            seen[k] = worked(job, gh.steps(r["id"]))
            with open(keep, "w", encoding="utf-8") as fh:
                json.dump(seen, fh)
        return seen[k]

    say(f"Planned times from {a:%a %b %d} to {b:%a %b %d}, 00:00 UTC; minutes from the planned time to the start of the run that did the work")
    rows = []
    try:
        for job in JOBS:
            if job != "news":            # several planned times an hour: not in the pass rule
                rs = gh.runs(job, a)
                rows += [(job, line, *x) for line in lines(job, root) for x in lateness(rs, line, a, b, lambda r: did(job, r), lambda r: dropped(gh, r))]
    except Away as e:
        say(f"GitHub stopped answering ({e}). What was read is kept: run it again in an hour")
        return None
    for job, line, t, m, n, note in rows:
        say(f"  {job:15} {t:%a %d %H:%M}  {'-' if m is None else f'{m:.0f}':>4}  {f'DONE {n} TIMES' if n > 1 else note or 'done'}")
    try:
        kick_report(gh, a, b, root, say)
    except (Away, Refused, OSError, ValueError, KeyError, TypeError) as e:
        say(f"Before kickoffs: couldn't look ({type(e).__name__}: {e})")
    got = [r[3] for r in rows if r[3] is not None]
    if not got:
        say("no starts to count")
        return None
    soon, late, never, twice = sum(m <= 45 for m in got), sum(m > 90 for m in got), len(rows) - len(got), sum(r[4] > 1 for r in rows)
    parts = [(soon >= .9 * len(rows), f"1. within 45 minutes: {soon} of {len(rows)} ({soon / len(rows):.0%}); at least 90% wanted"),
             (not late and not never, f"2. more than 90 minutes late: {late}, never started: {never}; the latest {max(got):.0f} minutes; none wanted"),
             (not twice, f"3. planned times whose work was done twice: {twice}; none wanted")]
    for good, text in parts:
        say(f"{'PASS' if good else 'FAIL'} {text}")
    red = sum(r[5] == "saved, but ended red" for r in rows)
    if red:
        say(f"Not part of the rule: {red} counted by a run that saved its files but ended red. Look at what failed in it: that work may have come later, or not at all")
    return all(good for good, _ in parts)


def main(argv):
    now = D.datetime.now(UTC)
    env = os.environ
    what = argv[1] if len(argv) > 1 else ""
    if what == "tick":
        gh = GitHub(env["GITHUB_REPOSITORY"], env["GITHUB_TOKEN"], env.get("GITHUB_API_URL", ""))
        started, refused = tick(gh, now, "--dry" in argv)
        print(f"{len(started)} started, {len(refused)} couldn't be")
        return 1 if refused else 0
    if what == "gate":
        try:
            job = re.search(r"/([\w-]+)\.yml@", env["GITHUB_WORKFLOW_REF"])[1]
            gh = GitHub(env["GITHUB_REPOSITORY"], env["GITHUB_TOKEN"], env.get("GITHUB_API_URL", ""))
            go, why = gate(gh, job, env["SLOT"], now, int(env["GITHUB_RUN_ID"]))
        except Exception as e:     # whatever it is: never the reason a job doesn't run
            go, why = True, f"couldn't look: {type(e).__name__} {e}"
        return out("go", go, why)
    if what == "values":
        skip, why = saved_since(argv[2], argv[3], now)
        if not skip and env.get("SLOT"):
            try:
                gh = GitHub(env["GITHUB_REPOSITORY"], env["GITHUB_TOKEN"], env.get("GITHUB_API_URL", ""))
                skip, more = tried(gh, "update-ktc", env["SLOT"], now, int(env["GITHUB_RUN_ID"]))
            except Exception as e:     # as in the gate: no reason not to run (Fable, Dec 30: an answer cut off half way stopped the values job)
                more = f"couldn't look at the earlier tries: {type(e).__name__} {e}"
            why = f"{why}; {more}"
        return out("skip", skip, why)
    if what == "report":
        good = report(GitHub("calverrd/dynasty-trade-calc", env.get("GITHUB_TOKEN", "")), now, int(argv[2]) if len(argv) > 2 else 3)
        return {True: 0, False: 1, None: 2}[good]
    print(__doc__)
    return 2


def out(name, value, why):
    text = f"{name}={'true' if value else 'false'}"
    print(f"{text}: {why}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
