"""Role Forecast rows with what a Tuesday page could add: Sleeper's number for his next game, moved back to early in the week, and the Schedule Edge of his next 1-4 games."""
import os, sys, json
sys.path[:0] = [os.environ["SL"]]; ARGV = sys.argv[:]; sys.argv = sys.argv[:1]
from role_confirm import *           # role_v3: A, full, rfit, RF3, US3, RAW, score
from join import sleeper, ids
from datetime import datetime, timezone; from zoneinfo import ZoneInfo
KEY = ["player_id", "season", "week"]; P3 = ("RB", "WR", "TE"); TM = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}
def moves():
    """real first-run-to-last-run moves of Sleeper's number, 2026 Weeks 14-15, by position and size (stack_lab's midweek.py)"""
    BAND = [0, 3, 6, 10, 15, 60]; g = pd.read_csv(RAW_ + "/games.csv", low_memory=False); g = g[(g.season == 2026) & (g.game_type == "REG")]; ET = ZoneInfo("America/New_York"); mv = []
    for w in (14, 15):
        ko = {}
        for r in g[g.week == w].itertuples(): ko[r.home_team] = ko[r.away_team] = datetime.strptime(f"{r.gameday} {r.gametime}", "%Y-%m-%d %H:%M").replace(tzinfo=ET).astimezone(timezone.utc)
        seen = {}
        for s in sorted(json.load(open(f"{os.environ['REPO']}/data/projlog/2026-w{w}.json"))["snaps"], key=lambda s: s["run"]):
            run = datetime.strptime(s["run"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
            for sid, v in s["p"].items():
                t = ko.get(TM.get(v[5], v[5]))
                if t is not None and run < t and v[2]: seen.setdefault(sid, []).append((v[2], v[6]))
        mv += [(L[0][1], L[-1][0] - L[0][0], L[-1][0]) for L in seen.values() if len(L) > 1]
    M = pd.DataFrame(mv, columns=["position", "ds", "s2"]); M["b"] = pd.cut(M.s2, BAND, labels=False); return {k: v.ds.values for k, v in M.groupby(["position", "b"])}, {k: v.ds.values for k, v in M.groupby("position")}, BAND
def build():
    B = full(A[A.season >= 2013]); B["tm"] = B.team.replace(TM); g = pd.read_csv(RAW_ + "/games.csv", low_memory=False); g = g[(g.game_type == "REG") & (g.season >= 2013)]
    sch = {}
    for s, w, h, a in zip(g.season, g.week, g.home_team, g.away_team):
        for t in (h, a): sch.setdefault((s, TM.get(t, t)), []).append(w)
    for v in sch.values(): v.sort()
    nx = [[u for u in sch.get((s, t), []) if u > w][:4] for s, t, w in zip(B.season, B.tm, B.week)]; B["nw"] = [x[0] if x else np.nan for x in nx]
    S = sleeper(); inv = {v: k for k, v in ids().items()}; S["player_id"] = S.sid.map(inv); S = S.dropna(subset=["player_id"]).drop_duplicates(["player_id", "season", "week"])
    B = B.merge(S[["player_id", "season", "week", "s_pts_ppr"]].rename(columns={"week": "nw", "s_pts_ppr": "sl1"}), on=["player_id", "season", "nw"], how="left")
    P, PP, BAND = moves(); r = np.random.default_rng(7); b = pd.cut(B.sl1, BAND, labels=False); e = B.sl1.values.copy()   # early in the week
    for k, ix in B[B.sl1.notna()].groupby([B.position, b]).indices.items():
        ix = B.index[B.sl1.notna()][ix] if len(ix) else ix; pool = P.get(k); pool = pool if pool is not None and len(pool) >= 10 else PP[k[0]]; e[ix] = np.clip(e[ix] - pool[r.integers(0, len(pool), len(ix))], .05, None)
    B["sl_e"] = e
    E = pd.read_pickle(LAB + "/edge.pkl"); ed = {(y, t, w, m, p): v for y, t, w, m, p, v in zip(E.yr, E.t, E.w, E.tm, E.pos, E.edge)}
    def look(s, t, m, p, ws): v = [ed.get((s, t, w, m, p)) for w in ws]; v = [x for x in v if x is not None and x == x]; return np.mean(v) if v else 0.0
    B["e1"] = [look(s, w + 1, m, p, x[:1]) for s, w, m, p, x in zip(B.season, B.week, B.tm, B.position, nx)]; B["e4"] = [look(s, w + 1, m, p, x) for s, w, m, p, x in zip(B.season, B.week, B.tm, B.position, nx)]
    M = pd.read_pickle(LAB + "/role_mates.pkl"); new = [c for c in M.columns if c.startswith(("ab_", "mh_", "x_exit")) or (c.endswith("x") and c[:-1] in RAW)]; B = B.merge(M[KEY + new], on=KEY, how="left"); return B
