#!/usr/bin/env python3
"""Offline smoke test of scripts/proj/props_implied.py on one logged week (shadow, Dec 18 2026). Writes only OUT_FILE.

Prop-implied points (median over books) for every player in data/propslog/<season>-w<week>.json.gz, matched to Sleeper
ids by name (accents, punctuation and suffixes dropped; a name shared by two players is settled by position and the
game's teams), then compared with that week's data/proj.json (ours, PPR) and, if there is a private copy (ECR_DIR), FantasyPros' (projected
points). A comparison of levels only: nothing here is graded against results.
usage: python3 -I smoke_week.py REPO IDS_CSV SEASON WEEK OUT_FILE
"""
import json, os, re, statistics, sys, unicodedata
import pandas as pd

REPO, IDS, SEASON, WEEK, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, os.path.join(REPO, "scripts", "proj"))
import props_implied as PI  # noqa: E402

TF = {"JAC": "JAX", "LAR": "LA", "WSH": "WAS", "LVR": "LV", "OAK": "LV", "NOR": "NO", "GNB": "GB", "KAN": "KC", "NWE": "NE", "SFO": "SF", "TAM": "TB"}
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
def norm(x):
    x = unicodedata.normalize("NFKD", str(x or "")).encode("ascii", "ignore").decode().lower()
    x = re.sub(r"['’.]", "", x); x = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()

path = os.path.join(REPO, f"data/propslog/{SEASON}-w{WEEK}.json.gz")
rows, doc = PI.load_week(path)
game_teams, shown = {}, {}
for gid, g in doc["games"].items():
    for r in g["rows"]:
        nm = dict(zip(doc["cols"], r))["player"]; k, tag = PI.player_key(nm)
        shown.setdefault(k, re.sub(r"\s*\([A-Za-z]{2,3}\)\s*$", "", nm))
        game_teams.setdefault(k, set()).update({TF.get(g.get("home"), g.get("home")), TF.get(g.get("away"), g.get("away"))} if not tag else {TF.get(tag, tag)})
C = PI.consensus(rows)
say(f"# Prop-implied points smoke test, {SEASON} Week {WEEK}, run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')} (shadow)")
say(f"props file: {len(rows)} rows, {len(doc['games'])} games, layout {doc['cols']}; players with a usable price: {len(C)}")

ids = pd.read_csv(IDS, low_memory=False)
ids = ids[ids.position.isin(["QB", "RB", "WR", "TE", "K", "PK"])].copy()
ids["pos"] = ids.position.replace({"PK": "K"}); ids["n"] = ids.name.map(norm); ids["team"] = ids.team.map(lambda t: TF.get(t, t))
ids["sid"] = pd.to_numeric(ids.sleeper_id, errors="coerce"); ids["fp"] = pd.to_numeric(ids.fantasypros_id, errors="coerce")
by_name = {k: g for k, g in ids.dropna(subset=["sid"]).groupby("n")}
match, miss, amb = {}, [], 0
for pl, st in C.items():
    g = by_name.get(pl)
    if g is None: miss.append(pl); continue
    if len(g) > 1:
        g2 = g[g.team.isin(game_teams.get(pl, set()))]
        if len(g2) != 1: amb += 1; continue
        g = g2
    r = g.iloc[0]; match[pl] = (str(int(r.sid)), r.pos, None if pd.isna(r.fp) else str(int(r.fp)), r.team)
say(f"matched to a Sleeper id: {len(match)} of {len(C)} ({len(miss)} names not found, {amb} shared names left unmatched)")
if miss: say("  not found: " + ", ".join(shown.get(m, m) for m in sorted(miss)[:20]) + (" ..." if len(miss) > 20 else ""))

proj = json.load(open(os.path.join(REPO, "data/proj.json")))
ours = proj["p"] if proj.get("season") == SEASON and proj.get("week") == WEEK else {}
ecr = {}
ef = os.path.join(os.environ.get("ECR_DIR", ""), f"{SEASON}-w{WEEK}.json")   # the public log of them came out Jan 1 2027; a private copy, or none
if os.path.exists(ef):
    E = json.load(open(ef)); cols = E.get("cols_logged") or E["cols"]
    for v in E["rows"].values():
        d = dict(zip(cols, v)); ecr[(d["pos"], d.get("fp_id") or d["team"])] = d.get("proj_pts")
