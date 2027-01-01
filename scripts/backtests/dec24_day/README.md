# The Dec 24 day lab: how to rerun it

PLAN.md has every part (R, P, W, U, S, T, T2, V, X, Y, Z, AA): what was filed when, what was scored once, and the results. `out/` has the printouts. `fable_follow_up.md` is the answer to Fable's review; its two questions at the end were still open on Dec 24.

The data isn't in the repo. Two folders outside it: `RAW_DIR` (downloads, about 1.8 GB) and `LAB_DIR` (working files, about 1.2 GB).

    export RAW_DIR=~/raw LAB_DIR=~/lab REPO=<a clone of main>; mkdir -p $LAB_DIR
    export SL=~/sl; mkdir -p $SL; cp $REPO/scripts/backtests/stack_lab/*.py $REPO/scripts/backtests/role_v3/*.py $SL/   # some parts import both labs from one folder

1. **Downloads and shared tables:** stack_lab/README.md on main (`fetch.py`, `dump_frame.py`, `run_base.py`, `xframe.py`, `join.py`, `build_stack.py`, `ecr.py`, then role_v3/`role_build.py`). They write frame.pkl, base_oof.pkl, xframe.pkl, joined.pkl, stack.pkl, ecr.pkl, role_new.pkl and role_old.pkl.
2. **Also in RAW_DIR for this lab,** from the nflverse-data releases on GitHub: weekly rosters (`ros_<year>.csv`, 2002 on), play-by-play (`pbp/`), draft_picks.csv and combine.csv; and ffopportunity's weekly files back to 2006 (`ep_<year>.csv`).
3. **This lab's own tables:** `targets.py` (2003-2008 targets from play text), `rookie_frame.py REPO RAW_DIR $LAB_DIR/y2f.pkl`, `rookies_old.py 1` and `2` (rookies_old1.pkl, rookies_old2.pkl), `edge.py`, `exits.py`, `mates.py`, `wkfeat.py`, `rf_dev.py build`, `wk_page.py` (wk_page.pkl).
4. Then each part's script; its first lines say what it reads.

**For January:** the shared Year 2-3 gate (../y2_shared/PLAN.md) needs steps 1 to 3 as far as rookies_old2.pkl. Numbers can differ in the last digit or two on newer downloads: nflverse corrects old games.
