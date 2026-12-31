"""Lab 45 input: every WR's college seasons from build.py's own match (career_rows for a transfer when it returns
rows, else college_rows: the rows the shipped breakout age uses). build.py runs unchanged in a scratch copy except a
local download cache (CSV copies of the SportsDataverse files), one save line, and a stop after the dataset write.
Usage: python3 l45_seasons_wr.py <scratch repo root> <cache dir>  -> seasons45_wr.pkl (not committed)"""
import os, pickle, sys, urllib.request

root, cache = sys.argv[1], sys.argv[2]
src = open(os.path.join(root, "scripts", "predraft", "build.py"), encoding="utf-8").read()
hook_get = '''def get(url, kind="csv"):
    if kind == "parquet":
        url, kind = url.replace(".parquet", ".csv"), "csv"
    f = os.path.join(CACHE45, url.rsplit("/", 1)[1])
    if not os.path.exists(f):
        open(f, "wb").write(urllib.request.urlopen(url, timeout=180).read())
    return pd.read_csv(f, low_memory=False)


def _unused_get(url, kind="csv"):'''
a = 'def get(url, kind="csv"):'
assert src.count(a) == 1
src = src.replace(a, hook_get, 1)
a = '    cc = career_rows(candidates(o)) if o["pos"] == "WR" else None\n'
assert src.count(a) == 1
src = src.replace(a, a + '''    if o["pos"] == "WR":
        SEASONS45[(o["name"], int(o["yr"]))] = [dict(season=int(r.season), games=int(r.games or 0),
            rec=float(r.receiving_yards or 0), tpa=float(r.team_targets or 0), trec=float(r.t_rec or 0),
            age=age_at(o.get("birth"), r.season)) for r in (cc if cc else cr)]
''', 1)
a = 'df.to_csv(f"{OUT}/predraft_dataset.csv", index=False)\n'
assert src.count(a) == 1
src = src.replace(a, a + 'pickle.dump(SEASONS45, open(OUT45, "wb")); print("saved", len(SEASONS45), "WRs"); raise SystemExit(0)\n', 1)
os.chdir(root)
g = {"__name__": "__main__", "__file__": os.path.join(os.path.abspath(root), "scripts", "predraft", "build.py"), "CACHE45": cache, "SEASONS45": {}, "OUT45": os.path.join(os.path.dirname(os.path.abspath(__file__)), "seasons45_wr.pkl"),
     "pickle": pickle, "urllib": urllib}
try:
    exec(compile(src, "build.py(lab45)", "exec"), g)
except SystemExit:
    pass
