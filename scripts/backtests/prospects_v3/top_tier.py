"""Does the top tier hold up? Hits and busts in v3's Blue Chip tier, beside the first n players of each other model (n = the size of v3's tier), on 2011-2023 and on 2005-2010.

    python3 top_tier.py        # writes top_tier.txt and top_tier.json (make_beta_json.py reads the second)

Written Dec 22 2026, after the owner saw how many of RB's Blue Chip backs busted. RB's line went from 35% to 50% that day; both are printed. 2011-2023 is each class held out, but every form was picked with those
classes in view. 2005-2010 never trained anything. RB's form was fixed before they were scored; WR, TE and QB were changed after.
A hit is the tier mark (WR and RB 14+, TE 12+, QB 20+), a bust is under the second mark (12, 12, 10, 16). Reads classes 2005-2023 only.
"""
import json, os
import numpy as np
import pos_model as PM, wr_model_v3 as W
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = ((2011, 2023), (2005, 2010)); OUT, lines = {}, []
def say(s): print(s); lines.append(s)


def position(pos):
    wr = pos == "WR"; D = W.on(W.load(os.path.join(HERE, "wr_inputs.csv")), "two") if wr else PM.on(PM.load(pos), "two"); A, O = (D[D.yr.between(*s)].reset_index(drop=True) for s in SETS); S = dict(marks=W.MARKS, head=14, second=12, tiers=W.TIERS) if wr else PM.SPEC[pos]; j = S["marks"].index(S["head"])
    forms = {"v3": W.v3, "current": W.current, "January plan": W.january_plan, "draft slot": W.draft_only} if wr else {"v3": PM.new(S)} | PM.others(pos); held = W.held_out if wr else PM.held_out
    say(f"\n{pos}: hits at {S['head']}+ / busts under {S['second']}, out of n")
    for line in [S["tiers"]["Blue Chip"]] + ([35] if pos == "RB" else []):
        for (a, b), B, R in ((SETS[0], A, {k: held(A, f)[:, j] for k, f in forms.items()}), (SETS[1], O, {k: f(A, O)[:, j] for k, f in forms.items()})):
            y = B.best.values; n = int((100 * R["v3"] >= line).sum()); r = {}
            for k, p in R.items(): i = np.argsort(-p, kind="stable")[:n]; r[k] = [int((y[i] >= S["head"] - 1e-9).sum()), int((y[i] < S["second"] - 1e-9).sum())]
            say(f"  {line:g}%+, classes {a}-{b}, n {n:2d} (v3 said {100 * R['v3'][100 * R['v3'] >= line].mean():.0f}%): " + ", ".join(f"{k} {h} / {u}" for k, (h, u) in r.items()))
            if line == S["tiers"]["Blue Chip"]: OUT.setdefault(pos, {})[f"{a}-{b}"] = dict(n=n, line=line, **{k: v for k, v in r.items()})


for pos in ("QB", "RB", "WR", "TE"): position(pos)
open(os.path.join(HERE, "top_tier.txt"), "w").write("\n".join(lines).strip() + "\n"); json.dump(OUT, open(os.path.join(HERE, "top_tier.json"), "w"), indent=1)
