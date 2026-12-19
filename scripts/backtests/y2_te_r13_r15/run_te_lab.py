#!/usr/bin/env python3
"""
Shadow-mode lab: TE Stage 1 tiebreaker (lp vs pdl) + R13 (C grid) + R15 (FIRST_K grid).
Pre-registered in scripts/backtests/y2_te_r13_r15/PLAN.md (SWARM_BOARD.md Decision 1).
Never modifies data/*.json or scripts/y2/y2_model.py; writes only to out/.

Usage (after Week 18 settles):
  python3 scripts/backtests/y2_te_r13_r15/run_te_lab.py --root .
"""
from __future__ import annotations

import argparse
import inspect
import json
import os
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

C_GRID = (0.30, 0.10, 0.05, 0.03)
FIRST_K_GRID = (4, 6, 8, 10, 12)
PRIORS = ("lp", "pdl")
N_BOOT = 3000
BOOT_SEED = 42
FAMILY_ALPHA = 0.10  # 90% CIs, Bonferroni-adjusted across non-baseline challengers
WF_FIRST_TEST_CLASS = 2018  # Walk-forward: fit <= yr - 1 (settled classes), score yr


def make_logit(c_val: float) -> LogisticRegression:
    """Version-safe L2 LogisticRegression (sklearn 1.10+ deprecated C in favor of alpha=1/C)."""
    params = inspect.signature(LogisticRegression.__init__).parameters
    kwargs = {"max_iter": 1000, "solver": "lbfgs"}
    if "alpha" in params:
        kwargs["alpha"] = 1.0 / float(c_val)
    else:
        kwargs["C"] = float(c_val)
    return LogisticRegression(**kwargs)


def load_te_panel(root: str) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """
    TODO(Claude, Jan run): wire directly to scripts/y2/y2_model.py's TE builder so the
    exact shipped 118/118 TE cohort (classes 2013-2024, 14-slot k=4..17 rows) is loaded.

    Required columns in returned DataFrame (one row per TE x team-game slot k in 4..17):
      - player_id : str (gsis_id)
      - yr        : int (draft class, 2013..2024)
      - k         : int (team game number, 4..17)
      - gp        : int (games played through team game k)
      - y         : int (1 if 12+ PPG TE-1.5PPR over 8+ games in Year 2 or Year 3, else 0)
      - lp        : float (shipped draft-pick prior feature, e.g., log(pick))
      - pd_prob   : float (strictly OOS pre-draft hit probability in (0, 1) for pdl = logit(pd_prob))
      - U         : float (shipped Stage 1 usage/production feature through team game k)
      - A         : float (shipped Stage 1 availability/active feature through team game k)
      - shipped_p : float (optional: shipped probability from data/y2-odds.json for Step 0 parity)

    Returned parity_meta dict:
      - {"n_players": int, "expected_players": 118, "max_abs_diff": float}
    """
    raise NotImplementedError(
        "Wire load_te_panel() to scripts/y2/y2_model.py after Week 18 settles."
    )


def logit_clip(p: np.ndarray, eps: float = 1e-4) -> np.ndarray:
    p_c = np.clip(np.asarray(p, dtype=float), eps, 1.0 - eps)
    return np.log(p_c / (1.0 - p_c))


def fit_predict_slot(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    prior_col: str,
    c_val: float,
    first_k: int,
) -> np.ndarray:
    """
    Stage 1 probability prediction on test_df:
      - For k < first_k: hold at prior-only model fit on train_df (or pre-draft pd_prob when prior_col == 'pdl').
      - For k >= first_k: fit L2 logistic regression on [prior_col, U, A] per slot k (or pooled, matching y2_model.py).
    """
    preds = np.empty(len(test_df), dtype=float)
    feats_full = [prior_col, "U", "A"]

    # Prior-only model for k < first_k (keeps lp/pdl comparison apples-to-apples before hold lifts)
    tr_prior = train_df.drop_duplicates("player_id")
    prior_clf = make_pipeline(StandardScaler(), make_logit(c_val))
    prior_clf.fit(tr_prior[[prior_col]].to_numpy(), tr_prior["y"].to_numpy())

    for k_val, idx in test_df.groupby("k").groups.items():
        sub_te = test_df.loc[idx]
        if int(k_val) < first_k:
            if prior_col == "pdl":
                preds[test_df.index.get_indexer(idx)] = np.clip(sub_te["pd_prob"].to_numpy(), 1e-4, 1.0 - 1e-4)
            else:
                preds[test_df.index.get_indexer(idx)] = prior_clf.predict_proba(sub_te[[prior_col]].to_numpy())[:, 1]
            continue

        sub_tr = train_df[train_df["k"] == k_val]
        if sub_tr["y"].nunique() < 2:
            preds[test_df.index.get_indexer(idx)] = float(sub_tr["y"].mean())
            continue
        clf = make_pipeline(StandardScaler(), make_logit(c_val))
        clf.fit(sub_tr[feats_full].to_numpy(), sub_tr["y"].to_numpy())
        preds[test_df.index.get_indexer(idx)] = clf.predict_proba(sub_te[feats_full].to_numpy())[:, 1]

    return np.clip(preds, 1e-6, 1.0 - 1e-6)


