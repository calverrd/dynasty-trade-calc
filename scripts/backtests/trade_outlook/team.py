"""J74: what a trade did to a whole team. Weekly lineups with the league's own spots, an open spot filled from the waiver wire at replacement level, the roster kept at its size (one man too many: the cheapest is cut; one too few: the dearest free man is added).
Tested by check_team.py on made-up teams."""
import ctypes, importlib.util, os, subprocess, tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location("j73", os.path.join(HERE, "lab.py")); J = importlib.util.module_from_spec(s); s.loader.exec_module(J)
_so = os.path.join(tempfile.mkdtemp(), "lineup.so"); subprocess.run(["gcc", "-O3", "-shared", "-fPIC", "-o", _so, os.path.join(HERE, "lineup.c")], check=True); C = ctypes.CDLL(_so); I, D, B = (np.ctypeslib.ndpointer(t, flags="C") for t in (np.int32, np.float64, np.uint8)); n_ = ctypes.c_int; f_ = ctypes.c_double
C.expected.restype = C.season.restype = f_; C.expected.argtypes = [n_, I, D, I, f_]; C.season.argtypes = [n_, I, D, D, B, n_, I, D]; WEEKS = 18
C.trades.restype = None; C.trades.argtypes = [n_, I, n_, I, n_, I, D, D, I, n_, I, f_, D]
def spots(l): return np.array([l["QB"], l["RB"], l["WR"], l["TE"], l["fx"], l["sf"]], np.int32)


class Weekly:
    """each man's weeks in a league's scoring; J65's seasons() must agree with them"""
    def __init__(self, S, l):
        w = S.w; p = (l["py"] * w.passing_yards + l["ptd"] * w.passing_tds + l["pint"] * w.passing_interceptions + .1 * (w.rushing_yards + w.receiving_yards) + 6 * (w.rushing_tds + w.receiving_tds + w.special_teams_tds) + l["rec"] * w.receptions
                      - 2 * (w.sack_fumbles_lost + w.rushing_fumbles_lost + w.receiving_fumbles_lost) + 2 * (w.passing_2pt_conversions + w.rushing_2pt_conversions + w.receiving_2pt_conversions) + l["tep"] * w.receptions * (w.position == "TE"))
        if l["b100"]: p = p + l["b100"] * ((w.passing_yards >= 300).astype(int) + (w.rushing_yards >= 100).astype(int) + (w.receiving_yards >= 100).astype(int))
        self.m = {}; s = S.seasons(l); R = S.replacement(l); self.rep = {y: np.array([R[(q, y)] for q in J.POS]) for y in range(2015, int(w.season.max()) + 1)}; self.sl = spots(l)
        for i, y, k, x in zip(w.player_id, w.season, w.week, p):
            if y < 2015: continue
            a = self.m.get((i, y)); a = a if a is not None else self.m.setdefault((i, y), (np.zeros(WEEKS), np.zeros(WEEKS, np.uint8))); a[0][k - 1] += x; a[1][k - 1] = 1
        t = s[s.season >= 2015]; assert max(abs(self.m[(i, y)][0].sum() - q) for i, y, q in zip(t.player_id, t.season, t.p)) < 1e-6 and len(t) == len(self.m), "the weeks don't add up to J65's seasons"; self.ppg = {(i, y): q for i, y, q in zip(t.player_id, t.season, t.ppg)}

    def points(self, men, y):
        """men: [(id, position number)]; the team's points in season y with its best man on form in every spot"""
        q = sorted(((self.ppg[(i, y)], p, i) for i, p in men if (i, y) in self.ppg), reverse=True); n = len(q)
        if not n: return C.season(0, np.zeros(1, np.int32), np.zeros(1), np.zeros(WEEKS), np.zeros(WEEKS, np.uint8), 17 if y < 2021 else 18, self.sl, self.rep[y])
        W = 17 if y < 2021 else 18; return C.season(n, np.array([x[1] for x in q], np.int32), np.array([x[0] for x in q]), np.concatenate([self.m[(x[2], y)][0][:W] for x in q]), np.concatenate([self.m[(x[2], y)][1][:W] for x in q]), W, self.sl, self.rep[y])


def settle(team, send, get, size, val, free):
    """the roster after a trade, back at its size. team, send, get: men; val: the page's value of each man; free: men on no roster"""
    t = [i for i in team if i not in send] + list(get); assert len(t) == len(team) - len(send) + len(get) and set(send) <= set(team)
    while len(t) > size: t.remove(min(t, key=lambda i: val[i]))
    f = sorted((i for i in free if i not in t), key=lambda i: -val[i]); return t + f[:size - len(t)]


def expect(men, e, pos, sl, d=0.):
    """what a lineup of these men is expected to score over replacements: the best in every spot + d of the bench"""
    q = np.array(men); q = q[np.argsort(-e[q], kind="stable")]; return C.expected(len(q), pos[q].astype(np.int32), e[q].astype(np.float64), sl, d)


def many(tr, me, teams, pos, e, val, free, sl, d=0.):
    """expect() before and after for many trades of team `me`: rows of (partner, sent, got) -> after less before for me now, me later, them now, them later. e: men x 2"""
    q = np.full((len(tr), 7), -1, np.int32)
    for i, (o, a, b) in enumerate(tr): q[i, 0] = o; q[i, 1:1 + len(a)] = a; q[i, 4:4 + len(b)] = b
    t = np.array(teams, np.int32); f = np.array(sorted(free, key=lambda i: -val[i])[:3], np.int32); out = np.zeros((len(tr), 4)); C.trades(len(tr), q, me, np.ascontiguousarray(t).ravel(), t.shape[1], np.asarray(pos, np.int32), np.ascontiguousarray(e, np.float64).ravel(), np.asarray(val, np.float64), f, len(f), sl, d, out.reshape(-1)); return out
