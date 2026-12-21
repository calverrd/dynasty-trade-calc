# What goes to January (frozen Dec 21 2026, after the lab, before any 2026 row was read)

Fit on 2013–2025 with lab.py's own row builders, ridge alpha 10 on standardized inputs. One check on 2026; no re-tuning after it.

- **Waiver order (W2):** per position, inputs x, x3, x1, over, sn3, sn1, disc (lab.py), pool A, Weeks 4–13. **Ships if** 2026's mean Spearman beats the page's
  usage value and the top 3's points are not lower. W1 (half season, half last 3; no fit) is the fallback if W2 fails and W1 passes the same check.
- **Deep pool (added Dec 21 after Fable's review 13, before it was scored on any season):** pool A starts at players who are rostered in the owner's leagues.
  Deep pool = outside the top 53 QB / 92 RB / 118 WR / 50 TE by points to date: the average number rostered (with an NFL team) across the owner's
  four leagues on Dec 21 2026. Cells still need 10+ players, which leaves QB out in most weeks. W2 stays fit on pool A. **W2 must not be worse than the page's usage value there**
  (Spearman and the top 3's points), on 2016–2025 now (deep.py, a check on W2, not a new look) and on 2026 in January. If it's worse, W2 doesn't ship.
- **From 2027:** grade on the real free agents the prediction log has saved since Dec 16 2026.
- **"Expect next" (R2):** risers and fallers apart, inputs xb, xn, fb, fn, xl, sb, sn, rb, te, recap Weeks 5–13. **Ships if** 2026's MAE is lower. Each list on its own.
  Ships whole (Fable: WR risers at 3.704 → 3.708 are a tie; carving them out would be a new look).
  The column's text ("kept 44% of the jump") and the starter odds read the old number: the odds are refit on the new one, or keep the old one, in the same change.
- **One season is a weak check.** It can catch a break, not prove a gain; the ten seasons did the deciding.
- **Not covered:** free agents FantasyCalc gives a redraft value are ranked by that value first. No past copies exist before Dec 10 2026, so nothing here says the forecast beats it.
- **Before building:** nflverse's xFP can lag a week on the page; the forecast needs a rule for a missing newest game (lab.py uses his season average).
