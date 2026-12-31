# J101: which free agent helps your team? (written Dec 31 2026, STOPPED at its trial: the real run isn't worth a look)

**The answer the trial gives:** in made-up 12-team leagues with dynasty-sized rosters, the order of the free agent list hardly touches your lineup, whichever order it is. With 3 points a game PLANTED on every free man at a spot where the team is short, the boost still
adds only +0.009 lineup points a week [98.3% +0.000, +0.018]. With each choice made for another, random team it is +0.003. A free man would start for 30% of teams, and mostly as a fill-in. So no real result could justify the boost or make it harmful: it is a matter of a hundredth of a point.
**What follows:** nothing is run and no look is used. The simplest order wins: in January the x1.25 comes out of the order and the words "Fills X need" stay as a fact, if the owner says yes. Look at it again only for leagues with short benches, where free men start more often.
The design below is kept so nobody builds it twice.

Owner, Dec 30 2026: "There are a lot of things that I don't know of they are actually accurate." The accuracy list found one it couldn't settle. Scout's contender list lifts a free agent by a quarter when you're weak at his position ("Fills X need", x1.25, NUMBERS N148, no source).
J100 found that the men it lifts score about a point a game less than the ones they push out. An early read then showed that any boost costs nearly that (0.8 by lot), so the real question wasn't asked: **is a man who scores less, at the spot where you're thin, worth more to your team?**
This asks it, together with the last open part of R61 ("with 'Starts for you' against plain value").

## The three orders
All three start from the page's own usage number: expected points a game, times games over games plus one, from the live page's code after each week (J100's rows).
- **page:** that number.
- **boost:** times 1.25 at your weak positions, by the page's rule: your two weakest by everything you own there, if they rank in the league's bottom third.
- **lineup:** by what he adds to your best lineup today, ties by the page's number. This is "Starts for you" used as an order. One form; no other is tried.

## The leagues
J98's made-up 12-team leagues with real players' real points: summers 2015-2023 (nine; startup prices begin in 2015 and the leagues end in 2023, both data limits), three kinds of lineup and scoring, six leagues of each a summer, 162 in all, uneven teams (head start 0.9, matched there to real leagues).
The page after Weeks 4 to 13. A free agent is on no roster, plays RB, WR or TE, has expected points, hasn't missed his team's last two games, and isn't among the top 60 RB, 72 WR or 24 TE by points so far (someone would have him). Quarterbacks are left out as in J100; a team short at QB still uses up one of its two weak spots, as on the page.

## The measure
Add one of the first three men on the list, alone, and play the next four weeks: your lineup is set each week by what was known before it (a rostered man's September rank counts for four games beside what he has done; the free man by the page's number that week), men who don't play sit. The gain is lineup points a week with him less without him, averaged over the three men.
A man who never starts for you adds 0, and one you start by mistake costs you.

## Looks (3, sharing 5%: 98.3% ranges, seasons as the unit, t range)
| Look | Asked of | Passes if |
|---|---|---|
| 1. Boost against page | teams that are short at RB, WR or TE | the range is above 0 and 7 of 9 seasons |
| 2. Lineup against page | all teams | same |
| 3. Lineup against boost | teams that are short | same |

**What follows** (January, for the owner to say yes to; nothing changes on the site from this file):
- 1 passes: the boost stays, with this as its source. The wrong way or not shown: the boost comes out of the order and the chip stays as a plain fact.
- 2 passes: contenders' free agents go in order of what they add to the lineup, page number behind it. If not: "Starts for you" stays a tag.
- 3 only says which of the two does the job better.

It counts among the waiver data's looks for **2027** (2026's eight are used), so the code refuses to run before January 1. 2024 and later seasons aren't read.

## What it can see (`--deal`, `--plant`; nothing real printed)
`out/trials.txt`. Choices made for another team: look 1 +0.003 [-0.001, +0.007], look 2 +0.002 [-0.001, +0.004], look 3 -0.001: none passes, as it should be. Planted +3 a game at the short spots: look 1 +0.009 [+0.000, +0.018], 7 of 9: found, and too small to matter.

## Hand-set numbers (judgement unless said; none on the site)
First 3 men; next 4 weeks; Weeks 4-13; 4 games for the September rank and head start 0.9 (J98's); the free agent lines (J100's); 7 of 9 seasons (three quarters).

## Where I'd look hardest for my own error
1. **The leagues are frozen:** nobody else adds or drops anyone, so by Week 10 the free agents may be better than real ones, and teams thinner. The top 60 / 72 / 24 line is there for that, and it is a stand-in.
2. **Weak by August prices.** The page uses today's; past ones weren't kept. A team that got hurt since isn't "short" here, but its lineup order sees it.
3. **FantasyCalc's this-season values aren't in it.** The page puts men who have one first, by it. Those are few among free agents this deep, but they are the top of the real list.
4. **The lineup order ties at 0 for most men,** so it is the page's order for teams with no hole. The look is over all teams on purpose; the printout has the short ones apart.
5. **Nine seasons, one set of players each.** 162 leagues are not 162 answers.
