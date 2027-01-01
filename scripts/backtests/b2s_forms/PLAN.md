# J130: a closer projected best two seasons (Prospects 2.0)

The owner, Dec 31 2026, told that the projection usually misses by 3.2 points at receiver, 3.7 at running back, 2.6 at tight end and 5.1 at quarterback: "We should probably figure out a way to optimize that."

Filed with its code before any real result is scored. Classes 2011 to 2023, each held out; 13 classes, 1,019 players (QB 150, RB 272, WR 414, TE 183). The class of 2024 on is not read.
Result = his best two seasons of Years 1 to 3 averaged (a quarterback's best one; 7+ games, a shorter season 0; tight ends 1.5 a catch), as on the page.

**What is known already.** New inputs have been tried many times (REGISTER: the analysts' recipes, August prices, college conference and more); none helped, and this lab adds none. The checker's recount tonight found that of 62 quarterbacks projected between 3 and 11, 42 never had a
season that counts and the rest averaged 16.5. So at quarterback the number is an average of two different things, and few men land on it. That was seen before this was written; it is why quarterbacks have a look of their own.

**The idea.** The page has two models: the odds at each mark, and a straight line for the projected points, on other inputs. Ask the odds at every mark from "has a season at all" to 30 points instead of six, and the projection can be read off the same curve: his average, the middle (half the time more,
half less, which is how the Rookies tab's projection is made, N191), his chance to play, his points if he does, and where the middle half of the outcomes lie. Same inputs and strengths as the odds on the page (`live_on_b2s.odds`), nothing tuned. A mark fewer than three men of the fit reached counts as never reached.

## Two looks, and what passes

Error as a share of today's, each position counting the same where there is more than one; ranges 97.5% (two looks), from redrawing whole classes 20,000 times.

1. **The middle, all four positions.** Passes if the miss in points is lower with the whole range below 0, no position is more than 2% worse, and it is better in 8 of 13 classes.
2. **Quarterbacks, two numbers in place of one: the chance to play, and points if he does.** Scored as a whole spread of outcomes (the distance from what happened, in points) against today's number with its own usual misses around it. Same rule.

Report only, no verdict: the average read off the odds against today's line, in squared error. In a made-up world where the odds are exactly right it is only 1.3% closer and passes 2 times in 12, so a test of it couldn't say anything. The printout also has the miss by position, how much of it comes from men
who never had a season, whether the chance to play came true, and how often the result was inside the middle half.

**What follows.** Nothing goes live before the 2.0 switch, and the owner sees a picture first. If 1 passes, the projection on the new Prospects cards becomes the middle, made the way the Rookies tab makes it. If 2 passes, quarterbacks' cards say his chance to play and his points if he does. If neither does, the page keeps its number and says how far
off it usually is. The order of the page doesn't move either way: it goes by the odds.

Hand-set: 2% and 8 of 13 (the register's usual guards), three men a mark, marks to 30.

**Self-test** (`--selftest`, made-up results only): in a world drawn from the odds both looks pass 12 times of 12; in a world drawn from today's line with even misses neither passes in 12. A class's own results don't reach its projections.

**Where I'd look hardest for my own error.** A middle has to beat an average on this score wherever outcomes pile up at 0; that is the point, but it means a pass says "a better way to put it", not "we know more". The chance to play is learned from who got 7 games, so it mixes talent with teams' needs. These 13 classes have
been looked at many times, though not in this way. Quarterbacks are 150 men.

Run: `python3 lab.py --selftest`, then once `python3 lab.py > out/run.txt`.
