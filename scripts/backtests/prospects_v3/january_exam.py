"""WR model v3, step 3: the January exam, written and locked before any result is read.

    python3 january_exam.py freeze       # Dec 21 2026: write frozen_2024_2026.csv and print its hash. Uses results of classes 2011-2023 only.
    python3 january_exam.py grade        # after Week 18 of 2026 (Jan 10 2027): download the three seasons and grade once
    python3 january_exam.py rehearse     # the same exam on past seasons, to show how often it would have passed

The hit is the owner's offseason definition, the best-two-season average (7+ games, weeks 1-17, a short season = 0). Three classes, each graded
on the seasons it has had, against odds from both models fit to that same window on classes 2011-2023:
    2024  best two of Years 1-3, averaged      2025  Years 1-2, averaged      2026  Year 1
Score: log loss averaged over the nine marks (4, 6, ... 20 points a game).
RULE (amended Dec 22 2026 after Fable's review, before Week 18 and with no 2024-2026 result read; plans/EXAM_AMENDMENT.md): this is graded for the
record, and the live WR model stays whatever it prints. A lead counts only if it is MARGIN or more and in 2 of the 3 classes; the rule filed Dec 21
(any lead at all, in 2 of 3) passes a model that is no better about 4 times in 10. No change to v3 or to the frozen odds after the freeze.
Grade once, and only after the January list's own tests are finished (JANUARY_PROCESS.md section 3), so nothing printed here can steer them.
Printed beside it and not used by the rule: 14+, 12+, and the whole exam again on the best single season.
"""
import hashlib, os, sys
import numpy as np, pandas as pd
import wr_model_v3 as W
from wr_build_inputs import NFLV, Raw, outcome

HERE = os.path.dirname(os.path.abspath(__file__)); FROZEN = os.path.join(HERE, "frozen_2024_2026.csv"); INPUTS = os.path.join(HERE, "wr_inputs.csv"); READ = os.path.join(HERE, "exam_wr.txt")      # READ: grade's printout; grade runs once
SHA256 = "2ea54c06966eae51fcbdaa20a49cc4eb57b602de5e09e8552646c4f58b8288a9"                                 # of frozen_2024_2026.csv; grade refuses to run on anything else
MARGIN = .0083                                                                                              # a no-better model gets this far 1 time in 10 (simulate_exam.py)
MODELS = {"v3": W.v3, "current": W.current}; EXAM = {"two": "best two seasons average", "one": "best single season so far"}


def filed_ppg(raw, first, last, label, tep=False):
    """(player, season) -> PPR points a game (tep: 1.5 a catch), the rule this exam was filed and its odds locked on (Dec 21 2026): a game is a week with a stat line. "one" = every regular-season week, 8+ games; "two" = weeks 1-17, 7+ games.
    A shorter season counts as 0. wr_build_inputs.season_ppg has counted a game by the snap since Dec 31, for the rebuild; the exam must not follow it (EXAM_AMENDMENT.md, Amendment 5)."""
    k = pd.concat([raw.csv(f"{NFLV}/stats_player/stats_player_week_{y}.csv", f"nfl_week_{y}.csv", usecols=["player_id", "season", "week", "season_type", "fantasy_points_ppr", "receptions"]) for y in range(first, last + 1)])
    k = k[(k.season_type == "REG") & (k.week <= (17 if label == "two" else 99))]; k = k.assign(p=k.fantasy_points_ppr.fillna(0) + (.5 * k.receptions.fillna(0) if tep else 0)).groupby(["player_id", "season"]).agg(g=("week", "nunique"), p=("p", "sum"))
    return (k.p / k.g).where(k.g >= (7 if label == "two" else 8), 0.0).to_dict()


def exam_odds(D, q, end, label):
    """both models' odds for the classes end-2, end-1 and end, fit on finished classes before them with the matching window"""
    T, out = D[(D.yr >= W.FIRST_CLASS) & (D.yr <= end - 3)].reset_index(drop=True), []
    for years in (3, 2, 1):
        A, Q = T.assign(best=outcome(q, T.gsis, T.yr, label, years)), D[D.yr == end + 1 - years].sort_values("pick").reset_index(drop=True)
        r = Q[["yr", "name", "gsis", "pick", "rank"]].assign(label=label, years=years)
        for n, f in MODELS.items():
            P = f(A, Q)
            for j, k in enumerate(W.MARKS): r[f"{n}_{k}"] = P[:, j].round(6)
        out.append(r)
    return pd.concat(out, ignore_index=True)


