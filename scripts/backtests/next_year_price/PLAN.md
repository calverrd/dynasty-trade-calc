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
- **Look 2, late August**, the last word before the next season: startup drafts 2015 to 2023 (`trade_outlook/prices.py`), the same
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
