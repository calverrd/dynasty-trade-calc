"""My own build of points over a replacement by rookie-draft slot. RESULTS ARE ONLY EVER COMPUTED FOR CLASSES UP TO 2023 (worth() refuses a later class)."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import numpy as np, pandas as pd
RAW = _P.RAW; Z = _P.BT; POS = ["QB", "RB", "WR", "TE"]; MIN_G = 6
def L(teams, rb, wr, fx, sf, rec=1.0, tep=0.0, ptd=6.0, py=0.04, pint=-2.0, b100=0.0, te=1): return dict(teams=teams, QB=1, RB=rb, WR=wr, TE=te, fx=fx, sf=sf, rec=rec, tep=tep, ptd=ptd, py=py, pint=pint, b100=b100)
LEAGUES = {"A": (L(12, 2, 3, 3, 1, tep=.5, b100=1.0), "sf"), "B": (L(24, 1, 2, 2, 0, tep=.5, pint=-4.0), "sf"), "C": (L(12, 2, 2, 1, 0, py=.05), "1qb"), "D": (L(12, 2, 2, 1, 0, rec=.5), "1qb")}
class Data:
    def __init__(self, first=2005, last=2025):
        c = ["player_id", "position", "season", "week", "season_type", "passing_yards", "passing_tds", "passing_interceptions", "sack_fumbles_lost", "passing_2pt_conversions", "rushing_yards", "rushing_tds", "rushing_fumbles_lost", "rushing_2pt_conversions", "receptions", "receiving_yards", "receiving_tds", "receiving_fumbles_lost", "receiving_2pt_conversions", "special_teams_tds"]
        w = pd.concat([pd.read_csv(f"{RAW}/stats_player_week_{y}.csv", usecols=c, low_memory=False) for y in range(first, last + 1)], ignore_index=True); w["position"] = w.position.replace({"FB": "RB", "HB": "RB"}); self.w = w[(w.season_type == "REG") & w.position.isin(POS)].fillna(0).reset_index(drop=True); self.last = last
        d = pd.read_csv(f"{RAW}/draft_picks.csv", low_memory=False); d["position"] = d.position.replace({"FB": "RB", "HB": "RB"}); d = d[d.position.isin(POS) & d.season.between(first, 2023)][["season", "pick", "position", "gsis_id", "pfr_player_name"]].rename(columns=dict(season="yr", position="pos", pfr_player_name="name"))
        o = pd.read_csv(f"{Z}/prospects_v3/live_on_b2s.csv", usecols=["pos", "yr", "pick"]); o = o[o.pick.notna() & (o.yr <= 2023)]; o["pick"] = o.pick.astype(int); o["has_odds"] = True
        d = d.merge(o, on=["pos", "yr", "pick"], how="left"); d["has_odds"] = d.has_odds.fillna(False).astype(bool); self.D = d[(d.yr <= 2010) | d.has_odds].sort_values(["yr", "pick"]).reset_index(drop=True); self._s = {}; self._r = {}
    def seasons(self, l):
        k = tuple(l[x] for x in ("rec", "tep", "ptd", "py", "pint", "b100"))
        if k not in self._s:
            w = self.w; p = (l["py"] * w.passing_yards + l["ptd"] * w.passing_tds + l["pint"] * w.passing_interceptions + .1 * (w.rushing_yards + w.receiving_yards) + 6 * (w.rushing_tds + w.receiving_tds + w.special_teams_tds) + l["rec"] * w.receptions - 2 * (w.sack_fumbles_lost + w.rushing_fumbles_lost + w.receiving_fumbles_lost) + 2 * (w.passing_2pt_conversions + w.rushing_2pt_conversions + w.receiving_2pt_conversions) + l["tep"] * w.receptions * (w.position == "TE"))
            if l["b100"]: p = p + l["b100"] * ((w.passing_yards >= 300) * 1 + (w.rushing_yards >= 100) * 1 + (w.receiving_yards >= 100) * 1)
            s = w[["player_id", "position", "season"]].assign(p=p).groupby(["player_id", "season"]).agg(position=("position", "last"), g=("p", "size"), p=("p", "sum")).reset_index(); s["ppg"] = s.p / s.g; self._s[k] = s
        return self._s[k]
    def replacement(self, l):
        k = tuple(sorted(l.items()))
        if k in self._r: return self._r[k]
        s = self.seasons(l); out = {}; T = l["teams"]
        for y, d in s[s.g >= MIN_G].groupby("season"):
            d = d.sort_values("ppg", ascending=False); pos = d.position.values; used = np.zeros(len(d), bool)
            for p in POS: used[np.flatnonzero(pos == p)[:T * l[p]]] = True
            used[np.flatnonzero(~used & (pos != "QB"))[:T * l["fx"]]] = True; used[np.flatnonzero(~used)[:T * l["sf"]]] = True
            for p in POS: out[(p, y)] = d.ppg.values[np.flatnonzero(~used & (pos == p))[:max(T // 2, 1)]].mean()
        self._r[k] = out; return out
    def worth(self, l, H, classes, by_year=False):
        classes = [c for c in classes]; assert max(classes) <= 2023, "held: no result of a 2024-2026 class"; assert max(classes) + H - 1 <= self.last, "window not over"
        R = self.replacement(l); D = self.D; m = D[D.yr.isin(classes)][["gsis_id", "yr", "pos"]].dropna().merge(self.seasons(l), left_on="gsis_id", right_on="player_id"); m = m[(m.season >= m.yr) & (m.season < m.yr + H)]
        m["w"] = (m.ppg - np.array([R[(p, y)] for p, y in zip(m.pos, m.season)], float)).clip(lower=0) * m.g; z = D.gsis_id.map(m.groupby("gsis_id").w.sum()).fillna(0.0).astype(float); z[~D.yr.isin(classes)] = np.nan
        if by_year: m["n"] = m.season - m.yr + 1; return z, m.pivot_table(index="gsis_id", columns="n", values="w", aggfunc="sum").reindex(D.gsis_id).fillna(0).set_axis(D.index)
        return z
    def orders(self, fmt, real=True):
        D = self.D; at = {(y, p, k): i for i, y, p, k in zip(D.index, D.yr, D.pos, D.pick)}; O = {}
        for y in sorted(D.yr.unique()): d = D[D.yr == y]; k = d.pick - 18 * (d.pos == "RB") + (0 if fmt == "sf" else 40) * (d.pos == "QB"); O[int(y)] = list(d.assign(k=k).sort_values(["k", "pick"]).index)
        if real:
            m = pd.read_csv(f"{Z}/draft_list/market_orders.csv"); m = m[(m.fmt == fmt) & (m.yr <= 2023)]
            for y, d in m.groupby("yr"): d = d.sort_values("place"); O[int(y)] = [at[(y, p, k)] for p, k in zip(d.pos, d.pick) if (y, p, k) in at]
        return O
