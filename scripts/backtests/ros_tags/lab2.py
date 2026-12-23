"""Second look at injury tags (PLAN_2.md): counted return rates against the page's rule and the review's two rules, on tagged players' own later games.

Usage: python3 scripts/backtests/ros_tags/lab2.py RAW_DIR OUT_DIR      (RAW_DIR as lab.py's, with stats_, inj_ and rost_ files from 2012)
Writes OUT_DIR/results_2.txt and the tag numbers in scripts/proj/ros_coef.json.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, OUT = sys.argv[1], sys.argv[2]
# lab.py's own data, walk-forward predictions, tags and fits: the same source, run up to where it starts grading
SRC = open(os.path.join(HERE, "lab.py")).read()
CUT = "\nrows, seen = [], None\n"
assert SRC.count(CUT) == 1
LOGLINE = 'open(os.path.join(OUT, "results.txt"), "w")'            # its setup opens (and so empties) the first look's printout: not from here
assert SRC.count(LOGLINE) == 1
exec(compile(SRC.split(CUT)[0].replace(LOGLINE, "open(os.devnull, 'w')").replace("os.path.abspath(__file__)", repr(os.path.join(HERE, "lab.py"))), "lab.py (setup)", "exec"))   # noqa: S102
LINES = []


def say(*a):  # noqa: F811
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LINES.append(s)


J, Q, IR_MIN, IR_FROM, COUNT_FROM, OLD = 8, 7, 4, 2022, 2012, .5
WEEKS = range(5, 17)
FIX = {"OAK": "LV", "SD": "LAC", "STL": "LA"}

# ---- what every player did, 2012 on: weeks with stats, his team's games, his tag for each week
g = pd.read_csv(f"{RAW}/games.csv", low_memory=False)
g = g[(g.game_type == "REG") & (g.season >= COUNT_FROM) & g.home_score.notna()]
SCH = pd.concat([g[["season", "week", c]].rename(columns={c: "t"}) for c in ("home_team", "away_team")])
SCH = SCH.assign(t=SCH.t.replace(FIX)).groupby(["season", "t"]).week.apply(lambda s: sorted(int(w) for w in s)).to_dict()
PLAYED, TAG, LAST = {}, {}, {}
POOL_ROWS = []
for S in range(COUNT_FROM, 2026):
    s = pd.read_csv(f"{RAW}/stats_{S}.csv", low_memory=False, usecols=["player_id", "season_type", "week", "position", "team", "fantasy_points_ppr"])
    s = s[(s.season_type == "REG") & s.position.isin(M.POS)].assign(team=lambda d: d.team.replace(FIX))
    for p, x in s.sort_values("week").groupby("player_id"):
        PLAYED[(S, p)] = set(int(w) for w in x.week)
    inj = pd.read_csv(f"{RAW}/inj_{S}.csv", low_memory=False)
    inj = inj[inj.game_type == "REG"] if "game_type" in inj else inj
    for w, p, r in zip(inj.week, inj.gsis_id, inj.report_status):
        if isinstance(r, str) and isinstance(p, str):
            TAG[(S, int(w), p)] = r
    ro = pd.read_csv(f"{RAW}/rost_{S}.csv")
    for w, p, st in zip(ro.week, ro.gsis_id, ro.status):
        if st == "RES" and int(w) not in PLAYED.get((S, p), ()):      # 2012-2015 lists were taken after the week's game: a player with stats from it wasn't on IR for it
            TAG[(S, int(w), p)] = "IR"
    for W in WEEKS:                                                    # the graded pool, every season
        b = s[s.week < W].groupby(["player_id", "position"]).agg(n=("week", "size"), ppg=("fantasy_points_ppr", "mean"), team=("team", "last")).reset_index()
        b = b[b.n >= 2]
        for pos in M.POS:
            for r in b[b.position == pos].sort_values("ppg", ascending=False).head(POOL[pos]).itertuples():
                if W in SCH.get((S, r.team), ()):
                    POOL_ROWS.append((S, W, r.player_id, pos, r.team, float(r.ppg)))


def kind(t):
    return "IR" if t == "IR" else "Out" if t in ("Out", "Doubtful") else "Q" if t == "Questionable" else ""


def later(S, W, team):
    return [w for w in SCH.get((S, team), ()) if W < w <= M.LAST_WEEK]


def missed(S, W, p, team):
    n = 0
    for w in reversed([w for w in SCH.get((S, team), ()) if w < W]):
        if w in PLAYED[(S, p)]:
            break
        n += 1
    return n


C = pd.DataFrame([dict(S=S, W=W, p=p, pos=pos, team=t, k=kind(TAG.get((S, W, p), "")), m=missed(S, W, p, t), nx=[int(w in PLAYED[(S, p)]) for w in later(S, W, t)]) for S, W, p, pos, t, _ in POOL_ROWS])


def irq(m, j):
    """How many games past the four-game minimum his j-th later game is; 0 or less: he can't be back."""
    return j - max(0, IR_MIN - 1 - m)


