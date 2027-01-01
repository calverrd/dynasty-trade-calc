"""mended.py held against itself, against the lab's inputs files and against made-up college and league files. No network, no player's result printed.
    python3 check_mended.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); V3 = os.path.join(HERE, "..", "backtests", "prospects_v3"); sys.argv = sys.argv[:1]; sys.path[:0] = [HERE, V3]; import mended as M
n = 0
def ok(t, c, x=""):
    global n; print(("ok   " if c else "FAIL ") + t + ("" if c else f" :: {x}")); n += not c

I = {p: pd.read_csv(os.path.join(V3, f"{p.lower()}_inputs.csv")) for p in ("QB", "RB", "WR", "TE")}; who = {p: set(zip(d.name, d.yr)) for p, d in I.items()}; every = set().union(*who.values())
for t, k, inside in (("fullbacks", M.FULLBACKS, who["RB"]), ("Combine flags", M.NO_FORTY, who["RB"]), ("catch shares", M.CATCH_SHARE, who["RB"]), ("birthdays", M.BIRTHDAYS, every)): ok(f"every one of the {len(k)} {t} is a player in the lab's files, by name and class", set(k) <= inside, set(k) - inside)
ok("nobody is on two running back lists", not (M.FULLBACKS & (set(M.NO_FORTY) | set(M.CATCH_SHARE))) and not set(M.NO_FORTY) & set(M.CATCH_SHARE))
off = {k: abs((pd.Timestamp(v) - (pd.Timestamp(f"{k[1]}-04-28") - pd.Timedelta(days=365.25 * float(a)))).days) for k, v in M.BIRTHDAYS.items() for d in I.values() for a in d[(d.name == k[0]) & (d.yr == k[1])].age if pd.notna(a)}; ok(f"each birthday is another day than the file has now ({len(off)} compared), and within a year and a month of it", len(off) >= 9 and all(20 < v < 400 for v in off.values()), off)
ok("a nickname is found from either side, and a plain name is only itself", M.spellings("Hollywood Smothers") == M.spellings("Daylan Smothers") == {"hollywood smothers", "daylan smothers"} and M.spellings("Matt Fuller") == M.spellings("Matthew Fuller") and M.spellings("Bijan Robinson") == {"bijan robinson"})

# made-up college seasons: team 1 plays 12 games a year, team 2 too, team 3 has 5 games on file
box, team = [], []
for y in (2021, 2022, 2023, 2024):
    for t, k in ((1, 12), (2, 12), (3, 5)): team += [dict(season=y, team_id=t, game_id=y * 1000 + t * 100 + g, completionAttempts="20/30") for g in range(k)]
def plays(who_, y, t, games, catches): box.extend(dict(season=y, team_id=t, athlete_id=who_, game_id=y * 1000 + t * 100 + g, category="receiving", receptions=catches) for g in range(games))
plays(10, 2021, 1, 1, 1); plays(10, 2022, 1, 12, 5); plays(10, 2023, 2, 12, 5); plays(10, 2024, 2, 11, 6)      # one catch in Year 1, then two schools
plays(11, 2021, 1, 2, 9); plays(11, 2022, 1, 12, 5)      # nine catches a game in two games: he was hurt, not quiet
plays(12, 2021, 3, 5, 5); plays(12, 2022, 1, 12, 5)      # a school with 5 games on file
s = M.college_seasons(pd.DataFrame(box), pd.DataFrame(team)); got = {w: sorted(int(y) for i, y in s if i == w) for w in (10, 11, 12)}
ok("a year with one catch counts, and so do both schools", got[10] == [2021, 2022, 2023, 2024], got); ok("a year cut short after two busy games doesn't", got[11] == [2022], got); ok("nor does a school with hardly a game on file", got[12] == [2022], got)

# made-up league weeks: b has a snap and no stat line, c only a tackle on a kick
W = pd.DataFrame([dict(player_id=p, season=y, week=w, targets=t, carries=0, attempts=0) for p, y, w, t in (("a", 2024, 1, 3), ("a", 2024, 2, 0), ("c", 2024, 1, 0), ("a", 2012, 1, 0))]); S = pd.DataFrame([dict(season=2024, week=w, pfr_player_id=p, offense_snaps=k) for p, w, k in (("A", 1, 40), ("A", 2, 5), ("B", 1, 12), ("C", 1, 0))]); P = pd.DataFrame(dict(pfr_id=["A", "B", "C"], gsis_id=["a", "b", "c"]))
g = M.games(W, S, P); rows = sorted(g.itertuples(index=False, name=None)); ok("a snap is a game with or without a stat line, once a week; a tackle on a kick isn't; before 2013 any stat line is", rows == [("a", 2012, 1), ("a", 2024, 1), ("a", 2024, 2), ("b", 2024, 1)], rows)
ok("no snap file for a season loses nothing that has a touch", sorted(M.games(W, S.iloc[:0], P).itertuples(index=False, name=None)) == [("a", 2012, 1), ("a", 2024, 1)])

# what the 2.0 prospect model reads now, against the live files
import live_on_b2s as L
D, _ = L.frame("WR"); f, _ = L.live("WR"); m = D[D.yr >= 2011].merge(f[["yr", "pick", "ed"]].rename(columns={"ed": "site"}), on=["yr", "pick"]); q = m[m.ed != m.site]; ok(f"receivers: {len(q)} of {len(m)} are read another way than the live file has them, {int((q.site == 1).sum())} of them no longer short", len(q) >= 88 and (q.ed == 0).sum() >= 88 and q.ed.isin([0, 1]).all(), len(q))
ok("and the odds use it", all(x[1] == e for x, e in zip(D[D.yr >= 2011].X, D[D.yr >= 2011].ed)))
R, _ = L.frame("RB"); r = R.assign(k=list(zip(R.n, R.yr))).set_index("k"); ok("backs: no fullback, eight flags and five shares put right", not set(r.index) & M.FULLBACKS and all(r.X[k][2] == 1 for k in M.NO_FORTY) and all(abs(r.X[k][1] - v / 100) < 1e-9 for k, v in M.CATCH_SHARE.items()))
# quarterbacks from schools the college files don't cover: the shares are J155's own sums, they reach the odds and his row, a share our file has is never written over, and nobody is left out in silence
sys.path.insert(0, os.path.join(V3, "..", "small_school_qbs")); import importlib.util as U; s_ = U.spec_from_file_location("j155", os.path.join(V3, "..", "small_school_qbs", "lab.py")); J = U.module_from_spec(s_); s_.loader.exec_module(J)
ok("the nine rushing shares are the schools' own totals, by J155's sum", set(M.RUSH_SHARE) == set(J.TOTALS) and all(abs(100 * J.share(k) - v) < .0501 for k, v in M.RUSH_SHARE.items()), {k: round(100 * J.share(k), 2) for k in J.TOTALS})
Q, _ = L.frame("QB"); B, _ = L.frame("QB", filled=False); key = lambda d: d.assign(k=list(zip(d.n, d.yr))).set_index("k"); q, b = key(Q), key(B); hole = lambda d: {k for k, x in zip(d.index, d.X) if k[1] >= 2011 and np.isnan(x[1])}
ok("without them those nine are blank, with them the odds and his row have them", hole(b) >= set(M.RUSH_SHARE) and all(abs(q.X[k][1] - v / 100) < 1e-9 and q.cs[k] == v and q.ty[k] == L.QB.qtype(v / 100) for k, v in M.RUSH_SHARE.items()))
ok("nobody else's share moves", len(Q) == len(B) and all(np.array_equal(x, y, equal_nan=True) for x, y, w in zip(Q.X, B.X, zip(Q.n, Q.yr)) if w not in M.RUSH_SHARE))
ok("no quarterback the odds are fit on is without one", not {k for k in hole(q) if k[1] <= L.LAST}, sorted(hole(q)))
for k in sorted(k for k in hole(q) if k[1] > L.LAST): print(f"NOTE {k[0]}, class of {k[1]}: no rushing share on file, so he gets the middle passer's. His school's season totals go through J155's sum into mended.py RUSH_SHARE")
print("all passed" if not n else f"{n} failed"); sys.exit(bool(n))
