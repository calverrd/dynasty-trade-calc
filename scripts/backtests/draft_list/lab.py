"""J65. One rookie draft list a league: three quarters the market's price, a quarter our value. PLAN.md has the rule; the frozen formula is in value().

  python3 -I lab.py --history RAW            the list against the market, every finished class (out/history_now.txt, .json). out/history.txt and .json are that on Dec 24 2026, with the odds of that day: the floors January's exam goes by. They and locked_2024.csv are never written again
  python3 -I lab.py --checks RAW [DRAFTS.json]  what Fable asked for (Dec 24): draft slot in place of the odds, past classes only, a looser room, real drafts (out/checks.txt)
  python3 -I lab.py --settings RAW           which league settings move the list enough to keep in the file (out/settings.txt)
  python3 -I lab.py --build RAW OUT.json     data/draft-list.json: what each outcome and each rookie pick is worth, by league settings
  python3 -I lab.py --cases RAW LIST.json    tests/site/fixtures/draft_list_cases.json: the 2023 class valued here, for the page's own maths to match
  python3 -I lab.py --jan RAW [DRAFTS.json]  the 2024 class, once (out/jan.txt). Refuses until the 2026 regular season is final

RAW: stats_player_week_YYYY.csv (2011 on), draft_picks.csv and games.csv from nflverse (scripts/refresh/fetch_nflverse.py). Everything else is in the repo:
the odds (../prospects_v3/live_on_b2s.csv, each finished class scored by a fit that never saw it) and the market orders (market_orders.csv).
DRAFTS.json: ../j33_rookie_order/fetch_drafts.py's file, outside the repo. No league, manager or draft is named here: League A-D are the owner's four lineups."""
import json, os, subprocess, sys, tempfile, warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(ROOT, "scripts", "predraft")]; import seasons      # the classes and seasons it learns from go by the 2.0 models' dates (Dec 31 2026; until then 2023 and 2025 were typed in here, and a rebuild after the season would have left the new one out)
CLASSES, LAST = range(seasons.FLOOR, seasons.THREE + 1), seasons.DONE
warnings.filterwarnings("ignore")
POS = ["QB", "RB", "WR", "TE"]
W_MARKET = 0.75         # NUMBERS.md N229: the market's half of the list
YEARS = 5               # N230: worth = Years 1-5 (Years 1-3 is what a class is graded on)
MIN_G = 6               # N230: games a man needs to count toward the lineups and the replacement level
CURVE_SLOTS = 60        # N230: rookie picks the market's worth curve is learned on
MARKS = {"QB": (24, 20, 16), "RB": (16, 14, 12), "WR": (16, 14, 12), "TE": (14, 12, 10)}      # star / hit / starter: the Prospects 2.0 Beta marks


def L(teams, rb, wr, fx, sf, rec=1.0, tep=0.0, ptd=6.0, py=0.04, pint=-2.0, b100=0.0):
    return dict(teams=teams, QB=1, RB=rb, WR=wr, TE=1, fx=fx, sf=sf, rec=rec, tep=tep, ptd=ptd, py=py, pint=pint, b100=b100)


#            lineup and scoring; the market order it drafts in; rounds
LEAGUES = {"A": (L(12, 2, 3, 3, 1, tep=.5, b100=1.0), "sf", 4), "B": (L(24, 1, 2, 2, 0, tep=.5, pint=-4.0), "sf", 3),
           "C": (L(12, 2, 2, 1, 0, py=.05), "1qb", 5), "D": (L(12, 2, 2, 1, 0, rec=.5), "1qb", 5)}