def score(F, q, say=print, exam=True):      # exam=False: a rehearsal, or the best single season. The margin fits the 2024-2026 receivers on the best two only
    F = F.reset_index(drop=True); label = F.label.iloc[0]; best = np.concatenate([outcome(q, g.gsis, g.yr, label, int(y)) for y, g in F.groupby("years", sort=False)])
    Y = np.column_stack([(best >= k - 1e-9) * 1.0 for k in W.MARKS]); L = {n: W.loss(Y, F[[f"{n}_{k}" for k in W.MARKS]].values) for n in MODELS}; d = L["v3"] - L["current"]; low = 0
    for yr in F.yr.unique():
        m = (F.yr == yr).values; low += d[m].mean() < 0
        say(f"  {yr}: {m.sum()} receivers, {int((best[m] >= 14 - 1e-9).sum())} at 14+ over {int(F.years[m].iloc[0])} season(s): all marks {d[m].mean():+.4f}, 14+ {d[m, 5].mean():+.4f}, 12+ {d[m, 4].mean():+.4f}")
    ok = bool(d.mean() < 0 and low >= 2); say(f"  together: v3 {L['v3'].mean():.4f}, current {L['current'].mean():.4f}, difference {d.mean():+.4f}; lower in {low} of 3" + ("" if exam else f" -> {'PASS' if ok else 'FAIL'}"))
    if not exam: return ok
    say(f"  a lead that counts is {-MARGIN:+.4f} or more, in 2 of 3 classes -> {'NOT LOWER' if d.mean() >= 0 else 'LOWER BY THE MARGIN' if d.mean() <= -MARGIN and low >= 2 else 'INSIDE THE MARGIN'}, for the record only: the live model stays")
    if "no college input_14" in F and F["no college input_14"].notna().all(): x = W.loss(Y, F[[f"no college input_{k}" for k in W.MARKS]].values); e = L["v3"] - x; say(f"  against its own form with no college input {e.mean():+.4f} (14+ {e[:, 5].mean():+.4f}): the college inputs {'helped' if e.mean() < 0 else 'did not help'}")
    return ok


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""; raw = Raw(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "raw")); D = W.load(INPUTS)
    if mode == "freeze":
        old = set(D[D.yr <= 2023].gsis.dropna()); F = []
        for label in EXAM: q = {k: v for k, v in filed_ppg(raw, 2005, 2025, label).items() if k[0] in old}; F.append(exam_odds(D, q, 2026, label))      # no one drafted after 2023 is in q
        F = pd.concat(F, ignore_index=True); assert len(F) == 204 and F.notna().all().all(); F.to_csv(FROZEN, index=False); print("wrote", FROZEN, len(F), "rows; sha256", hashlib.sha256(open(FROZEN, "rb").read()).hexdigest())
    elif mode == "grade":
        assert hashlib.sha256(open(FROZEN, "rb").read()).hexdigest() == SHA256, "the frozen odds have changed since Dec 21 2026"
        k = raw.csv(f"{NFLV}/stats_player/stats_player_week_2026.csv", "nfl_week_2026.csv", usecols=["season_type", "week"]); assert k[k.season_type == "REG"].week.max() == 18, "Week 18 of 2026 isn't in the file yet (delete nfl_week_2026.csv and rerun after it is)"
        sys.path.insert(0, os.path.join(HERE, "..")); from season_final import made, read_once, require_final, tell; dry, L, say = made(raw.d), [], lambda s: L.append(s); dry or read_once(READ); require_final(os.path.join(raw.d, "games.csv"), ("nfl_week",))      # Amendment 4: some Week 18 lines isn't the whole season
        import january_exam_pos as JP; assert JP.sha(JP.DRAFT) == JP.SHA_DRAFT, "the no-college-input odds have changed since Dec 22 2026"
        F = pd.read_csv(FROZEN); G = pd.read_csv(JP.DRAFT); G = G[G.pos == "WR"].drop(columns=["name", "gsis", "rank", "years", "pos"]).assign(label="two"); F = F.merge(G, on=["label", "yr", "pick"], how="left"); assert len(F) == 204
        for label in EXAM: say(("THE EXAM: " if label == "two" else "\nbeside it, not used by the rule: ") + EXAM[label]); score(F[F.label == label], filed_ppg(raw, 2024, 2026, label), say, exam=label == "two")
        print("PRACTICE: made-up results, not the exam\n" + "\n".join(L)) if dry else tell(READ, L)      # Amendment 6
    elif mode == "rehearse":
        for label in EXAM:
            q = filed_ppg(raw, 2005, 2023, label); R = []; print(EXAM[label])
            for end in range(2017, 2024): print(f" exam at the end of {end}"); R.append(score(exam_odds(D[D.yr <= end], q, end, label), q, exam=False))
            print(f"by the rule filed Dec 21 it passes {sum(R)} of {len(R)} past exams. That isn't evidence: these are the classes the form was picked on, they overlap, and a model no better than the current one passes about 4 in 10\n")
    else: print(__doc__)


if __name__ == "__main__":
    main()
