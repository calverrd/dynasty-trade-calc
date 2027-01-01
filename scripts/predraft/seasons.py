"""The dates the 2.0 models are built on, in one place (built ahead Dec 31 2026 for January; JANUARY_PLAN step 5). Until now ten files had them typed in, and a rebuild that moved nine would have run.

Four are set by hand; the rest follow from them. Nothing here reads a clock: a model moves on when somebody moves it, after the tests that come first.
When the 2026 season is final and step 3's one-time tests are read:       DONE = 2026, SHUT = 2025, HELD = ()
When the 2027 season starts (the first Tuesday refresh, September 2027):  NOW = 2027 and nothing else. DONE stays 2026 until that season is over: season.py fills in a rookie's Year 1 by itself in December
Standard library only: refresh.py and the site checks import it."""
import os

NOW = 2026         # the season being played, or just played: this season's rookies and weekly files. The next draft class is NOW + 1
DONE = 2025        # the last NFL season that is over and may be learned from: NOW - 1 while it is played, NOW once it is final
SHUT = 2024        # the first draft class whose Years 2 and on stay blank (its one-time tests aren't read yet)
HELD = (2024,)     # classes left off both pages altogether until then

FLOOR = 2011       # the owner, Dec 28 2026: no class or season before it is learned from or graded (CLAUDE.md rule 5)
THREE = min(DONE - 2, SHUT - 1)      # the newest class with Years 1-3 on file: what Prospects 2.0 learns from
FOUR = min(DONE - 3, SHUT - 1)       # the newest class with Years 2-4 on file: what Rookies 2.0 learns from
SIX = min(DONE - 5, SHUT - 1)        # the newest class with six seasons: what the career number learns from (NUMBERS.md N171: 2020 in December 2026, when that class had six)


READ = {2024: ["p2_average/january24.txt", "year2_price/fresh24.txt", "rookies_v2/january24.txt", "draft_list/out/jan.txt", "draft_list_v2/out/jan_oneqb.txt", "rookie_prices/out/class2024.txt", "short_career/out/january.txt", "alpha_filter/out/january.txt"]}      # the printouts of the one-time tests waiting for a class (JANUARY_PLAN step 3, a to d2), in scripts/backtests/. A class with none gets an empty list; one with no entry stops refit.py


def unread(c, lab=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backtests")):
    """the class's one-time tests that have no printout on file. A later class without a list of its own isn't read either: write one into READ first, empty if it has no tests (Fable, Jan 1 2027: it passed here in silence and stopped refit.py)"""
    if c > max(READ): return [f"no list for the class of {c} in seasons.py READ"]
    return [f for f in READ.get(c, []) if not os.path.exists(os.path.join(lab, f))]


OVER = (1, 11)      # the first day, month and day, a season can be called over: Week 18 has ended on January 4 to 10 in every season since 2021, and no game is played on the Monday (NUMBERS.md N318)


def last_finished(today):
    """the last finished season for the builders that go by the calendar (scripts/predraft/*_model.py, build.py): from March on, last year's; before March the year before that, unless DONE already says more.
    It refuses a DONE set too early (Fable, Dec 31): these builders run by themselves on a push, and nothing else in them asks whether the last games have been played"""
    if DONE >= today.year or DONE == today.year - 1 and (today.month, today.day) < OVER: raise ValueError(f"seasons.py says the {DONE} season is over, and on {today:%Y-%m-%d} it isn't")
    said = today.year - (1 if today.month >= 3 else 2)
    if DONE > said and unread(DONE - 2): raise ValueError(f"seasons.py says the {DONE} season is over, which finishes the class of {DONE - 2}, and its one-time tests aren't read: {', '.join(unread(DONE - 2))} (JANUARY_PLAN step 3)")      # Fable, Dec 31: a DONE pushed before the tests would have shown the class's results in the old models that evening
    return max(said, DONE)


def wrong():
    """what can't be right about the four, or nothing"""
    bad = []
    if DONE not in (NOW - 1, NOW): bad.append(f"DONE is {DONE}: it is NOW - 1 or NOW ({NOW})")
    if not FLOOR < SHUT <= DONE: bad.append(f"SHUT is {SHUT}: a class drafted after {DONE} has no Year 2 to shut")
    if SHUT not in (DONE - 2, DONE - 1): bad.append(f"SHUT is {SHUT}: with {DONE} the last finished season it is {DONE - 2} until that class's tests are read, then {DONE - 1}")      # DONE forgotten while SHUT moved built December's models again and said done; SHUT one too far opened a class nobody had asked about (Fable, Dec 31)
    if any(c < SHUT for c in HELD): bad.append(f"HELD {HELD} has a class that is open (SHUT is {SHUT})")
    return bad


assert not wrong(), wrong()