def eval_oos(df: pd.DataFrame, prior_col: str, c_val: float, first_k: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (loco_preds, wf_preds, wf_mask) aligned to df's positional index."""
    df = df.reset_index(drop=True)
    classes = sorted(df["yr"].unique())
    loco = np.full(len(df), np.nan, dtype=float)
    wf = np.full(len(df), np.nan, dtype=float)

    for yr in classes:
        te_mask = (df["yr"] == yr).to_numpy()
        tr_loco = df[~te_mask]
        loco[te_mask] = fit_predict_slot(tr_loco, df[te_mask], prior_col, c_val, first_k)

        if yr >= WF_FIRST_TEST_CLASS:
            # Strict walk-forward: only classes settled before season yr (yr_tr <= yr - 2)
            # Adjust to yr_tr <= yr - 1 if Stage 1 trains on partial outcomes; default yr - 2 prevents lookahead.
            tr_wf = df[df["yr"] <= yr - 2]
            if tr_wf["y"].nunique() == 2:
                wf[te_mask] = fit_predict_slot(tr_wf, df[te_mask], prior_col, c_val, first_k)

    wf_mask = ~np.isnan(wf)
    return loco, wf, wf_mask


def paired_class_bootstrap(
    y: np.ndarray,
    classes: np.ndarray,
    p_cand: np.ndarray,
    p_base: np.ndarray,
    n_boot: int,
    alpha_adj: float,
    seed: int = BOOT_SEED,
) -> Tuple[float, float, float]:
    """
    Paired cluster bootstrap over draft classes on row-level log loss.
    Returns (point_delta, ci_lo, ci_hi) where delta = cand_ll - base_ll (negative is better).
    """
    eps = 1e-15
    pc = np.clip(p_cand, eps, 1.0 - eps)
    pb = np.clip(p_base, eps, 1.0 - eps)
    row_ll_c = -(y * np.log(pc) + (1.0 - y) * np.log(1.0 - pc))
    row_ll_b = -(y * np.log(pb) + (1.0 - y) * np.log(1.0 - pb))

    uniq = np.unique(classes)
    sum_c = np.array([row_ll_c[classes == c].sum() for c in uniq])
    sum_b = np.array([row_ll_b[classes == c].sum() for c in uniq])
    cnt = np.array([(classes == c).sum() for c in uniq], dtype=float)

    point = float((sum_c.sum() - sum_b.sum()) / cnt.sum())

    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(uniq), size=(n_boot, len(uniq)))
    boot_num = (sum_c[draws] - sum_b[draws]).sum(axis=1)
    boot_den = cnt[draws].sum(axis=1)
    deltas = boot_num / boot_den

    lo = float(np.quantile(deltas, alpha_adj / 2.0))
    hi = float(np.quantile(deltas, 1.0 - alpha_adj / 2.0))
    return point, lo, hi


def era_calibration(df: pd.DataFrame, probs: np.ndarray, split_yr: int = 2019) -> Dict[str, float]:
    early = df["yr"].to_numpy() < split_yr
    late = ~early
    return {
        "early_pred": float(probs[early].mean()),
        "early_obs": float(df["y"].to_numpy()[early].mean()),
        "late_pred": float(probs[late].mean()),
        "late_obs": float(df["y"].to_numpy()[late].mean()),
    }


