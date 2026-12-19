"""Shared scoring for the February prospect challengers (PLAN.md). Window, guard, missing values, pass rule."""
import numpy as np

FIRST, LAST = 2011, 2023          # PLAN.md "Window": 2024 is the B2S confirmation class, held back
WF_FROM = 2016                    # walk-forward: five earlier classes to train on
DRAWS = 3000                      # class bootstrap draws (PLAN.md)
CI = 0.90                         # before Bonferroni
SECOND_SLACK = 0.002              # second mark may not get worse by more than this (log loss)
WF_NEED = 6                       # of 8 walk-forward classes
CAL_SLACK = 2.0                   # points: neither era's |said - happened| may grow by more than this
ERAS = ((2011, 2016), (2017, 2023))


def guard(yrs):
    """No row from 2024 or later may reach a fit or a score (PLAN.md: the B2S confirmation class stays unseen)."""
    yrs = np.asarray(yrs)
    assert yrs.min() >= FIRST and yrs.max() <= LAST, f"classes {yrs.min()}-{yrs.max()} outside {FIRST}-{LAST}"


def with_missing(df, col, by="yr"):
    """PLAN.md amendment (Gemini): the number gets the class median where missing, and a flag column says it was
    missing (never read as 0 or as an early declare). Returns (filled values, flag)."""
    flag = df[col].isna().astype(float)
    med = df.groupby(by)[col].transform("median")
    filled = df[col].fillna(med).fillna(df[col].median())
    return filled.values.astype(float), flag.values


def ll(p, y):
    p = np.clip(np.asarray(p, float) / 100.0, 1e-6, 1 - 1e-6)
    y = np.asarray(y, float)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def brier(p, y):
    return (np.asarray(p, float) / 100.0 - np.asarray(y, float)) ** 2


def auc(p, y):
    p, y = np.asarray(p, float), np.asarray(y, int)
    pos, neg = p[y == 1], p[y == 0]
    if not len(pos) or not len(neg):
        return float("nan")
    # rank-sum AUC with average ranks for ties
    allv = np.concatenate([pos, neg]); ranks = np.empty(len(allv))
    order = np.argsort(allv, kind="mergesort"); sv = allv[order]
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def boot_diff(d, yrs, k, seed=7):
    """Class bootstrap of the mean per-player difference d (variant minus base). Returns (boot mean, lo, hi) with the
    Bonferroni-adjusted two-sided range for k variants."""
    rng = np.random.default_rng(seed)
    cls = np.unique(yrs)
    by = {c: d[yrs == c] for c in cls}
    out = np.empty(DRAWS)
    for b in range(DRAWS):
        pick = rng.choice(cls, len(cls), replace=True)
        v = np.concatenate([by[c] for c in pick])
        out[b] = v.mean()
    a = (1 - CI) / k
    return float(out.mean()), float(np.quantile(out, a / 2)), float(np.quantile(out, 1 - a / 2))


def era_gap(p, y, yrs):
    """Said minus happened (points) per era."""
    return [float(np.mean(p[(yrs >= a) & (yrs <= b)]) - 100 * np.mean(y[(yrs >= a) & (yrs <= b)])) for a, b in ERAS]


def verdict(base, var, k):
    """base / var: dicts with arrays head_p, head_y, second_p, second_y, yrs (held out, one row per player) and
    wf_base / wf_var: {class: mean head log loss} for the walk-forward classes. Returns (lines, pass?)."""
    yrs = base["yrs"]
    dh = ll(var["head_p"], base["head_y"]) - ll(base["head_p"], base["head_y"])
    ds = ll(var["second_p"], base["second_y"]) - ll(base["second_p"], base["second_y"])
    bm, lo, hi = boot_diff(dh, yrs, k)
    moved = int((np.abs(np.asarray(var["head_p"]) - np.asarray(base["head_p"])) > 1e-9).sum())
    wf = [c for c in sorted(var["wf"]) if var["wf"][c] < base["wf"][c]]
    gb, gv = era_gap(base["head_p"], base["head_y"], yrs), era_gap(var["head_p"], base["head_y"], yrs)
    cal_ok = all(abs(v) <= abs(b) + CAL_SLACK for b, v in zip(gb, gv))
    rules = [("headline log loss better, adjusted range below 0", dh.mean() < 0 and hi < 0),
             (f"second mark no worse than +{SECOND_SLACK}", ds.mean() <= SECOND_SLACK),
             (f"walk-forward better in {WF_NEED}+ of {len(var['wf'])}", len(wf) >= WF_NEED),
             (f"era calibration within {CAL_SLACK} pts", cal_ok)]
    ok = moved > 0 and all(r[1] for r in rules)
    lines = [f"    players whose headline odds moved: {moved}" + ("  -> DEGENERATE (fails)" if moved == 0 else ""),
             f"    headline log loss: base {ll(base['head_p'], base['head_y']).mean():.4f} variant "
             f"{ll(var['head_p'], base['head_y']).mean():.4f}; full-sample diff {dh.mean():+.4f}; "
             f"bootstrap mean {bm:+.4f}, adjusted range [{lo:+.4f}, {hi:+.4f}] (k={k})",
             f"    second mark log loss diff (full sample) {ds.mean():+.4f}",
             f"    Brier diff (full sample) headline {(brier(var['head_p'], base['head_y']) - brier(base['head_p'], base['head_y'])).mean():+.4f}; "
             f"AUC headline base {auc(base['head_p'], base['head_y']):.4f} variant {auc(var['head_p'], base['head_y']):.4f}",
             f"    walk-forward {WF_FROM}-{LAST}: better in {len(wf)} of {len(var['wf'])} ({', '.join(map(str, wf)) or 'none'})",
             f"    era calibration said - happened, base {gb[0]:+.1f} / {gb[1]:+.1f}, variant {gv[0]:+.1f} / {gv[1]:+.1f} (2011-16 / 2017-23)"]
    lines += [f"    rule: {n}: {'yes' if r else 'NO'}" for n, r in rules]
    lines.append(f"    -> {'PASS (preview; the February B2S rerun decides)' if ok else 'fail'}")
    return lines, ok
