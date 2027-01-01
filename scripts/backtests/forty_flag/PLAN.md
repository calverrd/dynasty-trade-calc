# J108: the running backs' "no Combine forty", held against a second file

Filed Dec 31 2026 with its code, before the run. Part of holding every input of the 2.0 models against a second source (the owner, Dec 30: "There are a lot of things that I don't know of they are actually accurate"). J107 did the receivers' short career.

**What the flag says.** A Day 3 back with no Combine forty hits less often (NUMBERS N54). The forties come from nflverse's Combine file.

**What the second file says** (the Combine and pro-day sheets kept in the public player-id project's archive; classes 2011-2019, all it covers; 201 drafted backs):
- **Five fullbacks ran at the Combine and are flagged as if they hadn't.** Known since Dec 17; the January rebuild already mends them (JANUARY_PLAN step 5).
- **New: eight Day 3 backs have no Combine time in the second file.** For four (Taiwan Jones, Powell, Ware, Grice) the site's time is the second file's pro-day time, to the hundredth. Edwin Baker's is another number than his pro-day one; Lattimore, Thompson and Booker have no time at all in the second file. The site says all eight ran at the Combine. They're named in lab.py. In a new class the file has only Combine times when the odds are made, so for them the flag would say "no forty".
- After 2019 there is no second file, so 2020-2023 stay as they are.

## The rule
As in J107, a mistake to mend, so the burden is turned round. Mend all thirteen unless that makes the odds worse: log loss on the classes of 2011-2023, each held out, best two seasons of Years 1-3, may not rise by more than 0.0010 (N311) over the nine marks (4 to 20) or at 14+. If it does, only the fullbacks are mended, and the flag is called "no forty on file".
One look at running backs. Nothing else is swapped.

## Already seen
I know the careers of these thirteen in outline: none was a 14-point back in his first three years, so at 14+ the pro-day eight can only help and the fullbacks can only hurt. The run asks how the two weigh against each other over every mark, and it can hardly fail by much. It is a guard, not a discovery.
The flag itself was chosen on these classes. No result of 2024-2026 is read (the run stops if one is there).

## Where I'd look hardest for my own error
1. The second file could itself lack a Combine time. For four of the eight the site's number equals the pro-day number, which settles those. Baker, Lattimore, Thompson and Booker rest on the second file's blank.
2. Thirteen men out of 283. Any difference will be small.

## Result (Dec 31 2026, once, commit 17fb34e4; out/lab.txt)
283 drafted backs of 2011-2023, each class held out, best two seasons of Years 1-3; log loss, right flags less the site's, full-sample point differences; the bracket is the 90% range over 20,000 redraws of whole classes.

| | Difference |
|---|---|
| Every mark, 4 to 20 (0.3342 today) | -0.0001 [-0.0032, +0.0029], better in 8 of 13 classes |
| 14+ (0.2744 today) | -0.0016 |
| Forward in time, 2016-2023, every mark | +0.0003 |

**Mend all thirteen, in January's rebuild. It changes next to nothing:** the 54 Day 3 backs of 2024-2027 move by half a point at most. The flag holds up with the right men under it.
- The eight with a pro-day time: none came to 8 points; the site said 31%, the right flag says 10%.
- The five fullbacks: none came to 8 either; the site said 7%, the right flag says 26%. So the wrong flag happened to be kind to them. A fullback isn't a running back for this purpose, and the January list already has "drop fullbacks" to try (NOTES F5).

**January** (JANUARY_PLAN.md step 5): the thirteen names go into the rebuild beside the fix for the fullbacks, as an override list, since nflverse's file can't tell a pro-day time from a Combine one.
