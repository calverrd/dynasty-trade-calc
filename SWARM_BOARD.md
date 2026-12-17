# Dynasty Trade Calc — Swarm Board

## Guardrails (Do Not Violate)
- **Active branch:** `swarm/dec-updates` (never commit directly to `main`)
- **Stop condition:** Halt if a change fails out-of-sample Brier/AUC checks or two consecutive passes go circular.
- **No silent refactors:** Log exact file paths changed and any metric deltas.

## Active Queue
- [ ] **Non-model fixes first:** Sleeper trade log missing trades, DST/kicker display on projections/matchup.
- [ ] **Shadow-score P-04 hit window:** Switch to Years 1–3 in shadow mode and compare drift on prospects/buckets before promoting.

## Handoff Log
### Pass 1 — Gemini (Auditor / Spec)
- Status: Ready
- Notes: (Write exact spec, formula checks, or red-team edge cases here.)

### Pass 2 — Claude (Builder / Verification)
- Status: Waiting for reset
- Files changed:
- Backtest deltas (Brier / AUC):
- Open questions for Gemini:
