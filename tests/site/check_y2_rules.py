"""Self-test of the Year 2-3 builders' shared rules (scripts/y2/y2_rules.py), from Gemini's Rookies tab audit (Dec 14).
Made-up inputs only, no network, no pandas. Each case also runs the rule the builders used before, and must catch it
(CLAUDE.md rule 4: a test that can't tell the old rule from the new one fails):
  1. current_season: a schedule with next season posted (May) and no game played -> this season, not next
  2. season_end: a 2026 rookie after Week 17 (16 team games) is not at season end; after Week 18 he is; a finished
     16-game season (2022's two teams) still ends at 16; a mid-season row never does
  3. league_weeks: a player with no team, after Week 14 and after Week 17 of a 17-game season with byes in Weeks 5-14:
     the median team's games (13, 16), not every week number seen (14, 17); after Week 18, all 17
  4. write_json_atomic: a write that fails (NaN with allow_nan=False) leaves the old file as it was; a good one replaces it
usage: python3 tests/site/check_y2_rules.py [repo root]"""
import json, math, os, sys, tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
sys.path.insert(0, os.path.join(ROOT, "scripts", "y2"))
import y2_rules as R  # noqa: E402

res = []
def ok(msg, cond, extra=""):
    res.append(bool(cond)); print(f"{'ok  ' if cond else 'FAIL'} {msg}{'' if cond or not extra else ' :: ' + str(extra)}")

# ---------------------------------------------------------------- 1. the current season
games = [(2025, 24.0)] * 272 + [(2026, 17.0)] * 200 + [(2026, None)] * 72 + [(2027, float("nan"))] * 272
old = max(s for s, _ in games)
ok(f"the schedule's newest season is 2027 (the old rule's read: {old}), so the case can tell the rules apart", old == 2027)
ok(f"current season with the 2027 schedule posted and no 2027 game played: {R.current_season(games)}", R.current_season(games) == 2026)
ok("once a 2027 game is played, 2027", R.current_season(games + [(2027, 21.0)]) == 2027)

# ---------------------------------------------------------------- 2. season end
cases = [  # (label, k, last, yr, last_done, want)
    ("2026 rookie after Week 17: 16 team games, season not over", 16, 16, 2026, 2025, False),
    ("2026 rookie after Week 18: 17 games, the season over", 17, 17, 2026, 2026, True),
    ("2022 rookie on a 16-game team, season over", 16, 16, 2022, 2025, True),
    ("2021 rookie's Week 12 row (not his last)", 11, 17, 2021, 2025, False),
    ("2026 rookie after Week 10 (9 games)", 9, 9, 2026, 2025, False),
]
oldrule = lambda k, last: (k == last) & (k >= 16)
for lab, k, last, yr, ld, want in cases:
    ok(f"season end, {lab}: {R.season_end(k, last, yr, ld)}", R.season_end(k, last, yr, ld) == want)
ok("the old rule called the 2026 rookie's Week 17 row the season's end (so case 1 catches it)", oldrule(16, 16) is True)
# (Dec 18, R51) each team's own season length: a 17-game team whose data stops at 16 games is not "season over"; a
# 16-game team (2020, or 2022's BUF / CIN) is at 16
sched = [(2022, "BUF", "NYJ")] * 8 + [(2022, "MIA", "BUF")] * 8 + [(2022, "KC", "DEN")] * 9 + [(2022, "LV", "KC")] * 8 + [(2020, "GB", "CHI")] * 16
TL = R.team_season_games(sched)
ok(f"team season length: 2022 BUF {TL[(2022, 'BUF')]}, 2022 KC {TL[(2022, 'KC')]}, 2020 GB {TL[(2020, 'GB')]}", (TL[(2022, 'BUF')], TL[(2022, 'KC')], TL[(2020, 'GB')]) == (16, 17, 16))
r51 = [  # (label, k, last, yr, last_done, n, want)
    ("2022 KC (17 games) with only 16 on file: not season over (failure injection; the old 16 said yes)", 16, 16, 2022, 2025, 17, False),
    ("2022 KC after its 17th game", 17, 17, 2022, 2025, 17, True),
    ("2022 BUF (16 games) after its 16th", 16, 16, 2022, 2025, 16, True),
    ("2020 GB after its 16th", 16, 16, 2020, 2025, 16, True),
]
for lab, k, last, yr, ld, n, want in r51:
    ok(f"season end (R51), {lab}: {R.season_end(k, last, yr, ld, n)}", R.season_end(k, last, yr, ld, n) == want)
ok("the old fixed 16 gets the first R51 case wrong (so it tells the rules apart)", R.season_end(16, 16, 2022, 2025) is True)

# ---------------------------------------------------------------- 3. weeks for a player with no team on record
def season(through, n_teams=32):   # byes in Weeks 5-14, spread over the teams
    tw = {}
    for t in range(n_teams):
        bye = 5 + t % 10
        tw[(2026, f"T{t}")] = [w for w in range(1, through + 1) if w != bye]
    return tw
for through, want, oldwant in ((14, 13, 14), (17, 16, 17), (18, 17, 17)):
    tw = season(through)
    old_weeks = sorted({w for (s, _), ws in tw.items() if s == 2026 for w in ws})[:17]
    got = R.league_weeks(tw, 2026, 17)
    ok(f"no team on record, after Week {through}: {len(got)} games (median team {want}; every week number read {len(old_weeks)})", len(got) == want and len(old_weeks) == oldwant)
ok("after Week 17 the old read was 17 games, the season's length (stage 2's \"season over\")", len(sorted({w for (s, _), ws in season(17).items() for w in ws})[:17]) == 17)
ok("a season with no games yet: no weeks", R.league_weeks({}, 2026, 17) == [])

# ---------------------------------------------------------------- 4. atomic write
d = tempfile.mkdtemp(prefix="y2rules-"); p = os.path.join(d, "rookie-y2.json")
json.dump({"keep": 1}, open(p, "w"))
try:
    R.write_json_atomic(p, {"bad": math.nan}, allow_nan=False); raised = False
except ValueError:
    raised = True
ok("a failed write raises and leaves the old file as it was", raised and json.load(open(p)) == {"keep": 1})
R.write_json_atomic(p, {"new": 2}, separators=(",", ":"))
ok("a good write replaces it, with no .tmp left", json.load(open(p)) == {"new": 2} and not os.path.exists(p + ".tmp"))
# the old write: open(OUT, "w") then json.dump, which empties the file before it fails
q = os.path.join(d, "old.json"); json.dump({"keep": 1}, open(q, "w"))
try:
    with open(q, "w") as f: json.dump({"bad": math.nan}, f, allow_nan=False)
except ValueError:
    pass
ok("the old write left a broken file in the same case (so this case catches it)", open(q).read() != json.dumps({"keep": 1}))

print(f"\n## Year 2-3 rules: {sum(res)} of {len(res)} passed")
sys.exit(0 if all(res) else 1)
