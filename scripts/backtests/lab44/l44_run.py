"""Lab 44: the four newsletter inputs against the shipped RB / TE prospect fits. Pass rule and forms: lab44 plan
(written before any run). Usage: python3 l44_run.py [N1 N3 N2 N4] (N2 / N4 need seasons44.pkl from l44_seasons.py)."""
import os, sys, pickle
import numpy as np, pandas as pd
import l44_common as C

F = C.frames()
HERE = os.path.dirname(os.path.abspath(__file__))


def top_frac(col, q):
    """flag-building helper: col at or above the training rows' q-quantile (drafted players at that position)"""
    def f(w, tr):
        v = w[col].astype(float)
        return (v >= np.nanquantile(v[tr], q)).astype(float).values
    return f


def n1_flag(w, tr):
    v = w.best_ypta.astype(float)
    return ((w.draft_age.astype(float) < 22.0) & (v >= np.nanquantile(v[tr], 2 / 3))).astype(float).values


def n1b_prod(w, tr):
    a, b = w.best_ypta.astype(float).values, (22 - w.draft_age.astype(float)).values
    za = (a - np.nanmean(a[tr])) / np.nanstd(a[tr]); zb = (b - np.nanmean(b[tr])) / np.nanstd(b[tr])
    return za * zb


def n3_flag(w, tr):
    v = w.best_rec_share.astype(float)
    return ((w.draft_age.astype(float) < 22.0) & (v >= np.nanquantile(v[tr], 0.75))).astype(float).values


def season_feats(pos):
    S = pickle.load(open(os.path.join(HERE, "seasons44.pkl"), "rb"))
    return S


def n2_flag(w, tr):
    S = season_feats("TE")
    best = np.array([max([s["ypta"] for s in S.get((r.name, int(r.yr)), []) if s["games"] >= 6] or [np.nan]) for r in w.itertuples()])
    med = np.nanmedian(best[tr])   # threshold from the same saved seasons (training rows only)
    out = []
    for r in w.itertuples():
        ss = S.get((r.name, int(r.yr)), [])
        out.append(float(sum(1 for s in ss if s["games"] >= 6 and s["ypta"] >= med) >= 2))
    return np.array(out)


def age_adj(share_key, pos):
    def f(w, tr):
        S = season_feats(pos)
        xs, ys = [], []
        for r, t in zip(w.itertuples(), tr):
            if not t:
                continue
            for s in S.get((r.name, int(r.yr)), []):
                if s["games"] >= 6 and s.get("age") is not None and np.isfinite(s["age"]):
                    xs.append(s["age"] - 21); ys.append(s[share_key])
        b = np.polyfit(xs, ys, 1)[0]
        out = []
        for r in w.itertuples():
            v = [s[share_key] - b * (s["age"] - 21) for s in S.get((r.name, int(r.yr)), []) if s["games"] >= 6 and s.get("age") is not None and np.isfinite(s["age"])]
            out.append(max(v) if v else np.nan)
        return np.array(out)
    return f


TESTS = {
    "N1": ("TE", C.te_odds, [n1_flag], "TE young and productive (flag)"),
    "N1b": ("TE", C.te_odds, [n1b_prod], "TE young x productive (product, secondary)"),
    "N3": ("RB", C.rb_odds, [n3_flag], "RB early entry with receiving (flag)"),
    "N2": ("TE", C.te_odds, [n2_flag], "TE two+ productive college seasons (flag)"),
    "N4te": ("TE", C.te_odds, [age_adj("yshare", "TE")], "TE age-adjusted best receiving-yard share"),
    "N4rb": ("RB", C.rb_odds, [age_adj("rshare", "RB")], "RB age-adjusted best reception share"),
}
HEAD = {"RB": ("up", "15+", "safe", "12+"), "TE": ("safe", "12+", "up", "17+")}


def run(name):
    pos, fn, extra, label = TESTS[name]
    w = F[pos]
    yh, hl, ys, sl = HEAD[pos]
    out = [f"\n=== {name}: {label} ({pos}, {len(w)} settled drafted, classes {w.yr.min()}-{w.yr.max()}) ==="]
    flags = extra[0](w, np.ones(len(w), bool))
    if set(np.unique(flags[~np.isnan(flags)])) <= {0.0, 1.0}:
        on = flags == 1
        out.append(f"flag on (full-sample threshold, for scale): {int(on.sum())} players; {hl} hits {int(w[yh][on].sum())} "
                   f"({100 * w[yh][on].mean():.0f}%) against {100 * w[yh][~on].mean():.0f}% off; {sl} {100 * w[ys][on].mean():.0f}% against {100 * w[ys][~on].mean():.0f}%")
    res = {}
    for view, wf in (("held out", None), ("walk-forward 2016+", 2016)):
        bh, bs = C.held_out(w, fn, (), walk_from=wf)
        nh, ns = C.held_out(w, fn, extra, walk_from=wf)
        for yc, lab, b, n in ((yh, hl, bh, nh), (ys, sl, bs, ns)):
            d, lo, hi, better, nc, base = C.compare(w, b, n, yc)
            y = w[yc].astype(float).values
            res[(view, lab)] = (d, lo, hi)
            out.append(f"{view:>18} {lab}: log loss {base:.4f} -> {base + d:.4f}  change {d:+.4f} (90% {lo:+.4f} to {hi:+.4f}), "
                       f"better in {better} of {nc} classes; AUC {C.auc(b, y):.3f} -> {C.auc(n, y):.3f}")
    ok = res[("held out", hl)][2] < 0 and res[("walk-forward 2016+", hl)][0] < 0 and res[("held out", sl)][0] <= 0
    out.append(f"RULE ({hl} held out clears zero, better walk-forward, not worse at {sl}): {'PASS' if ok else 'not shown better'}"
               + (" (secondary form: reported only)" if name == "N1b" else ""))
    return "\n".join(out)


if __name__ == "__main__":
    for n in (sys.argv[1:] or ["N1", "N1b", "N2", "N3", "N4te", "N4rb"]):
        print(run(n), flush=True)
