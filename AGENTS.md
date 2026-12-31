# How agents work on this project

Every agent working in this repo (Gemini, Claude, Codex, Copilot, Antigravity or any other model or tool) reads
[CLAUDE.md](CLAUDE.md) before doing anything and follows it; it says to read [NOTES.md](NOTES.md) first for how the site
works. If this file and CLAUDE.md ever seem to disagree, CLAUDE.md wins.

## Roles
- Builder (claude): makes the changes.
- Checker (claude or gemini): reviews the builder's changes.
- Scout (gemini): finds new ideas and sources; scores nothing.
- Who does what (owner, Dec 28 2026), until Neon's usage runs out:
  - Opus 5.6 builds and runs the tests.
  - Fable 5.2 checks the numbers and the code.
  - Gemini Neon gives finished pages their Gemini check (CLAUDE.md rule 7) first, then
    one research job at a time, then a second opinion when Opus and Fable disagree. It
    doesn't build, rerun tests or review long code. It works in its own copy and never
    commits or pushes.
  - When Neon is out: Opus and Fable carry on. A page still waits for a Gemini check.
- A scout's idea gets the same filed plan, one run and Fable check as any other.
- No agent reviews its own work.
- A task is not done until the checker has confirmed the fixes.

## Workflow
1. Work on the branch swarm/dec-updates. Never commit to main.
2. Builder writes a change report: what changed, why, which files,

   how it was tested, and anything it is unsure about.

3. Checker reviews the report and the diff, and lists each

   disagreement with evidence.

4. Builder fixes each point or explains why not. Checker confirms.
5. Stop and wait. Nothing goes to main until the owner types "push".

## When agents disagree
- Do not overrule each other. Show both positions with the

  evidence and ask the owner to decide.

## Project rules
- Playoffs pause until after NFL Week 18: no changes to live models,

  numbers, or rankings. Bug fixes and wording only.
- Every hand-set number must be documented with its source.
- Model fits use every season the data supports, from 2011 on (the

  floor: nothing before 2011 trains, grades, checks or picks a form). A shorter window

  needs a stated reason.
- Anything new must be graded and shown to beat its source.
- Audits should improve accuracy, not only list problems.
- Public repo: no real name or personal email in files or commits.

  Use the GitHub noreply address. Keep Sleeper league IDs and
  trade IDs out.
- Public repo: no outside analyst, their guide or site, and no paid
  service, named anywhere (owner, Dec 17 and again Dec 30 2026): files,
  folder names, code, commit messages. Say "guide A", "analyst 2",
  "a paid service". Sources the site credits (its value, projection,
  stats, news and schedule feeds) keep their names. No paid service's data goes in.
- Say plainly when something is untested or a guess.
