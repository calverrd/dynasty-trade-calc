# J113: does the market's price improve "X% to post 12+ next season"?

Filed Dec 31 2026 with its code, before its run. The player card, the Trade Chart, Scout and the League page print how often a veteran at 12+ points a
game repeats it next season. Receivers get a formula on this season's points, last season's and age (N72), backs and tight ends a table by
age and points (N93). It has never seen a price. A price knows what those can't: his contract, his new backup, an injury, his quarterback.
On the accuracy list these percents rank men hardly better than a coin at two positions (RB .635, TE .596).

**Rows.** RB, WR and TE with 12+ points a game in 8+ games (PPR, tight ends 1.5 a catch): the page's own rows, by its own code
(`scripts/age/nextyear_lib.py`). Hit: 12+ again next season in 8+ games. Base seasons 2011 to 2024. **Left out: everyone who entered the
league in 2024 or later** (those classes' later seasons stay shut until January). Base season 2025, whose outcome is 2026, isn't
read: it is January's unseen season.

**The price** is his place in one-QB dynasty leagues, all positions together (log of the place, 320 if he isn't on the list).
- **Look 1, January:** the experts' list nearest the end of the season (the last between Dec 20 and Feb 10). Base seasons 2019 to 2024, all there is: 6.
- **Look 2, late August** (in fact the summer: the 2016, 2019 and 2020 averages start in late May or June, the rest in August), the last word before the next season: startup drafts 2015 to 2023 (`trade_outlook/prices.py`), the same
  experts' list for 2024 and 2025. Base seasons 2014 to 2024: 11.

**The form, one for both looks.** Odds = a line on today's page's odds (as a logit), the log of his place, and a start for each position;
all three positions fitted together, light shrinkage (C 1). Graded a season at a time: today's odds and the line are both made without the
season they are scored on, and the line learns from odds that hadn't seen their own season either.

**Against** the page as it is: the receivers' formula and the table's cells recounted without the scored season.

**Rule (each look on its own).** Average log loss lower; the 97.5% range (two looks; players drawn 4,000 times) below zero; better in 5 of 6
(look 1) or 8 of 11 (look 2) seasons; no position worse by more than 0.01; and the top fifth of the odds within 5 points of what
happened, or within what luck allows for that many men (90%).

**What a pass means.** A form ready for January, tried once more on base season 2025 when 2026 is final, then the owner's call. Nothing
changes before. **What it can't be used for:** to tell whether a man is priced wrong, since the price is in it. The SELL flags are the
owner's rule by age and stay.

**Said before the run.** I expect look 2 to pass and look 1 to lean the same way. Printed beside them, no rule: the price alone.

**Where I'd look hardest for my own error.** August's price has seen the off-season, so look 2 says nothing about a percent shown in
December. The January list is the experts', the page would use KeepTradeCut's. A man out for most of next season counts as a miss,
as on the page.

## Result (Dec 31, one run; out/run.txt): neither look passes

| | Rows | Log loss, page → with price | 97.5% range | Better in |
|---|---|---|---|---|
| 1. January, base seasons 2019 to 2024 | 429 | 0.5848 → 0.5802 | -0.0348 to +0.0323 | 4 of 6 |
| 2. Late August, 2014 to 2024 | 760 | 0.6000 → 0.5840 | -0.0367 to +0.0063 | 9 of 11 |

Both miss on the range; look 1 on the seasons too. One season does most of the harm: 2019, whose next year took McCaffrey, Barkley and others early.

**Where the gain sits.** Printed beside the rule, so a lead and not a finding:

| Pairs in the right order, of 100 | Page | With price, January | Page | With price, August |
|---|---|---|---|---|
| RB | 69.0 | 76.7 | 67.3 | 76.1 |
| TE | 69.8 | 78.1 | 64.4 | 73.3 |
| WR | 76.5 | 76.1 | 74.6 | 75.2 |

- **Receivers: no use.** Their formula already ranks them as well as with the price.
- **Backs and tight ends:** the page's table ranks them seven to nine pairs in 100 worse than the same table with the price beside it, at both moments.
  **Too big, an early reader's catch (Dec 31):** those pairs mix seasons, and each season is scored by a table that left it out, which pulls the page's order down. Among men of the same season (`same_season.py`, after the run, no rule)
  the gain is **5 to 7**: backs 73.6 → 78.6 in January and 72.4 → 78.2 in August, tight ends 72.5 → 79.9 and 71.3 → 77.6 (65 and 125 men), receivers nothing. The reader's 95% ranges on the table above: backs +2.5 to +13.4 and +4.4 to +13.0, tight ends -0.2 to +17.8 and +1.5 to +16.6.
  The price alone does about as well.
- **No second look on these seasons**, and no form for backs and tight ends picked from this table.

## For January (filed Dec 31 with its code, `freeze.py`; the lines are in `form.json`)

The one season nobody has read: base season 2025, whose outcome is 2026. The same two lines as tested, all three positions fitted together on every
season above, are used for **backs and tight ends only**; receivers keep their formula. `freeze.py … --jan`, once, when 2026 is final
and after the locked reads of the class of 2024 (this one shows their second seasons). It holds if the log loss is lower and more pairs are in the right order. (Both already held in 5 of 6 and 10 of 11 of the past seasons, so a "holds" adds little; only a miss would say much.)
About 35 men, so it can stop the idea but not prove it. Then the owner decides, with both facts in front: it failed on all
positions together, and what the one unseen season said. The steps were tried on base season 2024 with lines that hadn't seen it
(out of the run above, not new evidence).

If it goes in, the words change with it: "his price included", and it stays out of anything that says a man is priced wrong.
