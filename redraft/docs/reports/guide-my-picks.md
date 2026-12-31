# The draft guide: My picks and the one-page sheet (December 30, 2026)

Built with its tests, not on a page yet. `assets/js/engines/plan.js`; tests `tests/engines/check_plan.mjs`.

**My picks.** Give it your spot in a snake draft. For each round it lists who should be there at your pick, with the chance he lasts to it and to your next one; targets to take if they slip to you; targets worth this pick who can wait; how many more targets there are; avoids to leave to someone else; and the points a week you give up at each position by waiting.
Nothing in it is a new call. The chances are `availability.js`'s race (tested on real drafts), targets and avoids are the board's own lists, and what waiting costs is the Draft tab's `waitCost`.

**It isn't a script.** Eleven set plans were played out over 15 seasons (`data/preseason_model.json`, `plans`). None was clearly better than taking the best man left: in a 12-team PPR league the best of them, one back in round 1 and no more until round 6, gained 0.68 points a week with a standard error of 0.70. The page has to say so.
From round 11 the list goes by draft price, because no way of picking late names has beaten it (four tried).

**The sheet.** 150 names in a 12-team league, by position in our order, with the pick each usually goes at, a mark for targets and avoids that doesn't lean on colour, a line where a new tier starts, and a box for each of your picks. It fits one letter page.

## Numbers set by hand

None has a source. They choose who gets a line and move no call, order or chance.

| Number | Value | What it does |
|---|---|---|
| `there` | 50% | the chance to last to your pick that puts a man on the list |
| `waits` | 70% | likely enough to be there next time that he can wait |
| `slips` | 10% | the least chance at which a target is named as one who might slip |
| `turn` | 3 picks | your next pick is this close: nobody has to wait, and waiting has no price |
| `rows`, `perPos` | 5, 2 | names in a round, and at one position (a target is never left off for his position) |
| `least` | 3 | with fewer than this, the best of those who can wait come back in |
| `few` | 3 | names in each of the three short lines |
| `SHEET` | QB 18, RB 54, WR 60, TE 18 | names on the sheet in a 12-team league, scaled to the league |

Two more limits use the league's size: nobody is listed, or named as one who can wait, more than a round before our own price, and an avoid is named only within a round of your pick.

## Not known

- Whether a drafter who follows the list does better. It hasn't been played out as a plan, and the page doesn't say it would.
- The chances are for a room that drafts by the usual prices. In your own room they are only a guide, and once the draft starts the Draft tab's live chances are the ones to read.
- Kickers and defenses aren't in the race here, so late chances are a little low.

## What the page has to do

- Show a man's injury tag beside his name (`r.inj`); the engine doesn't leave him out.
- Say "and 2 more targets" when `more` is above zero.

## The page (December 30, `assets/js/views/guide.js`)

The Pre-Season tab opens on the guide; "Full board" beside it is the old view, and the choice is remembered. Seven parts: Targets, Avoids, Late round, Positions, My picks, What changed, Print.

- **Each man** has his price, our price, the chance his kind of call has come true, one line of why, his injury tag and his bye. Kept players leave every list in a keeper league.
- **Positions** says what each part of the draft has bought at that position since 2011 (`data/preseason/positions.json`, copied out of two filed runs by `export.py` in the dynasty repo; nothing typed in).
- **My picks** asks for your spot and shows who should be there at each pick. "Two more targets" when there are more than the page lists.
- **What changed** reads the dated weekly editions. The first one is due July 17, 2027; until then the page shows the 2026 look-back with how each call did.
- **Print** is one page: the board by position with the calls marked.
- The words, the odds and the order all come from the engines. The page works nothing out.

Checked: `tests/site/check_guide_page.mjs` (201 checks in four parts; phone, desktop, dark, light, keeper league, 2026 look-back, missing files), and twelve faults put in by hand were all caught. The full board's own checks pass (212, 94, 254), and the season walk-through 17,365 with 3 failures of one older check ("a starter on IR: says since when") that fails the same way without this page.

**December 31, the shorter page.** Shown the first version beside it on a phone, the owner: "Yes. I like the compressed shorter version." Targets, Avoids and Late round are one line a player (where he goes, where he's worth taking, a bar and his odds; the reasons open under him). My picks: rounds 1 to 3 are open, the others are one line that names up to three men, targets first. Three rounds and three names are display choices. No number, list or order changed. The checks are 218 now (60, 55, 29, 74).

Not checked by a second model yet.

## First check (Fable, December 30, stopped on its usage limit before a verdict)

Its notes held three faults the 37 tests let through: the late list starting a round late, men out for the season counted in what waiting costs, and slips read at the wrong pick. There are 47 tests now, and all three are caught, with ten others put in by hand.
Mended from the same notes: a spot that isn't a whole number gives nothing; at picks 12 and 13 nobody picks in between, so both show the same chances; a target isn't dropped by the two-a-position limit (pick 1 left out a target who was sure to be there); "can wait" no longer names men priced several rounds later. It still needs its verdict.

## Where I'd look hardest for my own error

The chance at your next pick is read before the draft starts, so it doesn't know whom you or anyone else took in between. Your own pick counts like anybody's (the man you take would mostly have gone by then), apart from two picks in a row.
