#!/usr/bin/env python3
"""A made-up GitHub for the clock: runs clock.py's own tick and gate against cron lines that start as late as ours did.

    python3 scripts/clock/trial.py            the table in README.md

delays.json holds the 45 delays. A line planned between two of those gets a delay between theirs; before the first and after the last, the nearest one's.
The real rules it copies: one run of a job at a time, one waiting, and a waiting one is dropped when a third comes.
"""
import datetime as D
import heapq
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clock  # noqa: E402

UTC = D.timezone.utc
MIN = D.timedelta(minutes=1)
HALF = (7, 37)
# minutes a run takes, the longest seen from Dec 24 to 30 (GitHub's list); the news: the middle one, its longest is a two-hour stay
TAKES = {"trade-log": 25, "update-ktc": 5, "wr-model": 2, "stats-refresh": 10, "proj-refresh": 6, "propslog": 1, "ecrlog": 1, "weather-shadow": 5,
         "pred-log": 3, "injury-daily": 1, "news": 15, "rookie-adp": 12,
         "redraft-data": 5, "redraft-refresh": 1, "redraft-snapshot": 1}      # (Dec 31) the redraft site's own runs at its old address, the longest of 28


def measured():
    with open(os.path.join(HERE, "delays.json"), encoding="utf-8") as fh:
        rows = json.load(fh)["rows"]
    pts = [(D.datetime.fromisoformat(t.replace("Z", "+00:00")), m) for t, m, _ in rows]

    def late(t):
        before, after = [p for p in pts if p[0] <= t], [p for p in pts if p[0] > t]
        if not before or not after:
            return D.timedelta(minutes=(after[0] if after else before[-1])[1])
        (t0, d0), (t1, d1) = before[-1], after[0]
        return D.timedelta(minutes=d0 + (d1 - d0) * ((t - t0) / (t1 - t0)))
    return late


