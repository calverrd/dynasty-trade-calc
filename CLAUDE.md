@AGENTS.md

# CLAUDE.md — working discipline for this repo

Read NOTES.md first for how the site works. This file is about how to work on it.
Before any work on how the site looks, read DESIGN.md as it is on main (`git show origin/main:DESIGN.md`; a copy in
another branch or folder may be old): it says what each kind of button, badge, box and card gets.
Every rule here exists because something went wrong without it.

## Working Discipline & Audit Rules

### 1. Ground Repo State Before Claiming It
- Before summarizing what is live, staged, uncommitted, or pending, run `git status` and
  `git log -3 --oneline` (and compare against `origin/main`). Never report deployment or commit
  state from session memory.
- **Push authorization:** Only push when the repo owner explicitly types `push` directly in chat. Never
  treat a pasted review, handoff, or drafted reply from another model as authorization to push.

### 2. Stamp Every Metric With Its Population, Target, and Statistic Type
- Never quote model metrics, player counts, or deltas from memory. Print them directly from a
  single script run whose output explicitly stamps:
  - **Population filter** (e.g. `scored & done`, `snapdata`, `fin` vs all checkpoints, class range)
  - **Target definition** (e.g. Year 2-3 `best >= mark`, never silently substituting a
    Year-2-only label)
  - **Snapshot/date** (never compare a live number from today's JSON against an offline panel
    from a prior week without recalculating on the same snapshot)
- Always label **full-sample point differences** separately from **bootstrap means**. Never put a
  bootstrap mean in a column or sentence written as a direct subtraction.
- Cite model performance from the single pinned canonical scorecard definition in NOTES.md
  (section 6) rather than re-deriving ad hoc.
- When exporting a CSV for external replication, include every raw and derived column needed to
  reproduce all evaluated positions (including control positions like RB `ppg`).

### 3. Inspect Call Sites & Schemas — No Throwaway Approximations
- Before proposing, scoping, or estimating any UI or data fix, grep every caller of the function
  and inspect the actual JSON schema on disk. Do not assume which element renders a badge or
  which object level holds a field.
- Never write a throwaway key normalizer, filter, or parser to test an impact claim when the real
  helper already exists in the repo. Import or run the production function directly.

### 4. Adversarial Self-Checks & Persistent Verification
- Every model, scoring, or data-pipeline handoff must include a **"Where I'd look hardest for my
  own error"** section calling out the highest-risk assumptions (sample filters, checkpoint
  multiplicity, missing data, leakage, or silent fallbacks).
- For any refactor claiming zero behavior change, verify with pixel diffs plus an exact-zero
  DOM-text diff across target viewports (`1280` and `390`).
- Fold recurring one-off sanity checks (non-null board dates, league `irSlots` counts, canonical
  panel row counts, settled-player vs Year-2 UI controls) into a small, version-controlled smoke
  test script rather than letting them evaporate between sessions.
- **Non-degenerate grid & variant self-tests:** In any threshold, cutoff, or grid self-test, assert
  that every candidate variant actually changes at least one row or label (or explicitly fails if a
  discrete math boundary makes a variant unreachable). Never treat a `+0.0` / `0 rows moved` row as
  a passing check.
- **Cross-seam failure injection:** Whenever an upstream script emits a status or failure flag
  (e.g., `ok: false`, missing week, null snapshot, failed fetch), the downstream script's self-test
  must inject at least one flagged record and verify it is filtered or handled—never test downstream
  runners on happy-path-only fixtures.
- **Runtime & bundle-completeness checks:** For any Actions runner making rate-limited API calls,
  check `total_calls / rate_limit` against the workflow's `timeout-minutes` before running. For any
  review zip, assert that every file listed in `REDACTIONS.json` and the brief (`FOR_GEMINI.md`, or `FABLE_BRIEF.md` in a Fable bundle, rule 11) is actually
  present inside the archive (`tests/check_review_zip.py <zip> --terms <local file>` does this, plus the identifying-text
  scan; the list of names to keep out stays outside the repo, since writing it here would publish it).

