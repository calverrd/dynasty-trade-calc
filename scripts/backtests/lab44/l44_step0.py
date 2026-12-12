"""Step 0: the replica reproduces the shipped held-out odds (data/predraft-rb.json, predraft-te.json, oof rows)."""
import json, os
import numpy as np
import l44_common as C

F = C.frames()
for pos, fn, keys in (("RB", C.rb_odds, ("ph", "p2")), ("TE", C.te_odds, ("ph", "p2"))):
    w = F[pos]
    h, s = C.held_out(w, fn)
    d = json.load(open(os.path.join(C.ROOT, "data", f"predraft-{pos.lower()}.json")))
    fi = d["fields"]
    rows = {(C.RB.norm(r[fi.index("n")]), int(r[fi.index("yr")])): r for r in d["rows"] if r[fi.index("oof")] == 1}
    diffs, n = [], 0
    for i, r in w.iterrows():
        k = (C.RB.norm(r["name"]), int(r.yr))
        if k not in rows:
            continue
        n += 1
        for v, key in ((h[i], keys[0]), (s[i], keys[1])):
            diffs.append(abs(round(v, 1) - rows[k][fi.index(key)]))
    diffs = np.array(diffs)
    print(f"{pos}: {len(w)} settled drafted, {n} matched to the file; max |diff| {diffs.max():.2f}, within 0.1: {(diffs <= 0.1001).mean():.1%}")
