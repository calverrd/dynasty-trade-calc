#!/usr/bin/env python3
"""J33: the pick odds with the real order of rookie drafts, in the classes that have one. A correction, not a test (PLAN.md): it lists what would change and the owner decides. Nothing live is written.
  python3 -I lab.py --step0 RAW                    today's table rebuilt, equal to data/pick-odds.json cell for cell
  python3 -I lab.py --counts DRAFTS.json IDS.csv   how many drafts and players each class has; no odds
  python3 -I lab.py --build RAW DRAFTS.json IDS.csv OUT_DIR    after the season is final
RAW = build_pick_odds.py's folder, games.csv in it; DRAFTS = fetch_drafts.py's file; IDS = db_playerids.csv."""
import json, os, statistics, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pandas as pd

MIN_DRAFTS = 20                 # a class and format with fewer keeps the stand-in order (hand-set)
TEAMS = range(8, 15); MIN_PICKS = 12; CLASS_SHARE = 0.75; HALF = 0.5
POS = {"QB", "RB", "WR", "TE"}; NOT_TAKEN = 10 ** 6
SRC = open(os.path.join(REPO, "scripts/build_pick_odds.py")).read()


def id_map(path):
    d = pd.read_csv(path, low_memory=False); d = d[d.sleeper_id.notna()]; d = d.assign(sid=d.sleeper_id.astype(float).astype(int).astype(str)).drop_duplicates("sid")
    return {r.sid: (r.gsis_id if isinstance(r.gsis_id, str) else None, int(r.draft_year) if pd.notna(r.draft_year) else None, r.position) for r in d.itertuples()}


def rookies(d, ids):
    """The draft's players of that class in the order they went, or None if it isn't a rookie draft of that class held after the NFL draft."""
    P = [p for p in sorted(d["picks"]) if not p[3]]; new = [ids.get(p[1], (None, None, None))[1] == d["season"] for p in P]
    if d["day"] is None or d["day"] < 0 or (d["teams"] or 0) not in TEAMS or len(P) < MIN_PICKS or sum(new) < CLASS_SHARE * len(P): return None
    return [p[1] for p, n in zip(P, new) if n and ids[p[1]][2] in POS]


def slots(drafts, ids, season, sf, tep=None):
    """{Sleeper id: middle slot} over that class's drafts. A draft that didn't take a player counts as "after the last pick", so somebody taken in most drafts isn't flattered by the ones that left
    him out; anyone taken in half or fewer has no slot. Returns (slots, drafts used, players under half)."""
    O = [o for d in drafts if d["season"] == season and d["sf"] == sf and (tep is None or (d["tep"] > 0) == tep) and (o := rookies(d, ids))]; at = [{p: i + 1 for i, p in enumerate(o)} for o in O]; every = {p for a in at for p in a}; out, under = {}, 0
    for p in every:
        got = [a[p] for a in at if p in a]
        if len(got) >= HALF * len(at) and (m := statistics.median([a.get(p, NOT_TAKEN) for a in at])) < NOT_TAKEN / 2: out[p] = (m, sum(got) / len(got))   # ties go by the average where he was taken
        else: under += 1
    return out, len(O), under


def real_orders(drafts, ids, classes, tep=None):
    """{"sf" / "1qb": {class: [gsis id, best slot first]}} for the classes with MIN_DRAFTS or more; and the counts."""
    R, info = {"sf": {}, "1qb": {}}, []
    for fmt, sf in (("sf", True), ("1qb", False)):
        for y in classes:
            s, n, under = slots(drafts, ids, y, sf, tep); no_id = [p for p in s if not ids[p][0]]; info.append((fmt, y, n, len(s), under, len(no_id), n >= MIN_DRAFTS))
            if n >= MIN_DRAFTS: R[fmt][y] = [ids[p][0] for p in sorted(s, key=lambda p: (*s[p], p)) if ids[p][0]]
    return R, info


A_ORDER = '    d["rk"] = d.groupby("season").cumcount() + 1\n    return d\n'
REAL = '''    d["rk"] = d.groupby("season").cumcount() + 1
    for _y, _o in _REAL.get(fmt, {}).items():      # a class with real drafts: its own order, then everybody else in the stand-in's
        _m = d.season == int(_y); _at = {g: i for i, g in enumerate(_o)}; _k = d[_m].gid.map(_at).fillna(10 ** 6) * 10 ** 4 + d[_m].rk; d.loc[_m, "rk"] = _k.rank(method="first").astype(int)
    return d.sort_values(["season", "rk"])
'''


def run(raw, real=None):
    """The builder itself, with the real orders put in. real=None: untouched."""
    d = tempfile.mkdtemp(); f, out, src = os.path.join(d, "b.py"), os.path.join(d, "o.json"), SRC
    if real is not None:
        for a, b in [(A_ORDER, REAL), ("def order(df, qb_shift):", "_REAL = json.load(open(sys.argv[4]))\ndef order(df, qb_shift, fmt):"), ("sf = order(dd, 0)", 'sf = order(dd, 0, "sf")'), ("o = order(d1, sh)", 'o = order(d1, sh, "1qb")')]:
            if src.count(a) != 1: sys.exit(f"anchor not found exactly once: {a[:60]}")
            src = src.replace(a, b)
        src += '\n_s = pd.concat([order(dp, 0, "sf").assign(fmt="sf"), order(dp, QB_SHIFT, "1qb").assign(fmt="1qb")]); _s["out"] = [outcome(r, TE_PREM) for r in _s.itertuples(index=False)]; _s.to_csv(OUT + ".order.csv", index=False)\n'
        json.dump(real, open(os.path.join(d, "real.json"), "w"))
    open(f, "w").write(src); r = subprocess.run([sys.executable, f, os.path.abspath(raw), out, os.path.join(d, "r.txt"), os.path.join(d, "real.json")], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.join(REPO, "scripts"), os.environ.get("PYTHONPATH", "")])))   # model_facts.py
    if r.returncode: sys.exit(("" if real is not None else r.stdout[-800:]) + r.stderr[-2000:])      # with the real orders in, what the builder had printed by then is part of the answer: only its error is shown (Fable, check 27)
    return json.load(open(out)), (pd.read_csv(out + ".order.csv") if real is not None else None)


