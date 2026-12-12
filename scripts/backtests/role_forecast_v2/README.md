# Role Forecast v2 and the finish ranges' first build (committed Dec 11 2026, patch 124; R41-05)

fit.py (v1 weights re-scored), blend.py / blend_r2.py / final_blend.py (last 4 games blended with the season,
blend_w.json), v2grade.py / v2report.py (v1 against v2 on the Weekly Report lists), ranges.py / ranges100.py / topk.py
(the first finish-range tables; scripts/report/build_ranges.py --grade is the shipped grade). bp.py, bp2.py (breakpoints) and sit.py build
the windows table (W2.pkl) these read.
scripts/backtests/role_forecast_blend.py already reproduces the shipped Role Forecast numbers from the repo alone.
Paths are the builder's sandbox; saved inputs are not committed.
