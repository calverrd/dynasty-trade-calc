"""J74, step 1: whole made-up dynasty leagues at each summer's real prices (prices.py), written the way the page reads its own files. No result read.
  python leagues.py TRADE_LAB [SEEDS]      -> TRADE_LAB/leagues/K_YYYY_S.json (K = league A-D, S = seed)
Each file: ktc.json and FantasyCalc's cache as the page fetches them, Sleeper's league, users and rosters, and `row`: which line of prices.csv each made-up id is.
Men get made-up names and ids, so nothing the site knows about anyone today (odds, injuries, news, stats) can reach a trade of 2015."""
import importlib.util, json, os, string, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location("j73", os.path.join(HERE, "lab.py")); J = importlib.util.module_from_spec(s); s.loader.exec_module(J)
SIZE = {12: 24, 24: 13}      # men a team: 24 with 12 teams; with 24 teams the price list (320) allows 13. A summer whose list is shorter (2020-2023: 282 to 309 men) gets the most that leaves two men free (size())
NOISE, TASTE = .25, .20      # judgement: how far a man goes from his price (sd, in log places), and how far a team that likes youth (or age) moves a man 4 years from 26 (sd over teams). They make some teams young and weak now, some old and strong
CAP = dict(QB=(3, 4), RB=(9, 9), WR=(11, 11), TE=(3, 3)); CAP24 = dict(QB=(2, 2), RB=(5, 5), WR=(6, 6), TE=(2, 2))      # most men a team takes at a position (one QB, superflex)


