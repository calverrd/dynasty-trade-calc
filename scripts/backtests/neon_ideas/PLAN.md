# Three ideas from Gemini Neon on the Prospects 2.0 model (filed Dec 28 2026 with its code, before any is scored)

Owner, Dec 28: "send neon its first research job." Scout: Gemini Neon. Builder: Opus 5.6. Checker: Fable 5.2. The question it was given: what predicts a drafted receiver beyond his pick that we haven't tried?

| Idea | Input | Known by | Neon's odds | Mine |
|---|---|---|---|---|
| **August price** (WR, RB) | his average pick in PPR redraft leagues in the last days before Week 1: log(250) - log(price), and whether he is on the list at all | **start of the season, not draft week** | 28% | 15% |
| **Traded up** (WR) | his team traded up in April or May to take him in Round 1 | draft night | 12% | 4% |
| **Punt returns** (WR) | log(1 + college punt return yards a game) | January | 10% | 4% |

**The owner's rookie draft is the Sunday after the NFL draft (Dec 28: "our prospects model has to be updated quickly and not several weeks later"), so the August price can never be part of the prospect model.** A pass would only help Rookies 2.0 before Game 1, and trades in late August.

**Not run: Neon's fourth, reaching past the consensus board** (18%). Free boards start in 2016 and would have to be copied out by hand, year by year. Nearest relative: scouts' grades against the pick (prospect_scouts A), which failed.

**Checked before filing (its claims against our records and the files):** no trade-up or punt-return test is on file. The closest to August prices is late-August expert ranks (prospect_scouts D: three classes, WR +0.0055, worse).
**The free list has holes** the report didn't have: Le'Veon Bell (2013) is missing from the PPR file and 79th in the standard one, and 2012's PPR file has 93 players. Where the PPR list lacks a rookie the standard one is used. It is also short: 81 of 414 receivers, 110 of 283 backs. TE isn't run (9 on it). The paper behind the trade-up idea covers all positions of 1993-2012 and real-football value; I confirmed the paper, not its Round 1 number.

**Method and rule.** The analysts' lab's (../analysts/PLAN.md), unchanged: each added to the tab's own fit, classes 2011-2023 each held out, WR 414 and RB 283 drafted, the same seven rules, 200 deals for rule 6. Looks: WR 3, RB 1, in REGISTER.md in this commit.
**A pass buys** one fair test on the 2024 class, odds locked before Week 18 ends. Fail: closed on these classes.
Printed with no verdict: the August price without 2011 (its list runs a day into the season) and 2012 (thin), and by whether he was listed.

**Seen before filing.** out/inputs.txt (no result). out/check.txt (results scrambled): on scrambled results the trade-up flag keeps six of the seven rules by luck. It is 11 players, so read it with care whatever it does.

## Where I'd look hardest for my own error
1. Rookies matched to the August lists by name. A miss counts as pick 250.
2. "Not on the list" mixes the hurt, the buried and the file's holes.
3. A trade-up is found from the trade file's April and May rows; swaps that also moved players or later years' picks count only if this year's picks went up.