CELLS = [(k, i, c) for k in ("sf", "oneQb") for i in range(8) for c in range(5)]


def step0(raw):
    live = json.load(open(os.path.join(REPO, "data/pick-odds.json"))); a, _ = run(raw); b, _ = run(raw, {"sf": {}, "1qb": {}}); same = lambda x, y: [c for c in CELLS if x[c[0]][c[1]][c[2]] != y[c[0]][c[1]][c[2]]]
    print(f"live file: seasons through {live['seasonsThrough']}; this folder: {a['seasonsThrough']}"); d1, d2 = same(a, b), same(a, live); print("the patched builder with no real order equals the builder:", not d1); print("the builder equals the live file:", not d2, d2[:5])
    if d1 or (d2 and a["seasonsThrough"] == live["seasonsThrough"]): sys.exit("no match, no build")


def counts(drafts, ids, classes=range(2015, 2027)):
    D = json.load(open(drafts))["drafts"]; I = id_map(ids); _, info = real_orders(D, I, classes); print("format class drafts | players with a slot, under half the drafts, no gsis id | used"); [print(f"{f:4s} {y} {n:4d} | {k:3d} {u:3d} {m:2d} | {'real order' if ok else 'stand-in'}") for f, y, n, k, u, m, ok in info if n]
    for y in range(2021, 2027): a, b = (slots(D, I, y, True, t)[1] for t in (True, False)); print(f"superflex {y}: TE premium {a}, none {b}")


def build(raw, drafts, ids, out):
    from season_final import require_final
    from stamp import stamp
    require_final(os.path.join(raw, "games.csv"), ("stats_player_week",)); print(stamp(__file__)); step0(raw); D = json.load(open(drafts))["drafts"]; I = id_map(ids); old, _ = run(raw); cl = range(old["classes"][0], old["classes"][1] + 1); R, info = real_orders(D, I, cl); counts(drafts, ids, cl)
    if not any(R.values()) or not any(R[f] for f in R): sys.exit(f"no class has {MIN_DRAFTS} drafts: nothing to correct")
    new, S = run(raw, R); _, S0 = run(raw, {"sf": {}, "1qb": {}}); os.makedirs(out, exist_ok=True); part = os.path.join(out, "pick-odds.json.part"); json.dump(new, open(part, "w"), indent=1);      # its own name once the printout is on file (built): a stop after this line would have left the answer with no mark of the read
    G = [(r[0], r[1]) for r in new["sf"]]; grp = lambda k: next(i for i, (a, b) in enumerate(G) if a <= k <= b)
    for key, fmt in (("sf", "sf"), ("oneQb", "1qb")):
        print(f"\n{fmt}: classes with a real order {sorted(R[fmt])}"); m = S[S.fmt == fmt].merge(S0[S0.fmt == fmt][["season", "gid", "pick", "rk"]], on=["season", "gid", "pick"], suffixes=("", "_old")); real = m.season.isin([int(y) for y in R[fmt]]); mv = m.rk.map(grp) != m.rk_old.map(grp); print(f"players who change group: {int(mv.sum())}, all in real-order classes: {bool((~mv | real).all())}")
        for i, (a, b) in enumerate(zip(old[key], new[key])):
            x = m[m.rk.map(grp) == i]; r, s = x[x.season.isin([int(y) for y in R[fmt]])], x[~x.season.isin([int(y) for y in R[fmt]])]; h = lambda z: f"{100 * (z.out == 'hit').mean():.0f}% of {len(z)}" if len(z) else "none"
            print(f"  picks {a[0]}-{a[1] if a[1] < 999 else ''}: hit / starter / bust {a[2]}/{a[3]}/{a[4]} -> {b[2]}/{b[3]}/{b[4]}{'  *' if a[2:] != b[2:] else ''}   hits by class kind: real order {h(r)}, stand-in {h(s)}")
    T, _ = real_orders(D, I, cl, tep=False); print("\nleagues without a TE premium: classes with enough drafts of their own", {f: sorted(v) for f, v in T.items()})
    print(f"\nNothing live was changed. The new table is in {out}. The page's label: \"2021 on: real rookie drafts, mostly TE-premium leagues\". The owner decides.")


def built(raw, drafts, ids, out, printed=os.path.join(HERE, "build.txt")):
    from season_final import once
    with once(printed, raw): build(raw, drafts, ids, out)
    os.replace(os.path.join(out, "pick-odds.json.part"), os.path.join(out, "pick-odds.json"))


if __name__ == "__main__":
    a = sys.argv[1:]; M = {"--step0": (step0, 1), "--counts": (counts, 2), "--build": (build, 4)}
    if a[:1] == ["--build"] and len(a) == 5: built(*a[1:])
    elif a and a[0] in M and len(a) == M[a[0]][1] + 1: M[a[0]][0](*a[1:])
    else: sys.exit(__doc__)
