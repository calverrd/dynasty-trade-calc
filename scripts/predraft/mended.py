"""Facts about drafted players that our files have wrong, checked by hand against a second source on Dec 31 2026 (scripts/backtests/inputs_check, forty_flag, no_fullbacks, short_career), and the right count of a receiver's college seasons.
One place for them: the live prospect files (wr_model.py, rbte_model.py), Prospects 2.0 (backtests/prospects_v3/live_on_b2s.py) and Rookies 2.0 read this. A key is (name as the draft file has it, draft class). NUMBERS.md N50, N311."""
import re, unicodedata      # pandas only inside the two functions that need it: the site checks read the facts with the standard library alone

# Fullbacks, out of the running back sample and given no odds (the owner, Dec 11 2026; J109). FB in the Combine file, or in the league's player file, or a college fullback
FULLBACKS = {("Owen Marecic", 2011), ("Anthony Sherman", 2011), ("Shaun Chapas", 2011), ("Shane Bannon", 2011), ("Stanley Havili", 2011), ("Bradie Ewing", 2012), ("Kyle Juszczyk", 2013), ("Tommy Bohanon", 2013), ("Kiero Small", 2014), ("Nick Bawden", 2018), ("Chandler Cox", 2019)}
# "No forty at the Combine" that our file says the other way (J108): these have a pro-day time and none from the Combine. The five it had wrong the other way are all fullbacks, above
NO_FORTY = {(n, y): 1.0 for n, y in (("Taiwan Jones", 2011), ("Bilal Powell", 2011), ("Edwin Baker", 2012), ("Marcus Lattimore", 2013), ("Chris Thompson", 2013), ("Spencer Ware", 2013), ("Marion Grice", 2014), ("Devontae Booker", 2016))}
# Share of his team's catches, %, last season with 6+ games, by rbte_model's own rule: blank in our file (four are spelled another way in the college file; Gainwell also sat out his last year)
CATCH_SHARE = {("LaMichael James", 2012): 8.4, ("Dan Herron", 2012): 11.9, ("Brandon Wilson", 2017): 2.0, ("Matthew Dayes", 2017): 12.2, ("Kenneth Gainwell", 2021): 18.1}
# A quarterback's share of his team's rushing yards, %, last college season with 6+ games, sacks out of both (qb_model.py's rule, N56): blank in our file because the college files have no box scores for these schools. From each school's own season totals
# (the addresses and the sums are in backtests/small_school_qbs/lab.py, J155; its test_ compares the two). His part of the team's sacks is taken as his part of its passes: Lauletta is the one that hangs on it (6.4 to 18.5). The owner, Jan 1 2027: fill them.
# Any later quarterback from such a school needs his line here too: without one he gets the middle passer's share, and check_mended.py names him
RUSH_SHARE = {("B.J. Coleman", 2012): 5.3, ("Brad Sorensen", 2013): 12.8, ("Jimmy Garoppolo", 2014): 5.7, ("Carson Wentz", 2016): 17.7, ("Kyle Lauletta", 2018): 18.4, ("Easton Stick", 2019): 17.0, ("Trey Lance", 2021): 24.8, ("Chris Oladokun", 2022): 9.1,
              ("Tommy Mellott", 2025): 23.4}
# Birthdays: the player-id table and Sleeper agree with each other and not with our file. None changes an odds input
BIRTHDAYS = {("Austin Pettis", 2011): "1988-05-07", ("Bhayshul Tuten", 2025): "2003-02-14", ("Malcolm Mitchell", 2016): "1993-07-20", ("Gabe Davis", 2020): "1999-04-01", ("Clayton Thorson", 2019): "1995-12-25", ("Kendrick Law", 2026): "2003-06-13",
             ("Josh Cuevas", 2026): "2003-09-15", ("Malik Washington", 2024): "2001-01-04", ("Tyler Badie", 2022): "2000-02-07", ("CJ Williams", 2026): "2003-10-23", ("Austin Proehl", 2018): "1996-06-17"}
