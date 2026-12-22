"""Shared by rookies.py and prospects.py: the raw files, read again from scratch. Nothing here or there imports the code that built the two beta tabs."""
import collections, csv, json, math, os
import numpy as np

TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "RAM": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU", "SL": "LA", "GNB": "GB", "KAN": "KC", "NWE": "NE", "NOR": "NO", "SFO": "SF", "TAM": "TB"}
FIRST, NOW, HELD, DONE = 2011, 2026, 2024, 2023
code = lambda t: TEAM.get(t, t)
num = lambda v: float(v) if v not in ("", "NA", None) else 0.0
down = lambda x, k=10: math.floor(x * k + 1e-6) / k
sig = lambda z: 1 / (1 + np.exp(-z))
lgt = lambda p: np.log(np.clip(p, .001, .999) / (1 - np.clip(p, .001, .999)))
results = []


def say(ok, text):
    results.append(bool(ok)); print(("ok   " if ok else "OFF  ") + text)


class Raw:
    """weekly lines {player: {season: {week: (ppr, catches, passing tds, targets, carries, passes, team)}}}, the draft, the schedule"""
    def __init__(s, raw, first=2005):
        s.raw = raw; s.W = collections.defaultdict(lambda: collections.defaultdict(dict)); s.draft = collections.defaultdict(list); s.games = collections.defaultdict(list); s.open = collections.defaultdict(set)      # open: weeks of a season with a game still to play
        for y in range(first, NOW + 1):
            for r in s.rows(f"nfl_week_{y}.csv"):
                if r["season_type"] == "REG" and r["player_id"]: s.W[r["player_id"]][y][int(r["week"])] = tuple(num(r[c]) for c in ("fantasy_points_ppr", "receptions", "passing_tds", "targets", "carries", "attempts")) + (code(r["team"]),)
        for r in s.rows("draft_picks.csv"):
            if r["position"] in ("QB", "RB", "WR", "TE"): s.draft[(r["position"], int(r["season"]))].append(r)
        for r in s.rows("games.csv"):
            if r["game_type"] == "REG" and r["home_score"] in ("", "NA"): s.open[int(r["season"])].add(int(r["week"]))
            elif r["game_type"] == "REG" and int(r["season"]) >= first:
                for k in ("home_team", "away_team"): s.games[(int(r["season"]), code(r[k]))].append(int(r["week"]))
        s.by = {(p, y, int(r["pick"])): r for (p, y), v in s.draft.items() for r in v}

    def rows(s, f):
        with open(os.path.join(s.raw, f), newline="", encoding="utf-8") as h: yield from csv.DictReader(h)

    def pts(s, pos, l): return l[0] + (.5 * l[1] if pos == "TE" else 2 * l[2] if pos == "QB" else 0)

    def season(s, pos, gid, y, last, need):
        """points a game over the weeks through last, or 0 with fewer than need games"""
        X = [s.pts(pos, l) for w, l in s.W[gid].get(y, {}).items() if w <= last]; return sum(X) / len(X) if len(X) >= need else 0.0

    def result(s, pos, gid, y):
        """(what the tab grades: B2S, or a quarterback's best season, of Years 1-3; the three seasons)"""
        v = [s.season(pos, gid, y + j, 18 if pos == "QB" else 17, 8 if pos == "QB" else 7) for j in range(3)]; t = sorted(v); return (t[2] if pos == "QB" else (t[1] + t[2]) / 2), v

    def career(s, pos, gid, y): return [(s.season(pos, gid, k, 18, 8), k) for k in range(y, NOW)]


def table(path):
    """{position: (the file's block, [row dicts])}"""
    d = json.load(open(path, encoding="utf-8")); return d, {p: (v, [dict(zip(v["fields"], r)) for r in v["rows"]]) for p, v in d["pos"].items()}


def auc(y, s): y, s = np.array(y, bool), np.array(s, float); a, b = s[y], s[~y]; return float((a[:, None] > b).mean() + .5 * (a[:, None] == b).mean())


class Scale:
    def __init__(s, X): s.med = np.nanmedian(X, 0); A = s.fill(X); s.m, s.s = A.mean(0), A.std(0) + 1e-9
    def fill(s, X): return np.where(np.isnan(X), s.med, X)
    def __call__(s, X): return (s.fill(X) - s.m) / s.s


one = lambda A: np.column_stack([np.ones(len(A)), A])


def newton(X, y, pen):
    b = np.zeros(X.shape[1])
    for _ in range(100):
        p = sig(X @ b); step = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + np.diag(pen), X.T @ (p - y) + pen * b); b -= step
        if np.abs(step).max() < 1e-10: break
    return b


def logit(X, y, C): z = Scale(X); b = newton(one(z(X)), np.asarray(y, float), np.r_[0, np.full(X.shape[1], 1 / C)]); return lambda Q: sig(one(z(Q)) @ b)
def line(X, y, a=1.0): z = Scale(X); A = one(z(X)); b = np.linalg.solve(A.T @ A + np.diag(np.r_[0, np.full(X.shape[1], a)]), A.T @ y); return lambda Q: one(z(Q)) @ b
