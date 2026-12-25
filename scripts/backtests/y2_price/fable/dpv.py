"""My own reader of the DynastyProcess value history (prices only)."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import io, re, subprocess, unicodedata, numpy as np, pandas as pd
REPO = _P.DP; _log = {}; _cache = {}
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower(); s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s); return re.sub(r"[^a-z]", "", s)
def commits(f):
    if f not in _log: _log[f] = [q.split() for q in subprocess.run(["git", "-C", REPO, "log", "--format=%H %ad", "--date=short", "--", f], capture_output=True, text=True, check=True).stdout.splitlines()]
    return _log[f]
def at(f, day):
    c = commits(f); b = [q for q in c if q[1] <= day]
    if not b: return None, None
    h, d = b[0]
    if (f, h) not in _cache:
        x = pd.read_csv(io.StringIO(subprocess.run(["git", "-C", REPO, "show", f"{h}:{f}"], capture_output=True, check=True).stdout.decode("utf-8-sig"))); x = x.rename(columns=dict(mergename="player", dyno2QBECR="ecr_2qb", dynoECR="ecr_1qb")); _cache[(f, h)] = x
    return _cache[(f, h)], d
def players(day, col="ecr_2qb"):
    x, d = at("files/values-players.csv", day)
    if x is None: return None, None
    x = x.assign(k=x.player.map(norm), r=pd.to_numeric(x[col], errors="coerce")).dropna(subset=["r"]); return x.groupby("k").r.min(), d
val = lambda r: 10500 * np.exp(-.0235 * r)