def counts(lo, hi):
    """The return rates from seasons lo to hi: {"out": [J], "ir": [Q], "q": ratio}, and how many games each rests on."""
    d = C[C.S.between(lo, hi)]
    out, ir = [[0, 0] for _ in range(J)], [[0, 0] for _ in range(Q)]
    sh = {"Q": [0, 0], "": [0, 0]}
    for r in d.itertuples():
        for j, y in enumerate(r.nx, 1):
            if r.k == "Out":
                c = out[min(j, J) - 1]; c[0] += y; c[1] += 1
            elif r.k == "IR" and r.S >= IR_FROM and irq(r.m, j) >= 1:
                c = ir[min(irq(r.m, j), Q) - 1]; c[0] += y; c[1] += 1
            elif r.k in sh and (r.k == "Q" or r.m == 0):
                c = sh[r.k]; c[0] += y; c[1] += 1
    f = lambda L: [round(a / n, 3) if n else None for a, n in L]
    return {"out": f(out), "ir": f(ir), "q": round((sh["Q"][0] / sh["Q"][1]) / (sh[""][0] / sh[""][1]), 3)}, {"out": [n for _, n in out], "ir": [n for _, n in ir], "q": sh["Q"][1]}


# ---- PLAN.md's walk-forward numbers, at every week from 4 to 15
for S in GRADED:                               # lab.py holds the model's six cutoffs; the ones between are only predicted, never trained on
    for w in WEEKS:
        if (S, w - 1) not in frames:
            frames[(S, w - 1)] = M.cutoff_frame(df, tg, S, w - 1)
rows, seen, six, fitw = [], None, [], {}
for S in TEST:
    b = tags(predict(S, M.CUTOFFS, M.LAST_WEEK))
    b = step2(b, seen)
    six.append(b)
    if S in GRADED:
        x = step2(tags(predict(S, [w - 1 for w in WEEKS], M.LAST_WEEK)), seen)
        x = pd.concat([d.sort_values("std_pts", ascending=False).head(POOL[p]) for (_, p), d in x.groupby(["k0", "position"])])
        tr = seen
        wt, pg = fit_tags(tr, "new"), fit_pg(tr)
        rt, _ = counts(COUNT_FROM, S - 1)
        fitw.update({(S, q): wt[q] for q in wt})
        for r in x.itertuples():
            W = int(r.k0) + 1
            T = SCH.get((S, FIX.get(r.team, r.team)), ())
            nx = [w for w in T if W < w <= M.LAST_WEEK]
            P = PLAYED.get((S, r.pid), set())
            if W not in T or not nx:
                continue
            w, left, m = wt[r.position], 1 + len(nx), missed(S, W, r.pid, FIX.get(r.team, r.team)) if (S, r.pid) in PLAYED else 0
            u = float(np.clip(w[0] * r.av + w[6], M.AV_LO, M.AV_HI))
            rows.append(dict(S=S, W=W, pid=r.pid, pos=r.position, new=kind(r.new), old=kind(r.old) if kind(r.old) == "Out" else "", oldk=kind(r.old), sa=float(r.season_avg), u=u, m=m, left=left, now=int(W in P), y=[int(v in P) for v in nx],
                             a=float(M.tag_avail(w, [r.av], [r.new], [left])[0]), pts=float(r.ppg * M.pg_scale(pg[r.position], [r.ppg])[0]), tot=float(r.ros_pts / r.ros_team_games), rt=rt))
    seen = pd.concat(six)
    print(f"  {S}: {len(rows)} rows", flush=True)