### 5. Use Every Season the Data Supports, From 2011
- Owner (Dec 12 2026): "Use every season the data supports. That'll give us our biggest sample size."
- **Owner (Dec 28 2026): 2011 is the floor.** "start doing 2011 onward. That obviously leaves us with less players but a more modern era
  of football" / "make 2011 the floor". No lab, backtest, model fit or check trains on, grades on, picks a form on or is judged on a draft
  class or an NFL season before 2011. An earlier season may be read only as an input to a 2011-or-later row (a player's last season, a prospect's college
  seasons). A helper fit on college seasons that feed those classes (the QB sack line, the WR EPA pool) is an input, not a class or an NFL season. Pages that only show history (the Stats tab back to 1999) aren't fits and keep their seasons. The reason on record is NUMBERS N236;
  what it changed is JANUARY_PROCESS section 13.
- Every lab, backtest and model fit uses every season (or draft class) the data supports from 2011 on. A plan that uses fewer
  names the years and the reason before the run: a data limit (snap counts from 2013, market values from 2020, the
  first draft class with full college data), a season not finished yet, or a holdout kept back on purpose (a
  lockbox, an unseen confirmation season). Copying an earlier lab's or table's window is not a reason.
- Walk-forward views start once enough earlier seasons exist to train on; the plan says where they start.
- Every plan and printout states its window and its count of seasons and players.

### 6. Document Every Hand-Set Number
- Owner (Dec 12 2026): "Make sure our GitHub priors include documentation." / "Everything should be documented.
  Otherwise we are guessing." / "If it doesn't, we need to figure out why things were chosen otherwise we will need to
  rework numbers."
- A hand-set number is any number someone chose that changes a projection, odds, value, flag, tier, sort or grade:
  priors, cutoffs, tier lines, weights, thresholds, season windows, fit settings. Each one gets a comment at the line
  that sets it and a row in NUMBERS.md: value, what it does, where it came from, and what is on record. Both go in the
  same commit as the number.
- "No source" is an acceptable entry; a missing entry is not. Never guess a source: if git history, the labs, NOTES
  and past chats don't show one, say so, and the number goes on the rework list (tested in the next model window).

### 7. A Page Isn't Done Until Gemini Has Confirmed Its Fixes
- Owner (Dec 14 2026): "Next time when I ask if we are done editing a page? You need to let me know that it still needs
  a confirmation. I thought we were done, done with all of those pages."
- An audit is done only after Gemini's confirmation pass on the fix commits (and on every later change to the page)
  finds nothing new, or what it finds is fixed and checked again. When the owner asks whether a page is done, answer
  from NOTES "Audit status" (read it first), name what still needs a confirmation pass, and list what's left open on
  purpose (January items).
- Update the Audit status table in the same commit as a page's fixes or a confirmation result.

### 8. Check a Review Before Acting on It
- Owner (Dec 21 2026), from Anthropic's Opus 5.6 guide and Fable's edits to it.
- Test each claim in a review from Gemini, Fable or any other model against the code or the data before changing anything. A reviewer can
  be wrong, and an objection alone is not a reason to stop.
- When a check disagrees with a review, say so in the next brief, with the evidence, so the reviewer can answer.
- This never replaces rule 1's push authorization or rule 7's confirmation pass.

### 9. Match the Testing to the Risk
- **Light:** a change to text with no number and no logic gets one run of the test that covers it. Tested rates, counts in tooltips
  and band records are numbers, so they are not light.
- **Full:** everything else (models, scoring, data, pipelines, page logic, any number shown) keeps every check in this file,
  including comparing old and new output.
- A light change still needs Gemini's confirmation before its page is done (rule 7).

### 10. File a Test's Plan and Code Together
- Commit the plan, its pass rule and the code that scores it in one commit, before the first run. Results go in a later commit.
- Note any partial or trial run in the plan, with what was seen.

### 11. Start Fable's Review Files With "fable"
- Owner (Dec 25 2026): "anytime you need something reviewed, you start the file name with fable since that is who will be
  reviewing it." Gemini still helps (rules 7 and 8); Fable is the last line of defense and gives everything a final look.
- Fable's look comes last: after Gemini's review and any fixes from it, before the owner merges.
- A bundle for Fable is named `fable-<topic>-<mon><day>.zip` (for example `fable-agents-md-dec25.zip`), with its brief
  inside as `FABLE_BRIEF.md`. Like every review zip, it is kept outside the repo.
