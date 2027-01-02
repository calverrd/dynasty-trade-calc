#!/usr/bin/env python3
"""The clock (scripts/clock, clock.yml): the jobs' workflow files, the cron lines, the clock's decisions on a made-up GitHub whose starts are as late as ours,
what it sends over the wire, and what it does when things fail. No network, no browser; the FantasyCalc part needs node.

    python3 tests/site/check_clock.py [repo]
"""
import datetime as D
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "clock"))
import clock  # noqa: E402
import trial  # noqa: E402

KTC = "ktc" + ".json"       # a name only: this check never reads the site's price files (check_prices.mjs looks for the name written out)
FLOWS = os.path.join(ROOT, ".github", "workflows")
UTC = D.timezone.utc
at = lambda s: D.datetime.fromisoformat(s).replace(tzinfo=UTC)
res = []


def ok(what, good, got=""):
    res.append(bool(good))
    print(f"{'PASS' if good else 'FAIL'} {what}" + ("" if good else f"\n     {str(got)[:900]}"))


def read(job):
    with open(os.path.join(FLOWS, f"{job}.yml"), encoding="utf-8") as fh:
        return fh.read()


# ---------------------------------------------------------------- 1. the workflow files
SLOT = "github.event.schedule || inputs.slot"
WAITS = "    if: ${{ !cancelled() && needs.slot.outputs.go != 'false' }}"
LEFT_OUT = {"site-checks", "backup", "snapshot-class", "build-predraft-data"}


def jobs_of(text):
    body = text[text.index("\njobs:\n") + 7:]
    return dict(re.findall(r"^  ([\w-]+):\n((?:(?:    .*|\s*|  #.*)\n)+)", body + "\n", re.M))


def bare(block):
    return "\n".join(x for x in block.split("\n") if not x.strip().startswith("#"))


def faults(job, text, slot_job):
    """what would stop the clock, or let work be done twice, in one job's file"""
    out, code = [], bare(text)
    title = re.search(r'^run-name: "\$\{\{ \((.+?)\) && format\(\'(.+) \[\{0\}\]\', (.+?)\) \|\| \'(.+)\' \}\}"$', code, re.M)
    if not title or title[1] != SLOT or title[3] != SLOT or title[2] != title[4]: out.append("the run's title doesn't end in its cron line")
    dispatch = code[code.index("  workflow_dispatch:"):code.index("\npermissions:")] if "  workflow_dispatch:" in code else ""
    if not re.search(r'^    inputs:\n      slot:\n        description: ".+"\n        default: ""$', dispatch, re.M): out.append("no slot box")
    if re.search(r"^        required: true", dispatch, re.M): out.append("a box that has to be filled in: the clock fills only the slot")
    if len(re.findall(r"^concurrency:\n  group: [\w-]+\n  cancel-in-progress: false$", code, re.M)) != 1: out.append("two runs at a time, or a new one ends the old")
    if len(re.findall(r"github\.event\.schedule", code)) != code.count(SLOT): out.append("reads the cron line only of GitHub's own starts")
    if re.search(r"github\.event_name\s*==\s*'workflow_dispatch'(?! && !inputs\.slot| \}\})", re.sub(r"if: github\.event_name == 'schedule' \|\| github\.event_name == 'workflow_dispatch'", "", code)): out.append("takes the clock's start for a manual run")
    if re.search(r"github\.event_name\s*[!=]=\s*'schedule'", re.sub(r"if: github\.event_name == 'schedule' \|\| github\.event_name == 'workflow_dispatch'", "", code)): out.append("a step for GitHub's own starts only: the clock's start would skip it, and the late own one is stopped")
    js = jobs_of(text)
    if job == "news":
        return out
    names = re.findall(r"^      - name: (.+?)(?:\s+#.*)?$", code, re.M)
    if not all(any(n.startswith(x) for n in names) for x in clock.DONE.get(job, ("Commit",))): out.append("the report can't tell when its work was done")
    if job == "update-ktc":
        g = bare(js.get("gate", ""))
        if "      skip: ${{ steps.today.outputs.skip }}\n" not in g or f"        id: today\n        if: {SLOT}\n        env:\n          GITHUB_TOKEN: ${{{{ github.token }}}}\n          SLOT: ${{{{ {SLOT} }}}}\n        run: python3 scripts/clock/clock.py values {KTC} \"17 11 * * *\"" not in g: out.append("its gate doesn't ask when the values were saved, or by whom, or doesn't pass the answer on")
        if not re.search(r"^permissions:\n(?:  .+\n)*  actions: read\b", code, re.M): out.append("may not read its own runs")
        if "scripts/clock" not in g or KTC not in g[:g.index("run: python3")]: out.append("its gate doesn't fetch what it reads")
        if "    needs: gate\n    if: needs.gate.outputs.skip != 'true'\n" not in js.get("update-ktc", ""): out.append("the update doesn't wait for its gate")
        return out
    if bare(js.get("slot", "")).strip() != slot_job: out.append("its slot job isn't the common one")
    if not re.search(r"^permissions:\n(?:  .+\n)*  actions: read\b", code, re.M): out.append("may not read its own runs")
    passed = {"slot"}
    for name, block in js.items():
        if name == "slot": continue
        need = re.search(r"^    needs: (.+)$", bare(block), re.M); need = set(re.findall(r"[\w-]+", need[1])) if need else set()
        direct = "slot" in need and WAITS in block
        after = job == "proj-refresh" and name == "proj" and need == {"gate"} and "gate" in passed and "    if: ${{ !cancelled() && needs.gate.outputs.go == 'true' }}" in block
        if not (direct or after): out.append(f"job {name} doesn't wait for the slot job")
        passed.add(name)
    return out


common = bare(jobs_of(read("trade-log"))["slot"]).strip()
for want in ("if: " + SLOT, "go: ${{ steps.look.outputs.go }}", "sparse-checkout: scripts/clock", "GITHUB_TOKEN: ${{ github.token }}", "SLOT: ${{ " + SLOT + " }}", "run: python3 scripts/clock/clock.py gate"):
    ok(f"1. the common slot job has: {want}", want in common, common)
ok("1. nothing in the slot job can stop the job behind it: both steps may fail", common.count("continue-on-error: true") == 2, common)
for job in clock.JOBS:
    f = faults(job, read(job), common); ok(f"1. {job}: ready for the clock", not f, f)
planned = {f[:-4] for f in os.listdir(FLOWS) if f.endswith(".yml") and re.search(r"^  schedule:", read(f[:-4]), re.M)}
ok("1. every scheduled job is the clock's, or left out on purpose", planned == set(clock.JOBS) | LEFT_OUT | {"clock"}, sorted(planned ^ (set(clock.JOBS) | LEFT_OUT | {"clock"})))
breaks = [("trade-log", "run-name: ", "# run-name: "), ("trade-log", "      slot:\n", "      slott:\n"), ("trade-log", "  actions: read ", "  # actions: read "), ("trade-log", "    needs: slot\n", ""),
          ("trade-log", WAITS + "\n", "    if: needs.slot.outputs.go != 'false'\n"), ("trade-log", "cancel-in-progress: false", "cancel-in-progress: true"), ("trade-log", "        continue-on-error: true\n        env:", "        env:"),
          ("stats-refresh", "    needs: [slot, stats]\n", "    needs: stats\n"), ("stats-refresh", "(github.event.schedule || inputs.slot) == '13 13", "github.event.schedule == '13 13"),
          ("proj-refresh", "    if: ${{ !cancelled() && needs.gate.outputs.go == 'true' }}", "    if: needs.gate.outputs.go == 'true'"), ("rookie-adp", "SCHEDULE: ${{ github.event.schedule || inputs.slot }}", "SCHEDULE: ${{ github.event.schedule }}"),
          ("wr-model", "github.event_name == 'workflow_dispatch' && !inputs.slot", "github.event_name == 'workflow_dispatch' "), ("update-ktc", "        if: github.event.schedule || inputs.slot\n", ""),
          ("update-ktc", "steps.today.outputs.skip", "steps.todya.outputs.skip"), ("update-ktc", "  actions: read ", "  # actions: read "), ("update-ktc", "          SLOT: ${{", "          SLOTT: ${{"),
          ("trade-log", "      - name: Commit if anything changed\n", "      - name: Commit if anything changed\n        if: github.event_name == 'schedule'\n"), ("propslog", "      - name: Commit ", "      - name: Save "),
          ("update-ktc", "    needs: gate\n", ""), ("news", "run-name: ", "# run-name: "), ("trade-log", "[{0}]', github.event.schedule || inputs.slot)", "[{0}]', github.event.schedule)")]
for job, a, b in breaks:
    t = read(job); f = faults(job, t.replace(a, b), common); ok(f"1. {job} without “{a.strip()[:60]}” is caught".replace("\n", " "), a in t and f, "not in the file" if a not in t else "passes")

# the clock's own file
C = read("clock"); CL = clock.lines("clock", ROOT); one = [clock.parse(x) for x in CL]
starts = sorted(h * 60 + m for mi, ho, da, mo, wd in one for h in ho for m in mi)
ok("1. the clock has 48 lines, one start each, every half hour, every day", len(CL) == len(set(CL)) == 48 and all(len(x[0]) == len(x[1]) == 1 and x[2:] == clock.parse("0 0 * * *")[2:] for x in one) and {b - a for a, b in zip(starts, starts[1:])} == {30}, starts)
def clock_faults(C):
    out = []
    if not re.search(r"^  actions: write", C, re.M): out.append("may not start jobs")
    if "          ref: main\n          sparse-checkout: |\n            scripts/clock\n            .github/workflows\n" not in C: out.append("doesn't fetch what it reads, from main")
    if "        env:\n          GITHUB_TOKEN: ${{ github.token }}\n        run: python3 scripts/clock/clock.py tick ${{ inputs.dry && '--dry' || '' }}\n" not in C + "\n": out.append("no key, or not the tick")
    if "concurrency:\n  group: clock\n  cancel-in-progress: false\n" not in C: out.append("two ticks at a time, or a new one ends the old")
    return out
ok("1. the clock may start jobs, and gets what it reads: its code and the workflow files", not clock_faults(C), clock_faults(C))
for a, b in (("  actions: write", "  actions: read"), ("          GITHUB_TOKEN: ${{ github.token }}\n", ""), ("cancel-in-progress: false", "cancel-in-progress: true"), ("          ref: main\n", ""), ("            .github/workflows\n", "")):
    ok(f"1. the clock without “{a.strip()}” is caught", a in C and clock_faults(C.replace(a, b)))
calls = 2 * len(clock.JOBS) + 5; cap = int(re.search(r"timeout-minutes: (\d+)", C)[1]) * 60
ok(f"1. at worst {calls} calls (five for cancelled runs) of {clock.WAIT} s each stay inside the job's {cap} s, and two ticks an hour inside GitHub's 1,000 calls", calls * clock.WAIT < cap and calls * 2 < 100)

# ---------------------------------------------------------------- 2. cron lines
def slow(line, t):          # the same rule written another way
    def fits(field, v, lo, hi):
        for p in field.split(","):
            r, s = (p.split("/") + ["1"])[:2]; a, b = (lo, hi) if r == "*" else (r.split("-") * 2)[:2] if "-" not in r else r.split("-")
            if int(a) <= v <= int(b) and (v - int(a)) % int(s) == 0: return True
        return False
    mi, h, d, m, w = line.split(); wd = int(t.strftime("%w"))
    return fits(mi, t.minute, 0, 59) and fits(h, t.hour, 0, 23) and fits(d, t.day, 1, 31) and fits(m, t.month, 1, 12) and (fits(w, wd, 0, 7) or (wd == 0 and fits(w, 7, 0, 7)))


every = [(j, x) for j in clock.JOBS for x in clock.lines(j, ROOT)]; wrong = []
for j, x in every:
    for a in (at("2026-12-27"), at("2027-04-29"), at("2027-07-31"), at("2027-10-31")):
        b = a + D.timedelta(days=3); want = [t for t in (a + D.timedelta(minutes=i) for i in range(3 * 1440)) if slow(x, t)]
        if clock.fires(x, a, b) != want: wrong.append((j, x, a))
        n = a + D.timedelta(hours=31, minutes=8, seconds=20); w = [t for t in want if t <= n and t >= n - clock.LOOKBACK]
        if clock.last(x, n, clock.LOOKBACK) != (w[-1] if w else None): wrong.append((j, x, n))
ok(f"2. {len(every)} cron lines of {len(clock.JOBS)} jobs, read as a second reader reads them", not wrong and len(every) == sum(read(j).count("- cron:") for j in clock.JOBS), wrong[:4])
for bad in ("5 4 * *", "61 4 * * *", "5 4 1 * 1", "5 25 * * *", "x 4 * * *", "9-3 4 * * *"):
    try: clock.parse(bad); ok(f"2. “{bad}” is refused", False)
    except ValueError: ok(f"2. “{bad}” is refused", True)
ok("2. a planned time counts from its own minute", clock.last("17 11 * * *", at("2026-12-30T11:17:00"), clock.LOOKBACK) == at("2026-12-30T11:17") and clock.last("17 11 * * *", at("2026-12-30T11:16:59"), clock.LOOKBACK) is None)

# ---------------------------------------------------------------- 3. weeks on the made-up GitHub
late = trial.measured(); most = lambda rows: max(r[3] for r in rows)
WORK = [j for j in clock.JOBS if j != "news"]
def weeks(a, b, **k):
    g = trial.Made(at(a), at(b) + D.timedelta(days=1), late, root=ROOT, **k).play(); return g, g.planned(at(a), at(b), WORK)
def share(rows): return sum(r[3] is not None and r[3] <= 45 for r in rows) / len(rows)
def twice(rows): return [r for r in rows if r[4] > 1]
def undone(rows): return [r for r in rows if r[4] == 0 and r[1] != "43 15 * * *"]      # the 15:43 line is there to do nothing after a good morning

