"""Checks for scripts/backtests/feb_prospect_challengers (PLAN.md): the 2024 guard, the missing-value rule, the pass
rule's non-degenerate check, and that wr_model.schedule_ratings is the rating current_class used.
Run: python3 -I -m pytest tests/predraft/test_feb_challengers.py"""
import os
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "backtests", "feb_prospect_challengers"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import common as C  # noqa: E402
import wr_model  # noqa: E402


def test_guard_rejects_an_injected_2024_row():
    C.guard([2011, 2015, 2023])
    with pytest.raises(AssertionError):
        C.guard([2011, 2015, 2024])          # failure injection: the B2S confirmation class
    with pytest.raises(AssertionError):
        C.guard([2010, 2015])


def test_missing_value_gets_class_median_and_a_flag_never_zero():
    df = pd.DataFrame(dict(yr=[2015, 2015, 2015, 2016, 2016], college_seasons=[2.0, 4.0, np.nan, 3.0, 3.0]))
    v, f = C.with_missing(df, "college_seasons")
    assert v[2] == 3.0 and f[2] == 1.0       # the 2015 median, flagged
    assert list(f) == [0, 0, 1, 0, 0] and 0.0 not in v


def _pack(p, y, yrs, wf):
    return dict(head_p=np.array(p, float), head_y=np.array(y, float), second_p=np.array(p, float),
                second_y=np.array(y, float), yrs=np.array(yrs), wf=wf)


def test_a_variant_that_moves_nobody_fails():
    yrs = [2011, 2012, 2013, 2014] * 5
    y = [0, 1, 0, 0] * 5
    p = [20, 60, 20, 20] * 5
    wf = {c: 0.5 for c in range(2016, 2024)}
    base = _pack(p, y, yrs, wf)
    lines, ok = C.verdict(base, _pack(p, y, yrs, wf), 5)
    assert not ok and "DEGENERATE" in lines[0]


def test_schedule_ratings_matches_a_hand_case():
    # three teams, one season: A beats B by 10 at home, B beats C by 10 at home, C at A neutral, A by 10
    sc = pd.DataFrame(dict(game_id=[1, 2, 3], season=[2020] * 3, home_id=[1, 2, 3], away_id=[2, 3, 1],
                           home_score=[20, 20, 10], away_score=[10, 10, 20], neutral_site=["false", "false", "true"]))
    s = wr_model.schedule_ratings(sc)
    assert set(s) == {(2020, 1), (2020, 2), (2020, 3)}
    assert s[(2020, 1)] < s[(2020, 3)]       # A, the best team, has the easiest opponents (B and C)
    unplayed = sc.copy(); unplayed.loc[0, "home_score"] = np.nan
    assert set(wr_model.schedule_ratings(unplayed)) == {(2020, 1), (2020, 2), (2020, 3)}   # an unplayed game is dropped
