#!/usr/bin/env python3
"""January pre-work, step 1 (shadow, Dec 18 2026; owner: "test everything that we can now"): one hand-set number at a
time in the weekly builder, out-of-sample projections for every QB / RB / WR / TE player-week 2021 on.

Each variant is a copy of scripts/proj/build_proj.py with one patch (the anchor must match exactly once, or the run
stops), run on the cached nflverse files (no fresh downloads), dumping each season's projection from a fit on the
seasons before it (the builder's own predict_ppr) plus the range lab's inputs. "base" is the builder unchanged.
Writes only OUT_DIR/<variant>.pkl; an existing file is reused.
usage: python3 -I lab_variants.py REPO RAW_DIR OUT_DIR [variant,variant,...]
"""
import os, subprocess, sys, tempfile, time

REPO, RAW, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
ONLY = sys.argv[4].split(",") if len(sys.argv) > 4 else None
P1 = 'POS_PRIOR = {"QB": 15.5, "RB": 8.5, "WR": 8.5, "TE": 6.5}'
P2 = "w = df.games_played_std / (df.games_played_std + 4.0)"
P3 = 'ow["sched_edge"] = ow.cum / (ow.n + 4.0)'
SPLIT = "return 0.5 * r.predict(te[feats]) + 0.5 * h.predict(te[feats])"
VARIANTS = {   # name -> [(anchor, replacement)]; values chosen before the run (PLAN.md)
    "base": [],
    "P3_k0": [(P3, 'ow["sched_edge"] = ow.cum / (ow.n + 0.0)')],
    "P3_k2": [(P3, 'ow["sched_edge"] = ow.cum / (ow.n + 2.0)')],
    "P3_k8": [(P3, 'ow["sched_edge"] = ow.cum / (ow.n + 8.0)')],
    "P3_k16": [(P3, 'ow["sched_edge"] = ow.cum / (ow.n + 16.0)')],
    "P2_k2": [(P2, "w = df.games_played_std / (df.games_played_std + 2.0)")],
    "P2_k8": [(P2, "w = df.games_played_std / (df.games_played_std + 8.0)")],
    "P1_x0.75": [(P1, 'POS_PRIOR = {"QB": 11.625, "RB": 6.375, "WR": 6.375, "TE": 4.875}')],
    "P1_x1.25": [(P1, 'POS_PRIOR = {"QB": 19.375, "RB": 10.625, "WR": 10.625, "TE": 8.125}')],
    "R4_alpha10": [("Ridge(alpha=50.0)", "Ridge(alpha=10.0)")],
    "R4_alpha200": [("Ridge(alpha=50.0)", "Ridge(alpha=200.0)")],
    "R4_leaf20": [("min_samples_leaf=40,", "min_samples_leaf=20,")],
    "R4_leaf80": [("min_samples_leaf=40,", "min_samples_leaf=80,")],
    "R4_ridge0.3": [(SPLIT, "return 0.3 * r.predict(te[feats]) + 0.7 * h.predict(te[feats])")],
    "R4_ridge0.7": [(SPLIT, "return 0.7 * r.predict(te[feats]) + 0.3 * h.predict(te[feats])")],
    # (Dec 18, owner) the three that passed, together: January's combined check (PLAN.md "January confirmation")
    "COMBO_P1R4R2": [(P1, 'POS_PRIOR = {"QB": 11.625, "RB": 6.375, "WR": 6.375, "TE": 4.875}'), ("Ridge(alpha=50.0)", "Ridge(alpha=10.0)"),
                     ('        df[f"{c}_l3"] = sh.groupby(key).transform(lambda x: x.rolling(3, min_periods=1).mean())', '        df[f"{c}_l3"] = sh.groupby(key).transform(lambda x: x.rolling(2, min_periods=1).mean())')],
    # (Dec 18, owner's batch) R2: input window lengths (names kept, so the model's inputs are the same columns)
    "R2_l4to6": [('        # window lengths (last 3 / 4, season, recency half-life 4, career last 6): NUMBERS.md N2, never compared (R2)\n        df[f"{c}_l4"] = sh.groupby(key).transform(lambda x: x.rolling(4, min_periods=1).mean())', '        # window lengths (last 3 / 4, season, recency half-life 4, career last 6): NUMBERS.md N2, never compared (R2)\n        df[f"{c}_l4"] = sh.groupby(key).transform(lambda x: x.rolling(6, min_periods=1).mean())')],
    "R2_l3to2": [('        df[f"{c}_l3"] = sh.groupby(key).transform(lambda x: x.rolling(3, min_periods=1).mean())', '        df[f"{c}_l3"] = sh.groupby(key).transform(lambda x: x.rolling(2, min_periods=1).mean())')],
    "R2_career8": [('df["ppr_career_l6"] = pg["ppr"].shift(1).groupby(df.player_id).transform(lambda x: x.rolling(6, min_periods=1).mean())', 'df["ppr_career_l6"] = pg["ppr"].shift(1).groupby(df.player_id).transform(lambda x: x.rolling(8, min_periods=1).mean())'),
                   ('df["xfp_career_l6"] = pg["xfp"].shift(1).groupby(df.player_id).transform(lambda x: x.rolling(6, min_periods=1).mean())', 'df["xfp_career_l6"] = pg["xfp"].shift(1).groupby(df.player_id).transform(lambda x: x.rolling(8, min_periods=1).mean())')],
    # 3-model blend: ridge + boosting + a random forest (imputed, leaf 40 like the boosting), a third each
    "M3_rf": [(SPLIT, "rf = make_pipeline(SimpleImputer(strategy=\"median\"), RandomForestRegressor(n_estimators=200, min_samples_leaf=40, max_features=0.33, n_jobs=-1, random_state=42)); rf.fit(tr[feats], tr[y])\n        return (r.predict(te[feats]) + h.predict(te[feats]) + rf.predict(te[feats])) / 3"),
              ("from sklearn.ensemble import HistGradientBoostingRegressor", "from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor")],
}
FEATS = ["snap_l4", "targets_l4", "carries_l4", "xfp_l4", "ppr_sd", "games_played_std", "td_dep", "implied_team_total",
         "team_spread", "total_line", "isQB", "isRB", "isWR"]
