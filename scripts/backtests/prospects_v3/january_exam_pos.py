"""RB, TE and QB models, step 3: the January exam, written and locked before any result of the 2024-2026 classes is read. The receivers' exam (january_exam.py) for the other three positions.

    python3 january_exam_pos.py freeze RAW      # Dec 21 2026: write frozen_pos_2024_2026.csv and print its hash. Uses results of classes 2011-2023 only.
    python3 january_exam_pos.py freeze-draft RAW   # Dec 22 2026: write frozen_draft_score_2024_2026.csv, v3's form with no college input (RB, TE and WR). Same rules.
    python3 january_exam_pos.py grade RAW       # after Week 18 of 2026 (Jan 10 2027): grade once
    python3 january_exam_pos.py rehearse RAW    # the same exam on past seasons, to show how often it would have passed

Three classes, each graded on the seasons it has had, against odds fit to that same window on classes 2011-2023: 2024 on Years 1-3, 2025 on Years 1-2, 2026 on Year 1.
RB and TE: best two seasons averaged (7+ games, weeks 1-17, a short season = 0; TE catches 1.5; with one season played, that season). QB: best single season (8+ games, 6-point passing touchdowns).
RULE (amended Dec 22 2026 after Fable's review, before Week 18 and with no 2024-2026 result read; plans/EXAM_AMENDMENT.md). d = new minus current, log loss averaged over all marks and all players.
  CANDIDATE      d is lower by at least MARGIN, and lower in 2 of the 3 classes. RB only: it goes to the owner as a possible replacement. Of RB's two verdicts (against the current model, against
                 January's plan) the one that counts is against whichever is live at RB once the January list's tests are finished; the other is for the record (Amendment 2).
  INSIDE         lower, but by less than that. The live model stays, and next January grades it again with the 2027 class added.
  NOT LOWER      withdrawn.
WR (january_exam.py), TE and QB are graded for the record: their live models stay whatever this prints. The rule filed Dec 21 (any lead at all, in 2 of 3 classes) passes a model that is no better about 4 times in 10.
RB is also graded against January's plan (its own margin) and against v3's form with no college input: if v3 can't beat that, its college inputs have shown nothing in two tries.
Printed after it, for the record only: RB and TE with a few wrong Combine inputs put right (Amendment 3). The locked odds decide.
Printed beside it: the tier mark and draft slot alone. No change to a model or to the frozen odds after the freeze. Grade once, and only after the January list's own tests are finished (JANUARY_PROCESS.md
section 3), so nothing printed here can steer them.
"""
import hashlib, os, sys
import numpy as np, pandas as pd
import pos_model as PM, pos_build_inputs as R, qb_build_inputs as QB
from wr_build_inputs import NFLV, Raw, outcome
from january_exam import filed_ppg
HERE = os.path.dirname(os.path.abspath(__file__)); FROZEN, DRAFT, RIGHT = (os.path.join(HERE, f) for f in ("frozen_pos_2024_2026.csv", "frozen_draft_score_2024_2026.csv", "right_flags_2024_2026.csv")); READ = os.path.join(HERE, "exam_pos.txt")      # READ: grade's printout; grade runs once
SHA256 = "c03836ea63250f7478c963a5750481b34ecc1d735570de1d4a8151072b71c30b"                                                                                        # of frozen_pos_2024_2026.csv; grade refuses to run on anything else
SHA_DRAFT = "7fb290c7991e94f9fbfd0b733072cfb44e89561e76c7940c6d97306992d9d44f"                                                                                        # of frozen_draft_score_2024_2026.csv
SHA_RIGHT = "92075777e5589d28bcffc41c724a5de61a8d5fd94661fa4f642f69621f76f91f"                                                                                        # of right_flags_2024_2026.csv (Amendment 3)
LABEL = {"RB": "two", "TE": "two", "QB": "one"}
MARGIN, MARGIN_PLAN = {"RB": .0156, "TE": .0197, "QB": .0118}, {"RB": .0219}                 # a lead a no-better model reaches 1 time in 10 on these exact players, from the locked odds alone (simulate_exam.py)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
points = lambda pos, raw, last: QB.ppg(raw, last) if pos == "QB" else filed_ppg(raw, 1999, last, "two", pos == "TE")      # the rule the odds were locked on (Amendment 5)