G = pd.DataFrame(rows)


def chances(r, v):
    """The chance for each later game under one variant."""
    n = r.left - 1
    if r.new == "":
        return [r.u] * n
    if v == "P2":
        if r.new == "Out":
            return [min(r.u, r.rt["out"][min(j, J) - 1]) for j in range(1, n + 1)]
        if r.new == "Q":
            return [r.u * r.rt["q"]] * n
        if r.S > IR_FROM:
            return [0. if irq(r.m, j) < 1 else r.rt["ir"][min(irq(r.m, j), Q) - 1] or 0. for j in range(1, n + 1)]
    moved = r.a if r.new == "Q" else min(1., r.a * r.left / n)
    if v != "P0" and r.new == "Out":
        moved = min(moved, r.u)
    if v != "P0" and r.new == "IR" and r.left <= 4:
        moved = 0.
    return [moved] * n


for v in ("P0", "P1", "P2"):
    G[v] = [chances(r, v) for r in G.itertuples()]
G["B"] = [[r.u] * r.left for r in G.itertuples()]
G["D"] = [[OLD * r.u] + [min(r.u, r.rt["out"][min(j + 1, J) - 1]) for j in range(1, r.left)] for r in G.itertuples()]
G["ynow"] = [[r.now] + r.y for r in G.itertuples()]


def brier(d, v, y="y"):
    return float(np.mean([(c - o) ** 2 for cs, os_ in zip(d[v], d[y]) for c, o in zip(cs, os_)]))


def table(title, d, vs, y="y"):
    say(f"\n{title}: {len(d)} player-weeks, {sum(len(x) for x in d[y])} games")
    say("season " + "".join(f"{v:>9s}" for v in vs) + "    games")
    for S, x in d.groupby("S"):
        say(f"{int(S)}   " + "".join(f"{brier(x, v, y):9.4f}" for v in vs) + f"{sum(len(q) for q in x[y]):9d}")
    say("all    " + "".join(f"{brier(d, v, y):9.4f}" for v in vs))


def wins(d, a, b, y="y"):
    return [int(S) for S, x in d.groupby("S") if brier(x, a, y) < brier(x, b, y)]


