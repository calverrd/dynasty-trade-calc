# The clock: scheduled jobs on time

Filed Dec 30 2026 with the code, before it has run on GitHub. The owner asked for it that day ("Yes. Work on things in that order": the late jobs first).

## The problem
GitHub starts a job's cron line when it gets to it. Until Dec 23 2026 that was 24 to 60 minutes late here. Since Dec 24 most lines come 4 to 11 hours late:
the morning values (planned 5:17 am Central) arrive around midday, Tuesday night's prediction log on Wednesday morning, both of Sunday Dec 27's prop logs after the early games had begun.
Others report the same across GitHub since late in 2026 (its own forum, threads 215438 and 215300); GitHub has given no cause and no date. Nothing in this repo brought it about: the
cron lines of update-ktc.yml, trade-log.yml and wr-model.yml hadn't changed since Dec 10 or earlier.

What our own runs show (GitHub's public list, planned times from Dec 24 to Dec 30, 45 starts of the late jobs):
- Every line got its start each day; none was dropped. The delay was 0.6 to 10.8 hours, 6.5 in the middle.
- Lines planned hours apart began hours apart. They were not all served together.
- A line with many planned times (the news: every 15 minutes) got about one start per six hours, not one for each.

So a job started by many separate lines, spread over the day, should wake up often, even with each line hours late.

## What it does
`clock.yml` has 48 lines, one for each half hour of the day. Each start runs `clock.py tick`, which reads the jobs' own cron lines and presses "Run workflow" (GitHub starts that within
seconds) for each job whose planned time has passed and which hasn't begun since. The cron line goes along in a box called `slot`, and into the run's title in [brackets].

- **The jobs keep their own cron lines.** If the clock stops or is switched off, everything goes on as today, late. When a job's own late start comes for work that is done, its first
  step (`clock.py gate`) ends it in seconds. When the first try failed, that late start does the work again: a free second try.
- `update-ktc.yml` has its own gate instead: it skips when the values were saved since the last 11:17. `news.yml` has none: a second look costs a few seconds.
- A gate that can't get an answer lets the job run. A tick that can't get an answer about one job goes on with the next, and the next tick tries again.
- If GitHub ever stopped showing the titles, a job would be pressed three times at the most, and the clock's run would go red.
- One start a job and tick, the oldest planned time first, and none while that job is at work.
- A planned time more than six hours old is left to the job's own line (picked by hand: well over the longest wait between two ticks below).
- `fetch-fc-cache.mjs` now keeps a file asked for less than three hours ago, so no way of starting the job can break FantasyCalc's term.
- Left out, because a late start costs them nothing: site-checks, backup, snapshot-class, build-predraft-data.

## Tried on the measured delays, before the first run
`python3 scripts/clock/trial.py` runs `clock.py`'s own code on a made-up GitHub: each made-up line gets a delay between those of our two nearest late lines (`delays.json`). Dec 24 to 30, the 71 planned
times of every job but the news:

| Lines a day | Between two ticks, middle / longest | A job starts late by, middle / 9 in 10 within / most |
|---|---|---|
| none (as it is) | | 364 / 474 / 646 minutes |
| 24 | 59 / 126 minutes | 27 / 58 / 110 |
| **48** | 30 / 63 | 14 / 27 / 47 |
| 96 | 15 / 31 | 7 / 17 / 23 |

48 it is: 96 saves about seven minutes in the middle and doubles the load. This is a guess built on delays between neighbouring lines. What it can't show is whether GitHub treats 48 lines of one
file as it treats one or two; that is what the first days are for. The made-up GitHub also makes the jobs that were on time (stats-refresh, weather-shadow, ecrlog) late, so its first row is worse than the week was.

## Pass rule
`python3 scripts/clock/clock.py report 3`, after the first three full days (UTC) with the clock on main. Every planned time of the jobs in `JOBS` except the news counts. It passes when
1. at least 90% started within 45 minutes of the planned time, and
2. none started more than 90 minutes late or never, and
3. no planned time's work was done twice (two runs for it that both ended well and both did the work; a run its gate ended doesn't count).

45 minutes: the tightest job that matters is Sunday's 11:41 am Eastern projections run, which takes about ten minutes and has to be in before the 1 pm games.

**If 1 or 2 fails** the clock stays, since it makes nothing later than it is, and an outside timer presses the clock's own button every 15 minutes: one key that can only start this repo's jobs, made by the
owner. The table of what to start stays here. **If 3 fails** it is a bug in the gate: fix it, and count three new days.

## Results
None yet.