# Board name -> how the college box scores spell him, where that isn't a nickname sync_boards.ALIAS has
COLLEGE_NAMES = {"matt fuller": "matthew fuller", "cam edwards": "camryn edwards"}
SNAPS = 2013      # the first season with snap counts in the league's files
GAMES = 5      # a college season counts at 5 games or half the schedule (prospects_v3/wr_build_inputs.py: 3, 5 and 6 tried on 2011-2023, no difference)


def norm(x):
    """wr_model.norm: the name key every predraft file joins on"""
    x = re.sub(r"['’.]", "", unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode().lower())
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", x)).strip()


def spellings(name):
    """every key he may be under in the college files"""
    from sync_boards import ALIAS
    k = norm(name); return {k} | {b for d in (ALIAS, COLLEGE_NAMES) for p in d.items() for a, b in (p, p[::-1]) if a == k}


def college_seasons(box, team_box):
    """(athlete_id, season) -> True, for every season he played. A box score lists him only when he touched the ball, so games are estimated from his touches a game, and a year with a single catch comes out as a season (short_career/PLAN.md).
    box: the player_box files, every category; team_box: the team_box files. Any school with 8 or more of its games on file; in 2020, half the schedule."""
    import numpy as np, pandas as pd
    k = ["season", "team_id", "athlete_id"]; b = box[box.athlete_id.notna() & box.team_id.notna()].astype({"athlete_id": "int64", "team_id": "int64"})
    num = lambda s: pd.to_numeric(s, errors="coerce"); g = b.groupby(k).game_id.nunique().rename("g").to_frame(); g["touch"] = 0.0
    for cat, col in (("receiving", "receptions"), ("rushing", "rushingAttempts"), ("puntReturns", "puntReturns"), ("kickReturns", "kickReturns")):
        q = b[b.category == cat]; g["touch"] = g.touch.add(q.assign(v=num(q[col]) if col in q else np.nan).groupby(k + ["game_id"]).v.max().groupby(level=k).sum(), fill_value=0)
    t = team_box[team_box.team_id.notna()].astype({"team_id": "int64"}); t = t[num(t.completionAttempts.astype(str).str.extract(r"\d+\D+(\d+)")[0]) > 0].groupby(["season", "team_id"]).game_id.nunique().rename("tg"); full = set(t[t >= 8].index)
    g = g.reset_index().merge(t.reset_index(), on=["season", "team_id"]); g = g[[(s, i) in full or (s == 2020 and ((2019, i) in full or (2021, i) in full)) for s, i in zip(g.season, g.team_id)]]; gp = g.g.values.astype(float)
    for _ in range(60): gp = np.minimum(g.tg.values, g.g.values / np.maximum(1 - np.exp(-g.touch.values / np.maximum(gp, 1e-9)), 1e-6))
    return set(zip(*(g.loc[gp >= np.minimum(GAMES, .5 * g.tg.values), c] for c in ("athlete_id", "season"))))


def games(W, snaps, players):
    """The owner's rule of Dec 21 2026 for backs, receivers and tight ends: a game is a week with an offensive snap, or a target, a carry or a pass; so a week with only a tackle on a kick isn't one. Snap counts are on file from 2013: before that, any stat line.
    W: the weekly stat file (player_id, season, week, targets, carries, attempts); snaps: the snap files (season, week, pfr_player_id, offense_snaps); players: the player file (pfr_id, gsis_id). Gives (player_id, season, week), once each. The caller cuts the weeks and the season type first."""
    import pandas as pd
    ids = players[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id"); s = snaps[snaps.offense_snaps > 0].merge(ids, left_on="pfr_player_id", right_on="pfr_id").rename(columns={"gsis_id": "player_id"})
    k = ["player_id", "season", "week"]; line = W[(W.season < SNAPS) | (W[["targets", "carries", "attempts"]].fillna(0).sum(axis=1) > 0)]
    return pd.concat([line[k], s[k]]).astype({"season": "int64", "week": "int64"}).drop_duplicates()