g0, r0 = weeks("2026-12-24", "2026-12-31", ticks=()); g, r = weeks("2026-12-24", "2026-12-31")
ok(f"3. without the clock the made-up GitHub is as late as the real one: {share(r0):.0%} of {len(r0)} within 45 minutes, the latest {most(r0):.0f}", share(r0) < .3 and most(r0) > 600)
ok(f"3. with it {share(r):.0%} of {len(r)} within 45 minutes, the latest {most(r):.0f}", share(r) >= .9 and most(r) <= 90, [x for x in r if x[3] is None or x[3] > 45])
ok("3. no planned time's work is done twice, none is left undone", not twice(r) and not undone(r), twice(r) + undone(r))
own = [x for x in g.all if x["event"] == "schedule" and x["job"] in WORK and x["job"] != "update-ktc" and x["at"] < at("2026-12-31")]
ok(f"3. the jobs' own {len(own)} late starts found the work done and stopped", len(own) > 40 and sum(x["did"] for x in own) <= 1, [(x["job"], x["slot"], str(x["at"])) for x in own if x["did"]])
vals = [x for x in g.all if x["job"] == "update-ktc" and x["did"]]; gap = min((y["from_"] - x["from_"]).total_seconds() / 3600 for x, y in zip(vals, vals[1:]))
ok(f"3. the values are read once a day, never less than 3 hours apart (nearest {gap:.1f} hours)", len({x["at"].date() for x in vals}) == len(vals) and gap >= 3, [str(x["at"]) for x in vals])
nw = lambda g: sum(at("2026-12-25") <= x["at"] < at("2026-12-26") for x in g.all if x["job"] == "news")
ok(f"3. looks at the news on Dec 25: {nw(g0)} without the clock, {nw(g)} with it", nw(g) >= 3 * max(nw(g0), 1))
sun = [x for x in r if x[2].date() == D.date(2026, 12, 27) and x[0] in ("propslog", "proj-refresh", "weather-shadow") and x[2].hour < 18]
ok(f"3. Sunday Dec 27: all {len(sun)} runs planned before the 1 pm Eastern games begin before them", len(sun) >= 6 and all(x[2] + D.timedelta(minutes=x[3]) < at("2026-12-27T18:00") for x in sun), sun)
g, r = weeks("2027-04-24", "2027-05-10"); r = [x for x in r if x[0] != "rookie-adp"]      # its half-hourly lines overtake each other: counted by its reads, next
ok(f"3. draft weeks, Apr 24 to May 9 2027: {share(r):.0%} of {len(r)} within 45 minutes, no work twice", share(r) >= .9 and not twice(r), (r, twice(r)[:3]))
eve = sorted(x["from_"] for x in g.all if x["job"] == "rookie-adp" and x["did"] and at("2027-05-01T20:20") <= x["at"] < at("2027-05-02T01:00")); wait = max((b - a).total_seconds() / 60 for a, b in zip(eve, eve[1:]))
ok(f"3. draft night, 3:20 to 8 pm Central: {len(eve)} reads of the drafts, at most {wait:.0f} minutes apart", len(eve) >= 8 and wait <= 65, [str(x) for x in eve])
g, r = weeks("2026-12-24", "2026-12-31", fail=lambda job, slot, n: n == 1 and job == "trade-log"); t = [x for x in r if x[0] == "trade-log"]
ok("3. a job whose first try fails is done by GitHub's own late start, once", len(t) == 7 and all(x[4] == 1 for x in t), t)
g, r = weeks("2026-12-24", "2026-12-31", fail=lambda job, slot, n: job == "wr-model"); n = sum(x["job"] == "wr-model" and x["did"] and at("2026-12-26") <= x["at"] < at("2026-12-28") for x in g.all)
ok(f"3. one that always fails is tried twice a day, not every half hour ({n} tries in two days)", n in (3, 4, 5), n)
g, r = weeks("2026-12-24", "2026-12-31", fail=lambda job, slot, n: job == "update-ktc"); v = [x["from_"] for x in g.all if x["job"] == "update-ktc" and x["did"] and at("2026-12-25") <= x["at"] < at("2026-12-31")]; near = min((b - a).total_seconds() / 3600 for a, b in zip(v, v[1:]))
ok(f"3. KeepTradeCut failing all week: two tries a day, as before the clock ({len(v)} in six days, the nearest two {near:.1f} hours apart)", len(v) in (11, 12, 13) and near >= 3, [str(x) for x in v])
g, r = weeks("2026-12-24", "2026-12-31", fail=lambda job, slot, n: job == "update-ktc" and "cancelled"); v = [x["from_"] for x in g.all if x["job"] == "update-ktc" and x["did"] and at("2026-12-25") <= x["at"] < at("2026-12-31")]; near = min((b - a).total_seconds() / 3600 for a, b in zip(v, v[1:]))
ok(f"3. the values job hitting its time limit all week, so nothing is saved, FantasyCalc's times neither: two tries a day too, the nearest two {near:.1f} hours apart", len(v) in (11, 12, 13) and near >= 3, [str(x) for x in v])
g, r = weeks("2026-12-24", "2026-12-31", fail=lambda job, slot, n: job == "update-ktc" and slot == "17 11 * * *"); v = [x for x in g.all if x["job"] == "update-ktc" and x["did"] and x["end"] == "success" and at("2026-12-25") <= x["at"] < at("2026-12-31")]
ok(f"3. the morning line failing all week: the 15:43 one reads the values, once a day ({len(v)} in six days)", len(v) == 6 and {x["slot"] for x in v} == {"43 15 * * *"}, v)
g, r = weeks("2026-12-24", "2026-12-31", down=lambda now: at("2026-12-26T06:00") <= now < at("2026-12-26T22:00")); d = [x for x in r if x[2].date() == D.date(2026, 12, 26)]
ok("3. GitHub's list out of reach for 16 hours: every job still runs, on its own late line, and later days are as before", all(x[3] is not None for x in r) and not undone(r) and max(x[3] for x in d) > 90 and share([x for x in r if x[2] > at("2026-12-27")]) >= .9, undone(r))

# ---------------------------------------------------------------- 4. one tick at a time
class Hub:
    def __init__(self, runs=(), no=None): self.r, self.no, self.sent, self.asked = {}, no or {}, [], []; [self.r.setdefault(x["job"], []).append(x) for x in runs]
    def runs(self, job, since):
        self.asked.append((job, since))
        if ("runs", job) in self.no: raise self.no[("runs", job)]
        return [x for x in self.r.get(job, []) if x["at"] >= since]
    def steps(self, id): return [("look", "success")] if id >= 50 else []      # 50 and up: began its work
    def start(self, job, slot):
        if ("start", job) in self.no: raise self.no[("start", job)]
        self.sent.append((job, slot))
def R(job, when, slot="", event="workflow_dispatch", end="success", id=1): return dict(id=id, job=job, at=at(when), slot=slot, event=event, over=end is not None, end=end)
def T(hub, when, **k):
    said = []; s, no = clock.tick(hub, at(when), root=k.pop("root", ROOT), say=said.append, **k); return hub.sent, no, "\n".join(said)
WED = "2026-12-30T12:05"; V, TL = "17 11 * * *", "23 9 * * *"; both = {("trade-log", TL), ("update-ktc", V)}
rest = lambda sent: {x for x in sent if x[0] in ("trade-log", "update-ktc", "wr-model")}
s, no, _ = T(Hub(), WED); ok("4. nothing has begun: both due jobs start, the one planned for 12:41 doesn't", rest(s) == both and not no, s)
s, *_ = T(Hub([R("trade-log", "2026-12-30T09:40", TL)]), WED); ok("4. one already begun by the clock is left alone", rest(s) == {("update-ktc", V)}, s)
s, *_ = T(Hub([R("trade-log", "2026-12-30T09:40", TL, end="failure")]), WED); ok("4. also when it ended badly: its own late line is the second try", rest(s) == {("update-ktc", V)}, s)
s, *_ = T(Hub([R("trade-log", "2026-12-30T09:40", TL, end="cancelled")]), WED); ok("4. one cancelled start gets one more", rest(s) == both, s)
s, *_ = T(Hub([R("trade-log", "2026-12-30T09:40", TL, end="cancelled", id=50)]), WED); ok("4. one stopped at work, by its time limit or by hand, isn't started again", rest(s) == {("update-ktc", V)}, s)
s, *_ = T(Hub([R("trade-log", "2026-12-30T09:40", TL, end="cancelled", id=1), R("trade-log", "2026-12-30T10:10", TL, end="cancelled", id=2)]), WED); ok("4. two cancelled are meant: no third", rest(s) == {("update-ktc", V)}, s)
s, *_ = T(Hub([R("trade-log", "2026-12-30T09:20", TL)]), WED); ok("4. a run from before the planned time doesn't count for it", rest(s) == both, s)
s, *_ = T(Hub([R("trade-log", "2026-12-30T10:00", event="schedule")]), WED); ok("4. an untitled scheduled run (from before the clock) counts", rest(s) == {("update-ktc", V)}, s)
s, *_ = T(Hub([R("trade-log", "2026-12-30T10:00")]), WED); ok("4. a manual run doesn't: it may have been a trial with other settings", rest(s) == both, s)
s, _, said = T(Hub([R("trade-log", "2026-12-30T12:00", end=None)]), WED); ok("4. a job at work gets no second start", rest(s) == {("update-ktc", V)} and "at work now" in said, (s, said))
s, *_ = T(Hub(), "2026-12-30T17:30"); ok("4. planned over six hours ago: left to its own line", rest(s) == {("update-ktc", "43 15 * * *"), ("wr-model", "41 12 * * *")}, s)
s, *_ = T(Hub(), "2026-12-29T16:20"); st = [x for x in s if x[0] == "stats-refresh"]; ok("4. two of a job's lines due: the older one, alone", st == [("stats-refresh", "47 14 * 1,9-12 2")], st)
s, *_ = T(Hub([R("stats-refresh", "2026-12-29T15:50", "47 14 * 1,9-12 2")]), "2026-12-29T16:20"); st = [x for x in s if x[0] == "stats-refresh"]; ok("4. then the newer one at the next tick", st == [("stats-refresh", "11 16 * 1,9-12 2")], st)
h = Hub(); s, _, said = T(h, WED, dry=True); ok("4. --dry says it and starts nothing", not s and "trade-log: would start" in said and h.asked, said)
s, no, said = T(Hub(no={("runs", "update-ktc"): clock.Away("x")}), WED); ok("4. no answer about one job: a yellow note, the others start, not red", rest(s) == {("trade-log", TL)} and not no and "::warning::update-ktc" in said, (s, no, said))
s, no, said = T(Hub(no={("start", "update-ktc"): clock.Refused("HTTP 422")}), WED); ok("4. a refused start is red, the others start", rest(s) == {("trade-log", TL)} and no == ["update-ktc"] and "::error::update-ktc" in said, (s, no, said))
s, no, said = T(Hub(no={("start", "news"): clock.Off("x")}), WED); ok("4. a job the owner switched off is left alone, not red", not no and "news: switched off" in said and rest(s) == both, (no, said))
blind = lambda n: Hub([R("trade-log", f"2026-12-30T{10 + i}:00", id=i) for i in range(n)])
s, no, _ = T(blind(2), "2026-12-30T14:00"); s3, no3, said = T(blind(3), "2026-12-30T14:00"); ok("4. three starts by button without a title: pressed no more, and red", ("trade-log", TL) in s and not no and ("trade-log", TL) not in s3 and no3 == ["trade-log"] and "losing theirs" in said, (s, s3, said))
tmp = tempfile.mkdtemp(); shutil.copytree(FLOWS, os.path.join(tmp, ".github", "workflows")); p = os.path.join(tmp, ".github", "workflows", "update-ktc.yml")
for name, new in (("a cron line in another form", read("update-ktc").replace('- cron: "17 11 * * *"', "- cron: 17 11 * * *")), ("a cron line it can't read", read("update-ktc").replace('"17 11 * * *"', '"17 11 1 * 1"')), ("the file gone", None)):
    if new is None: os.remove(p)
    else: open(p, "w").write(new)
    s, no, said = T(Hub(), WED, root=tmp); ok(f"4. {name}: red for that job, the others start", no == ["update-ktc"] and rest(s) == {("trade-log", TL)}, (s, no, said))
