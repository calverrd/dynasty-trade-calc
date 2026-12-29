# Gemini Neon's ideas on the Prospects 2.0 model (run once, Dec 28 2026)

**Answer: none of the four passes.** The nearest is the August draft price at running back, which is only known in late August. Nothing for draft night. Plan, rule and code were filed before the run (PLAN.md, a0265ff). Not yet checked by Fable. Nothing on the site changed.
Drafted players of 2011-2023, 13 classes, each held out: WR 414, RB 283. Error is the average log loss over the position's marks, new minus the tab's.

| | Known by | Error [range] | Classes better | Pairs right against the tab, in 100 | Rules held |
|---|---|---|---|---|---|
| **RB August price** | late August | **-0.0153 [90% -0.0301, -0.0008]** | **7 (8 needed)** | +0.71 | 6 of 7 |
| WR August price | late August | -0.0024 [96.7% -0.0105, +0.0054] | 7 | +0.73 | 4 |
| WR traded up in Round 1 | draft night | +0.0009 [96.7% -0.0026, +0.0058] | 7 | -0.01 | 1 |
| WR punt returns | January | -0.0010 [96.7% -0.0053, +0.0033] | 8 | +0.16 | 5 |

## The running back result
4.6% less error is the largest gain in tonight's labs, and it is still a miss: better in 7 classes of 13, and the rule asked for 8.
- **Much of it is seven players:** backs taken in Rounds 1-2 and missing from the August list (-0.20 each). Ryan Williams, Shane Vereen and Mikel Leshoure (2011), Isaiah Pead and LaMichael James (2012), Derrius Guice (2018), Travis Etienne (2021). From memory, not checked here: at least four of them had been lost for the season by then. The rest are partly holes in the 2011 and 2012 lists.
- Without 2011 and 2012, whose lists are weak, it is -0.0058 on 233 backs (no verdict).
- So what August knows is mostly who is hurt or buried. That is real, and a manager knows it too by then.

By the filed rule it is closed on these classes. If it is looked at again it should be as a start-of-season line in Rookies 2.0, on classes not used here, with a better August source.

## Where I'd look hardest for my own error
1. "Not on the list" mixes the hurt, the buried and the file's holes. 2011 and 2012 are thin.
2. Names are matched by hand rules; a miss counts as pick 250.
3. The trade-up flag is 11 receivers. It can't show anything but a huge effect.