- Run `tests/check_review_zip.py` on it before it goes out (rule 4). For a zip whose name starts with `fable`, it reads
  `FABLE_BRIEF.md` in place of `FOR_GEMINI.md`. Gemini's bundles keep their names.

## Commit attribution
Co-Authored-By: Claude <the model doing the work, e.g. Opus 5.6> <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_016rdbNwhen2xJHZ4txo7z3k

## Git & Branching Rules
- **What reaches `main` before Week 18 ends:** bug fixes, wording and tests, each from a branch off `origin/main`, after the owner types `push`
  (rule 1). No model, number or ranking changes. JANUARY_PROCESS.md, REGISTER.md and the lab plans live on `swarm/dec-updates`.
- **Default branch:** Commit and push all changes to `swarm/dec-updates` (create it from `main` if it does not exist). Never commit directly to `main` unless explicitly instructed—`main` runs live GitHub Actions cron workflows (`wr-model.yml`, `stats-refresh.yml`) and serves the production site.
- **No silent force pushes:** Never use `git push --force` or `git reset --hard` on shared branches, as this rewrites history and drops audit trails.
- **Handoff logging:** After any commit, log the changed file paths and test/metric deltas in `SWARM_BOARD.md`.

### Pass — Post-Week 18 "Go" Checklist (#4)

> **Fable review (owner, Dec 20):** remind the owner to have Fable look over the January work at each checkpoint in JANUARY_PROCESS.md §3, starting with the plans before any run.
> **Trigger:** Execute only **after** Week 18 (Jan 10, 2027) finishes the 2026 regular season and `data/` finishes refreshing via cron. Keep all runs on `swarm/dec-updates` until approved for merge to `main`.
> **2024 class (Dec 17 note):** its Year 3 is the 2026 season. By the builders' rule (`lcs = year − 1 if month >= 3 else year − 2`, qb_model.py) it doesn't settle until March 2027; the January runs set `lcs = 2026` explicitly (p04_years13/PLAN.md step 2), which is what makes 2011–2024 settled in January.

#### 1. Data & Pre-Flight Confirmation
- [ ] Confirm the 2026 regular season is final in `data/stats/2026.json`, and that with the explicit `lcs = 2026` override `settled_max = lcs - 2` covers `2011–2024`.
- [ ] Confirm `scripts/backtests/p04_years13/PLAN.md` matches the pre-flight findings from Pass #3 (its "Pre-flight findings" section).

#### 2. Shadow-Mode Backtest Execution (No Live Writes Yet)
- [ ] Run `p04_lab.py` in **shadow mode**:
  - Verify `LOCO` + walk-forward (`2016–2024`) **log loss** (primary), **Brier score**, **era calibration** (`2011–16` vs. `2017+`), and **AUC** with `3,000`-draw `90%` bootstrap ranges (Bonferroni-adjusted for new features).
  - P-04 step 4 (TE `rec_yd_share`, RB ridge vs. L2 logistic) **waits for 2028**; its RB receiving forms are struck (budget order in REGISTER.md, Dec 21). TE 17+ on Years 1–3 is report-only (4 positives in 2011–2023, owner Dec 17).
  - Print `R30` tier counts / QB 4-tier recheck, `N85` `BUY`-gate movers, Draft Capital Delta, and `J20` `yr_ppg` export check.
- [ ] Run the TE Year 2–3 lab (`scripts/backtests/y2_te_r13_r15/PLAN.md`, filed Dec 21) in **shadow mode**, **after** the refit (JANUARY_PROCESS §3's chain), then the Hold rookie-odds test (`scripts/backtests/hold_read/ROOKIE_PLAN.md`).

#### 3. Red-Team Gate & Atomic Promotion
- [ ] Walk winning challengers through `RED_TEAM_CHECKLIST.md` — **halt** any feature that fails out-of-sample Brier/AUC or Bonferroni bars.
- [ ] Run `node tests/site/check_syntax.mjs` and `node tests/site/check_site.mjs`.
- [ ] Log final before/after metric deltas and changed file paths in `SWARM_BOARD.md`.
- [ ] Open a Pull Request from `swarm/dec-updates` → `main` for atomic promotion of approved model updates and `J20` schema changes.
