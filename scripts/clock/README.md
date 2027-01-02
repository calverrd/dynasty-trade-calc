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
- `update-ktc.yml` has its own gate instead: it skips when the values were saved since the last 11:17, and when the same cron line has been tried since its planned time, however that ended.
  So a day has two tries at the values, as before the clock, also when KeepTradeCut fails (Fable: without the second part it was four). `news.yml` has none: a second look costs a few seconds.
- A gate that can't get an answer, or gets half of one or a strange one, lets the job run. A tick that can't get an answer about one job goes on with the next, and the next tick tries again.
- If GitHub ever stopped showing the titles, a job would be pressed three times at the most, and the clock's run would go red. A person's
  own starts of a job don't count towards the three.
- One start a job and tick, the oldest planned time first, and none while that job is at work. Known: on a winter Sunday the 15:41 projections line has nothing to do and the 16:41 one is real;
  should both be due at one tick (over an hour between two ticks), the real one waits for the next.
- Known: GitHub keeps one run at work and one waiting, and drops the waiting one when a third comes. Each line makes two runs now, so a manual or push run that waits behind the clock's own
  can be dropped by GitHub's late start of the same job. It needs all three within minutes; press it again then.
- Known: "Re-run jobs" on a failed run of the values job is stopped by its gate once GitHub's late start of the same line has come and gone. "Run workflow" always goes.
- A job that ends red after saving its work (stats-refresh with a game missing) is built once more by GitHub's late start: the same build a manual run makes, with the game perhaps there by then.
- A planned time more than six hours old is left to the job's own line (picked by hand: well over the longest wait between two ticks below).
- `fetch-fc-cache.mjs` now keeps a file asked for less than three hours ago (FantasyCalc's term), whatever starts the job. It knows that from what the earlier run saved. A run that hits its
  15-minute limit, or whose three pushes all fail, saves nothing; the next try is then the other line's, planned 4 hours 26 minutes later. (GitHub calls a run stopped by its limit "cancelled", like
  one it dropped from the queue; the clock tells them apart by whether any step ran.)
- Left out, because a late start costs them nothing: site-checks, backup, snapshot-class, build-predraft-data.

## Before each kickoff (Jan 2 2027)
The owner: "Work on game day projections refresh". Sunday's 1:00, 4:05 and 4:25 games have a projections run after the inactive lists; the others (night games, Saturdays, holidays, games abroad: 71 of
this season's 122 kickoff times) had the last run's, often from that morning: 11 hours old on a Monday or Thursday night. Each tick now also reads the schedule (`data/venues.json`) and starts `proj-refresh` from 85 to 20 minutes before such a kickoff, under
the title [kickoff <time>]. It is the same run as any other: nothing about how a number is made changes, and teams that have kicked off keep the number they had.

- No cron line of its own: a moved game moves its run. GitHub's late start can't stand in for it, so a run that fails is pressed once more. If the clock is off, the earlier number stays, as before.
- It goes before the job's other lines when both are due. A schedule file that can't be read gives a note, and everything else starts as usual.
- If the projections are at work on something else, a kickoff's run is started all the same and waits for them; with one waiting already, the next tick looks again. The next tick alone could come too late.
- A line of the job that is skipped on this half of the year (`KICK_HALF`) does for no kickoff. None of 2026's games needed this; a Sunday game moved to noon would have (both from Gemini Neon's read, Jan 2).
- `clock.py report` says how long before each kickoff its run began, outside the pass rule.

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
file as it treats one or two; that is what the first days are for. The made-up GitHub also makes the jobs that were on time (stats-refresh, weather-shadow and the experts' log that ran until Jan 1 2027) late, so its first row is worse than the week was.

## Pass rule
`python3 scripts/clock/clock.py report 3`, twelve hours or more after the first three full days (UTC) with the clock on main; it refuses days the clock wasn't there for, and prints pass or fail for
each part. Every planned time of the jobs in `JOBS` except the news counts, by the start of the first run that did the work (its commit step ended well; for the values, the read too: `DONE`), so a
clock start that fails and is made good hours later counts as hours late. Where no run did the work, because there was nothing to do or the job itself failed, the first start counts. It passes when
1. at least 90% started within 45 minutes of the planned time, and
2. none started more than 90 minutes late or never, and
3. no planned time's work was done again after a run had already done it and ended well.

A run that saves its files but ends red (stats-refresh with a game missing, or the page's log failing before its commit) counts as a start on time, since a clock can only start things, and its second
build by GitHub's late start isn't a fail of part 3: that is meant. The report counts such runs on a line of its own, so a pass can't hide them.

45 minutes: the tightest job that matters is Sunday's 11:41 am Eastern projections run, which takes about ten minutes and has to be in before the 1 pm games.

**If 1 or 2 fails** the clock stays, unless the jobs' own starts have become later or fewer than before it (whether 48 more lines slow the others isn't known), and an outside timer presses the clock's own button every 15 minutes: one key that can only start this repo's jobs, made by the
owner. The table of what to start stays here. **If 3 fails**, look at the second run's gate first. When it says "couldn't look", GitHub didn't answer it and it was right to let the job run. Otherwise it is a bug in the gate: fix it, and count three new days.

## Results
None yet.
