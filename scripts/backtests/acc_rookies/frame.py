"""J99: the Year 2-3 odds after every game, each class by a fit that never saw it, and the page's "of the 10 closest" count, made by the site's own builder
(scripts/y2/y2_model.py at the commit lab.py names), run with no network. python3 -W ignore frame.py REPO_FILES RAW PICKS OUT.pkl
REPO_FILES: the site's files at that commit. RAW: weekly stats, snaps, games and players. PICKS: draft_picks.csv. Drafted classes 2011-2023 only; seasons through 2025. Prints counts, never a result."""
import os, re, sys
import pandas as pd
REPO, RAW, PICKS, OUTF = sys.argv[1:5]
src = open(f"{REPO}/scripts/y2/y2_model.py").read()
a, b = src.index("def get(url"), src.index("GAMES = get(")
src = src[:a] + "def get(url, name, fresh_hours=None, optional=False):\n    p = PICKS if name == 'draft_picks.csv' else os.path.join(RAW, name)\n    if not os.path.exists(p): raise SystemExit('missing ' + name)\n    return p\n\n\n" + src[b:]
def one(old, new):
    global src
    if src.count(old) != 1: raise SystemExit("builder changed: " + old)
    src = src.replace(old, new)
one('(games.season >= FIRST)]', '(games.season >= FIRST) & (games.season <= 2025)]')        # 2026 isn't read: Weeks 16-18 are shut
one('dp = dp[(dp.season >= FIRST) &', 'dp = dp[(dp.season >= FIRST) & (dp.season <= 2023) &')  # classes 2024 on are shut
one('        if o.get("pk"):', '        if o.get("pk") and o["yr"] <= 2023:')
src = src[:src.index('out = {"built"')]
sys.argv = ["y2_model.py", RAW, f"{REPO}/data/rookie-y2.json"]; sys.path.insert(0, f"{REPO}/scripts/y2")
G = {"__name__": "y2", "__file__": f"{REPO}/scripts/y2/y2_model.py", "PICKS": PICKS}
exec(compile(src, "y2_model.py", "exec"), G)
F, np = G["F"], G["np"]; assert F.yr.max() == 2023 and G["LAST_DONE"] == 2025
keep = []
for pos in ("WR", "RB", "TE", "QB"):
    H = F[(F.pos == pos) & F.scored & (F.snapdata | (pos != "TE"))].reset_index(drop=True); hm, sm = G["HIT"][pos], G["STARTER"][pos]
    a, _ = G["held_out"](H, H.iloc[:0], (H.best >= hm).astype(int).values); b, _ = G["held_out"](H, H.iloc[:0], (H.best >= sm).astype(int).values)
    H["p"], H["p12"] = 100 * np.minimum(a, b), 100 * b; H["hit"] = (H.best >= hm).astype(int); H["mark"] = hm
    H["c10"] = np.nan; H["c3"] = np.nan
    for c in sorted(H.yr.unique()):        # the ten closest, his own class left out, as the page leaves the class being scored out
        P = H[H.yr != c]; M = G["fit"](P, P.hit.values)
        for i, r in H[(H.yr == c) & (H.fin | H.k.isin([4, 8, 12]))].iterrows():
            bl = G["blurb"](P, M, r, hm)
            if bl: H.loc[i, "c10"] = bl["c10"]; H.loc[i, "c3"] = sum(x[2] >= hm for x in bl["cm"])
    keep.append(H[["pos", "yr", "gid", "n", "pk", "k", "gp", "ppg", "fin", "p", "p12", "hit", "mark", "best", "c10", "c3"]]); print(pos, H.gid.nunique(), "rookies", len(H), "rows,", H.c10.notna().sum(), "with a closest-ten count")
pd.concat(keep, ignore_index=True).to_pickle(OUTF)
