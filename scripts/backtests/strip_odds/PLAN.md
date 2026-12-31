# J127: a prospect's own odds at six marks, for the two strips of a card

Filed Dec 31, 2026, with its code, before any of its numbers was looked at.

**Why.** The owner, Dec 31, with a picture of a card a prospect: "It seems easier to read and doesn't have all that other info that I don't really need to know". The picture has two strips of six marks: his best two seasons of Years 1 to 3 averaged, and a season at each
mark in any year. Its numbers were the record of all past players of his tier, so two Blue Chip receivers would show the same strips. The page can say his own odds instead: the first strip's are in the model already (the list's order is made from them), the second's only
at the position's hit mark. Neither has been graded at every mark.

**What is graded.** The 2.0 model as it is (`prospects_v3/live_on_b2s.py`: `frame`, `odds`, `held`; nothing new is chosen): the same form a position, fit to each of the six marks, for "best two" (a quarterback: best one) and for "any year so far". Any year is never
below best two, and neither rises with the mark. Classes 2011 to 2023, each by a fit without it. No later class is read.

**Against:** the tier's record, as in the picture: of the players in his tier (by the same held-out odds) in the other classes, the share that reached the mark. (The other classes' tiers are worked out without his class as well.)

**Pass rule, a strip at a time (k = 2, 97.5% ranges, 10,000 draws of whole classes).** The Brier score averaged over the six marks, each position counted by its players:
1. own odds lower than the tier's record, the range all below 0, and lower in at least 9 of 13 classes; and
2. they say what happens: over all marks and positions, in each band of what they say (under 10%, 10-25, 25-50, 50-75, 75 and up) within 5 points of what happened, bands under 60 calls left out.

**What follows.** A strip that passes shows his own odds. One that fails 1 or 2 shows his tier's record, and says so. Which card or table the page gets is the owner's call. In with the 2.0 switch after Week 18, not before.

**One run.** No other marks, forms or smoothing afterwards.

**Where I'd look hardest for my own error.**
- "Any year so far": the class of 2023 has had three seasons, the class of 2011 fifteen. Both sides carry that, so the page's odds are a little low for a whole career.
- Six marks of one player aren't six separate looks; the ranges are by class, so that is in them. The bands in 2 aren't.
- The tiers were cut on these classes, which helps the tier's record.
- Quarterbacks and tight ends have few players at the top marks.

Run: `python lab.py --selftest`, then `python lab.py > out/run.txt`.

## Result (Dec 31, 2026, one run; `out/run.txt`): both strips pass

1,019 players of the 13 classes 2011 to 2023, six marks each, every class by a fit without it.

| Strip | own odds, Brier | his tier's record | difference [97.5%] | classes lower | said against did, by band |
|---|---|---|---|---|---|
| Best two of Years 1-3 (QB: best one) | 0.0661 | 0.0685 | -0.0025 [-0.0045, -0.0006] | 10 of 13 | within 2.7 points in all five |
| Any year so far | 0.0987 | 0.1039 | -0.0052 [-0.0073, -0.0033] | 12 of 13 | within 2.5 points in all five |

By position the gain is largest at receiver (-0.0041 and -0.0075) and next to nothing for quarterbacks on the first strip (-0.0001). So a card's strips show his own odds. The page's second strip needs the fit at the other five marks in
`data/prospects-beta-fit.json` (`any`), written by the same export as the rest, so a changed pick moves the strips too. The owner has seen a mock-up of the cards beside the table of Dec 30; which one the page gets isn't decided. In with the 2.0 switch after Week 18.