say("Injury tags and the weeks after this one (PLAN_2.md). Built", pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M UTC"))
say(f"Graded: {len(G)} player-weeks, seasons {min(GRADED)}-{max(GRADED)}, weeks {WEEKS[0]}-{WEEKS[-1]}, later games through Week {M.LAST_WEEK}; tags for week W: " + str({(k or "none"): int((G.new == k).sum()) for k in ("", "Q", "Out", "IR")}))
say("Score: Brier, the average squared gap between the chance and playing (lower is better).")
out, ir, qq, old = G[G.new == "Out"], G[(G.new == "IR") & (G.S > IR_FROM)], G[G.new == "Q"], G[G.old == "Out"]
for a, b, d, y in (("P0", "P1", out, "y"), ("P1", "P2", out, "y"), ("P1", "P2", ir, "y"), ("P0", "P2", qq, "y"), ("B", "D", old, "ynow")):
    n = sum(any(abs(p - q) > 1e-9 for p, q in zip(x, z)) for x, z in zip(d[a], d[b]))
    say(f"player-weeks where {b} differs from {a}: {n} of {len(d)}")
    assert n > 0, (a, b)
table("OUT OR DOUBTFUL, later games", out, ["P0", "P1", "P2"])
table("ON IR, later games", ir, ["P0", "P1", "P2"])
table("QUESTIONABLE, later games", qq, ["P0", "P2"])
table("OUT OR DOUBTFUL LEFT OVER FROM THE LAST GAME, this week's game and later ones", old, ["B", "D"], "ynow")

say("\nChance given against what happened, by games after this one (all graded seasons)")
for lab, d, vs in (("Out or Doubtful", out, ("P0", "P1", "P2")), ("IR", ir, ("P0", "P1", "P2")), ("Questionable", qq, ("P0", "P2")), ("no tag", G[G.new == ""], ("P0",))):
    for j in range(1, 7):
        z = [(r.y[j - 1], *[getattr(r, v)[j - 1] for v in vs]) for r in d.itertuples() if len(r.y) >= j]
        if len(z) >= 20:
            a = np.array(z, float).mean(0)
            say(f"  {lab:16s} +{j}: played {100 * a[0]:3.0f}% of {len(z):5d}   " + "  ".join(f"{v} {100 * q:3.0f}%" for v, q in zip(vs, a[1:])))
say("\nThe same with one later game left (this week is Week 16, or the last but one)")
for lab, d, vs in (("Out or Doubtful", out, ("P0", "P1", "P2")), ("IR", ir, ("P0", "P1", "P2")), ("Questionable", qq, ("P0", "P2")), ("no tag", G[G.new == ""], ("P0",))):
    d = d[d.left == 2]
    if len(d):
        say(f"  {lab:16s} played {100 * np.mean([y[0] for y in d.y]):3.0f}% of {len(d):4d}   " + "  ".join(f"{v} {100 * np.mean([c[0] for c in d[v]]):3.0f}%" for v in vs))

r1 = len(set(wins(out, "P2", "P0")) & set(wins(out, "P2", "P1"))) >= 5 and brier(out, "P2") < min(brier(out, "P0"), brier(out, "P1"))
r2 = len(set(wins(ir, "P2", "P0")) & set(wins(ir, "P2", "P1"))) >= 2 and brier(ir, "P2") < min(brier(ir, "P0"), brier(ir, "P1"))
r3 = len(wins(qq, "P2", "P0")) >= 5 and brier(qq, "P2") < brier(qq, "P0")
r4 = len(wins(old, "D", "B", "ynow")) >= 5 and brier(old, "D", "ynow") < brier(old, "B", "ynow")
say(f"\nRule 1 (Out, Doubtful): P2 beats both in {sorted(set(wins(out, 'P2', 'P0')) & set(wins(out, 'P2', 'P1')))} -> {'P2' if r1 else 'P1'}")
say(f"Rule 2 (IR): P2 beats both in {sorted(set(wins(ir, 'P2', 'P0')) & set(wins(ir, 'P2', 'P1')))} -> {'P2' if r2 else 'P1'}")
say(f"Rule 3 (Questionable): P2 beats P0 in {wins(qq, 'P2', 'P0')} -> {'P2' if r3 else 'P0'}")
say(f"Rule 4 (left-over tags): D beats B in {wins(old, 'D', 'B', 'ynow')} -> {'D' if r4 else 'B'}")

# rule 5: the season total, every graded player: this week's game counts 0 for Out and IR, his chance otherwise
qnow = float(np.mean([r.now for r in qq.itertuples()]))
ship = {"Out": "P2" if r1 else "P1", "IR": "P2" if r2 else "P1", "Q": "P2" if r3 else "P0", "": "P0"}
tot = [r.pts * ((0. if r.new in ("Out", "IR") else r.a if r.new == "" else qnow * r.u) + sum(getattr(r, ship[r.new]))) / r.left for r in G.itertuples()]
l1 = float((G.pts * G.a - G.tot).abs().mean()); new = float(np.abs(np.array(tot) - G.tot.values).mean())
tg = (G.new != "").values
say(f"\nRule 5: average miss in PPR points per team game left, {len(G)} player-weeks: PLAN.md's L1 {l1:.3f}, with what ships {new:.3f} ({'fine' if new <= l1 + .005 else 'STOP'}); tagged players only ({int(tg.sum())}): "
    f"{float((G.pts * G.a - G.tot).abs()[tg].mean()):.3f} and {float(np.abs(np.array(tot) - G.tot.values)[tg].mean()):.3f}")
assert new <= l1 + .005, "rule 5"

# added after the first run, for the pages' text only (nothing is chosen by it): the same rows for a season average, and for what ships on a Tuesday, when the tags are last week's
tue = []
for r in G.itertuples():
    n_ = r.left - 1
    if r.oldk == "Out":
        c = r.D
    elif r.oldk == "IR" and r.S > IR_FROM:
        c = [0.] + [0. if irq(r.m, j) < 1 else r.rt["ir"][min(irq(r.m, j), Q) - 1] or 0. for j in range(1, n_ + 1)]
    elif r.oldk == "IR":                        # before the four-game rule has a season to count: PLAN.md's shift, as in rule 5
        w = fitw[(r.S, r.pos)]
        c = [0.] + [min(1., max(M.AV_LO, r.u + w[1] + w[2] * r.left) * r.left / n_)] * n_
    else:
        c = r.B
    tue.append(r.pts * sum(c) / r.left)
say(f"What ships, the same {len(G)} player-weeks: {new:.3f} with this week's tags, {float(np.abs(np.array(tue) - G.tot.values).mean()):.3f} on a Tuesday (last week's tags), against {float((G.sa - G.tot).abs().mean()):.3f} for the season average")
for q in M.POS:
    m_ = (G.pos == q).values
    say(f"  {q:3s} {float(np.abs(np.array(tot) - G.tot.values)[m_].mean()):.2f} / {float(np.abs(np.array(tue) - G.tot.values)[m_].mean()):.2f} against {float((G.sa - G.tot).abs()[m_].mean()):.2f}   ({int(m_.sum())})")

rates, n = counts(COUNT_FROM, 2025)
say("\nCounted on every season (Out, Doubtful, Questionable 2012-2025; IR 2022-2025), for scripts/proj/ros_coef.json:")
say("  Out or Doubtful, games after this one:", rates["out"], "from", n["out"], "games")
say("  IR, games past the four-game minimum: ", rates["ir"], "from", n["ir"], "games")
say("  Questionable, times his untagged chance:", rates["q"], "from", n["q"], "games")
p = os.path.join(HERE, "..", "..", "proj", "ros_coef.json")
coef = json.load(open(p))
assert r1 and r2 and r4, "a rule chose P1 or B: the page would need that variant"      # ros_model.chance() is P2 for Out, Doubtful and IR, and D
late = coef["tags"] if "QB" in coef["tags"] else coef["tags_v1"]                       # PLAN.md's weights, as lab.py writes them
coef["tags_v1"] = late
coef["what"] = "scripts/proj/ros_model.py steps 2 and 3. Written by scripts/backtests/ros_tags/lab.py, then its tags by lab2.py; don't edit by hand."
coef["old"] = "half his projection this week, then the ruled-out line one game further along (PLAN_2.md, rule 4)"
# base: his chance before tags -> the chance used, with Questionable's shift (rule 3 kept it); the rest are the counts above
coef["tags"] = {"base": {q: [w[0], w[5], w[6]] for q, w in late.items()}, "out": rates["out"], "ir": rates["ir"], "ir_min": IR_MIN}
json.dump(coef, open(p, "w"), indent=1)
say("  written, with PLAN.md's line for a player with no tag and for Questionable" + ("" if not r3 else " (rule 3 chose the ratio: change chance() to use it)"))
os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/results_2.txt", "w").write("\n".join(LINES) + "\n")
