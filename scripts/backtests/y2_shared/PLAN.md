# One fit for all four positions in the Year 2-3 update: its January gate (DRAFT, Dec 24 2026)

Status: **draft from Fable's review of the Dec 24 day (D24-08 to D24-11). Not filed.** It is filed when this plan and the code that scores it go up in one commit, before any run (CLAUDE.md rule 10) and before Week 18 ends. Nothing here has been run and nothing live changes.

## Why it gets a gate
dec24_day PLAN.md part S: 2011-2023, each class held out, 0.1628 -> 0.1559, -0.0069 [97.5% -0.0100, -0.0033], 12 of 13 classes, all three parts. **By its own rule it did not pass** (a shuffled run passed too), and it is recorded as that. Fable's read: when there is nothing to learn, one steady
fit beats four jumpy ones, so a plain shuffle can't clear or fail a shared form. Good enough for a gate, not to ship without one.

**The size to expect:** WR and RB about -0.003 each. TE (-0.020) and QB (-0.013) carry most of the total on 202 of 739 players; without TE it's -0.0042; one player is a seventh of it. TE was never in the development classes. On 1999-2010 the next-season half is backed (-0.0114); the this-season
half isn't (-0.0015, range through 0).

**Dec 28 (the 2011 floor; CLAUDE.md rule 5, JANUARY_PROCESS section 13):** the 1999-2010 figures above come from before the floor and no longer count for or against this form. Step 6's "as the half with older classes behind it" loses its reason; it needs another, or to go, before this is filed. Gate 1 keeps part S's pair "unchanged", and that pair was picked inside 1999-2010 (dec24_day part S), so the form's choice needs a new reason too.

## The gate
1. **Form:** part S's pair, unchanged (this season: today's fits and one shared fit at strength 1.0, averaged in log-odds; next season: one shared fit at 0.3). Both sides are refit on classes 2011-2023. The baseline is today's form refit that way, not the live file: the live file's this-season half has
   already learned from the 2024 class's 2025 season.
2. **Order:** after M's gate and tripwire (JANUARY_PROCESS section 3, step 4), on whichever end-of-rookie-year odds are live by then. Those odds are an input here, and the shared fit has only been tried on today's.
3. **A re-check on 2011-2023 with that input, once:** the gain still below 0 with its 95% range. If not, stop.
4. **A leak check that suits a shared form:** on ten shuffles, neither form may beat quoting each position's own hit rate. A leak fails that; a steadier fit doesn't.
5. **Tripwire:** the 2024 class, all three parts, once. Stop if it is worse by 0.005 or more. Anything else goes on, and **a win proves nothing**: a single class comes out better 92% of the time on real results and 68% on shuffled ones (part Z).
   A loss that size would come about 1 time in 20 if the gain is what it looked like and 1 in 4 if the two are level, so this catches a disaster and little else.
6. **If the tripwire trips on this-season rows only,** the next-season half may go on alone, as the half with older classes behind it. Said now, not after the look.
7. **A running record:** if it goes live, both forms' odds are kept for every class from 2024 on. Go back if the shared form falls behind with its range above 0. That's about 60 players a year and the only thing that will ever confirm it.

## Printed beside, not part of the rule
By position and part; hits and misses apart (does it order players better, or only sit lower?); how far the odds move (middle and largest); the 2025 class's Year 2 this-season rows, which finish at Week 18 too.

## To settle in writing before it's filed
- **QBs who sat as rookies** were left out of part S on both sides, and the shared table has no column for them. Proposed: they keep today's QB fit.
- **The label:** part S's target is a hit in Year 2 or 3. If January's label switch changes what this update aims at, the re-check in 3 runs on the new one.
- **Who reads it first:** Fable, then the owner (JANUARY_PROCESS section 3).
