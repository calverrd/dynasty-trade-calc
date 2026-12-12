# Lab 44: four prospect-model inputs from an outside newsletter's class notes (Dec 11 2026)

Owner's request. Each idea tested in our own form against the shipped RB / TE prospect fits
(scripts/predraft/rbte_model.py, imported unchanged), each draft class held out and walk-forward from 2016, 90%
ranges by resampling classes, thresholds from the training classes only. Pass rule written before any run (F2's).

- l44_common.py: the shipped fits with room for one extra input, scoring and resampling.
- l44_step0.py: the replica reproduces data/predraft-rb.json and predraft-te.json held-out odds exactly (run first).
- l44_seasons.py SCRATCH_ROOT CACHE_DIR: build.py's own college match run in a scratch copy of the repo, saving each
  drafted RB / TE's college seasons to seasons44.pkl (not committed). Needed by N2 and N4.
- l44_run.py [N1 N1b N2 N3 N4te N4rb]: the tests. Printout: l44_out.txt.
- l44_n3v.py: Gemini's four variations on N3 (smooth or swapped forms), filed before the run. Printout:
  l44_n3v_out.txt. All four worse than the shipped fit.

Result: none passes. N3 (RB drafted before 22 with a top-quarter best reception share) pointed the right way at every
view with a range touching zero: retest once the 2025 class settles (NOTES F9).