HOOK = '    test["proj"] = predict_ppr(train, test); test["proj6"] = np.nan\n'
DUMP = HOOK + f'''    _h = []
    for _S in range(2021, cur + 1):   # jan_prework lab: out-of-sample, each season from the seasons before it
        _tr, _te = train[train.season < _S], train[train.season == _S]
        if len(_tr) and len(_te):
            _h.append(_te[["player_id", "season", "week", "position", "team", "ppr"] + {FEATS!r}].assign(proj=predict_ppr(_tr, _te)))
    pd.concat(_h).to_pickle(os.environ["LAB_OUT"]); return
'''
BASE_PATCH = [(HOOK, DUMP), ('fresh=(y == cur))', 'fresh=False)'), ('get(GAMES_URL, "games.csv", fresh=True)', 'get(GAMES_URL, "games.csv", fresh=False)')]
SRC = open(os.path.join(REPO, "scripts/proj/build_proj.py")).read()

for name, patches in VARIANTS.items():
    if ONLY and name not in ONLY:
        continue
    out = os.path.join(OUT, f"{name}.pkl")
    if os.path.exists(out):
        print(f"{name}: cached"); continue
    src = SRC
    for a, b in BASE_PATCH + patches:
        if src.count(a) != 1:
            sys.exit(f"{name}: anchor not found exactly once: {a[:70]}")
        src = src.replace(a, b)
    d = tempfile.mkdtemp(); f = os.path.join(d, "build_proj.py"); open(f, "w").write(src)
    for m in ("weather.py", "ranges.py", "stadiums.json"):
        p = os.path.join(REPO, "scripts/proj", m)
        if os.path.exists(p): open(os.path.join(d, m), "wb").write(open(p, "rb").read())
    env = dict(os.environ, LAB_OUT=os.path.abspath(out), PROJ_LOCAL_IDS="1", PROJ_OFFSEASON="1", PROJ_RANGES_OFF="1")
    t0 = time.time()
    r = subprocess.run([sys.executable, f, os.path.abspath(RAW), os.path.join(d, "proj.json")], env=env, capture_output=True, text=True)
    if not os.path.exists(out):
        print(r.stdout[-1500:], r.stderr[-2500:]); sys.exit(f"{name}: the builder stopped before the dump")
    print(f"{name}: done in {time.time() - t0:.0f} s", flush=True)
