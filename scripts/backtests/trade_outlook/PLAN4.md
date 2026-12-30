# J76. Real trades: which side scored more later, and how big is the bonus real people put on the best man? (filed Dec 29 2026 with its code, before any real result was scored)

Owner, Dec 29: "Can trades be pulled from fantasycalc? They have a database of past trades" (no: its terms; Sleeper's public feed instead, `fetch_trades.py`). "You'll likely need some kind of stud player bonus so that several low level guys don't equal a stud." "Also, league size."

**Why.** J73 to J75 use trades and leagues I made up. These were made by people, in their own leagues, with their own scoring.

## The rows
24,824 trades of 400 public dynasty leagues, 2020-2023 (no league, manager or trade id kept). Gradeable: two teams, mid-June to mid-October (the price list is each summer's start), every man on that summer's list, picks one or two drafts out of a class no later than 2023, no waiver money, one tight end spot, 8 teams or more. That leaves **3,110 trades of 303 leagues**; `real.py prep` prints what was left out and why. 2023's are players only, because its picks are the classes of 2024 and 2025, whose results stay shut. Each league is scored by its own rules and lineup spots (kickers and defense left out; points for a first down or a long play, too, since they weren't kept).

## Part S. The bonus for the best man (prices only, no result)
The page adds KeepTradeCut's adjustment to the side with the best man, at a strength it starts at 1.0 (P15, the owner's setting, never checked on trades from outside their leagues). In trades of unequal numbers, which strength makes real trades come out evenest: middle gap in % at 0, 0.1 ... 1.5, by league size, superflex or not, and shape.
**Rule, on trades of players only** (521; the 1,140 with picks are printed beside them, because a pick's price here is today's, about a fifth above what was paid, and picks sit mostly on the bigger side): the strength that was evenest in the other three seasons takes 1.0's place if its middle gap in the season left out is smaller in 3 of 4, by half a point or more on average. If not, 1.0 stays, now with a test behind it. By league size: report; a size gets its own strength only by a later plan, if its 90% range leaves the pooled one out. **24 teams can't be answered here:** few leagues that big are in the sample.

## Part R. Who scored more later
**Trades of players only decide,** because J75 showed that points alone can't speak for picks. **The new read** (J73's form, fitted only on summers whose seasons two and three were over by then: up to three summers before. J73's own way, every summer but the one scored, shares seasons with the result and led by 8 more on these four summers; it's printed beside it) **against the page's 2-year edge** (value after its age table, at strength 1.0), and beside both the side that simply won at the market. The result: league points over a replacement in seasons two and three. An open spot is filled as in J73. Trades with picks are printed beside them, no rule: a pick is read by J75's curve at its round's average and graded by the man really taken with it where the feed shows him (else our own guess of it, which favours nobody).
**Rule:** the new read passes if the favoured side's lead is bigger than with the 2-year edge: (1) one-sided 95% low end above 0, leagues drawn again 3,000 times; (2) better in 3 of 4 summers; (3) not under 0 in superflex or in one-QB leagues; (4) not under 0 in trades of as many pieces each; (5) not under a read of price by position alone, on average. One look.
**Reported:** with picks, unequal numbers, within 10% at the market; fifths by how sure the read is.

## What follows
Pass, with J74: the long-run read goes to the page's January plan. Fail here but not in J73: the owner hears that it works on made-up trades and hasn't been shown on real ones, and the page says so if it's used. Part S changes a number the owner set, so it goes to them either way. Nothing before January 10 without their say and `push`.

## Trial runs before filing
`prep` and `edges.mjs` read no result. `score --shuffle` ran once, whole (results dealt among men of one position and nearly one price): players only, 1,287 trades of 288 leagues, the new read +5.8 over today's 2-year edge, low end -0.3, fails. Real trades are mostly lopsided at a summer's prices (105 of 1,287 within 10%), so all three reads mostly name the same side and the test has little power: about 6 points of lead are needed to pass. A miss here is weaker evidence than a pass. After that run the picks were taken out of the rule (J75). Then Fable read it, and three things changed before any real run: the fit on past summers only, the read of price alone beside it with point 5, and part S on players only. `stud` hasn't been run.
**What a shuffled run doesn't wipe out** is what a price at a position led to. So its figure is the floor of the test, not zero: a pass near it shows that price by position works in real trades, and says nothing about age, last season or this season's price. The shuffled run on the code as filed: the new read +3.0 over today's 2-year edge, low end -3.2, 2 of 4 summers, fails; the read of price alone +6.1, so point 5 fails too; J73's way of fitting +6.0. With picks, no rule: +7.6, low end +2.1. The new read is behind price alone here because it learns from few summers (three for 2020's trades, six for 2023's) what the shuffle has just wiped out.

## Where I'd look hardest for my own error
1. **The price at the time.** A September trade is priced at the summer's start; an injury in Week 2 moves the real price, not ours. Real trades then look less even than they were, and a side can "win" on news both teams had.
2. **Four summers,** and 2020-2023 are four of the nine J73 was chosen on (each man's number is from fits without the summer).
3. **Which leagues.** Found by going from league to league; keen players, not a fair sample.
4. **Left out:** trades with a man past the price list (634) and with later picks (4,276). Deep bench trades and sales for far-off picks aren't judged.
5. **The people in a trade knew their teams.** A side may score less and still have been right to deal.
