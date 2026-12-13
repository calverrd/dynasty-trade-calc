# Lab 60 — what real trades say picks are worth (plan, filed Sun Dec 13 2026 2:04pm CT, before any run)

**Questions:**
- **Part A:** in 12-team leagues, is the site's Blend price for 3rd- and 4th-round picks (KTC and FantasyCalc on KTC's
  scale, averaged) too high against what managers actually trade them for, and is KTC's own price closer? The two
  disagree by about 25% (NOTES section 5, round-4 gap).
- **Part B:** in 24- and 32-team leagues, are the site's deep-pick prices right as a whole? That covers the
  12-team-curve mapping, the decay past the priced rounds (×0.6 a round, which R40's check found too steep), and the
  24-team discount (N82: ×0.90 / 0.80 / 0.70). Settle the decay and the discount together.

**Data:**
- **Trades:** data/trades (the public trade log; no league or trade ids leave the lab).
- **Values:** each trade's players and KTC pick tiers at the trade date, from ktc-history.json (daily since Nov 23
  2026). FantasyCalc pick prices are today's (fc-history has no picks): the page's own values, read through the site
  checks' hook on made-up 12-team superflex and 1QB leagues (no real league).

**Windows** (house rule 5: every season the data supports):
- **Primary:** trade-date values exist only from Nov 23 2026, a data limit, so the primary window is Nov 23–Dec 13 2026.
- **Part B sensitivity:** Sep 1–Dec 13 with today's values, labelled as such (values drift over months).
- **Counts:** every printout states its trades and leagues.

**Scoring** (pick-receiver view):
- **Players:** every player on KTC's scale (trade-date KTC, superflex or 1QB by the league's format, TE+ tier by its
  premium). Only the pick price changes between schemes.
- **Picks:** each pick (year.round, no slot) is valued at the mid slot of its round for the league's size, through the
  page's own pickValueFrom.
- **The adjustment:** each trade is graded with the page's own evalValues at KTC's full value adjustment (strength 1),
  since players are on KTC's scale.
- **The gap:** signed gap g = (side with more pick value − other side) / larger side, in %.
- **What fair looks like:** accepted trades are fair on average, so under the right pick price the mean g is about 0.
  A positive mean means the site's pick price is too high (pick receivers look like winners).
- **Implied multiplier m:** the factor on the scheme's pick values that brings the mean g to 0.
- **Intervals:** 95% bootstrap (2,000 resamples, seed 60). Part A resamples trades. Part B resamples leagues, which
  are clustered: each league's trades go in together. League ids are hashed in memory only.
- **Which trades:** a trade is dropped when any asset has no value under a scheme (unlisted players, picks outside the
  three priced years), or when it isn't two-sided.

**Schemes:**
- **Part A** (12-team leagues; trades with at least one 2027–2029 3rd or 4th):
  - K: KTC's own pick price, all rounds.
  - B: the site's Blend price (½ KTC + ½ FantasyCalc on KTC's scale).
  - F: FantasyCalc on KTC's scale.
  - Players are the same in all three.
- **Part B** (24- and 32-team leagues; trades with any pick):
  - S0: the site today (decay ×0.6, N82 discount).
  - S1: the decay set to the sources' own step (×0.77, the median Mid(r)/Late(r−1) in pick_curve/decay_check_out.txt,
    over the round's −15%-across factor: 0.77 / 0.925 ≈ 0.83 a round), with the N82 discount.
  - S2: S1 without the discount.
  - Each gets its implied multiplier m.

**Pass rules:**
- **Part A:**
  - If B's 95% interval for mean g lies entirely above 0 and K's interval contains 0, the Blend overprices 3rd/4th
    picks. Report m for B. How to fix it is the owner's call: KTC-only pricing for rounds 3–4, or a factor.
  - If both intervals contain 0, no change.
  - Anything else gets reported as it is, with no change.
- **Part B:**
  - Change the deep-pick pricing only if S0's interval for m excludes 1.
  - Then adopt the scheme among S0–S2 whose m interval contains 1 and is nearest 1. If none contains 1, adopt S2 × its
    m, rounded to 0.05.
  - If S0's interval contains 1, keep S0.
  - Fewer than 25 usable trades in the primary window means no change; report only.
- **Both parts:** anything chosen after looking is labelled. The 0.77 in S1 comes from Dec 13's decay check, done
  before this plan.