class Made:
    """GitHub, as far as the clock sees it"""
    def __init__(self, a, b, late, ticks=HALF, own=True, fail=lambda job, slot, n: False, down=lambda now: False, root=clock.ROOT):
        self.now, self.end, self.fail, self.down, self.root = a, b, fail, down, root
        self.all, self.queue, self.n, self.busy, self.waiting, self.ticks, self.values = [], [], 0, {}, {}, [], None
        for h in range(-24, int((b - a).total_seconds() / 3600) + 1):     # a day before too: its late starts come inside the window
            for m in ticks:
                t = a + D.timedelta(hours=h, minutes=m)
                self.put(t + late(t), "tick", None)
        if own:
            for job in clock.JOBS:
                for line in clock.lines(job, root):
                    times = clock.fires(line, a - D.timedelta(hours=24), b)
                    if job == "news":                   # a line with many planned times got one start per six hours
                        times = times[::24]
                    for t in times:
                        self.put(t + late(t), "own", (job, line))

    def put(self, at, kind, what):
        self.n += 1
        heapq.heappush(self.queue, (at, self.n, kind, what))

    # what clock.py asks of GitHub
    def runs(self, job, since):
        if self.down(self.now):
            raise clock.Away("made-up: no answer")
        return [dict(r) for r in self.all if r["job"] == job and r["at"] >= since]

    def start(self, job, slot):
        self.create(job, slot, "workflow_dispatch")

    def steps(self, id):
        r = next(r for r in self.all if r["id"] == id)
        end = r["end"] if r["did"] else "skipped"
        return [("look", "success"), ("Scrape KeepTradeCut", end), ("Commit if anything changed", end)] if r["from_"] else []

    # one run at a time, one waiting
    def create(self, job, slot, event):
        self.n += 1
        r = dict(id=self.n, job=job, at=self.now, slot=slot, event=event, over=False, end=None, did=False, from_=None)
        self.all.append(r)
        if job in self.busy:
            if job in self.waiting:
                self.waiting[job].update(over=True, end="cancelled")
            self.waiting[job] = r
        else:
            self.begin(r)

    def begin(self, r):
        self.busy[r["job"]] = r
        r["from_"] = self.now
        if r["job"] == "update-ktc":            # its own gate, on the values' time
            t = clock.last("17 11 * * *", self.now, clock.DAY)
            go = not (r["slot"] and self.values and self.values >= t)
            if go and r["slot"]:
                try:
                    go = not clock.tried(self, r["job"], r["slot"], self.now, r["id"])[0]
                except clock.Away:
                    pass
        elif r["job"] == "news":
            go = True
        else:
            try:
                go = clock.gate(self, r["job"], r["slot"], self.now, r["id"])[0]
            except clock.Away:
                go = True
        r["did"] = go
        tries = sum(x["did"] and x["slot"] == r["slot"] and x["job"] == r["job"] for x in self.all)
        bad = go and self.fail(r["job"], r["slot"], tries)      # True, or how GitHub calls the end ("cancelled": the time limit)
        r["will"] = bad if isinstance(bad, str) else "failure" if bad else "success"
        self.put(self.now + (TAKES[r["job"]] * MIN if go else MIN / 4), "over", r)

    def play(self):
        while self.queue and self.queue[0][0] < self.end:
            self.now, _, kind, what = heapq.heappop(self.queue)
            if kind == "tick":
                self.ticks.append(self.now)
                clock.tick(self, self.now, root=self.root, say=lambda _: None)
            elif kind == "own":
                self.create(what[0], what[1], "schedule")
            else:
                what.update(over=True, end=what["will"])
                if what["job"] == "update-ktc" and what["did"] and what["end"] == "success":
                    self.values = self.now
                del self.busy[what["job"]]
                if what["job"] in self.waiting:
                    self.begin(self.waiting.pop(what["job"]))
        return self

    def planned(self, a, b, jobs):
        """[(job, line, planned, minutes to the first start or None, times its work was done)]"""
        out = []
        for job in jobs:
            for line in clock.lines(job, self.root):
                times = clock.fires(line, a, b + D.timedelta(days=8))
                for t, nxt in zip(times, times[1:] + [b + D.timedelta(days=9)]):
                    if t < b:
                        mine = [r for r in self.all if r["job"] == job and r["slot"] == line and t <= r["at"] < nxt]
                        out.append((job, line, t, (mine[0]["at"] - t).total_seconds() / 60 if mine else None, sum(r["did"] and r["end"] == "success" for r in mine)))
        return out


def spread(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2], xs[min(len(xs) - 1, int(len(xs) * .9))], xs[-1]


DAILY = ["update-ktc", "trade-log", "wr-model", "injury-daily"]


def main():
    a, b = D.datetime(2026, 12, 24, tzinfo=UTC), D.datetime(2026, 12, 31, tzinfo=UTC)
    late = measured()
    for name, ticks in (("no clock", ()), ("24 lines", (7,)), ("48 lines", HALF), ("96 lines", (7, 22, 37, 52))):
        g = Made(a, b + D.timedelta(days=1), late, ticks).play()
        for what, jobs in (("the daily jobs", DAILY), ("every job but the news", [j for j in clock.JOBS if j != "news"])):
            rows = g.planned(a, b, jobs)
            m = [r[3] for r in rows if r[3] is not None]
            mid, nine, most = spread(m)
            t = [x for x in g.ticks if a <= x < b]
            gap = spread([(y - x).total_seconds() / 60 for x, y in zip(t, t[1:])]) if t else (0, 0, 0)
            print(f"{name}, {what}: {len(rows)} planned times Dec 24 to 30, {len(rows) - len(m)} never started; minutes late: middle {mid:.0f}, 9 in 10 within {nine:.0f}, most {most:.0f}; "
                  f"between two ticks: middle {gap[0]:.0f}, longest {gap[2]:.0f}")


if __name__ == "__main__":
    main()