shutil.rmtree(tmp)

G = lambda runs, when, line=TL, own=9: clock.gate(Hub(runs), "trade-log", line, at(when), own)
ok("4. gate: done on time, so the late start stops", G([R("trade-log", "2026-12-30T09:40", TL, id=5)], "2026-12-30T17:40")[0] is False)
ok("4. gate: its own run doesn't count", G([R("trade-log", "2026-12-30T17:40", TL, id=9)], "2026-12-30T17:40")[0] is True)
ok("4. gate: a failed, cancelled or unfinished one doesn't count", all(G([R("trade-log", "2026-12-30T09:40", TL, end=e, id=5)], "2026-12-30T17:40")[0] for e in ("failure", "cancelled", "timed_out", "startup_failure", None)))
ok("4. gate: yesterday's doesn't count", G([R("trade-log", "2026-12-29T17:36", TL, id=5)], "2026-12-30T09:40")[0] is True)
ok("4. gate: another line's doesn't count", G([R("trade-log", "2026-12-30T09:40", V, id=5)], "2026-12-30T17:40")[0] is True)
ok("4. gate: a start after midnight still finds the day it was planned for", clock.gate(Hub([R("trade-log", "2026-12-29T21:50", "41 21 * 9-12,1,2 *", id=5)]), "trade-log", "41 21 * 9-12,1,2 *", at("2026-12-30T06:20"), 9)[0] is False)
ok("4. gate: no planned time in the last day: goes", G([], "2026-12-30T09:40", "13 3 * 1,9-12 5")[0] is True)

# ---------------------------------------------------------------- 5. update-ktc's own gate, FantasyCalc's three hours
Y = lambda runs, when, line=V, own=9: clock.tried(Hub(runs), "update-ktc", line, at(when), own)[0]
ok("5. the morning line tried by the clock, badly or well: GitHub's own late start of it stops", all(Y([R("update-ktc", "2026-12-30T11:24", V, end=e, id=5)], "2026-12-30T17:40") for e in ("failure", "success", "timed_out")))
ok("5. nor when it hit its time limit, which GitHub calls cancelled", Y([R("update-ktc", "2026-12-30T11:24", V, end="cancelled", id=50)], "2026-12-30T17:40"))
ok("5. not tried: nothing began, only itself, a cancelled one, one still at work, the other line's, yesterday's", not any(Y(r, "2026-12-30T17:40") for r in ([], [R("update-ktc", "2026-12-30T17:40", V, id=9)], [R("update-ktc", "2026-12-30T11:24", V, end="cancelled", id=5)],
   [R("update-ktc", "2026-12-30T11:24", V, end=None, id=5)], [R("update-ktc", "2026-12-30T15:50", "43 15 * * *", id=5)], [R("update-ktc", "2026-12-29T17:36", V, id=5)])))
tmp = tempfile.mkdtemp(); K = os.path.join(tmp, KTC)
def saved(when, now, text=None):
    open(K, "w").write(text if text is not None else json.dumps(dict(updatedAt=when))); return clock.saved_since(K, V, at(now))[0]
for name, when, now, want in (("the morning run, yesterday's values", "2026-12-29T18:51:36.539Z", "2026-12-30T11:40", False), ("the 15:43 backup after a good morning", "2026-12-30T11:42:00.000Z", "2026-12-30T16:00", True),
                              ("GitHub's own late start of the morning line", "2026-12-30T11:42:00.000Z", "2026-12-30T17:50", True), ("the late start of the backup, after midnight UTC", "2026-12-30T11:42:00.000Z", "2026-12-31T00:20", True),
                              ("the backup after a morning that failed", "2026-12-29T11:42:00.000Z", "2026-12-30T16:00", False), ("the morning run after values saved at midnight", "2026-12-30T00:20:00.000Z", "2026-12-30T11:40", False)):
    ok(f"5. {name}: {'skips' if want else 'runs'}", saved(when, now) is want)
ok("5. a file it can't read, or without the time: runs", not saved("", WED, "{") and not saved("", WED, "{}") and not saved("", WED, "[]") and not saved("x", WED) and clock.saved_since(K + "x", V, at(WED))[0] is False)
fc = open(os.path.join(ROOT, "scripts", "fetch-fc-cache.mjs"), encoding="utf-8").read(); os.makedirs(os.path.join(tmp, "scripts")); open(os.path.join(tmp, "scripts", "fetch-fc-cache.mjs"), "w").write(fc)
open(os.path.join(tmp, "pre.mjs"), "w").write("""import fs from 'node:fs'; const st = globalThis.setTimeout; globalThis.setTimeout = (f, ms, ...a) => st(f, 0, ...a);
const row = (i, pos) => (pos = i <= 12 ? 'PICK' : pos) && ({ player: { id: i, name: 'Player ' + i, sleeperId: String(i), position: pos, maybeTeam: 'CHI', maybeAge: 24.5 }, value: 9000 - i, redraftValue: 5000 - i, overallRank: i, positionRank: i, trend30Day: 0 });
let n = 0; globalThis.fetch = async u => { n++; fs.writeFileSync('asked.txt', String(n)); if (process.env.FAIL && String(u).includes(process.env.FAIL)) return { ok: false, status: 404 };
  return { ok: true, json: async () => Array.from({ length: 480 }, (_, i) => row(i + 1, ['QB', 'RB', 'WR', 'TE'][i % 4])) }; };""")
def fetch(**env):
    a = os.path.join(tmp, "asked.txt"); os.path.exists(a) and os.remove(a)
    r = subprocess.run(["node", "--import", "./pre.mjs", "scripts/fetch-fc-cache.mjs"], cwd=tmp, capture_output=True, text=True, env={**os.environ, **env})
    return r.returncode, int(open(a).read()) if os.path.exists(a) else 0, json.load(open(M)) if os.path.exists(M) else {}, r.stdout + r.stderr