@dataclass
class CellResult:
    prior: str
    c_val: float
    first_k: int
    rows_moved: int
    loco_ll: float
    loco_brier: float
    loco_auc: float
    wf_ll: float
    wf_brier: float
    wf_auc: float
    loco_delta: float
    loco_ci: Tuple[float, float]
    wf_delta: float
    wf_ci: Tuple[float, float]
    era: Dict[str, float]
    passed: bool


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="Repo root path")
    ap.add_argument("--base-c", type=float, default=0.30, help="Shipped TE Stage 1 C")
    ap.add_argument("--base-k", type=int, default=4, help="Shipped TE Stage 1 FIRST_K")
    ap.add_argument("--parity-tol", type=float, default=1e-3, help="Max abs prob diff for Step 0 parity")
    ap.add_argument("--skip-parity", action="store_true", help="Debug only: bypass Step 0 parity abort")
    args = ap.parse_args()

    df, parity_meta = load_te_panel(args.root)
    df = df.reset_index(drop=True)
    df["pdl"] = logit_clip(df["pd_prob"].to_numpy())

    # Step 0: strict parity gate before running any challenger
    n_players = int(df["player_id"].nunique())
    n_seasons = int(df["yr"].nunique())
    print(f"Window: classes {int(df['yr'].min())}-{int(df['yr'].max())} ({n_seasons} seasons, {n_players} TEs, {len(df)} slot rows)")
    if not args.skip_parity:
        exp_n = parity_meta.get("expected_players")
        max_diff = parity_meta.get("max_abs_diff", 0.0)
        if exp_n is not None and n_players != exp_n:
            raise SystemExit(f"Step 0 parity FAIL: expected {exp_n} TEs, got {n_players}")
        if max_diff > args.parity_tol:
            raise SystemExit(f"Step 0 parity FAIL: max_abs_diff={max_diff:.6f} > {args.parity_tol}")
        print(f"Step 0 parity PASS: {n_players}/{exp_n} TEs, max_abs_diff={max_diff:.6f}")

    # Baseline (shipped lp + base-c + base-k)
    base_loco, base_wf, wf_mask = eval_oos(df, "lp", args.base_c, args.base_k)
    y_all = df["y"].to_numpy()
    yr_all = df["yr"].to_numpy()
    y_wf = y_all[wf_mask]
    yr_wf = yr_all[wf_mask]

    grid = [(pr, c, fk) for pr in PRIORS for c in C_GRID for fk in FIRST_K_GRID]
    n_challengers = sum(1 for (pr, c, fk) in grid if not (pr == "lp" and c == args.base_c and fk == args.base_k))
    alpha_adj = FAMILY_ALPHA / max(1, n_challengers)
    print(f"Grid: {len(grid)} cells ({n_challengers} challengers); Bonferroni alpha_adj={alpha_adj:.5f} (90% FWER)")

    results: List[CellResult] = []
    for pr, c, fk in grid:
        cand_loco, cand_wf, _ = eval_oos(df, pr, c, fk)
        rows_moved = int(np.sum(np.abs(cand_loco - base_loco) > 1e-6))

        l_delta, l_lo, l_hi = paired_class_bootstrap(y_all, yr_all, cand_loco, base_loco, N_BOOT, alpha_adj)
        w_delta, w_lo, w_hi = paired_class_bootstrap(y_wf, yr_wf, cand_wf[wf_mask], base_wf[wf_mask], N_BOOT, alpha_adj)

        is_base = (pr == "lp" and c == args.base_c and fk == args.base_k)
        passed = (not is_base) and (rows_moved >= 1) and (l_delta < 0) and (w_delta < 0) and (l_hi < 0) and (w_hi < 0)

        results.append(
            CellResult(
                prior=pr, c_val=c, first_k=fk, rows_moved=rows_moved,
                loco_ll=float(log_loss(y_all, cand_loco)),
                loco_brier=float(brier_score_loss(y_all, cand_loco)),
                loco_auc=float(roc_auc_score(y_all, cand_loco)),
                wf_ll=float(log_loss(y_wf, cand_wf[wf_mask])),
                wf_brier=float(brier_score_loss(y_wf, cand_wf[wf_mask])),
                wf_auc=float(roc_auc_score(y_wf, cand_wf[wf_mask])),
                loco_delta=l_delta, loco_ci=(l_lo, l_hi),
                wf_delta=w_delta, wf_ci=(w_lo, w_hi),
                era=era_calibration(df, cand_loco),
                passed=passed,
            )
        )

    results.sort(key=lambda r: (not r.passed, r.loco_ll + r.wf_ll))
    out_dir = os.path.join(args.root, "scripts", "backtests", "y2_te_r13_r15", "out")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "te_lab_results.json")
    with open(out_path, "w") as f:
        json.dump([r.__dict__ for r in results], f, indent=2)

    print("\nTop 10 cells (sorted by pass, then LOCO + WF log loss):")
    hdr = f"{'Prior':<5} {'C':>5} {'K':>3} {'Moved':>6} | {'LOCO_LL':>8} {'dLOCO (adj 90% CI)':>26} | {'WF_LL':>8} {'dWF (adj 90% CI)':>26} | {'Pass'}"
    print(hdr)
    print("-" * len(hdr))
    for r in results[:10]:
        print(
            f"{r.prior:<5} {r.c_val:>5.2f} {r.first_k:>3d} {r.rows_moved:>6d} | "
            f"{r.loco_ll:>8.5f} {r.loco_delta:>+8.5f} [{r.loco_ci[0]:>+.4f},{r.loco_ci[1]:>+.4f}] | "
            f"{r.wf_ll:>8.5f} {r.wf_delta:>+8.5f} [{r.wf_ci[0]:>+.4f},{r.wf_ci[1]:>+.4f}] | "
            f"{'YES' if r.passed else 'no'}"
        )

    winners = [r for r in results if r.passed]
    if winners:
        w = winners[0]
        print(f"\nVERDICT: Adopt {w.prior} (C={w.c_val}, FIRST_K={w.first_k}) pending RED_TEAM_CHECKLIST.md.")
    else:
        print("\nVERDICT: No cell cleared Bonferroni-adjusted 90% CI on both LOCO and WF. Keep shipped lp.")
    print(f"Saved full table -> {out_path}")


if __name__ == "__main__":
    main()