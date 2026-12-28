#!/usr/bin/env python3
"""The builder's check of the checker's findings 1, 3 and 6 and its note on 2024 (README.md, "The checker's review"). Written Dec 28 2026 AFTER the scored
run and after the review. It scores no new form and gives no verdict: the same eight looks, described further, from lab.py's own objects.

    python3 after_review.py [--work DIR]      # after inputs.py and lab.py, same --work; writes out/after_review.txt

  1. `pool`: where the slope it lands on sits against the tab's slope, the four-position average it is centred on, and the slope with no penalty at all.
  3. RB `no_nf`: the cost by flagged and unflagged backs, and without the fullbacks whose Combine rows were dropped (p04_years13/PLAN.md): seven lost their row; six of them ran a forty,
     so six flags are wrong. Nick Bawden didn't run, so his flag is right (corrected after the checker's second pass; the first printout called all seven wrong).
  6. WR `epa` on 2005-2010: receivers with the input and without; which decay the forward-in-time folds picked.
  And: how many rows of 2024 on carry a filled result column in main's frame (a count; no value is read or printed).
"""
import os, sys, tempfile, warnings
import numpy as np, pandas as pd
import importlib.util
warnings.filterwarnings("ignore"); HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("p2_more_lab", os.path.join(HERE, "lab.py")); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)      # this folder's lab.py; it imports the first lab's file of the same name itself
B = M.B; RAN = ["Owen Marecic", "Anthony Sherman", "Shaun Chapas", "Stanley Havili", "Bradie Ewing", "Tommy Bohanon"]; FULLBACKS = RAN + ["Nick Bawden"]      # p04_years13/PLAN.md, "The combine join drops off-position workouts"


def main():
    work = sys.argv[sys.argv.index("--work") + 1] if "--work" in sys.argv else os.path.join(tempfile.gettempdir(), "p2_refine"); L, root, dp, _ = B.load(work); S = {p: M.P(p, L, root, dp) for p in M.IDEAS}; lines = []; say = lambda x="": (print(x, flush=True), lines.append(x))
    for s in S.values(): s.others = S
    say("p2_more/after_review.py (written after the scored run and the review; no new form, no verdict). Drafted players of 2011-2023 unless a line says otherwise; differences are full-sample point differences in log loss over every exam mark, new minus the tab's model")
    say("\n1. pool: log-pick slopes in the model's own scaled units, from a fit on all of 2011-2023")
    for pos in ("QB", "TE"):
        s = S[pos]; tr = s.new; away = 0; rows = []
        for k in s.ALL:
            y = (s.best[tr] >= k - 1e-9) * 1.0; c = [i for i in range(s.X.shape[1]) if not (pos == "TE" and k <= 12 and i == 2)]; z = s.RT.zfit(s.X[tr][:, c]); Z = s.RT.zapp(s.X[tr][:, c], z)
            sl = [v for v in (o.slope(o.new, o.head + k - s.head) for o in S.values()) if v is not None]; avg = float(np.mean(sl)); m0 = np.zeros(len(c)); tab = M.newton(Z, y, M.C[pos], m0)[1]; free = M.newton(Z, y, 1e6, m0)[1]; m0[0] = avg; got = M.newton(Z, y, M.C[pos], m0)[1]
            away += abs(got - avg) > abs(tab - avg); rows.append(f"{k}+ ({int(y.sum())} hits): no penalty {free:+.2f}, the tab's {tab:+.2f}, the average {avg:+.2f}, pool {got:+.2f}")
        say(f"  {pos}: pool's slope ends further from the four-position average than the tab's own slope at {away} of {len(s.ALL)} marks"); [say("    " + r) for r in rows]
    s = S["RB"]; G0, G = s.grade(("add", [])), s.grade(("no_nf",)); d = (G["all"] - G0["all"]); new = s.new; flag = s.X[:, 2] > 0; fb = np.isin(s.D.name.values, FULLBACKS); hit = s.best >= s.head - 1e-9
    say(f"\n3. RB no_nf: +{d[new].mean():.4f} over {int(new.sum())} backs. Backs with the flag: {int((flag & new).sum())}, of whom {int((flag & new & hit).sum())} reached {s.head}+; the cost on them {d[new & flag].mean():+.4f}, on the other {int((new & ~flag).sum())} {d[new & ~flag].mean():+.4f}")
    ran = np.isin(s.D.name.values, RAN)
    say(f"   the six fullbacks who ran a forty and carry the flag wrongly, found in the frame: {int((ran & new).sum())}, all flagged: {bool(flag[ran & new].all())}. Left out of the average (still in the fit): {d[new & ~ran].mean():+.4f} over {int((new & ~ran).sum())} backs")
    say(f"   all seven fullbacks whose Combine row was dropped (the seventh didn't run, so his flag is right): {int((fb & new).sum())}, all flagged: {bool(flag[fb & new].all())}. Left out: {d[new & ~fb].mean():+.4f} over {int((new & ~fb).sum())} backs")
    s = S["WR"]; G0, G = s.grade(("add", [])), s.grade(("epa",)); d = G["old_all"] - G0["old_all"]; old = ~s.new; has = np.isfinite(s.E["epa_pct"])
    say(f"\n6. WR epa on 2005-2010: {d[old].mean():+.4f} over {int(old.sum())} receivers; with the input {d[old & has].mean():+.4f} ({int((old & has).sum())}), without {d[old & ~has].mean():+.4f} ({int((old & ~has).sum())}). By class (difference, receivers with the input): " + ", ".join(f"{c} {d[s.yr == c].mean():+.4f} ({int((has & (s.yr == c)).sum())}/{int((s.yr == c).sum())})" for c in range(B.OLD[0], B.OLD[1] + 1)))
    say("   decay picked, each class held out: " + ", ".join(f"{c} {s._decay[(s.new & (s.yr != c)).tobytes()]}" for c in range(B.FIRST, B.LAST + 1)) + "; forward in time: " + ", ".join(f"{c} {s._decay[(s.new & (s.yr < c)).tobytes()]}" for c in range(B.FORWARD, B.LAST + 1)))
    say("\nResult columns filled for classes after 2023 in main's frame (counts only; lab.py's stop check reads the best_* columns, and inputs.py drops every one of these):")
    for pos in M.IDEAS:
        D, _ = L.frame(pos); late = D[D.yr > B.LAST]; say(f"  {pos}: {len(late)} rows; filled: " + ", ".join(f"{c} {int(late[c].notna().sum())}" for c in ("best_two", "best_any", "best_one", "b2s", "up", "safe") if c in late))
    open(os.path.join(HERE, "out", "after_review.txt"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__": main()
