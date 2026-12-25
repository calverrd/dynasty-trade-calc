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
- **After the run (after.py, out/after.txt; none of it can change the verdict).** One man sinks A: Saquon Barkley, 97% by us and hurt in both years; without him +4.0 [-2.2, +10.2], still not clear of 0. B holds with another yardstick (+50), at 5- and 15-point gaps (+31, +47) and without Barkley (+38). Rookie points a game and NFL pick in the model's place don't give it (-11). Dealt at random among men of the same class and price third, a gap that big comes up 7 times in 100, so it isn't settled. The walk-forward stand-in for our odds was too wide to say (+56 [-22, +134]).
- **Where it was:** receivers (MORE +36%, LESS -49%), and men we liked less in general. Running backs: one man liked more, 13 less, nothing there.
- **What would settle it:** the 2024 class in January, with a rule written on B alone, and KTC's own prices.

## Gemini's read (Dec 24): code matches the plan, no overclaims
Each point rerun here before it was written down. The verdict stays NO EDGE SHOWN.
- **Nobody is counted as fallen off the list by mistake.** 19 men have no value a year on; the dearest was priced 84, and none is in MORE or LESS.
- **The price line isn't what makes B.** Value a year on over expected, by price fifth from the bottom: 0.83, 0.58, 1.06, 1.07, 0.97. MORE (mean price 2,974) and LESS (3,535) sit where it's level. All classes thrown together, MORE +24% and LESS -20% (class by class, as filed: +19% and -24%).
- Not read by it: after.py, ../rookies_v2/forms.py, the full outputs. **Fable's read is still to come.**

## Hand-set, all chosen before the run, no source
10 points; 15 for the names; 15% for a swap; February 15; September 8; the price fits' strength (C = 1).

## Where I'd look hardest for my own error
1. **Six classes.** One great class can carry it, so ranges are over classes, not players.
2. **The odds' form was chosen on 2011-2023.** His class is out of the fit, not out of the choice of inputs.
3. **The price is expert ranks.** A real league trades on KTC, which can be softer or sharper.
4. **Value isn't points.** A man can give points and lose value (age, position), RBs most.
