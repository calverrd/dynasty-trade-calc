# Year 2-3 odds: stage 2 (the live update in Years 2 and 3) and the QB work (committed Dec 11 2026, patch 124; R41-05)

y2s2/: build.py builds the panel from data/rookie-y2.json and nflverse weekly stats; model.py fits and grades held out by
draft class at C = 0.1 / 0.3 / 1.0 (out_model_C*.txt; 0.3 shipped); forward.py is the time-ordered check
(out_forward.txt). model.py imports _pairs from y2lab/lab.py.
y2qb/: the QB Year 2-3 research (build.py, ev*.py, s2*.py, live.py) behind the QB block of scripts/y2/y2_model.py and
y2_stage2.py.
y2lab/: the Dec 5 audit of the Year 2-3 model (a1-a3, ev1-ev6 and their printouts; lab.py holds shared helpers).
Paths are the builder's sandbox (/home/claude/..., /tmp/nfl for nflverse files); saved pickles are not committed.
