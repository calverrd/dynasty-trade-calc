#!/usr/bin/env python3
"""Near-miss item 11 (PLAN.md): team weekly ranges, round 2's lean reworked. Execs team_range_lab/run_team_range2.py
unchanged except its variant table and lean function; round 2's rows, drafts, copula, pass rule and self-tests all
stand. Variants (k = 3): lean4 = the shrunk mean over the last 4 weeks only; lean_half = season-to-date lean x 0.5;
lean4_half = lean4 x 0.5. usage: nm_teamrange.py REPO FRAME IDS OUTDIR"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.path.join(HERE, "..", "team_range_lab")
src = open(os.path.join(TR, "run_team_range2.py")).read()
src = src.replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {os.path.abspath(TR)!r}')
WIN = 4      # PLAN item 11: the last four weeks
# a window-aware lean: same shrink (N0) and 5+ projection gate as round 2
src = src.replace('E = G[(G.week < w) & (G.position == p) & (G.proj >= LEAN_MIN)]',
                  'E = G[(G.week < w) & (G.week >= w - WINDOW) & (G.position == p) & (G.proj >= LEAN_MIN)]')
src = src.replace('N0, LEAN_MIN = 200, 5.0', 'N0, LEAN_MIN = 200, 5.0\nWINDOW = 99')
head, tail = src.split("\nVARS = ")
tail = "VARS = " + tail
tail = tail.replace('VARS = {"base": (False, False), "lean": (True, False), "shock": (False, True), "both": (True, True)}',
  'VARS = {"base": (False, False), "lean4": (True, False), "lean_half": (True, False), "lean4_half": (True, False)}')
# per-variant lean column: rows use D["lean_<variant>"]
tail = tail.replace('tr["proj"] = tr.proj + tr.lean', 'tr["proj"] = tr.proj + tr["L_" + vn]')
tail = tail.replace('T["c"] = T.proj + (T.lean if useL else 0)', 'T["c"] = T.proj + (T["L_" + vn] if useL else 0)')
tail = tail.replace('Lu["c"] = Lu.proj + (Lu.lean if useL else 0)', 'Lu["c"] = Lu.proj + (Lu["L_" + vn] if useL else 0)')
tail = tail.replace('(D[(D.season == S) & (D.week >= 4)].lean.abs() >= 0.1).any()', '(D[(D.season == S) & (D.week >= 4)]["L_" + vn].abs() >= 0.1).any()')
tail = tail.replace('order = ["shock", "lean", "both"]', 'order = ["lean_half", "lean4", "lean4_half"]')
tail = tail.replace('team_range2_rows.csv.gz', 'nm_teamrange_rows.csv.gz').replace('team_range2_out.txt', 'nm_teamrange_out.txt')
mid = '''
WINDOW = 99; LS = leans(D); WINDOW = WIN; L4 = leans(D)
# self-test (rule 4): the window must change some leans, and week 5's 4-week lean ignores week 1
Y = D[D.season == 2024].copy(); Y.loc[Y.week == 1, "ppr"] += 50; WINDOW = WIN; Ly = leans(Y); L4b = leans(D[D.season == 2024])
assert all(abs(Ly[(2024, w, p)] - L4b[(2024, w, p)]) < 1e-12 for w in range(6, 19) for p in POS), "week 1 must drop out of the 4-week lean from week 6"
assert sum(abs(LS[k] - L4[k]) > 1e-6 for k in LS) > 0, "degenerate: the 4-week window changed nothing"
say("self-tests: week 1 drops out of the 4-week lean from week 6; the window changes leans — passed")
key = list(zip(D.season, D.week, D.position))
D["L_base"] = 0.0; D["L_lean4"] = [L4[k] for k in key]; D["L_lean_half"] = [0.5 * LS[k] for k in key]; D["L_lean4_half"] = [0.5 * L4[k] for k in key]
'''
sys.argv = ["x"] + sys.argv[1:5]
g = {"__name__": "lab", "WIN": WIN}
exec(compile(head + "\n" + mid + "\n" + tail, "nm_teamrange", "exec"), g)
