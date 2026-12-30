# The four Dec 22 2026 labs: how to rerun them

`stack_lab/` (the shown projection), `../role_v3/` (Role Forecast and usage score), `../sched_edge_v2/` (Schedule Edge), `../kdst_v2/` (kickers and D/ST). Each has a PLAN.md: what was frozen when, what was scored once,
and where to look hardest for a mistake. `out/` holds the printouts the page and METHODS quote.

Two folders outside the repo, set by environment variables: `RAW_DIR` (downloads, about 450 MB; default ~/dec22_raw) and `LAB_DIR` (working files; default ~/dec22_lab). Needs
pandas, numpy, scikit-learn, scipy, pyarrow. Every script reads those two and the repo it sits in.

    export RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab; mkdir -p $LAB_DIR
    python3 stack_lab/fetch.py                         # everything below reads these files

    # the projection
    python3 -I stack_lab/dump_frame.py REPO $RAW_DIR $LAB_DIR/frame.pkl   # the live builder's own training frame
    python3 stack_lab/run_base.py                      # ours, walk-forward (step 0: must print the recorded miss)
    python3 stack_lab/xframe.py && python3 stack_lab/join.py && python3 stack_lab/build_stack.py && python3 stack_lab/ecr.py
    python3 stack_lab/dev1.py ... dev5.py              # development, 2018-2021 only
    python3 stack_lab/confirm.py                       # 2022-2025; --veto for the season in progress
    python3 stack_lab/nocons.py; ss_nocons.py; ss_range.py; qb6.py; roof.py; roof_closed.py; ranges_check.py; midweek.py; range2026.py     # after the verdicts
    python3 stack_lab/export_model.py REPO             # writes scripts/proj/mix_model.json, then make_fixture.py REPO

    # the role
    python3 role_v3/role_build.py                      # one definition of a game, 2013 on
    python3 role_v3/role_dev1.py; role_dev2.py; role_dev3.py              # 2013-2019 only
    python3 role_v3/role_confirm.py                    # 2020-2025; --veto
    python3 role_v3/finish_lookup.py                   # after the verdicts: which games the finish odds' lookup should read
    python3 role_v3/role_export.py $LAB_DIR/role_w3.json                  # the page's RF3_W; then role_fixture.py REPO STATS_FILE

    # the schedule
    python3 sched_edge_v2/se_build.py; se_rel.py; se_loo.py
    python3 sched_edge_v2/se_dev.py ... se_dev5.py     # 2002-2013 only
    python3 sched_edge_v2/se_confirm.py; se_confirm_b.py                  # first look, second look; --veto
    python3 sched_edge_v2/se_final.py $LAB_DIR/se_w2.json                 # the page's SE2_W; then se_fixture.py REPO

    # kickers and D/ST (needs statsmodels for explore.py)
    python3 kdst_v2/fetch.py; rows.py; audit_scores.py                    # the site's own scoring code on every game since 1999, against Sleeper's box scores
    python3 kdst_v2/panel.py; ratings.py; base.py; explore.py; explore_dst.py              # 2002-2017 only
    python3 kdst_v2/forms.py dev; forms.py confirm; forms.py 2026         # the two frozen forms
    python3 kdst_v2/mixdata.py; mixdev.py                                 # Sleeper and the experts, 2018-2021 only
    python3 kdst_v2/fair.py; era.py; ahead.py; bench.py                           # after the verdicts
    python3 kdst_v2/forms.py fit                                          # the page's and kdst_log.py's K2_W

**January:** refit with 2026 in, in this order: `fetch.py`, the build steps, then `export_model.py`, `role_export.py`, `se_final.py` and `kdst_v2/forms.py fit` with their last training season
moved from 2025 to 2026, then the three fixtures. The page's tests fail until weights and fixtures agree.
