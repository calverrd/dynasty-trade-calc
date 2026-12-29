import datetime as dt, json, math, re, subprocess, sys, unicodedata
from io import StringIO
import numpy as np, pandas as pd
MIN_GAP = 500
DP_FILE = 'files/values-players.csv'
rng = np.random.default_rng(7)
DP = None
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s)
    return re.sub(r"[^a-z]", "", s)


def season_start(y):
    d = dt.date(y, 9, 1)
    while d.weekday() != 0: d += dt.timedelta(days=1)
    return d + dt.timedelta(days=3)


def week_date(y, wk): return season_start(y) + dt.timedelta(days=7 * (wk - 1) + 5)


_snap = {}
def snapshot(date):
    global DP
    sha = subprocess.run(["git", "-C", DP, "rev-list", "-n", "1", f"--before={date.isoformat()} 23:59", "HEAD", "--", DP_FILE], capture_output=True, text=True).stdout.strip()
    if not sha: return None, None
    if sha not in _snap:
        for _ in range(3):   # a fresh partial clone fetches old files one at a time, and a failed fetch used to drop that week without a word (J70, Fable, Dec 29)
            g = subprocess.run(["git", "-C", DP, "show", f"{sha}:{DP_FILE}"], capture_output=True, text=True)
            if g.returncode == 0: break
        else: raise RuntimeError(f"couldn't read {DP_FILE} at {sha}: {g.stderr.strip()[-200:]}")
        txt = g.stdout
        df = pd.read_csv(StringIO(txt)) if txt else pd.DataFrame()
        if df.empty or "value_2qb" not in df or "player" not in df:
            df = pd.DataFrame()
        else:
            df["key"] = df.player.map(norm)
            df = df[df.pos.isin(["WR", "RB", "TE"])].sort_values("value_2qb", ascending=False).drop_duplicates(["key", "pos"])
        _snap[sha] = df
    df = _snap[sha]
    return df, (df.scrape_date.max() if not df.empty else None)


def flags(cls, col):
    """the site's CHEAP / PRICEY rule on odds column `col` vs v0, within one class and position"""
    n = len(cls)
    by_o = cls.sort_values([col, "v0"], ascending=False).reset_index(drop=True)
    by_v = cls.sort_values("v0", ascending=False).reset_index(drop=True)
    vrank = {k: i + 1 for i, k in enumerate(by_v.key)}
    th = max(3, round(n * 0.2))
    out = {}
    for i, r in by_o.iterrows():
        hr, kr = i + 1, vrank[r.key]
        v_at = by_v.v0.iloc[hr - 1]
        big = abs(r.v0 - v_at) >= max(MIN_GAP, 0.15 * r.v0)
        gap = kr - hr
        out[r.key] = ("CHEAP" if gap >= th else "PRICEY" if gap <= -th else "FAIR") if big else "FAIR"
    return out


def pct(x): return "—" if x is None or pd.isna(x) else f"{100 * (math.exp(x) - 1):+.0f}%"


def edge(df, fcol, a, b, col, boots=1000):
    """mean log change a minus b within (pos, tier) cells, weighted by the smaller group; bootstrap players in cells"""
    cells = [g for _, g in df.groupby(["pos", "tier", "when"], observed=True) if (g[fcol] == a).any() and (g[fcol] == b).any()]
    if not cells: return None
    def est(f):
        num = den = 0.0
        for g in cells:
            ga, gb = f(g[g[fcol] == a][col].dropna().values), f(g[g[fcol] == b][col].dropna().values)
            if len(ga) == 0 or len(gb) == 0: continue
            w = min(len(ga), len(gb)); num += w * (ga.mean() - gb.mean()); den += w
        return num / den if den else np.nan
    p = est(lambda v: v)
    if pd.isna(p): return None
    bs = [x for x in (est(lambda v: rng.choice(v, len(v)) if len(v) else v) for _ in range(boots)) if pd.notna(x)]
    nn = sum(min((g[fcol] == a).sum(), (g[fcol] == b).sum()) for g in cells)
    return p, (np.percentile(bs, 5) if bs else np.nan), (np.percentile(bs, 95) if bs else np.nan), nn


