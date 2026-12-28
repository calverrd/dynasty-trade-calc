# How agents work on this project

## Roles
- Builder (claude): makes the changes.
- Checker (claude or gemini): reviews the builder's changes.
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
- Say plainly when something is untested or a guess.
