# J135: ideas of the builder's own against Prospects 2.0 and Rookies 2.0. Written, tried on made-up results, not run

The owner, Dec 31 2026: "Your goal would be to beat adp, [guide A]'s model, and our 2.0 model. No overfitting." and "They don't all have to be my ideas. You can try other things."

Six ideas were written in `lab.py` with a rule each: thirteen classes, 2011 to 2023 (Rookies: 2011 to 2022), each held out in turn, the change in error at the page's six marks, a 99% range (five looks) and most classes better.
Before any real result was read, each was tried on made-up ones: results dealt so that the idea does nothing, and dealt so that it is true. **None of the six could be told from nothing (the sixth wasn't tried to the end), so none was run on real results and no look is used.**

| Idea | What was dealt | Found |
|---|---|---|
| `near`: a near miss counts as part of a hit when the odds are learned | nothing there | 2 of 30 by luck, middle gain 0.0003: nothing to gain even when it can't hurt |
| `rivals`: the draft capital his team spent at his position in the two drafts before and ahead of him in his own | nothing there; true at half the pull of his own pick | 0 of 30, 0 of 30; the full pull is in the code and wasn't tried |
| `newer`: recent classes count more (six years off counts half) | the pull of the pick moving over the years, two sizes | 0 of 30, 0 of 30; costs 0.002 to 0.004 because it throws men away |
| `loose`: the ridge let go a little | true (results dealt from the looser odds); not true (dealt from the page's own) | 4 of 60 when true, 1 of 60 when not. In `out/trials.txt` the first is called 'nothing' and the second 'flat' |
| `r_coach`: a new head coach after his rookie year | nothing there, two sizes | 0 of 60, 0 of 60, 3 of 60 |
| `r_newer`: `newer` for Rookies 2.0 | nothing there | 0 of 12, costs 0.0006; stopped there, the two worlds where it is true weren't tried |

What that says: thirteen classes hold about 150 to 400 men a position and 20 to 80 hits at the main mark. An input has to move the odds about as much as the early breakout or the short career do before the classes can show it. Smaller true effects exist and can't be proven here. It isn't a finding that these ideas are wrong.

The printed trials are in `out/trials.txt`. They were run while the code was being written, in pieces, so each shows the time and the script as it was.

## A reading behind `loose` (`slopes.py`, in-sample, no form picked from it)
The shipped prospect odds, asked against the same men they learned from, are a little flatter than the results: the slope is over 1 at most marks at every position, as any ridge's is. (A held-out version was looked at on the way and not filed, so nothing is claimed from it.) Stretching by a number learned out of class was already tried and did worse (`p2_average/README.md`), and `loose` can't be told from nothing, so the odds stay.

## Not to be done
None of the six is to be run on the classes of 2011 to 2023 in another form unless a trial first finds a planted effect. The class of 2024 alone can't settle any of them.

## After the checker's read (Fable 5.2, Dec 31 2026)
"None could be told from nothing" stands. Put right above: the `loose` row had its two worlds the wrong way round, a sentence on held-out slopes had no printout behind it, and the trials not run are named.
