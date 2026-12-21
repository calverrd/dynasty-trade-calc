# What goes to January (frozen Dec 21 2026, after the lab, before any 2026 row was read)

Fit on 2013–2025 with lab.py's own row builders, ridge alpha 10 on standardized inputs. One check on 2026; no re-tuning after it.

- **Waiver order (W2):** per position, inputs x, x3, x1, over, sn3, sn1, disc (lab.py), pool A, Weeks 4–13. **Ships if** 2026's mean Spearman beats the page's
  usage value and the top 3's points are not lower. W1 (half season, half last 3; no fit) is the fallback if W2 fails and W1 passes the same check.
- **"Expect next" (R2):** risers and fallers apart, inputs xb, xn, fb, fn, xl, sb, sn, rb, te, recap Weeks 5–13. **Ships if** 2026's MAE is lower. Each list on its own.
  The column's text ("kept 44% of the jump") and the starter odds read the old number: the odds are refit on the new one, or keep the old one, in the same change.
- **One season is a weak check.** It can catch a break, not prove a gain; the ten seasons did the deciding.
- **Not covered:** free agents FantasyCalc gives a redraft value are ranked by that value first. No past copies exist before Dec 10 2026, so nothing here says the forecast beats it.
- **Before building:** nflverse's xFP can lag a week on the page; the forecast needs a rule for a missing newest game (lab.py uses his season average).