def exam_odds(pos, D, q, end):
    S, out = PM.SPEC[pos], []; F = {"new": PM.new(S)} | PM.others(pos); T = D[(D.yr >= PM.FIRST) & (D.yr <= end - 3)].reset_index(drop=True)
    for years in (3, 2, 1):
        A, Q = T.assign(best=outcome(q, T.gsis, T.yr, LABEL[pos], years)), D[D.yr == end + 1 - years].sort_values("pick").reset_index(drop=True); r = Q[["yr", "name", "gsis", "pick", "rank"]].assign(pos=pos, years=years)
        for n, f in F.items():
            P = f(A, Q)
            for j, k in enumerate(S["marks"]): r[f"{n}_{k}"] = P[:, j].round(6)
        out.append(r)
    return pd.concat(out, ignore_index=True)


def score(pos, F, q, say=print, exam=True):      # exam=False: a rehearsal, judged by the rule filed Dec 21 (the margins fit the 2024-2026 players only)
    S = PM.SPEC[pos]; M, h = S["marks"], S["head"]; ih = M.index(h); F = F[F.pos == pos].reset_index(drop=True); best = np.concatenate([outcome(q, g.gsis, g.yr, LABEL[pos], int(y)) for y, g in F.groupby("years", sort=False)]); Y = np.column_stack([(best >= k - 1e-9) * 1.0 for k in M])
    L = {n: PM.loss(Y, F[[f"{n}_{k}" for k in M]].values) for n in ("new", "draft slot", "current", "January plan") if f"{n}_{M[0]}" in F and F[f"{n}_{M[0]}"].notna().all()}; d = L["new"] - L["current"]; low = 0
    for yr in F.yr.unique(): m = (F.yr == yr).values; low += d[m].mean() < 0; say(f"  {yr}: {m.sum()} drafted, {int((best[m] >= h - 1e-9).sum())} at {h}+ over {int(F.years[m].iloc[0])} season(s): all marks {d[m].mean():+.4f}, {h}+ {d[m, ih].mean():+.4f}")
    ok = bool(d.mean() < 0 and low >= 2); say("  together: " + ", ".join(f"{n} {x.mean():.4f} ({h}+ {x[:, ih].mean():.4f})" for n, x in L.items()) + ("" if exam else f"; new lower than current in {low} of 3 classes -> {'PASS' if ok else 'FAIL'}"))
    if not exam: return ok
    verdict = lambda d, m, low: "NOT LOWER" if d.mean() >= 0 else "CANDIDATE" if d.mean() <= -m and low >= 2 else "INSIDE THE MARGIN"
    say(f"  against the current model {d.mean():+.4f}, needs {-MARGIN[pos]:+.4f} and 2 of 3 classes (has {low}) -> {verdict(d, MARGIN[pos], low)}{'' if pos == 'RB' else ', for the record only: the live model stays'}")
    for n, m in ([("January plan", MARGIN_PLAN[pos])] if pos in MARGIN_PLAN else []) + ([("no college input", None)] if all(f"no college input_{k}" in F and F[f"no college input_{k}"].notna().all() for k in M) else []):
        x = PM.loss(Y, F[[f"{n}_{k}" for k in M]].values); e = L["new"] - x; c = sum(e[(F.yr == yr).values].mean() < 0 for yr in F.yr.unique()); say(f"  against {'January' + chr(39) + 's plan' if m else 'its own form with no college input'} {e.mean():+.4f} ({h}+ {e[:, ih].mean():+.4f}), lower in {c} of 3" + (f", margin {-m:+.4f} -> {verdict(e, m, c)}" if m else ": the college inputs helped" if e.mean() < 0 else ": the college inputs didn't help"))
    return ok