class Lab:
    def __init__(self, raw, last, first=2011, odds=None):
        """last = the last season whose results may be read; first, odds: older.py's, for classes 2005-2010"""
        c = ["player_id", "position", "season", "week", "season_type", "passing_yards", "passing_tds", "passing_interceptions", "sack_fumbles_lost", "passing_2pt_conversions", "rushing_yards", "rushing_tds",
             "rushing_fumbles_lost", "rushing_2pt_conversions", "receptions", "receiving_yards", "receiving_tds", "receiving_fumbles_lost", "receiving_2pt_conversions", "special_teams_tds"]
        at = lambda y: next((f for f in (f"{raw}/stats_player_week_{y}.csv", f"{raw}/nfl_week_{y}.csv") if os.path.exists(f)), f"{raw}/stats_player_week_{y}.csv"); w = pd.concat([pd.read_csv(at(y), usecols=c, low_memory=False) for y in range(first, last + 1)], ignore_index=True)      # nfl_week_: the same file under the 2.0 builders' name
        w["position"] = w.position.replace({"FB": "RB", "HB": "RB"}); self.w = w[(w.season_type == "REG") & w.position.isin(POS)].fillna(0).reset_index(drop=True); self.last = last; self._s = {}; self._f = {}
        d = pd.read_csv(f"{raw}/draft_picks.csv", low_memory=False); d["position"] = d.position.replace({"FB": "RB", "HB": "RB"}); d = d[d.position.isin(POS)][["season", "pick", "position", "gsis_id"]].rename(columns={"season": "yr", "position": "pos"})
        o = pd.read_csv(os.path.join(HERE, "..", "prospects_v3", "live_on_b2s.csv")) if odds is None else odds; o = o[o.pick.notna() & (o.yr <= seasons.NOW)]; o["pick"] = o.pick.astype(int)
        down = lambda v: np.floor((v + 1e-9) * 10) / 10      # as the page's file rounds them
        D = d.merge(o[["pos", "yr", "pick", "name", "p_head", "p_second", "p_top", "best_two"]], on=["pos", "yr", "pick"]); D["h"], D["s"], D["t"] = down(D.p_head), down(D.p_second), down(D.p_top)
        D["b2"] = (np.floor((D.best_two.fillna(0) + 1e-9) * 100) / 100); self.D = D.sort_values(["yr", "pick"]).reset_index(drop=True)
        self.P = np.column_stack([D.t, (D.h - D.t).clip(lower=0), (D.s - D.h).clip(lower=0), 100 - np.maximum(D.s, D.h)])[np.lexsort((D.pick, D.yr))] / 100

    # ---- worth: league points over a replacement
    def seasons(self, l):
        k = tuple(l[x] for x in ("rec", "tep", "ptd", "py", "pint", "b100"))
        if k not in self._s:
            w = self.w; p = (l["py"] * w.passing_yards + l["ptd"] * w.passing_tds + l["pint"] * w.passing_interceptions + .1 * (w.rushing_yards + w.receiving_yards) + 6 * (w.rushing_tds + w.receiving_tds + w.special_teams_tds)
                             + l["rec"] * w.receptions - 2 * (w.sack_fumbles_lost + w.rushing_fumbles_lost + w.receiving_fumbles_lost) + 2 * (w.passing_2pt_conversions + w.rushing_2pt_conversions + w.receiving_2pt_conversions)
                             + l["tep"] * w.receptions * (w.position == "TE"))
            if l["b100"]: p = p + l["b100"] * ((w.passing_yards >= 300).astype(int) + (w.rushing_yards >= 100).astype(int) + (w.receiving_yards >= 100).astype(int))
            s = w[["player_id", "position", "season"]].assign(p=p).groupby(["player_id", "season"]).agg(position=("position", "last"), g=("p", "size"), p=("p", "sum")).reset_index(); s["ppg"] = s.p / s.g; self._s[k] = s
        return self._s[k]

    def replacement(self, l):
        """each season: fill every team's lineup with the best by PPG (fixed spots, then FLEX, then SUPERFLEX); replacement = the mean of the next teams / 2 men at the position"""
        k = tuple(sorted(l.items()))
        if k in self._f: return self._f[k]
        s = self.seasons(l); out = {}; T = l["teams"]
        for y, d in s[s.g >= MIN_G].groupby("season"):
            d = d.sort_values("ppg", ascending=False); pos, idx = d.position.values, d.index.values; used = np.zeros(len(d), bool)
            for p in POS: used[np.flatnonzero(pos == p)[:T * l[p]]] = True
            used[np.flatnonzero(~used & (pos != "QB"))[:T * l["fx"]]] = True; used[np.flatnonzero(~used)[:T * l["sf"]]] = True
            for p in POS: out[(p, y)] = d.ppg.values[np.flatnonzero(~used & (pos == p))[:T // 2]].mean()
        self._f[k] = out; return out

    def worth(self, l, H, classes, whole=False):
        """points over a replacement in Years 1-H; blank for a class that isn't asked for or whose window isn't over"""
        R = self.replacement(l); D = self.D; m = D[["gsis_id", "yr", "pos"]].dropna().merge(self.seasons(l), left_on="gsis_id", right_on="player_id"); m = m[(m.season >= m.yr) & (m.season < m.yr + H) & m.yr.isin(classes)]
        m["w"] = (m.ppg - np.array([R[(p, y)] for p, y in zip(m.pos, m.season)], float)).clip(lower=-1e9 if whole else 0) * m.g if len(m) else []      # whole: the floor of 0 on the window's total, not on each season (a check, not the list)
        z = D.gsis_id.map(m.groupby("gsis_id").w.sum().clip(lower=0)).fillna(0.0).astype(float); z[~D.yr.isin(classes) | (D.yr + H - 1 > self.last)] = np.nan; return z

    # ---- the two halves
    def tier(self):
        a = np.array([MARKS[p] for p in self.D.pos]); b = self.D.b2.values; return np.where(b >= a[:, 0], 0, np.where(b >= a[:, 1], 1, np.where(b >= a[:, 2], 2, 3)))

    def tier_worth(self, y, pos, leave=None):
        """what a star / hit / starter / bust at the position turned out to be worth, over the other classes"""
        D = self.D; ok = y.notna() & (D.pos == pos) & (D.yr != leave); c = self.tier(); m = [y[ok & (c == i)].mean() if (ok & (c == i)).any() else np.nan for i in range(4)]
        for i in (0, 1, 2):
            if np.isnan(m[i]): m[i] = m[i + 1] if i and not np.isnan(m[i + 1]) else np.nanmax(m)
        return np.array(m)

    def expected(self, y, classes):
        e = pd.Series(np.nan, index=self.D.index)
        for c in classes:
            for p in POS: q = (self.D.pos == p) & (self.D.yr == c); e[q] = self.P[q.values] @ self.tier_worth(y, p, c)
        return e.clip(lower=1.0)

    def curve(self, y, O, leave=None):
        """what each rookie pick returned, all positions, over the other classes"""
        r = [(s + 1, y[i]) for c, o in O.items() if c != leave for s, i in enumerate(o[:CURVE_SLOTS]) if not np.isnan(y[i])]; s, v = (np.array(q, float) for q in zip(*r))
        return sm.GLM(v, np.column_stack([np.ones(len(s)), np.log(s), s]), family=sm.families.Poisson()).fit().params

    # ---- market orders
    def orders(self, fmt):
        D = self.D; at = {(y, p, k): i for i, y, p, k in zip(D.index, D.yr, D.pos, D.pick)}; O = {}
        for y in range(2011, 2019):      # no real rookie drafts: the site's stand-in (N71), NFL pick with RBs up 18 and, in one-QB leagues, QBs down 40
            d = D[D.yr == y]; k = d.pick - 18 * (d.pos == "RB") + (0 if fmt == "sf" else 40) * (d.pos == "QB"); O[y] = list(d.assign(k=k).sort_values(["k", "pick"]).index)
        m = pd.read_csv(os.path.join(HERE, "market_orders.csv")); m = m[m.fmt == fmt]
        for y, d in m.groupby("yr"): O[int(y)] = [at[(y, p, k)] for p, k in zip(d.sort_values("place").pos, d.sort_values("place").pick) if (y, p, k) in at]
        return O


def F(b, s): s = np.asarray(s, float); return np.maximum(np.exp(b[0] + b[1] * np.log(s) + b[2] * s), 1.0)
def value(b, place, e, w=W_MARKET): return F(b, place) ** w * np.maximum(e, 1.0) ** (1 - w)      # THE LIST, frozen Dec 24 2026, its weight that evening: sort by this, take the top name left


# ---- whole drafts: one team drafts off a list, the rest take the market's next man with the spread real drafts show (N214: a 9.01, s 0.077)
_bin = None
def sim(m, v, y, T, R, n=1500, spread=0.077):
    global _bin
    if _bin is None: _bin = os.path.join(tempfile.mkdtemp(), "sim"); subprocess.run(["gcc", "-O3", "-o", _bin, os.path.join(HERE, "sim.c"), "-lm"], check=True)
    P = min(len(m), 95); q = f"{P} {T} {R} {n} 9.01 {spread}\n" + "\n".join(f"{m[i]:.5f} {v[i]:.5f} {y[i]:.5f}" for i in range(P)); a, b = subprocess.run([_bin], input=q, capture_output=True, text=True, check=True).stdout.split(); return float(a), float(b)


def boot(v, n=4000, seed=1): v = np.asarray(v, float); i = np.random.default_rng(seed).integers(0, len(v), (n, len(v))); return np.percentile(v[i].mean(1), [5, 95])
def line(v): lo, hi = boot(v); return f"{np.mean(v):+.1f}% [{lo:+.1f}, {hi:+.1f}], up in {int((np.asarray(v) > 0).sum())} of {len(v)}"


PAIRS = dict(superflex="AB", oneqb="CD")
def pair(G, p, classes): return {c: float(np.mean([G[k][c][0] for k in PAIRS[p]])) for c in classes}
def floor(v): v = np.asarray(list(v), float); return float(v.mean() - 1.645 * v.std(ddof=1))      # the worst one class in twenty should be, if the average is right
def tline(v):
    """five classes or fewer: a t range; resampling five numbers is too sure of itself (Fable F6)"""
    from scipy.stats import t
    v = np.asarray(v, float); h = t.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5; return f"{v.mean():+.1f}% [{v.mean() - h:+.1f}, {v.mean() + h:+.1f}], up in {int((v > 0).sum())} of {len(v)}"


def gains(lab, H, classes, w=W_MARKET, learn=None, spread=0.077):
    """% over the market's haul, by league and class. The list is always built on Years 1-5 worth from the OTHER classes; H is what the haul is graded on"""
    learn = learn or CLASSES; G = {}
    for k, (l, fmt, R) in LEAGUES.items():
        O = lab.orders(fmt); y5 = lab.worth(l, YEARS, learn); yH = lab.worth(l, H, classes); e = lab.expected(y5, classes); LO = {c: o for c, o in O.items() if c in learn}; res = {}
        for c in classes:
            if yH[lab.D.yr == c].isna().any(): continue
            o = O[c]; pl = np.arange(1, len(o) + 1); b = lab.curve(y5, LO, c); res[c] = sim(-pl.astype(float), value(b, pl, e[o].values, w), yH[o].values, l["teams"], R, spread=spread)
        base = np.mean([a for a, _ in res.values()]); G[k] = {c: (100 * (b - a) / base, a, b) for c, (a, b) in res.items()}
    return G


def replay(lab, drafts, years, days=None, sf=True, tep=None, l=None, fmt="sf"):
    """real drafts again: each seat drafts off the list, everyone else makes the picks they made. The list never uses the class it drafts"""
    D = lab.D; l = l or LEAGUES["A"][0]; O = lab.orders(fmt); y5 = lab.worth(l, YEARS, range(2011, 2024)); y3 = lab.worth(l, 3, years); e = lab.expected(y5, years); ids = lab.ids; out = []
    for q in drafts:
        if q["season"] not in years or bool(q["sf"]) != sf or (tep is not None and q["tep"] != tep) or q["teams"] is None or not 8 <= q["teams"] <= 14 or q["day"] is None or q["day"] < -.5 or (days is not None and q["day"] > days) or any(p[3] for p in q["picks"]): continue
        got = {p[0]: ids.get((q["season"], p[1])) for p in q["picks"]}; got = {n: i for n, i in got.items() if i is not None}
        if len(got) < 12 or len(got) < .75 * len(q["picks"]): continue
        c, T, N = q["season"], q["teams"], max(p[0] for p in q["picks"]); o = O[c]; b = lab.curve(y5, {k: v for k, v in O.items() if k <= 2023}, c); v = value(b, np.arange(1, len(o) + 1), e[o].values); lst = [o[j] for j in np.argsort(-v, kind="stable")]; a = m = f = 0.0; win = lose = 0
        for seat in range(T):
            gone, x, z, G2 = set(), 0.0, 0.0, set()      # G2: the same seat drafting by the market instead
            for n in range(1, N + 1):
                r = got.get(n)
                if r is None: continue
                if (n - 1) % T == seat: u = next(i for i in lst if i not in gone); gone.add(u); x += y3[u]; z += y3[r]
                else: gone.add(r if r not in gone else next(i for i in o if i not in gone))
                if (n - 1) % T == seat: u = next(i for i in o if i not in G2); G2.add(u); f += y3[u] / T
                else: G2.add(r if r not in G2 else next(i for i in o if i not in G2))
            a += x / T; m += z / T; win += x > z; lose += x < z
        out.append((c, a, m, win / T, lose / T, f))
    return pd.DataFrame(out, columns=["yr", "list", "real", "win", "lose", "market"])


def replay_line(q):
    pc = lambda v, k: 100 * (v.list.mean() / v[k].mean() - 1); return f"{len(q)} drafts, list {q.list.mean():.0f} v the managers' own {q.real.mean():.0f} ({pc(q, 'real'):+.1f}%) and {q.market.mean():.0f} by the market from the same seats ({pc(q, 'market'):+.1f}%); against the managers by class " + ", ".join(f"{y} {pc(v, 'real'):+.0f}% ({len(v)})" for y, v in q.groupby("yr")) + f"; better from {100 * q.win.mean():.0f}% of seats, worse from {100 * q.lose.mean():.0f}%"


def load_ids(lab, raw):
    i = pd.read_csv(f"{raw}/db_playerids.csv", low_memory=False); g = {str(int(a)): b for a, b in zip(i.sleeper_id, i.gsis_id) if a == a and isinstance(b, str)}; at = {(y, x): j for j, y, x in zip(lab.D.index, lab.D.yr, lab.D.gsis_id)}; lab.ids = type("I", (dict,), {})(); [lab.ids.__setitem__((y, s), at[(y, x)]) for s, x in g.items() for y in range(2021, 2027) if (y, x) in at]


# ---- the page's file: one row a league setting. Dimensions kept: --settings
GRID = dict(teams=(10, 12, 14, 24), sf=(0, 1), tep=(0.0, 0.5, 1.0), rec=(0.5, 1.0), rb=(1, 2), wr=(2, 3), fx=(1, 2, 3))      # left out: passing TDs, interceptions, bonuses (under half a place)
def cell(lab, l, fmt, O, learn=CLASSES):
    y = lab.worth(l, YEARS, learn); return [[int(round(v)) for v in lab.tier_worth(y, p)] for p in POS], [round(float(v), 5) for v in lab.curve(y, O[fmt])]


def tested(record, J):
    """January's outcome (out/jan.json, written when jan.run is through) into the page's file: the class and the % for PLAN's sentence, and off for a kind of league under its floor. The page reads both (dlNote, dlOff), so nothing on it is edited with the result in hand"""
    for p, q in J["pairs"].items(): record["pairs"][p]["tests"] = [dict(cls=J["cls"], pct=q["main"])]; record["pairs"][p].update(dict(off=True) if q["verdict"] == "DON'T SHIP" else {})
    return record


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("--history", "--checks", "--settings", "--build", "--cases", "--jan"): sys.exit(__doc__)
    from stamp import stamp
    raw = a[1]; say_ = []
    def say(s=""): say_.append(s); a[0] == "--jan" or print(s, flush=True)      # the one-time read is shown when it is whole and on file (tell)
    say(stamp(__file__))
    if a[0] == "--jan":
        from season_final import read_once, require_final, tell
        read_once(os.path.join(HERE, "out", "jan.txt"), raw); require_final(f"{raw}/games.csv", ("stats_player_week|nfl_week",)); import jan; J = jan.run(sys.modules[__name__], raw, a[2] if len(a) > 2 else None, say); json.dump(J, open(os.path.join(HERE, "out", "jan.json"), "w"), indent=1); return tell(os.path.join(HERE, "out", "jan.txt"), say_)
    else:
        lab = Lab(raw, LAST); C = list(CLASSES)      # no class that is still shut is ever asked for (worth())
        if a[0] == "--history":
            say(f"rows: drafted QB / RB / WR / TE with model odds, classes {C[0]}-{C[-1]} ({int((lab.D.yr <= C[-1]).sum())} men); results through {LAST}; no later class is graded. One team drafts off the list from every seat, 1,500 drafts a seat; the rest draft by the market")
            for H, cl in ((3, C), (5, [c for c in C if c + 4 <= LAST])):
                G = gains(lab, H, cl); say(f"\nGraded on Years 1-{H} worth, {len(cl)} classes: % over the market's haul")
                for k in G: say(f"  League {k}: market {np.mean([v[1] for v in G[k].values()]):.0f}, list {np.mean([v[2] for v in G[k].values()]):.0f}: {line([v[0] for v in G[k].values()])}; real prices (2019 on) {tline([v[0] for c, v in G[k].items() if c >= 2019])}")
                p = {c: np.mean([G[k][c][0] for k in G]) for c in cl}; say(f"  All four together: {line(list(p.values()))}; by class " + ", ".join(f"{c} {v:+.0f}" for c, v in p.items())); say("  Without the two best classes: " + f"{np.mean(sorted(p.values())[:-2]):+.1f}%")
                if H == 3: v = np.array(list(p.values())); Q = {p: pair(G, p, cl) for p in PAIRS}; [say(f"  {p} pair (League {' and '.join(PAIRS[p])}): {line(list(Q[p].values()))}; one class's sd {np.std(list(Q[p].values()), ddof=1):.0f} points, floor {floor(Q[p].values()):+.1f}%; by class " + ", ".join(f"{c} {x:+.0f}" for c, x in Q[p].items())) for p in PAIRS]; json.dump(dict(by_league={k: round(float(np.mean([q[0] for q in G[k].values()])), 1) for k in G}, base={k: float(np.mean([q[1] for q in G[k].values()])) for k in G}, by_class={str(c): float(x) for c, x in p.items()}, pairs={p: dict(floor=round(floor(Q[p].values()), 1), by_class={str(c): x for c, x in Q[p].items()}) for p in PAIRS}), open(os.path.join(HERE, "out", "history_now.json"), "w"), indent=1)
            # the other weights on the market's price are in out/history.txt: 0.75 was settled on them on Dec 24, and they aren't read again
            f = "history_now.txt"
        if a[0] == "--checks":
            from sklearn.linear_model import LogisticRegression
            show = lambda n, G: (say(f"{n}: " + "; ".join(f"{p} {line(list(pair(G, p, C).values()))}" for p in PAIRS)), say("    by league " + ", ".join(f"{k} {np.mean([v[0] for v in G[k].values()]):+.1f}" for k in G) + "; 2021-2023 only " + ", ".join(f"{k} {np.mean([G[k][c][0] for c in (2021, 2022, 2023)]):+.1f}" for k in G)))
            show("As frozen", gains(lab, 3, C)); D = lab.D; keep = lab.P; t = lab.tier(); P2 = keep.copy(); lp = (np.log(D.pick.values) - 4.5)[:, None]
            for p in POS:
                for c in C:
                    tr, te = ((D.pos == p) & (D.yr != c) & (D.yr <= 2023)).values, ((D.pos == p) & (D.yr == c)).values; q = np.array([LogisticRegression(C=1).fit(lp[tr], (t[tr] <= i) * 1).predict_proba(lp[te])[:, 1] for i in (0, 1, 2)]); q = np.maximum.accumulate(q); P2[te] = np.column_stack([q[0], q[1] - q[0], q[2] - q[1], 1 - q[2]])
            lab.P = P2; show("F1. Odds from draft slot alone, nothing tuned", gains(lab, 3, C)); lab.P = keep
            for s in (.0385, .154, .308): show(f"F8. The other teams' spread {s} (real drafts: 0.077)", gains(lab, 3, C, spread=s))
            G = gains(lab, 3, C); r = {}
            for k, (l, fmt, R) in LEAGUES.items():
                O = lab.orders(fmt); base = np.mean([v[1] for v in G[k].values()]); r[k] = []
                for c in range(2019, 2024):
                    y5 = lab.worth(l, YEARS, range(2011, c - YEARS + 1)); y3 = lab.worth(l, 3, [c]); T = {p: lab.tier_worth(y5, p) for p in POS}; b = lab.curve(y5, {x: o for x, o in O.items() if x < c}); o = O[c]; e = np.array([lab.P[i] @ T[D.pos[i]] for i in o]); pl = np.arange(1, len(o) + 1); m, x = sim(-pl.astype(float), value(b, pl, e), y3[o].values, l["teams"], R); r[k].append(100 * (x - m) / base)
            what = {}
            for k, (l, fmt, R) in LEAGUES.items():      # whose points the gain is made of: the same drafts, one position's worth counted at a time
                O = lab.orders(fmt); y5, y3 = lab.worth(l, YEARS, C), lab.worth(l, 3, C); e = lab.expected(y5, C); LO = {c: o for c, o in O.items() if c in C}; t_ = {p: 0.0 for p in POS}
                for c in C:
                    o = O[c]; pl = np.arange(1, len(o) + 1); v = value(lab.curve(y5, LO, c), pl, e[o].values)
                    for p in POS: m, x = sim(-pl.astype(float), v, np.where(D.pos[o] == p, y3[o].values, 0.0), l["teams"], R); t_[p] += x - m
                what[k] = {p: 100 * v / sum(t_.values()) for p, v in t_.items()}
            say("F4. Share of the gain by position: " + "; ".join(f"{k} " + ", ".join(f"{p} {v:+.0f}%" for p, v in d_.items()) for k, d_ in what.items()))
            w0 = lab.worth; lab.worth = lambda l, H, classes: w0(l, H, classes, True); show("F8. The floor of 0 on the whole window instead of each season", gains(lab, 3, C)); lab.worth = w0
            import itertools
            four = dict(LEAGUES); LEAGUES.clear(); [LEAGUES.__setitem__(f"{t}|{sf}|{te}|{wr}", (L(t, 2, wr, 2, sf, tep=te), "sf" if sf else "1qb", 4)) for t, sf, te, wr in itertools.product((10, 12, 14), (1, 0), (0., .5, 1.), (2, 3))]; G = gains(lab, 3, C); LEAGUES.clear(); LEAGUES.update(four)
            for sf, n in ((1, "superflex"), (0, "one QB")): q = [np.mean([v[0] for v in G[k].values()]) for k in G if k.split("|")[1] == str(sf)]; say(f"Item 7. {len(q)} other {n} settings (10, 12, 14 teams; TE 0, .5, 1; 2 or 3 WR; 2 RB, 2 FLEX): up in {sum(x > 0 for x in q)}, {min(q):+.1f}% to {max(q):+.1f}%")
            say("F5. 2019-2023, worths and curve from classes already finished then: " + ", ".join(f"{k} {np.mean(v):+.1f}" for k, v in r.items()))
            if len(a) > 2:
                load_ids(lab, raw); d = json.load(open(a[2]))["drafts"]; say("F2. Real drafts of 2021-2023")
                for n, days, sf, te, l, fmt in (("superflex, TE +0.5, all", None, True, .5, None, "sf"), ("superflex, TE +0.5, begun within 3 days", 3, True, .5, None, "sf"), ("one QB, all", None, False, None, LEAGUES["C"][0], "1qb")):
                    say(f"  {n}: {replay_line(replay(lab, d, [2021, 2022, 2023], days, sf, te, l, fmt))}")
            f = "checks.txt"
        if a[0] == "--settings":
            O = {x: {c: o for c, o in lab.orders(x).items() if c <= 2023} for x in ("sf", "1qb")}; Q = {x: lab.orders(x) for x in O}
            def order(l, fmt, c): t, b = cell(lab, l, fmt, O); o = Q[fmt][c]; e = np.array([lab.P[i] @ np.array(t[POS.index(lab.D.pos[i])]) for i in o]); v = value(b, np.arange(1, len(o) + 1), e); return {o[j]: n for n, j in enumerate(np.argsort(-v, kind="stable"))}
            def diff(l, m, fmt): r = []; [r.extend(abs(x[i] - z[i]) for i in x if x[i] < 36) for c in (2021, 2022, 2023) for x, z in [(order(l, fmt, c), order(m, fmt, c))]]; return f"{np.mean(r):.2f} places on average, most {max(r)}"
            A, B_, C_ = LEAGUES["A"][0], LEAGUES["B"][0], LEAGUES["C"][0]; say("How far a man in the list's first 36 moves when one setting changes (classes 2021-2023, order only, no results)")
            for nm, l, m, x in [("teams 12 -> 10", A, dict(A, teams=10), "sf"), ("teams 12 -> 14", A, dict(A, teams=14), "sf"), ("teams 12 -> 24, one QB", C_, dict(C_, teams=24), "sf"), ("RB spots 2 -> 1", A, dict(A, RB=1), "sf"), ("RB spots 2 -> 1, one QB", C_, dict(C_, RB=1), "1qb"), ("WR spots 3 -> 2", A, dict(A, WR=2), "sf"), ("FLEX 3 -> 1", A, dict(A, fx=1), "sf"),
                                ("superflex -> one QB, market held", A, dict(A, sf=0), "sf"), ("TE premium .5 -> 0", A, dict(A, tep=0.), "sf"), ("TE premium .5 -> 1", A, dict(A, tep=1.), "sf"), ("catch 1 -> .5", A, dict(A, rec=.5), "sf"), ("passing TD 6 -> 4", A, dict(A, ptd=4.), "sf"), ("passing TD 6 -> 4, one QB", C_, dict(C_, ptd=4.), "1qb"), ("interception -2 -> -4", A, dict(A, pint=-4.), "sf"), ("100-yard bonuses off", A, dict(A, b100=0.), "sf"), (".05 -> .04 a passing yard, one QB", C_, dict(C_, py=.04), "1qb")]: say(f"  {nm:36s} {diff(l, m, x)}")
            say("The owner's leagues against the file's nearest row"); near = lambda l: dict(l, py=.04, pint=-2., b100=0.)
            for k, (l, x, _) in LEAGUES.items(): say(f"  League {k}: {diff(l, near(l), x)}")
            f = "settings.txt"
        if a[0] == "--cases":
            J = json.load(open(a[2])); out = []
            for k, (l, fmt, _) in LEAGUES.items():
                sf = l["sf"]; key = f"{l['teams']}|{sf}|{l['tep']:g}|{l['rec']:g}|{l['RB']}|{l['WR']}|{l['fx']}"; w = J["rows"][key]; o = lab.orders(fmt)[2023]; e = np.array([lab.P[i] @ np.array(w[4 * POS.index(lab.D.pos[i]):][:4], float) for i in o]); v = value(w[16:], np.arange(1, len(o) + 1), e)
                out.append(dict(key=key, rows=[[lab.D.pos[i], n + 1, float(lab.D.t[i]), float(lab.D.h[i]), float(lab.D.s[i]), round(float(x), 6)] for n, (i, x) in enumerate(zip(o, v))]))
            json.dump(out, open(os.path.join(ROOT, "tests", "site", "fixtures", "draft_list_cases.json"), "w"), separators=(",", ":")); say(f"{len(out)} leagues, {sum(len(c['rows']) for c in out)} values"); return
        if a[0] == "--build":
            import itertools
            O = {x: {c: o for c, o in lab.orders(x).items() if c in CLASSES} for x in ("sf", "1qb")}; rows = {}
            for t, s, te, r, rb, wr, fx in itertools.product(*GRID.values()):
                if t == 24 and s: continue      # 24 teams can't start two QBs each
                fmt = "sf" if s or t == 24 else "1qb"; q, b = cell(lab, L(t, rb, wr, fx, s, rec=r, tep=te), fmt, O); rows[f"{t}|{s}|{te:g}|{r:g}|{rb}|{wr}|{fx}"] = [v for z in q for v in z] + b
            h = os.path.join(HERE, "out", "history_now.json"); h = json.load(open(h if os.path.exists(h) else os.path.join(HERE, "out", "history.json"))); assert sorted(map(int, h["by_class"])) == C, f"the record is on classes {min(h['by_class'])}-{max(h['by_class'])} and the list on {C[0]}-{C[-1]}: --history first"
            out = dict(version=f"draft-list {C[0]}-{C[-1]}, through {LAST}", w=W_MARKET, years=YEARS, classes=[C[0], C[-1]], through=LAST, record=dict(avg=round(float(np.mean(list(h["by_class"].values()))), 1), up=sum(v > 0 for v in h["by_class"].values()), n=len(h["by_class"]), pairs={p: dict(avg=round(float(np.mean(list(v["by_class"].values()))), 1), up=sum(x > 0 for x in v["by_class"].values()), sd=round(float(np.std(list(v["by_class"].values()), ddof=1)), 1), last3=round(float(np.mean([v["by_class"][str(c)] for c in C[-3:]])), 1)) for p, v in h["pairs"].items()}), marks=MARKS, key=["teams", "superflex", "TE bonus", "catch", "RB spots", "WR spots", "flex spots"], grid={k: list(v) for k, v in GRID.items()}, cols=[f"{p}{i}" for p in POS for i in ("star", "hit", "starter", "bust")] + ["b0", "b1", "b2"], rows=rows)
            for p, q in json.load(open(os.path.join(HERE, "out", "older.json"))).items(): out["record"]["pairs"][p]["older"] = q      # older.py: 2005-2010, classes the odds never trained on
            jf = os.path.join(HERE, "out", "jan.json")
            if os.path.exists(jf): tested(out["record"], json.load(open(jf)))
            json.dump(out, open(a[2], "w"), separators=(",", ":")); say(f"wrote {len(rows)} rows, {os.path.getsize(a[2]) // 1024} KB"); return
    open(os.path.join(HERE, "out", f), "w").write("\n".join(say_) + "\n")


if __name__ == "__main__": main()
