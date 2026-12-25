# When our odds and the trade market disagree about a second-year player, who's right?

Owner, Dec 24 2026: "Run the disagreement test", after the draft list (J65) showed little edge on draft day. A look at finished classes. **It changes nothing on the site,** whatever it says.
Filed with its code before the first run (CLAUDE.md rule 10). Before this was written: the classes, the file dates and columns of the value history were looked at, and no outcome.

**Known already.** The rookie tabs' CHEAP / PRICEY flags were tested in season (NOTES, Nov 26; `scripts/backtest_market.py`): at Week 5 the few PRICEY flags lost value against similar players, CHEAP was unclear, and at Week 9 neither worked. Nobody has tested the offseason after the rookie year.

## Who and when
- **Rows.** Drafted QB / RB / WR / TE of classes 2018-2023 who played 2+ games as rookies, have our odds on file and are on the value list at the decision date. 2018 is the first class the value history reaches; 2024 and later are held for January. Six classes is all there is (rule 5).
- **Decision date.** The last value list on or before February 15 after the rookie season. 2018: April 6 2019, the first list there is (before that year's NFL draft).
- **Our odds.** `livenext` in `../rookies_v2/<pos>_odds.csv`: the live rookie page's inputs at the end of the rookie year, fit to the next two years, his own class left out. A hit = Years 2 and 3 averaging 14+ (WR, RB; PPR) or 12+ (TE; 1.5 a catch), or the better of the two at 20+ (QB). A season under the site's games minimum counts 0.
- **The price.** DynastyProcess superflex value (built on expert dynasty ranks; not KTC). One formula for every date, 10,500 x exp(-0.0235 x superflex rank), which is theirs; the early files print only the rank. Off a later list = 0. The April 2019 list has 178 names and the others 430 to 630, so 2018's rows are its better half.

## Two questions
1. **Points: do our odds say something the price doesn't?** Hit or not, from the price alone (position and log value), against price plus our log-odds, each class by a fit without it. **Main A** = how much smaller the error (log loss) is with our odds in, class by class, averaged; 90% t range over the six classes.
2. **Trades: do the ones we like more gain?** The price-only fit gives each man the odds his price implies. We like him MORE when our odds are 10+ points above that, LESS when 10+ below. Expected value a year later comes from his price and position, fit on the other classes. **Main B** = (value a year later / expected) for MORE minus the same for LESS, sums over the class, averaged over classes with both groups; 90% t range.

## Rule
| A's range | B's range | Reading |
|---|---|---|
| above 0 | above 0 | **AN EDGE**: worth building something on, with its own plan |
| above 0 | touches or under 0 | **POINTS, NOT PRICE**: right about players, no proof a trade pays |
| touches or under 0 | any | **NO EDGE SHOWN** |

## Reported, no bar
- The same two at the start of Year 2 (last list on or before September 8), and B at two years.
- By position; our odds alone against the price alone; the 2.0 model's odds (`next`) in ours' place; rookie points a game in ours' place (is it the model, or just the box score?).
- **A walk-forward version of A:** log NFL pick and rookie points a game, by position, fit only on classes whose Year 3 was over by the decision date. Leaving a class out still learns from later ones.
- **Same-price swaps:** every pair of one class and position within 15% in price and 10+ points apart in our odds: how often the one we liked gave more in Years 2-3 and was worth more a year later.
- Who they were: every man we liked 15+ points more or less than his price, and what happened.

## Result (run once, Dec 24, out/result.txt): NO EDGE SHOWN by the rule, and the two halves disagree
- **Main A, points: -3.7 [-21.6, +14.2]**, above 0 in 5 of 6 classes. **Main B, trades: +42 points [+23, +61]**, 6 of 6 classes: the 29 men we liked more were worth 19% more a year later than their price said, the 35 we liked less 24% less. At two years +60 [+30, +90].
- The rule asked for both, so it isn't a pass. It had no line for B without A.
- **After the run (after.py, out/after.txt; none of it can change the verdict).** One man sinks A: Saquon Barkley, 97% by us and hurt in both years; without him +4.0 [-2.2, +10.2], still not clear of 0. B holds with another yardstick (+50), at 5- and 15-point gaps (+31, +47) and without Barkley (+38). Rookie points a game and NFL pick in the model's place don't give it (-11). (Fable's read, below: a receiver's targets per team game may.) Dealt at random among men of the same class and price third, a gap that big comes up 7 times in 100, so it isn't settled. The walk-forward stand-in for our odds was too wide to say (+56 [-22, +134]).
- **Where it was:** receivers (MORE +36%, LESS -49%), and men we liked less in general. (Fable's read, below: receivers only. "Men we liked less in general" isn't shown: without receivers B is +11 [-21, +43].) Running backs: one man liked more, 13 less, nothing there.
- **What would settle it:** the 2024 class in January, with a rule written on B alone, and KTC's own prices. (Fable's read, below: one class can't. The rule it proposes reads 2024 and then 2025.)

## Gemini's read (Dec 24): code matches the plan, no overclaims
Each point rerun here before it was written down. The verdict stays NO EDGE SHOWN.
- **Nobody is counted as fallen off the list by mistake.** 19 men have no value a year on; the dearest was priced 84, and none is in MORE or LESS.
- **The price line isn't what makes B.** Value a year on over expected, by price fifth from the bottom: 0.83, 0.58, 1.06, 1.07, 0.97. MORE (mean price 2,974) and LESS (3,535) sit where it's level. All classes thrown together, MORE +24% and LESS -20% (class by class, as filed: +19% and -24%).
- Not read by it: after.py, ../rookies_v2/forms.py, the full outputs. **Fable's read is still to come.**

## Fable's read (Dec 24): the trade half is rookie receivers, and one class can't settle it
Run in Fable's own code from this lab's rows (`fable/`, each figure printed in `fable/out/`), not rerun in the lab's code. Gemini read it that night; what it changed is at the end of this file. The verdict stays NO EDGE SHOWN.
- **Both mains rebuild** with separate fits: A -3.7 [-21.6, +14.3], B +42.4 [+23.4, +61.3] (t1.txt).
- **B is receivers.** Without them +11 [-21, +43], 4 of 6 classes. Among the men priced 1,000 or more, ten points of gap went with +29% a year on for the 36 receivers [+21, +35] and +3% for the other 56 [-6, +12], each fit alone (t1d); both in one fit, +26% [+13, +36] and +2% [-5, +10] (t1c). Of the receivers priced 1,000 or more, five of the 10 liked less are the 2022 class and five of the 11 liked more are 2020 (at any price: 12 and 14); without any one class it is +27% to +32% (t1b, t1c, t1h).
- **[+23, +61] is too sure.** It treats six numbers as a sample. With the gaps dealt again among like-priced men of the class, a gap this big comes up 1.4 times in 100 (price bands at 1,000 and 3,000), 2.3 (price fifths) or 9.6 (thirds; after.py's 7 is thirds on its other yardstick). The line to quote: +42, 6 of 6 classes, 1 to 10 in 100 by chance (t1b, t1f).
- **Whether the model is needed isn't known.** (It said "The model isn't needed". Reworded after Gemini's read, at the end.) A receiver's targets per team game against his price runs .89 with our gap, flags 8 of our 10 LESS and 9 of our 11 MORE among receivers priced 1,000+, and scores MORE +44%, LESS -50% (ours +31%, -45%). Odds from NFL pick and targets per team game alone, fit on finished classes only: +38% per ten points [+24, +51]. Points a game doesn't give it among these receivers either (+2% per sd, t1d); after.py's item 5 is another test, every position's points a game and pick in the model's place (-11). Six plain measures were tried; this one came from forms.py's usage score (t1d, t1f, t1h).
- **Under-reaction, not a markdown already under way.** 23 of the 28 men liked less (2019-2023) cost more in February than the September before, median +89%. A rule on that price change alone gives +10 [-47, +67] (t1c).
- **Hindsight in the fit doesn't make it.** forms.py's live inputs refit on finished classes only: receivers +41% per ten points [+29, +55], against +35% [+25, +49] with the class left out; with NFL pick in place of draft-day odds, +41% [+25, +55]. The stand-in here (+56 [-22, +134]) is one class at +240, and the same form with the class left out gives -8 [-39, +24], so it never carried the signal. Fable's rebuild speaks for receivers only: no snap counts for TE, and its QB fit flagged third-string passers (t1d, t1e).
- **A fails at every position.** WR +22 [-17, +62], RB -6 [-19, +7], TE -16 [-42, +10], QB -19 [-39, +1]: at QB our odds made the price worse in 6 of 6 classes. Worth a look before QB odds sit beside a price anywhere (t1f).
- **One class can't confirm B.** A class that behaves like one of the six clears "10 in 100 by chance" one time in six, two together about half the time, three 86%. With nothing there a class still lands above 0 54% of the time (t1g).
- **Not checked:** KTC's own prices; whether the odds' inputs were chosen with the 2024 class's seasons known.
- **Where Fable would look hardest for its own error:** the plain rule's 1,000 floor and half-sd cut, its join to nflverse by class, position and NFL pick, and the price bands for dealing gaps again. All three are its own choices.

## A rule for B alone (Fable's, Dec 24). NOT FILED: its code and its locks come first (rule 10)
One class can knock B but not confirm it, so the rule reads two classes and says what each can show. Nothing here has been run, and no 2024, 2025 or 2026 class result has been read.
- **Rows.** The class's rookies as above: 2+ games, odds on file, on the list at the decision date (the last on or before February 15 after the rookie year).
- **The price.** DynastyProcess superflex, the same formula, so the yardstick doesn't change in the same test as the class.
- **The two fits, frozen on all six classes of 2018-2023** (`fable/coef.py`, `fable/out/coef.txt`). Price odds: logit = -1.287977 + 0.932392 x (log price - 7) - 0.294910 RB - 0.135199 WR + 1.021201 TE. Value a year on, in thousands: exp(0.374532 + 0.826500 x (log price - 7) - 0.124550 RB + 0.054779 WR + 0.015050 TE). QB is the base.
- **The cut.** Ten points, as filed here.
- **Main.** B as filed here: value a year on over expected, MORE minus LESS. If either group is empty: the rank correlation of the gap with value over expected among men priced 1,000+.
- **Chance.** The class's gaps dealt again 5,000 times among its own men in the same price band: under 1,000; 1,000 to 3,000; over 3,000.
- **Beside it, no bar.** Receivers priced 1,000+ alone; the same men by targets per team game against the price, half an sd either side of the 2018-2023 line; KTC's values for the flagged men at both dates.

| 2024 alone (January) | Reading |
|---|---|
| B at or below 0 | **AGAINST.** Nothing is built. If 2025 is at or below 0 too, it is dropped |
| B above 0, chance over 10 in 100 | **NOT CONTRADICTED.** Nothing is built |
| B above 0, chance 10 in 100 or under | **SUPPORTED ONCE.** Nothing is built; the plan for a receivers card gets written |

- **The 2025 class, read on February 15 2027** (decision list February 2026). Both classes above 0 and the two together at 10 in 100 or under: **AN EDGE ON EXPERT PRICES**, which then has to stand on KTC's values before anything reaches the site. Otherwise **NOT SHOWN**, read again with the 2026 class in February 2028 at 5 in 100.
- **Why 2025 counts for more, and how much.** Its February 2027 price doesn't exist yet; the 2024 answer is already in DynastyProcess's history. But the season behind it was 16 weeks old when this was written, so most of the answer can be guessed. Only the 2026 class is a clean look ahead (Gemini).
- **Before this can be filed:**
  1. **The 2024 class has no `livenext` on file.** `../rookies_v2/<pos>_current.csv` holds 2025 and 2026, and `locked_2024_2026.csv` has no such column. It has to be built from the 2024 rookie season alone, on the fit of 2011-2023.
  2. **The code that scores it,** committed with the rule.
  3. **The locks, in this order.** 2024's MORE and LESS from the February 2025 list, written and hashed before any script reads the February 2026 list. Then 2025's from the February 2026 list, reading the 2025 rookies' rows only, since that list also holds 2024's answer.
- **Hand-set, Fable's, no source:** the price bands (1,000 and 3,000), 5,000 deals, 10 and 5 in 100, half an sd, the 1,000 floor.

## Hand-set, all chosen before the run, no source
10 points; 15 for the names; 15% for a swap; February 15; September 8; the price fits' strength (C = 1).

## Where I'd look hardest for my own error
1. **Six classes.** One great class can carry it, so ranges are over classes, not players.
2. **The odds' form was chosen on 2011-2023.** His class is out of the fit, not out of the choice of inputs.
3. **The price is expert ranks.** A real league trades on KTC, which can be softer or sharper.
4. **Value isn't points.** A man can give points and lose value (age, position), RBs most.

## Gemini's read of Fable's read (Dec 24, night), checked before it changed anything
- **The plain rule is weaker than the read says.** Its rank correlation with the outcome, by class 2018 to 2023, is +0.5, +0.6, -0.6, +1.0, +0.9, +0.2: mean +0.45, 90% range [-0.04, +0.93], 5 of 6. 2018 is three men; without it +0.43 [-0.19, +1.06], 4 of 5. Our gap on the same men: +0.39 [-0.03, +0.81],
  5 of 6, and without 2018 +0.57 [+0.27, +0.86], 5 of 5. So the rule points the wrong way in 2020, where 5 of the 11 receivers liked more are, and it hasn't been shown to replace the model. It was also the best of six measures tried.
- **It isn't targets alone.** Targets per game played and target share, against the price, gave nothing on top of our gap (t1d). This one is targets over the team's games, so games missed are in it.
- **Two things that flatter it:** the half-sd cut uses the spread of all six classes, the scored one too (t1f), and the price odds under every gap here are fit on the other classes, later ones included. "Nothing in it saw a later class" (t1e) is true of the odds, not of the price side.
- **Before the rule for B can be filed, on top of the three points above:**
  4. **2024 isn't scored until 2025's list is committed and hashed.** The February 2026 list holds both. Unmatched names are fixed from the names alone, with the values hidden. The same for February 2027, which holds 2025's answer and 2026's prices: lock 2026 first.
  5. **"The two together"** needs its statistic: the mean of the two classes' B, chance dealt within class and band. A class with an empty group has no B, so then there is no reading, not a rank correlation averaged with it.
  6. **KTC's values** need their own bar before any are read, or they stay a printout with no say.
  7. **The bands** are 1,000 up to but not with 3,000, and 3,000 and over, as the code has them. The plain rule's line and spread have to be frozen in `coef.txt` too.
  8. **Reading it again each year** at 10 in 100, then 5, lets more through than either number says. And if the true gap is half as big, two classes pass at 10 in 100 never and three 2% of the time (t1g).
- **Not taken: "2025's odds may have seen 2024's outcomes".** `../rookies_v2/current.py` fits them on classes 2011-2023.
- The verdict stays NO EDGE SHOWN. No 2024, 2025 or 2026 class result was read for any of this.
