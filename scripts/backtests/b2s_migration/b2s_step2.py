#!/usr/bin/env python3
"""B2S migration, build step 2 (PLAN.md in this folder): one continuous B2S distribution per position, three filed forms
(D1 Normal with an sd line, D2 empirical residual quantiles on the same sd line, D3 log(1 + B2S) Normal), graded by
the filed rules. PREVIEW (Dec 18): classes 2011-2023; the form is picked and frozen only on the January run with 2024.

Mean: b2s_proj.py's inputs and fit (ridge alpha 1, inputs standardised, missing = training median): WR lr + bsp + eb,
RB lp + rs, TE lp + ms. Labels: b2s_dataset.csv (drafted position for the TE premium). Every class is scored by fits
that never saw it: the mean by leave-one-class-out, and the spread by residuals from an inner leave-one-class-out on
the training classes only (nested, so the held-out class never shapes its own spread).
Rules (PLAN): 1 calibration at every rung within 5 points and inside the 90% class-bootstrap range of 0 (rungs with
under 15 hits reported only); 2 ranked probability score (RPS, summed over the rungs) below a per-rung L2 logistic
baseline made monotone, 90% class-bootstrap range, Bonferroni k = 3 forms; 3 AUC at 14+ B2S beside today's headline
odds on their own target (reported; a drop over 0.02 goes to the owner); 4 walk-forward from 2015: rule 2 holds.
usage: python3 -I b2s_step2.py REPO DATASET_CSV OUT_FILE
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score

REPO, DS, OUT = sys.argv[1:4]
RUNGS = {"WR": [10, 12, 14, 16, 18, 20], "RB": [10, 12, 14, 16, 18, 20], "TE": [8, 10, 12, 14, 16, 18]}
SPEC = {"WR": ("wr", ["lr", "bsp", "eb"], "p14", "up"), "RB": ("rb", ["lp", "rs"], "ph", "up"), "TE": ("te", ["lp", "ms"], "ph", "safe")}
TODAY = {"WR": "P(14+ any season)", "RB": "P(15+ any season)", "TE": "P(12+ any season)"}
NB, K, WF0 = 3000, 3, 2015
rng = np.random.default_rng(14)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))


def fit(X, y):   # b2s_proj.py's fit
    imp = np.nanmedian(X, axis=0); Z = np.where(np.isnan(X), imp, X); mu, sd = Z.mean(0), Z.std(0) + 1e-9
    return Ridge(alpha=1).fit((Z - mu) / sd, y), imp, mu, sd


def pred(m, X):
    mod, imp, mu, sd = m; return mod.predict((np.where(np.isnan(X), imp, X) - mu) / sd)


def sd_line(mu_hat, res):
    """sd as a straight line in the projected mean, from E|res| = sd sqrt(2 / pi); floored at 0.5 PPG (0.05 on log)."""
    A = np.c_[np.ones_like(mu_hat), mu_hat]; b = np.linalg.lstsq(A, np.abs(res) * np.sqrt(np.pi / 2), rcond=None)[0]
    return b


def loco_means(D, cols, target, classes):
    """mean predictions for the rows of `classes`, each class from a fit on the other classes in `classes`."""
    out = pd.Series(np.nan, index=D.index)
    for c in classes:
        tr, te = D[D.yr.isin(classes) & (D.yr != c)], D[D.yr == c]
        out[te.index] = pred(fit(tr[cols].values, tr[target].values), te[cols].values)
    return out


def score_class(D, cols, c, train_classes, rungs, log=False):
    """P(B2S >= r) for class c in D1 / D2 / D3 and the baseline, from fits on train_classes only."""
    tr, te = D[D.yr.isin(train_classes)], D[D.yr == c]
    out = {}
    # D1 / D2: raw scale
    m = fit(tr[cols].values, tr.b2s.values); mu_te = pred(m, te[cols].values)
    inner = loco_means(D, cols, "b2s", train_classes); r_tr = (tr.b2s - inner[tr.index]).values; mu_tr = inner[tr.index].values
    b = sd_line(mu_tr, r_tr); sdf = lambda x: np.maximum(b[0] + b[1] * x, 0.5)
    z = r_tr / sdf(mu_tr)
    out["D1"] = np.column_stack([1 - norm.cdf((r - mu_te) / sdf(mu_te)) for r in rungs])
    out["D2"] = np.column_stack([np.array([(mu + s * z >= r).mean() for mu, s in zip(mu_te, sdf(mu_te))]) for r in rungs])
    # D3: log(1 + B2S)
    D_ = D.assign(lb=np.log1p(D.b2s)); trl = D_[D_.yr.isin(train_classes)]
    ml = fit(trl[cols].values, trl.lb.values); lmu_te = pred(ml, te[cols].values)
    inl = loco_means(D_, cols, "lb", train_classes); lr_tr = (trl.lb - inl[trl.index]).values; lmu_tr = inl[trl.index].values
    bl = sd_line(lmu_tr, lr_tr); sdl = lambda x: np.maximum(bl[0] + bl[1] * x, 0.05)
    out["D3"] = np.column_stack([1 - norm.cdf((np.log1p(r) - lmu_te) / sdl(lmu_te)) for r in rungs])
    # baseline: one L2 logistic per rung on the same inputs, made monotone by sorting each row descending
    imp = np.nanmedian(tr[cols].values, 0); Zt = np.where(np.isnan(tr[cols].values), imp, tr[cols].values); Ze = np.where(np.isnan(te[cols].values), imp, te[cols].values)
    mu_, sd_ = Zt.mean(0), Zt.std(0) + 1e-9
    P = []
    for r in rungs:
        y = (tr.b2s >= r).astype(int).values
        P.append(LogisticRegression(C=1.0, max_iter=2000).fit((Zt - mu_) / sd_, y).predict_proba((Ze - mu_) / sd_)[:, 1] if 0 < y.sum() < len(y) else np.full(len(te), y.mean()))
    out["base"] = -np.sort(-np.column_stack(P), axis=1)
    return out


ds = pd.read_csv(DS)
say(f"# B2S migration step 2 (PREVIEW: classes 2011-2023; the form is frozen only on the January run with 2024), run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')}")
picks = {}
for pos, (f, cols, today, tgt) in SPEC.items():
    d = json.load(open(os.path.join(REPO, "data", f"predraft-{f}.json")))
    R = pd.DataFrame([dict(zip(d["fields"], r)) for r in d["rows"]])
    R = R[R.st == "oof"].copy(); R = R[R.pk.notna()].copy(); R["pk"] = R.pk.astype(int)
    R["lr"] = np.log(R.rk.astype(float) + 2) if "rk" in R else np.nan
    R["lp"] = np.log(R.ep.astype(float)) if "ep" in R else np.nan
    for c in ("bsp", "rs", "ms", "eb"):
        R[c] = R[c].astype(float) if c in R else np.nan
    D = R.drop(columns=["b2s"]).merge(ds[ds.pos == pos][["yr", "pk", "b2s"]], on=["yr", "pk"], how="inner").reset_index(drop=True)
    rungs = RUNGS[pos]; classes = sorted(D.yr.unique()); Y = np.column_stack([(D.b2s >= r).astype(int) for r in rungs])
    say(f"\n## {pos}: {len(D)} players, classes {classes[0]}-{classes[-1]} ({len(classes)}); inputs {', '.join(cols)}; rungs {rungs}; "
        f"hits per rung " + ", ".join(f"{r}+ {int(Y[:, i].sum())}" for i, r in enumerate(rungs)))
    # leave-one-class-out
    S = {k: np.zeros((len(D), len(rungs))) for k in ("D1", "D2", "D3", "base")}
    for c in classes:
        o = score_class(D, cols, c, [x for x in classes if x != c], rungs); ix = D.index[D.yr == c]
        for k in S: S[k][ix] = o[k]
    rps = {k: ((S[k] - Y) ** 2).sum(1) for k in S}
    cl = D.yr.values; uc = np.array(classes); IX = rng.integers(0, len(uc), (NB, len(uc)))
    def boot(v):   # class-bootstrap means of a per-player vector
        sums = np.array([v[cl == c].sum() for c in uc]); cnt = np.array([(cl == c).sum() for c in uc])
        return sums[IX].sum(1) / cnt[IX].sum(1)
    res = {}
    for k in ("D1", "D2", "D3"):
        # rule 1
        cal, fail1 = [], False
        for i, r in enumerate(rungs):
            said, did, hits = 100 * S[k][:, i].mean(), 100 * Y[:, i].mean(), int(Y[:, i].sum())
            gb = boot(100 * (S[k][:, i] - Y[:, i])); lo, hi = np.percentile(gb, [5, 95])
            graded = hits >= 15; bad = graded and (abs(said - did) > 5 or not (lo <= 0 <= hi))
            fail1 |= bad
            cal.append(f"{r}+ said {said:4.1f} did {did:4.1f}{'' if graded else ' (thin, reported)'}{' X' if bad else ''}")
        # rule 2
        dd = boot(rps[k] - rps["base"]); a = 0.10 / K; lo2, hi2 = np.percentile(dd, [100 * a / 2, 100 * (1 - a / 2)])
        ok2 = hi2 < 0
        # rule 4 walk-forward
        wf = [c for c in classes if c >= WF0]; wrps, wbase = [], []
        for c in wf:
            o = score_class(D, cols, c, [x for x in classes if x < c], rungs); yc = Y[D.yr == c]
            wrps += list(((o[k] - yc) ** 2).sum(1)); wbase += list(((o["base"] - yc) ** 2).sum(1))
        wdiff = np.mean(wrps) - np.mean(wbase)
        res[k] = dict(fail1=fail1, ok2=ok2, wdiff=wdiff, rps=rps[k].mean())
        say(f"{k}: RPS {rps[k].mean():.4f} vs baseline {rps['base'].mean():.4f}, diff {rps[k].mean() - rps['base'].mean():+.4f} [{lo2:+.4f}, {hi2:+.4f}] "
            f"(rule 2 {'pass' if ok2 else 'no'}); walk-forward {WF0}+ diff {wdiff:+.4f} (rule 4 {'pass' if wdiff < 0 else 'no'}); "
            f"calibration (rule 1 {'pass' if not fail1 else 'no'}): " + "; ".join(cal))
    say("baseline (per-rung logistic, sorted; reported for context, not a candidate in the plan): calibration " +
        "; ".join(f"{r}+ said {100 * S['base'][:, i].mean():4.1f} did {100 * Y[:, i].mean():4.1f}" for i, r in enumerate(rungs)))
    # rule 3: AUC at 14+ B2S on its own target, beside today's headline on its own
    i14 = rungs.index(14); ok_today = D[today].notna() & D[tgt].notna()
    auc_today = roc_auc_score(D.loc[ok_today, tgt].astype(int), D.loc[ok_today, today].astype(float))
    say(f"rule 3 (reported): today's headline {TODAY[pos]} AUC {auc_today:.3f} on its own target; the 14+ B2S rung: " +
        ", ".join(f"{k} {roc_auc_score(Y[:, i14], S[k][:, i14]):.3f}" for k in ("D1", "D2", "D3", "base")) + " on 14+ B2S")
    passing = [k for k in ("D1", "D2", "D3") if not res[k]["fail1"] and res[k]["ok2"] and res[k]["wdiff"] < 0]
    picks[pos] = min(passing, key=lambda k: res[k]["rps"]) if passing else None
    say(f"{pos} preview: forms passing rules 1, 2 and 4: {passing or 'none'}; lowest RPS among them: {picks[pos] or '-'} (not frozen: January decides)")
say("\n## Where I'd look hardest for my own error")
say("- The sd line is fit on |residual| x sqrt(pi / 2), which assumes Normal tails for the scale; D2 keeps the residuals' own shape.")
say("- Nested leave-one-class-out: the spread for a held-out class comes from residuals of fits that also never saw it.")
say("- Rule 3 compares AUCs on different targets (B2S 14+ vs any-season hits), so it's a report, not a test.")
say("- Preview only: the 2024 class adds about 1 class in 14 in January, and the frozen pick comes from that run.")
open(OUT, "w").write("\n".join(lines) + "\n")