def put_right(pos, K, q, say=print):
    """Amendment 3: the same players with a few wrong Combine inputs put right. For the record: the locked odds above decide."""
    K = K[K.pos == pos].reset_index(drop=True); M = PM.SPEC[pos]["marks"]; best = np.concatenate([outcome(q, g.gsis, g.yr, LABEL[pos], int(y)) for y, g in K.groupby("years", sort=False)]); Y = np.column_stack([(best >= k - 1e-9) * 1.0 for k in M])
    say("  for the record, with the wrong Combine inputs put right (Amendment 3): " + ", ".join(f"{n} {PM.loss(Y, K[[f'{n}_{k}' for k in M]].values).mean():.4f}" for n in ("new", "draft slot", "current", "January plan")))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""; raw = Raw(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "raw"))
    if mode == "freeze":
        F = []
        for pos in PM.SPEC: D = PM.load(pos); old = set(D[D.yr <= 2023].gsis.dropna()); q = {k: v for k, v in points(pos, raw, 2025).items() if k[0] in old}; F.append(exam_odds(pos, D, q, 2026))      # no one drafted after 2023 is in q
        F = pd.concat(F, ignore_index=True); F.to_csv(FROZEN, index=False); print("wrote", FROZEN, F.groupby(["pos", "yr"]).size().to_dict(), "no id yet:", F[F.gsis.isna()].name.tolist(), "\nsha256", hashlib.sha256(open(FROZEN, "rb").read()).hexdigest())
    elif mode == "freeze-draft":
        import january_exam as WX, wr_model_v3 as W; F = []
        for pos in ("RB", "TE", "WR"):
            D = W.load(WX.INPUTS) if pos == "WR" else PM.load(pos); old = set(D[D.yr <= 2023].gsis.dropna()); q = {k: v for k, v in (filed_ppg(raw, 2005, 2025, "two") if pos == "WR" else points(pos, raw, 2025)).items() if k[0] in old}      # no one drafted after 2023 is in q
            M, f = (W.MARKS, W.draft_only) if pos == "WR" else (PM.SPEC[pos]["marks"], PM.new(PM.SPEC[pos] | dict(inputs=[]))); T = D[(D.yr >= PM.FIRST) & (D.yr <= 2023)].reset_index(drop=True)
            for years in (3, 2, 1): Q = D[D.yr == 2027 - years].sort_values("pick").reset_index(drop=True); r = Q[["yr", "name", "gsis", "pick", "rank"]].assign(pos=pos, years=years); P = f(T.assign(best=outcome(q, T.gsis, T.yr, "two", years)), Q); F.append(pd.concat([r, pd.DataFrame({f"no college input_{k}": P[:, j].round(6) for j, k in enumerate(M)})], axis=1))
        F = pd.concat(F, ignore_index=True); F.to_csv(DRAFT, index=False); print("wrote", DRAFT, F.groupby(["pos", "yr"]).size().to_dict(), "\nsha256", sha(DRAFT))
    elif mode == "grade":
        assert sha(FROZEN) == SHA256 and sha(DRAFT) == SHA_DRAFT and sha(RIGHT) == SHA_RIGHT, "the frozen odds have changed since December 2026"
        k = raw.csv(f"{NFLV}/stats_player/stats_player_week_2026.csv", "nfl_week_2026.csv", usecols=["season_type", "week"]); assert k[k.season_type == "REG"].week.max() == 18, "Week 18 of 2026 isn't in the file yet (delete nfl_week_2026.csv and rerun after it is)"
        sys.path.insert(0, os.path.join(HERE, "..")); from season_final import made, read_once, require_final, tell; dry, L, say = made(raw.d), [], lambda s: L.append(s); dry or read_once(READ); require_final(os.path.join(raw.d, "games.csv"), ("nfl_week",))      # Amendment 4: some Week 18 lines isn't the whole season
        F = pd.read_csv(FROZEN); G = pd.read_csv(DRAFT); F = F.merge(G[G.pos != "WR"].drop(columns=["name", "gsis", "rank", "years"]), on=["pos", "yr", "pick"], how="left"); assert len(F) == 141
        K = pd.read_csv(RIGHT)
        for pos in PM.SPEC: say(f"THE EXAM: {pos}"); q = points(pos, raw, 2026); score(pos, F, q, say); [put_right(pos, K, q, say)] if pos in ("RB", "TE") else None
        print("PRACTICE: made-up results, not the exam\n" + "\n".join(L)) if dry else tell(READ, L)      # Amendment 6
    elif mode == "rehearse":
        for pos in PM.SPEC:
            D = PM.load(pos); q = points(pos, raw, 2023); r = []; print(pos)
            for end in range(2017, 2024): print(f" exam at the end of {end}"); r.append(score(pos, exam_odds(pos, D[D.yr <= end], q, end), q, exam=False))
            print(f"by the rule filed Dec 21 it passes {sum(r)} of {len(r)} past exams. That isn't evidence: these are the classes the form was picked on, they overlap, and a model no better than the current one passes about 4 in 10\n")
    else: print(__doc__)


if __name__ == "__main__": main()