def names(n): L = [c for c in string.ascii_lowercase if c not in "ivx"]; return [f"Zo {'Q' + L[i // 529 % 23] + L[i // 23 % 23] + L[i % 23] + 'ab'}" for i in range(n)]
def size(l, n): return min(SIZE[l["teams"]], (n - 2) // l["teams"])
def slots(l): return ["QB"] * l["QB"] + ["RB"] * l["RB"] + ["WR"] * l["WR"] + ["TE"] * l["TE"] + ["FLEX"] * l["fx"] + ["SUPER_FLEX"] * l["sf"]


def fc_value(d, f, rec):
    """FantasyCalc's own dynasty value for a man at his place: today's list, which falls off faster than KeepTradeCut's (the page grades a trade on both and mixes them, so each needs its own curve)"""
    F = json.load(open(os.path.join(HERE, "..", "..", "..", "data", "fc", f"fc-{'sf' if f == '2' else '1qb'}-ppr{'1' if rec == 1 else '05'}-none.json"))); i = F["fields"].index("val"); c = np.sort([float(x[i] or 0) for x in F["players"]])[::-1]; assert len(c) >= 320 and c[0] > 9000 > 500 > c[319]
    return np.interp(d[f"p{f}"].values, np.arange(1, len(c) + 1), c).round().astype(int)


def draft(d, l, rng):
    """a snake draft off the summer's prices: each team takes the man it rates highest among those it has room for, starters covered by the end"""
    T, R = l["teams"], size(l, len(d)); cap = {p: v[l["sf"]] for p, v in (CAP if T < 20 else CAP24).items()}; pos, lp, a = d.pos.values, np.log(d.p.values), np.clip((d.age.values - 26) / 4, -1.5, 2.5); taste = rng.normal(0, TASTE, T); see = lp[None] + rng.normal(0, NOISE, (T, len(d))) + taste[:, None] * a[None]
    free, team, have = np.ones(len(d), bool), [[] for _ in range(T)], [dict.fromkeys(J.POS, 0) for _ in range(T)]
    for r in range(R):
        for t in (range(T) if r % 2 == 0 else range(T - 1, -1, -1)):
            short = [p for p in J.POS if have[t][p] < l[p]]; left = R - r; must = short if sum(l[p] - have[t][p] for p in short) >= left else J.POS      # the last rounds go to the spots still empty
            ok = free & np.isin(pos, [p for p in must if have[t][p] < cap[p]]); ok = ok if ok.any() else free; assert ok.any(), "the price list ran out of men"; i = int(np.argmin(np.where(ok, see[t], 99))); team[t].append(i); free[i] = False; have[t][pos[i]] += 1
    return team, taste


def write(k, y, seed, D, out):
    l = J.LG[k]; kind = J.FMT[k].replace("x", ""); f = kind[0]; d = D[D.yr == y].assign(p=lambda q: q[f"p{kind}"]).sort_values("p"); d = d[d.p <= 320].reset_index(); rng = np.random.default_rng(7400 + 100 * y + 10 * "ABCD".index(k) + seed); team, taste = draft(d, l, rng); n = len(d); nm = names(n); sid = [str(9000000 + i) for i in range(n)]
    red = J.money(d, dict(l, tep=0.), k); T = l["teams"]; fcv = fc_value(d, f, l["rec"]); V = lambda c: d[c].astype(int).tolist(); v = {q: (V(f"v{q}"), V(f"v{q}t"), V(f"v{q}T")) for q in "12"}; z = lambda q, i: dict(value=v[q][0][i], tep=dict(value=v[q][1][i]), tepp=dict(value=v[q][2][i]), teppp=dict(value=v[q][2][i]))
    ktc = dict(updatedAt="2026-09-08T12:00:00.000Z", count=n, players=[dict(playerName=nm[i], position=d.pos[i], team="FA", age=round(float(d.age[i]), 1), sleeperId=sid[i], oneQBValues=z("1", i), superflexValues=z("2", i)) for i in range(n)])
    fc = dict(updated="2026-09-08T12:00:00.000Z", params=dict(isDynasty=True, numQbs=int(f), numTeams=12, ppr=l["rec"], tep="none"), fields=["sleeperId", "name", "pos", "team", "age", "val", "rval", "t30"], pickFields=["name", "val", "id"], picks=[], players=[[sid[i], nm[i], d.pos[i], "FA", round(float(d.age[i]), 1), int(fcv[i]), int(red[i]), 0] for i in range(n)])
    L = "900000000000000002"; sc = dict(pass_yd=l["py"], pass_td=l["ptd"], pass_int=l["pint"], pass_2pt=2, rush_yd=.1, rush_td=6, rush_2pt=2, rec=l["rec"], rec_yd=.1, rec_td=6, rec_2pt=2, fum_lost=-2, bonus_rec_te=l["tep"]); st = slots(l); bench = size(l, n) - len(st)
    league = dict(league_id=L, name="Test League", season="2026", status="in_season", total_rosters=T, roster_positions=st + ["BN"] * bench, scoring_settings=sc, settings=dict(playoff_teams=6 if T < 20 else 12, playoff_week_start=15, num_teams=T, type=2, reserve_slots=0, taxi_slots=0, draft_rounds=4 if T < 20 else 3, leg=1))
    users = [dict(user_id=f"u{t + 1}", display_name=f"Team{t + 1}", metadata=dict(team_name=f"Team {t + 1}")) for t in range(T)]
    rosters = [dict(roster_id=t + 1, owner_id=f"u{t + 1}", players=[sid[i] for i in team[t]], reserve=[], taxi=[], starters=[sid[i] for i in team[t][:len(st)]], settings=dict(wins=0, losses=0, ties=0, fpts=0, fpts_decimal=0, ppts=0, ppts_decimal=0, fpts_against=0, fpts_against_decimal=0)) for t in range(T)]
    json.dump(dict(k=k, yr=int(y), seed=seed, slots=st, lg=dict(id=L, numTeams=T, isSf=bool(l["sf"]), ppr=l["rec"], tep=l["tep"], slots=st), ktc=ktc, fc=fc, body={f"/league/{L}": league, f"/league/{L}/users": users, f"/league/{L}/rosters": rosters, f"/league/{L}/traded_picks": [], "/state/nfl": dict(season="2026", season_type="regular", week=1, display_week=1, leg=1, league_season="2026")},
                   row={sid[i]: int(d["index"][i]) for i in range(n)}, taste=[round(float(x), 3) for x in taste]), open(os.path.join(out, f"{k}_{y}_{seed}.json"), "w"))
    return [np.mean([d.age[i] for i in t]) for t in team], taste


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    import pandas as pd
    lab, S = sys.argv[1], int(sys.argv[2]) if len(sys.argv) == 3 else 3; out = os.path.join(lab, "leagues"); os.makedirs(out, exist_ok=True); D = pd.read_csv(f"{lab}/prices.csv"); q = [write(k, y, s_, D, out) for k in "ABCD" for y in J.YEARS for s_ in range(S)]
    a, t = np.concatenate([x[0] for x in q]), np.concatenate([x[1] for x in q]); print(f"{len(q)} leagues; a team's average age {a.mean():.1f}, from {np.percentile(a, 5):.1f} to {np.percentile(a, 95):.1f} (5% to 95%); its age goes with its taste, correlation {np.corrcoef(a, t)[0, 1]:.2f}"); assert np.corrcoef(a, t)[0, 1] < -.5
