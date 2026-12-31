"""Lab 44, N2 / N4 input: every drafted RB / TE's college seasons, from build.py's OWN match (college_rows), so the
seasons are the ones the dataset's best-season features were taken from. Runs build.py unchanged except: downloads
go through a local cache (and the CSV copies of the SportsDataverse parquet files: no pyarrow here), one line saves
each player's seasons, and it stops once the dataset is written (the validation report takes 10+ minutes).
Usage (in a scratch copy of the repo, so data/ isn't touched): python3 l44_seasons.py <scratch repo root> <cache dir>"""
import os, pickle, sys, urllib.request

root, cache = sys.argv[1], sys.argv[2]
src = open(os.path.join(root, "scripts", "predraft", "build.py"), encoding="utf-8").read()
hook_get = '''def get(url, kind="csv"):
    if kind == "parquet":
        url, kind = url.replace(".parquet", ".csv"), "csv"
    f = os.path.join(CACHE44, url.rsplit("/", 1)[1])
    if not os.path.exists(f):
        open(f, "wb").write(urllib.request.urlopen(url, timeout=180).read())
    return pd.read_csv(f, low_memory=False)


def _unused_get(url, kind="csv"):'''
a = 'def get(url, kind="csv"):'
assert src.count(a) == 1
src = src.replace(a, hook_get, 1)
a = "    cr, how = college_rows(o)\n"
assert src.count(a) == 1
src = src.replace(a, a + '''    if o["pos"] in ("RB", "TE"):
        SEASONS44[(o["name"], int(o["yr"]))] = [dict(season=int(r.season), games=int(r.games or 0),
            ypta=(r.receiving_yards or 0) / r.team_targets if r.team_targets else 0.0,
            yshare=(r.receiving_yards or 0) / r.t_rec if r.t_rec else 0.0,
            rshare=(r.receptions or 0) / max(1, (r.team_targets or 0) * 0.62),
            age=age_at(o.get("birth"), r.season)) for r in cr]
''', 1)
a = 'df.to_csv(f"{OUT}/predraft_dataset.csv", index=False)\n'
assert src.count(a) == 1
src = src.replace(a, a + 'pickle.dump(SEASONS44, open(OUT44, "wb")); print("saved", len(SEASONS44), "players"); raise SystemExit(0)\n', 1)
os.chdir(root)
g = {"__name__": "__main__", "__file__": os.path.join(os.path.abspath(root), "scripts", "predraft", "build.py"), "CACHE44": cache, "SEASONS44": {}, "OUT44": os.path.join(os.path.dirname(os.path.abspath(__file__)), "seasons44.pkl"),
     "pickle": pickle, "urllib": urllib}
try:
    exec(compile(src, "build.py(lab44)", "exec"), g)
except SystemExit:
    pass