kf = os.path.join(REPO, f"data/projlog/{SEASON}-w{WEEK}-kdst.json"); ours_k = {}
if os.path.exists(kf):
    for sn in json.load(open(kf))["snaps"]:
        for tm, v in (sn.get("t") or {}).items():
            if v[0] is not None: ours_k[TF.get(tm, tm)] = v[0]
say(f"data/proj.json: {'Week ' + str(proj.get('week')) if ours else 'not this week'} ({len(ours)} players); K: our kicker numbers for {len(ours_k)} teams "
    f"(data/projlog K / D/ST log); FantasyPros: {len(ecr)} rows")

out = []
for pl, (sid, pos, fp, team) in match.items():
    im = PI.implied(C[pl], pos)
    v = im.get("prop_implied_k") if pos == "K" else im.get("prop_implied_ppr")
    if v is None: continue
    o = ours_k.get(team) if pos == "K" else (ours.get(sid) or [None])[0]
    f = ecr.get((pos, fp))   # the ranking log keys every position, kickers too, by FantasyPros id
    out.append(dict(player=shown.get(pl, pl), pos=pos, sid=sid, complete=im["complete"], props=v, qb6=im.get("prop_implied_qb6"), ours=o, fp=f,
                    n_markets=len(im["markets"])))
O = pd.DataFrame(out)
say("\n## Coverage and levels by position (complete = every core market priced; diffs on complete players only)")
say("pos   matched  complete  w/ ours  mean props  mean |props-ours|  max |props-ours|  mean (props-ours)  w/ FP  mean |props-FP|  max |props-FP|")
for pos in ["QB", "RB", "WR", "TE", "K"]:
    X = O[O.pos == pos]
    if X.empty: say(f"{pos:<4}  0"); continue
    c = X[X.complete]; co = c[c.ours.notna()]; cf = c[c.fp.notna()]
    d = (co.props - co.ours); df = (cf.props - cf.fp)
    say(f"{pos:<4} {len(X):>8} {len(c):>9} {len(co):>8} {c.props.mean():11.2f} {d.abs().mean() if len(d) else float('nan'):18.2f} "
        f"{d.abs().max() if len(d) else float('nan'):17.2f} {d.mean() if len(d) else float('nan'):18.2f} {len(cf):>6} "
        f"{df.abs().mean() if len(df) else float('nan'):15.2f} {df.abs().max() if len(df) else float('nan'):15.2f}")
say("\n## Sanity checks")
bad = O[(O.props < 0) | (O.props > 60)]
say(f"implied points outside 0-60: {len(bad)}" + (f" ({', '.join(bad.player.head(8))})" if len(bad) else ""))
c = O[O.complete & O.ours.notna()]
if len(c) >= 5:
    say(f"correlation, props vs ours (complete players, all positions): {c.props.corr(c.ours):.3f} on {len(c)} players")
for pos in ["QB", "RB", "WR", "TE"]:
    X = O[(O.pos == pos) & O.complete & O.ours.notna()].assign(d=lambda x: x.props - x.ours).sort_values("d")
    if len(X) >= 4:
        say(f"  {pos} biggest gaps: props below ours " + ", ".join(f"{r.player} {r.props:.1f} vs {r.ours:.1f}" for r in X.head(2).itertuples())
            + "; above " + ", ".join(f"{r.player} {r.props:.1f} vs {r.ours:.1f}" for r in X.tail(2).itertuples()))
say("\nNote: Week 15's file was logged before the Yes / No fix, so Anytime TD comes only from books that posted it as "
    "Over 0.5 TDs; the next run logs every book's Yes price.")
open(OUT, "w").write("\n".join(lines) + "\n")
O.drop(columns="fp").to_csv(OUT.replace(".txt", ".csv"), index=False)   # (Jan 1 2027) never the experts' own points: this folder is public