M = os.path.join(tmp, "data", "fc", "manifest.json")
def age(hours, only=None):
    m = json.load(open(M)); t = (D.datetime.now(UTC) - D.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    for k, f in m["files"].items():
        if only is None or k in only: f["updated"] = t
    if only is None: m["updated"] = t
    json.dump(m, open(M, "w")); return t
c, n, m, said = fetch(); full = n; ok(f"5. FantasyCalc, a first run: {n} calls, {len(m.get('files', {}))} files", c == 0 and n == 36 and len(m["files"]) == 18, (c, n, said[-600:]))
t = age(2.9); c, n, m, said = fetch(); ok("5. FantasyCalc, 2.9 hours later: no call, the files and their time stay", c == 0 and n == 0 and m["updated"] == t and all(f["updated"] == t for f in m["files"].values()), (c, n, said[-300:]))
age(2); m = json.load(open(M)); k = list(m["files"])[0]; m["files"][k]["stale"] = True; json.dump(m, open(M, "w")); c, n, m, said = fetch(); ok("5. FantasyCalc, two hours later with one file marked as failed: that one alone is asked for", c == 0 and n == 2 and not m["files"][k].get("stale"), (c, n, m["files"][k]))
age(3.1); c, n, m, said = fetch(); ok("5. FantasyCalc, 3.1 hours later: all asked again", c == 0 and n == 36, (c, n))
age(5); age(1, only=list(m["files"])[:4]); c, n, m, said = fetch(); ok("5. FantasyCalc, four files fresh: the other fourteen are asked for", c == 0 and n == 28 and len(m["files"]) == 18, (c, n))
age(5); c, n, m, _ = fetch(FAIL="ppr=0.5"); st = [f for f in m["files"].values() if f.get("stale")]; c2, n2, m2, _ = fetch(); ok(f"5. FantasyCalc, {len(st)} files failed: red, and the next run asks for those alone", c == 1 and len(st) == 6 and c2 == 0 and n2 == 12 and not any(f.get("stale") for f in m2["files"].values()), (c, len(st), c2, n2))
shutil.rmtree(tmp)

# ---------------------------------------------------------------- 6. over the wire: the real commands against a small server
class Web(http.server.BaseHTTPRequestHandler):
    log, state, code = [], {}, {}
    def log_message(self, *a): pass
    def answer(self, body=None):
        Web.log.append((self.command, self.path, self.headers.get("Authorization"), body)); job = (re.search(r"/workflows/([\w-]+)\.yml/", self.path) or [0, "steps"])[1]
        c, text = Web.code.get((self.command, job), (204, "") if body else (200, json.dumps(dict(workflow_runs=Web.state.get(job, [])))))
        self.send_response(c); cut = text.startswith("CUT"); cut and self.send_header("Content-Length", str(len(text) + 500)); self.end_headers(); c != 204 and self.wfile.write(text.removeprefix("CUT").encode())
    def do_GET(self): self.answer()
    def do_POST(self): self.answer(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Web); threading.Thread(target=srv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{srv.server_port}"
now = D.datetime.now(UTC); ago = lambda m: (now - D.timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ")
root = tempfile.mkdtemp(); shutil.copytree(FLOWS, os.path.join(root, ".github", "workflows")); shutil.copytree(os.path.join(ROOT, "scripts", "clock"), os.path.join(root, "scripts", "clock"), ignore=shutil.ignore_patterns("__pycache__"))
q = now - D.timedelta(minutes=20); line = f"{q.minute} {q.hour} * * *"; other = now - D.timedelta(hours=9); idle = f"{other.minute} {other.hour} * * *"
for j in clock.JOBS:                       # only trade-log is due, whatever the hour this runs at
    p = os.path.join(root, ".github", "workflows", f"{j}.yml"); t = open(p).read(); t = re.sub(r"^    - cron: .*\n", "", t, flags=re.M); open(p, "w").write(t.replace("  schedule:", f'  schedule:\n    - cron: "{line if j == "trade-log" else idle}"', 1))
def cli(what, state=None, code=None, **env):
    Web.log, Web.state, Web.code = [], state or {}, code or {}; f = os.path.join(root, "out.txt"); open(f, "w").close()
    r = subprocess.run([sys.executable, os.path.join(root, "scripts", "clock", "clock.py"), *(what.split() if isinstance(what, str) else what)], capture_output=True, text=True, env={**os.environ, "GITHUB_REPOSITORY": "someone/a-site", "GITHUB_TOKEN": "made-up", "GITHUB_API_URL": base,
        "GITHUB_OUTPUT": f, "GITHUB_WORKFLOW_REF": "someone/a-site/.github/workflows/trade-log.yml@refs/heads/main", "GITHUB_RUN_ID": "9", "SLOT": line, **env})
    return r.returncode, open(f).read(), r.stdout + r.stderr
def web(id, m, title, event="workflow_dispatch", status="completed", end="success", who="Bot"): return dict(actor={"type": who} if who else None, id=id, created_at=ago(m), display_title=title, event=event, status=status, conclusion=end)
c, _, said = cli("tick"); post = [x for x in Web.log if x[0] == "POST"]; get = [x for x in Web.log if x[0] == "GET"]
ok("6. tick asks for the due job's runs since its planned time", c == 0 and len(get) == 1 and get[0][1] == f"/repos/someone/a-site/actions/workflows/trade-log.yml/runs?per_page=100&created=%3E%3D{q.strftime('%Y-%m-%dT%H')}%3A{q:%M}%3A00Z" and get[0][2] == "Bearer made-up", (c, get, said))
ok("6. and presses its button on main, with the cron line in the slot box", [(x[1], x[3]) for x in post] == [("/repos/someone/a-site/actions/workflows/trade-log.yml/dispatches", {"ref": "main", "inputs": {"slot": line}})] and "1 started" in said, (post, said))
c, _, said = cli("tick", {"trade-log": [web(5, 10, f"Trade log [{line}]")]}); ok("6. a run with that line in its title: nothing to start", c == 0 and not [x for x in Web.log if x[0] == "POST"], said)
for who, red in (("Bot", True), (None, True), ("User", False)):
    c, _, said = cli("tick", {"trade-log": [web(i, 3 + i, "Trade log", who=who) for i in (1, 2, 3)]}); n = len([x for x in Web.log if x[0] == "POST"])
    ok(f"6. three starts without a cron line, by {dict(Bot='the clock', User='a person').get(who, 'nobody knows who')}: {'pressed no more, red' if red else 'not the clock misfiring, it starts'}", (c, n) == ((1, 0) if red else (0, 1)), (c, n, said))
c, _, said = cli("tick --dry"); ok("6. --dry presses nothing", c == 0 and not [x for x in Web.log if x[0] == "POST"] and "would start" in said, said)
c, _, said = cli("tick", code={("GET", "trade-log"): (502, "bad gateway")}); ok("6. GitHub's own trouble: a yellow note, green", c == 0 and "::warning::" in said, (c, said))
c, _, said = cli("tick", code={("GET", "trade-log"): (403, '{"message": "API rate limit exceeded"}')}); ok("6. too many calls: a yellow note, green", c == 0 and "::warning::" in said, (c, said))
c, _, said = cli("tick", code={("GET", "trade-log"): (429, "slow down")}); ok("6. HTTP 429: a yellow note, green", c == 0 and "::warning::" in said, (c, said))
c, _, said = cli("tick", {"trade-log": [web(5, 10, f"Trade log [{line}] by hand"), web(6, 9, f"[{line}] Trade log")]}); ok("6. the cron line counts at the title's end only", c == 0 and len([x for x in Web.log if x[0] == "POST"]) == 1, said)
kf = os.path.join(root, KTC); cron = "17 11 * * *"
def vals(when, state=None, **k):
    open(kf, "w").write(json.dumps(dict(updatedAt=when))); return cli(["values", kf, cron], state, **k)
old = "2026-01-01T00:00:00Z"; vt = clock.last(cron, now, clock.DAY); mv = (now - vt).total_seconds() / 60
c, o, said = vals(now.strftime("%Y-%m-%dT%H:%M:%SZ")); ok("6. values: saved just now: skip, and GitHub isn't asked", (c, o) == (0, "skip=true\n") and not Web.log, (c, o, said))
c, o, said = vals(old, {"update-ktc": [web(5, mv / 2, f"Values [{cron}]", end="failure"), web(9, mv / 4, f"Values [{cron}]", "schedule", "in_progress", None)]}, SLOT=cron); ok("6. values: old, and this line's first try failed: skip", (c, o) == (0, "skip=true\n") and "was tried" in said, (c, o, said))
c, o, said = vals(old, {"update-ktc": [web(9, mv / 4, f"Values [{cron}]", "schedule", "in_progress", None)]}, SLOT=cron); ok("6. values: old, nobody tried yet: runs", (c, o) == (0, "skip=false\n"), (c, o, said))
c, o, said = vals(old, code={("GET", "update-ktc"): (500, "")}, SLOT=cron); ok("6. values: old, no answer from GitHub: runs", (c, o) == (0, "skip=false\n") and "couldn't look" in said, (c, o, said))
gh = clock.GitHub("someone/a-site", "made-up", base); Web.log, Web.code = [], {("GET", "steps"): (200, json.dumps(dict(jobs=[dict(name="slot", steps=[dict(name="look", conclusion="success")]), dict(name="log", steps=[dict(name="Commit if anything changed", conclusion="success")]), dict(name="beta", steps=None)])))}
got = gh.steps(77); ok("6. a run's steps, over its jobs", got == [("look", "success"), ("Commit if anything changed", "success")] and Web.log[0][1] == "/repos/someone/a-site/actions/runs/77/jobs?per_page=100", (got, Web.log))
Web.log, Web.code = [], {}; Web.state = {"clock": [web(1, 9000, "The clock")]}; got = gh.before("clock", at("2026-12-31")); ok("6. had the clock run by then: asked with the day", got is True and Web.log[0][1].endswith("/workflows/clock.yml/runs?per_page=1&created=%3C%3D2026-12-31T00%3A00%3A00Z"), (got, Web.log))
c, _, said = cli("tick", code={("GET", "trade-log"): (200, "<html>")}); ok("6. an answer that isn't one: a yellow note, green", c == 0 and "::warning::" in said, (c, said))
c, _, said = cli("tick", code={("POST", "trade-log"): (422, '{"message": "Unexpected inputs provided: [\\"slot\\"]"}')}); ok("6. a job without the slot box: red", c == 1 and "::error::trade-log" in said, (c, said))
c, _, said = cli("tick", code={("POST", "trade-log"): (403, '{"message": "Resource not accessible by integration"}')}); ok("6. a key that may not start jobs: red", c == 1 and "::error::trade-log" in said, (c, said))
c, _, said = cli("tick", code={("POST", "trade-log"): (422, '{"message": "Cannot trigger a \'workflow_dispatch\' on a disabled workflow"}')}); ok("6. a job switched off: green", c == 0 and "switched off" in said, (c, said))
c, o, said = cli("gate", {"trade-log": [web(5, 10, f"Trade log [{line}]"), web(9, 1, f"Trade log [{line}]", "schedule", "in_progress", None)]}); ok("6. gate: done, go=false", (c, o) == (0, "go=false\n"), (c, o, said))
c, o, said = cli("gate", {"trade-log": [web(5, 10, f"Trade log [{line}]", end="failure"), web(9, 1, f"Trade log [{line}]", "schedule", "in_progress", None)]}); ok("6. gate: the first try failed, go=true", (c, o) == (0, "go=true\n"), (c, o, said))
for name, code, env in (("no answer", {("GET", "trade-log"): (500, "")}, {}), ("refused", {("GET", "trade-log"): (403, "no")}, {}), ("nobody there", {}, {"GITHUB_API_URL": "http://127.0.0.1:9"}), ("a cron line that isn't one", {}, {"SLOT": "soon"}), ("no name", {}, {"GITHUB_WORKFLOW_REF": "?"})):
    c, o, said = cli("gate", code=code, **env); ok(f"6. gate, {name}: go=true, the job runs", (c, o) == (0, "go=true\n"), (c, o, said))
nodate = json.dumps(dict(workflow_runs=[dict(id=5, display_title=f"Trade log [{line}]", status="completed", conclusion="success")]))
for name, status, body in (("cut off half way", 200, 'CUT{"workflow_runs": ['), ("an error cut off half way", 502, "CUTbad gate"), ("a bare list", 200, "[]"), ("null", 200, "null"), ("a run without a date", 200, nodate), ("runs that aren't", 200, '{"workflow_runs": [7]}'), ("a list that isn't one", 200, '{"workflow_runs": {}}'), ("a run with a date without a zone", 200, nodate.replace('"id": 5', '"id": 5, "created_at": "2026-12-30T09:40:00"')), ("no runs at all", 200, "{}")):
    c, o, said = cli("gate", code={("GET", "trade-log"): (status, body)}); c2, o2, said2 = vals(old, code={("GET", "update-ktc"): (status, body)}, SLOT=cron); c3, _, said3 = cli("tick", code={("GET", "trade-log"): (status, body)})
    red = "zone" in name      # nothing GitHub sends: said in red, and the other jobs go on
    ok(f"6. an answer {name}: the gate and the values job run, the tick {'says so in red' if red else 'is yellow, not red'}, and presses nothing", (c, o, c2, o2, c3) == (0, "go=true\n", 0, "skip=false\n", int(red)) and f"::{'error' if red else 'warning'}::trade-log" in said3 and "1 started" not in said3, (c, o, said, c2, o2, said2, c3, said3))
c, _, said = cli("tick", {"trade-log": [web(5, 10, f"Trade log [{line}]", end="cancelled")]}, {("GET", "steps"): (200, '{"jobs": {}}')}); ok("6. a cancelled run whose steps can't be read: a yellow note, not pressed", c == 0 and "::warning::trade-log" in said and not [x for x in Web.log if x[0] == "POST"], (c, said))
class Pages(clock.GitHub):
    def _call(self, url, body=None): self.urls = [*getattr(self, "urls", []), url]; k = len(self.urls); return dict(workflow_runs=[web(1000 * k + i if i or k == 1 else 1000 * (k - 1) + 99, 5, "x") for i in range(100 if k < 3 else 7)])      # each page begins with the last one of the page before
gh = Pages("someone/a-site"); got = gh.runs("rookie-adp", now); ok("6. more than 100 runs: read page by page, one that is on two pages once", len({x["id"] for x in got}) == len(got) == 205 and ["page=2" in gh.urls[1], "page=3" in gh.urls[2], "&page=" in gh.urls[0], len(gh.urls)] == [True, True, False, 3], gh.urls)
srv.shutdown(); shutil.rmtree(root)

# ---------------------------------------------------------------- 7. the Sunday windows, and the report's own arithmetic
step = read("proj-refresh").split("      - name: Inactives window\n")[1].split("        run: |\n")[1]; sh = "\n".join(x[10:] for x in step.split("\n\n")[0].split("\n"))
ok("7. the step under test is the short one that sets go, nothing else", len(sh.split("\n")) < 12 and sh.strip().endswith('>> "$GITHUB_OUTPUT"') and not re.search(r"\b(git|python|rm|cp|mv|curl)\b", sh), sh)
def window(cron, off):
    if not res[-1]: return "not run"
    f = tempfile.NamedTemporaryFile(delete=False).name
    r = subprocess.run(["bash", "-e", "-c", f"date() {{ echo '{off}'; }}\n" + sh], capture_output=True, text=True, env={**os.environ, "CRON": cron, "GITHUB_OUTPUT": f}); o = open(f).read().strip(); os.remove(f); return r.returncode, o
want = {"41 15 * 1,9-12 0": "-0400", "5 19 * 1,9-12 0": "-0400", "41 16 * 1,9-12 0": "-0500", "5 20 * 1,9-12 0": "-0500"}
got = {(x, off): window(x, off) for x in clock.lines("proj-refresh", ROOT) + [""] for off in ("-0400", "-0500")}
ok("7. the Sunday inactives lines run in their own half of the year, whoever starts them; every other line and a manual run always", all(v == (0, f"go={'true' if want.get(x, off) == off else 'false'}") for (x, off), v in got.items()), got)
a, b = at("2026-12-28"), at("2026-12-30"); good = lambda r: r["end"] == "success"
rs = [R("t", "2026-12-28T09:43", TL, end="failure"), R("t", "2026-12-28T17:00", TL), R("t", "2026-12-29T11:03", TL, end="failure")]
ok("7. the report counts to the start of the run that did the work, not to one that failed", clock.lateness(rs, TL, a, b, good) == [(at("2026-12-28T09:23"), 457, 1, ""), (at("2026-12-29T09:23"), 100, 0, "tried, not done")], clock.lateness(rs, TL, a, b, good))
ok("7. a run its gate ended isn't work done, a line with nothing to do counts its start, no start at all is said", clock.lateness([R("t", "2026-12-28T09:43", TL)], TL, a, b, lambda r: False) == [(at("2026-12-28T09:23"), 20, 0, "nothing to do"), (at("2026-12-29T09:23"), None, 0, "never started")])
LT = lambda rs, did=good, **k: clock.lateness(rs, TL, a, at("2026-12-29"), did, **k)[0][1:]; yes = lambda r: True
ok("7. work saved by a run that ended red, then built again by the late start: once, on time, and said", LT([R("t", "2026-12-28T09:43", TL, end="failure"), R("t", "2026-12-28T17:00", TL)], yes) == (20, 1, "saved, but ended red"))
ok("7. work done again after a run that ended well: twice, whatever the first one did", LT([R("t", "2026-12-28T09:43", TL), R("t", "2026-12-28T17:00", TL)], yes) == (20, 2, "") and LT([R("t", "2026-12-28T09:43", TL, end="failure"), R("t", "2026-12-28T12:00", TL), R("t", "2026-12-28T17:00", TL)], yes) == (20, 2, "saved, but ended red"))
ok("7. one with nothing to do, then one that did it because its gate couldn't look: done once", LT([R("t", "2026-12-28T09:43", TL, id=5), R("t", "2026-12-28T17:00", TL, id=6)], lambda r: r["id"] == 6) == (457, 1, ""))
ok("7. a run still at work hasn't done it", LT([R("t", "2026-12-28T09:43", TL, end=None)], yes) == (20, 0, "tried, not done"))
ok("7. one that failed, then a late start that stopped: tried, not done", LT([R("t", "2026-12-28T09:43", TL, end="failure"), R("t", "2026-12-28T17:00", TL)], lambda r: False) == (20, 0, "tried, not done"))
ok("7. a run GitHub dropped is no start; one stopped at work is", LT([R("t", "2026-12-28T09:43", TL, end="cancelled")]) == (None, 0, "never started") and LT([R("t", "2026-12-28T09:43", TL, end="cancelled")], gone=lambda r: False) == (20, 0, "tried, not done"))
ok("7. what counts as done: the commit step, however the run ended; for the values the read too; a skipped or failed commit doesn't", clock.worked("trade-log", [("Commit if anything changed", "success"), ("Report", "failure")]) and not clock.worked("trade-log", [("look", "success")])
   and not clock.worked("trade-log", [("Commit if anything changed", "skipped")]) and clock.worked("update-ktc", [("Scrape KeepTradeCut into", "success"), ("Commit and push", "success")]) and not clock.worked("update-ktc", [("Scrape KeepTradeCut into", "failure"), ("Commit and push", "success")])
   and not clock.worked("stats-refresh", [("Commit if anything changed", "skipped"), ("Commit the beta if it changed", "success")]))
class Rep:           # the made-up GitHub as the report reads it
    def __init__(self, g, first="2026-12-01", limit=10 ** 6, saves=False): self.saves = saves; self.g, self.first, self.left, self.asked = g, first and at(first), limit, 0; self.by = {r["id"]: r for r in g.all}
    def before(self, job, t):
        if self.first is None: raise clock.Refused("HTTP 404 Not Found")
        return t >= self.first
    def runs(self, job, since): return [r for r in self.g.all if r["job"] == job and r["at"] >= since]
    def steps(self, id):
        self.left -= 1; self.asked += 1
        if self.left < 0: raise clock.Away("HTTP 403 rate limit")
        r = self.by[id]; end = "skipped" if not r["did"] else "success" if self.saves else r["end"]; return [("look", "success"), ("Scrape KeepTradeCut", end), ("Commit if anything changed", end)]
tmp = tempfile.mkdtemp(); n = [0]
def rep(g, when="2026-12-30T13:00", days=3, keep=None, **k):
    n[0] += 1; said = []; h = Rep(g, **k); return clock.report(h, at(when), days, root=ROOT, say=said.append, keep=keep or os.path.join(tmp, f"{n[0]}.json")), "\n".join(said), h
marks = lambda said: "".join("P" if x.startswith("PASS") else "F" for x in said.split("\n") if re.match("PASS|FAIL", x))
g, r = weeks("2026-12-24", "2026-12-31"); v, said, h = rep(g); m = [x for x in r if at("2026-12-27") <= x[2] < at("2026-12-30")]
ok(f"7. the report on three made-up days: three passes, the {len(m)} planned times the trial counts itself", v is True and marks(said) == "PPP" and f" of {len(m)} " in said and f"within 45 minutes: {sum(x[3] <= 45 for x in m)} of" in said, said[-400:])
v, said, _ = rep(weeks("2026-12-24", "2026-12-31", ticks=())[0]); ok("7. without the clock: the first two parts fail", v is False and marks(said) == "FFP", said[-300:])
gf, _ = weeks("2026-12-24", "2026-12-31", fail=lambda job, slot, k: k == 1 and job != "update-ktc"); v, said, _ = rep(gf); ok("7. every clock start failing and GitHub's late one doing the work: that is late, not on time", v is False and marks(said) == "FFP", said[-300:])
real = clock.gate; clock.gate = lambda *a: (True, ""); gt, _ = weeks("2026-12-24", "2026-12-31"); clock.gate = real; v, said, _ = rep(gt); ok("7. a gate that lets everything through: the third part fails, and says which", v is False and marks(said) == "PPF" and "DONE 2 TIMES" in said, said[-300:])
v, said, h = rep(g, first="2026-12-28"); ok("7. days before the clock's first start: refused", v is None and not marks(said) and "too early" in said and not h.asked, said)
v, said, _ = rep(g, when="2026-12-30T11:00"); ok("7. before noon UTC yesterday isn't counted yet: its late starts are still to come", said.startswith("Planned times from Sat Dec 26 to Tue Dec 29"), said[:80])
v, said, h = rep(g, first=None); ok("7. no clock file on main yet: refused", v is None and not marks(said) and "too early" in said and not h.asked, said)
def but(g, change):          # the same weeks with some runs changed; change gives None for a run that never came
    n = trial.Made.__new__(trial.Made); n.__dict__.update(g.__dict__); n.all = [y for x in g.all for y in [change(dict(x))] if y]; return n
days3 = [x for x in r if at("2026-12-27") <= x[2] < at("2026-12-30")]; line1 = lambda x, day: x["job"] == "trade-log" and x["slot"] == TL and at(f"2026-12-{day}T09:23") <= x["at"] < at(f"2026-12-{day + 1}T09:23")
v, said, _ = rep(but(g, lambda x: None if line1(x, 28) else x)); ok("7. one planned time that nobody started: the second part fails, the first still passes", v is False and marks(said) == "PFP" and "never started: 1;" in said, said[-300:])
few = {x[2] for x in days3 if x[0] in ("trade-log", "wr-model", "injury-daily")}; v, said, _ = rep(but(g, lambda x: None if x["job"] in ("trade-log", "wr-model", "injury-daily") else x)); ok(f"7. {len(few)} planned times nobody started: they count in the first part's share too", len(few) > .1 * len(days3) and v is False and marks(said) == "FFP", said[-300:])
v, said, _ = rep(but(g, lambda x: {**x, "end": "failure", "did": True} if line1(x, 28) and x["event"] == "workflow_dispatch" else {**x, "did": True} if line1(x, 28) else x), saves=True); ok("7. a run that saved and ended red, built again: all three pass, and the red one is pointed out", v is True and marks(said) == "PPP" and "saved, but ended red" in said and "Not part of the rule: 1 " in said, said[-500:])
cut = but(g, lambda x: {**x, "end": "cancelled", "did": True} if x["job"] == "update-ktc" and x["slot"] == V and x["event"] == "workflow_dispatch" and x["at"].day == 28 else x); v, said, _ = rep(cut); row = next(x for x in said.split("\n") if "update-ktc" in x and "Mon 28 11:17" in x); ok("7. the values run stopped by its time limit: its own start counts, not the late one's that found it tried", row.endswith("tried, not done") and int(row.split()[4]) < 60, row)
def odd(*a): raise RuntimeError("something nobody thought of")
two = clock.gate, clock.tried; clock.gate = clock.tried = odd; f = os.path.join(tmp, "out.txt"); had = dict(os.environ); vf = os.path.join(tmp, "v.json"); open(vf, "w").write("{}")
os.environ.update(GITHUB_OUTPUT=f, GITHUB_WORKFLOW_REF="x/y/.github/workflows/trade-log.yml@main", GITHUB_REPOSITORY="x/y", GITHUB_TOKEN="", GITHUB_RUN_ID="9", SLOT=TL); codes = [clock.main(["clock.py", "gate"]), clock.main(["clock.py", "values", vf, V])]; os.environ.clear(); os.environ.update(had); clock.gate, clock.tried = two
got = open(f).read(); ok("7. an error nobody thought of in either gate: the job runs", codes == [0, 0] and got == "go=true\nskip=false\n", (codes, got))
kept = clock.report; seen = []
for x in (True, False, None): clock.report = lambda *a, **k: x; seen.append(clock.main(["clock.py", "report"]))
clock.report = kept; ok("7. the report's exit: 0 when it passes, 1 when not, 2 when it can't say", seen == [0, 1, 2], seen)
g2 = but(g, lambda x: x); K3 = os.path.join(tmp, "again.json"); rep(g2, keep=K3); g3 = but(g, lambda x: {**x, "go": 2} if line1(x, 28) else x); _, _, h3 = rep(g3, keep=K3); ok("7. a run pressed again by “Re-run jobs” is read again, the others aren't", h3.asked == sum(line1(x, 28) for x in g.all), h3.asked)
K2 = os.path.join(tmp, "keep.json"); v, said, h = rep(g, keep=K2, limit=30); v2, said2, h2 = rep(g, keep=K2); ok("7. out of answers half way: no verdict; an hour later it goes on where it stopped", v is None and not marks(said) and "again in an hour" in said and v2 is True and 0 < h2.asked < 45, (v, v2, h.asked, h2.asked))
shutil.rmtree(tmp)

# ---------------------------------------------------------------- 8. the projections before each kickoff (Jan 2 2027)
from zoneinfo import ZoneInfo  # noqa: E402
NY = ZoneInfo("America/New_York"); mine = clock.lines("proj-refresh", ROOT); P = "proj-refresh"
def season(*kos, text=None):
    """a repo with the real workflow files and a schedule of our own"""
    d = tempfile.mkdtemp(); shutil.copytree(FLOWS, os.path.join(d, ".github", "workflows")); os.makedirs(os.path.join(d, "data"))
    open(os.path.join(d, "data", "venues.json"), "w").write(json.dumps({"cols": ["w", "home", "away", "ko", "st"], "g": [[18, "A", "B", k, "X"] for k in kos]}) if text is None else text); return d
et = lambda day, hm: D.datetime.fromisoformat(f"{day}T{hm}").replace(tzinfo=NY)
own = {f"{day} {hm}": clock.own_line(et(day, hm), mine) for day, hm in [("2026-10-11", "13:00"), ("2026-10-11", "16:05"), ("2026-10-11", "16:25"), ("2026-12-13", "13:00"), ("2026-12-13", "16:05"), ("2026-12-13", "16:25"),
       ("2026-10-11", "09:30"), ("2026-10-11", "20:20"), ("2026-12-13", "20:20"), ("2026-12-14", "20:15"), ("2026-12-10", "20:15"), ("2026-12-19", "13:00"), ("2026-12-19", "16:30"), ("2026-11-26", "13:00"), ("2026-11-27", "15:00")]}
ok("8. Sunday's 1:00, 4:05 and 4:25 games have a line of their own shortly before, on summer and winter time; no other kickoff does", list(own.values()) == [True] * 6 + [False] * 9, own)
real = clock.kickoffs(ROOT); bare_ = [k for k in real if not clock.own_line(k, mine)]
ok(f"8. this season's schedule is read ({len(real)} kickoff times, {len(bare_)} without a line of their own)", len(real) > 100 and 40 < len(bare_) < len(real) and all(k.tzinfo for k in real))
half = {x: int(off[:3]) for a_, b_, off in re.findall(r'"([^"]+)"\|"([^"]+)"\) \[ "\$off" = "([-+]\d{4})" \]', read("proj-refresh")) for x in (a_, b_)}
ok("8. the lines that only count on half of the year are the ones the job itself lets through on that half", half == clock.KICK_HALF and len(half) == 4, half)
off_ = {f"{day} {hm}": clock.own_line(et(day, hm), mine) for day, hm in [("2026-12-13", "12:00"), ("2026-12-13", "15:25"), ("2026-10-11", "14:00"), ("2026-10-11", "17:25")]}
ok("8. a game moved to where only the other half's line would be near gets its own run", not any(off_.values()), off_)
KO = "2027-01-04T01:20Z"; d = season(KO, None); name = f"kickoff {KO}"
clear = [R(P, "2027-01-03T19:30", x) for x in ("7 15 * 1,9-12 0", "41 16 * 1,9-12 0", "5 20 * 1,9-12 0", "41 15 * 1,9-12 0", "5 19 * 1,9-12 0")]; [x.update(at=at(t_), id=i) for i, (x, t_) in enumerate(zip(clear, ("2027-01-03T15:20", "2027-01-03T16:50", "2027-01-03T20:15", "2027-01-03T15:45", "2027-01-03T19:10")), 1)]
def K(when, *runs, root=d, **k): s, no, said = T(Hub(list(clear) + list(runs), **k), when, root=root); return [x for x in s if x[0] == P], no, said
ok("8. 86 minutes before: not yet; 84: started, under the kickoff's name; 21: still; 19 and after it: left alone", [K(w)[0] for w in ("2027-01-03T23:54", "2027-01-03T23:56", "2027-01-04T00:59", "2027-01-04T01:01", "2027-01-04T01:30")] == [[], [(P, name)], [(P, name)], [], []], [K(w)[0] for w in ("2027-01-03T23:54", "2027-01-03T23:56", "2027-01-04T00:59", "2027-01-04T01:01", "2027-01-04T01:30")])
N = "2027-01-04T00:25"; ran = lambda when="2027-01-03T23:58", end="success", id=60, slot=name: R(P, when, slot, end=end, id=id)
ok("8. once it has run, or while it runs, it isn't started again", K(N, ran())[0] == [] and K(N, ran(end=None))[0] == [])
work = lambda i, when="2027-01-04T00:20": R(P, when, "5 20 * 1,9-12 0", end=None, id=i)
ok("8. with the job at work on something else it is started all the same and waits; with one waiting already, the next tick looks again", K(N, work(70))[0] == [(P, name)] and K(N, work(70), work(71))[0] == [])
ok("8. one that failed is tried once more, and no more", K(N, ran(end="failure"))[0] == [(P, name)] and K(N, ran(end="failure"), ran("2027-01-04T00:20", "failure", 61))[0] == [])
ok("8. one GitHub dropped from the queue is started again", K(N, ran(end="cancelled", id=7))[0] == [(P, name)])
ok("8. another kickoff's run, or a late start of an old line, doesn't count for it", K(N, ran(slot="kickoff 2027-01-03T21:25Z"))[0] == [(P, name)] and K(N, ran(slot="", id=62) | {"event": "schedule"})[0] == [(P, name)])
s, no, said = T(Hub(), "2027-01-04T00:10", root=d); ok("8. with a line of its own still open too, the kickoff goes first", [x for x in s if x[0] == P] == [(P, name)], s)
for what, text in (("missing", ""), ("cut off", '{"cols": ["w"'), ("of another shape", '{"cols": [], "g": []}'), ("with a row cut short", '{"cols": ["w", "ko"], "g": [[18]]}'), ("with a time that isn't one", '{"cols": ["ko"], "g": [["soon"]]}')):
    b = season(text=text); [os.remove(os.path.join(b, "data", "venues.json"))] if what == "missing" else None; s, no, said = T(Hub(), "2027-01-03T16:55", root=b)
    ok(f"8. a schedule file {what}: a note, and the job's own lines start as before", (P, "7 15 * 1,9-12 0") in s and not no and "can't read the kickoffs" in said, (s, no, said)); shutil.rmtree(b)
ok("8. the job's first step lets a kickoff run through", clock.gate(Hub(clear), P, name, at(N), 99)[0] is True)
ok("8. clock.yml fetches the schedule file", "            data/venues.json\n" in read("clock"))
# the days of Dec 24 to 31 as they were, every start as late as GitHub's: how long before each kickoff did the projections begin?
g8 = trial.Made(at("2026-12-24"), at("2026-12-31"), late, root=ROOT).play(); due8 = [k for k in bare_ if at("2026-12-24") <= k < at("2026-12-31")]; first = {k: [x for x in g8.all if x["job"] == P and x["slot"] == clock.before_kickoff(k)] for k in due8}
mins = [round((k - v[0]["at"]).total_seconds() / 60) for k, v in first.items() if v]; ok(f"8. played on the made-up GitHub, {len(due8)} kickoffs: the projections began {min(mins or [0])} to {max(mins or [0])} minutes before each, once", len(due8) > 4 and len(mins) == len(due8) and min(mins) >= 20 and max(mins) <= 85 and all(len(v) == 1 for v in first.values()), {str(k): [str(x["at"]) for x in v] for k, v in first.items()})
said = []; clock.kick_report(Hub([R(P, "2027-01-03T23:58", name, id=60)]), at("2027-01-01"), at("2027-01-05"), d, said.append); ok("8. the report says how long before it began", "82 minutes before (success)" in said[-1], said)
said = []; clock.kick_report(Hub(), at("2027-01-01"), at("2027-01-05"), d, said.append); ok("8. and when it never did", "never started" in said[-1], said); shutil.rmtree(d)

print(f"\n## The clock: {sum(res)} of {len(res)} passed")
sys.exit(0 if all(res) else 1)
