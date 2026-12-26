import contextlib, io, runpy, sys, os
import numpy as np

REPO = "/home/antigravity/calverrd/dynasty-trade-calc"
RAW = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/2efb81fc-3b45-4f21-9b7c-2bf4c8e288d4/scratch/weather_lab/raw"
sys.path.insert(0, os.path.join(REPO, "scripts/backtests/weather_report"))

with contextlib.redirect_stdout(io.StringIO()):
    sys.argv = ["lab.py", RAW]
    L = runpy.run_path(os.path.join(REPO, "scripts/backtests/weather_report/lab.py"))

g, known, C, S, POS, PASS, N = (L[k] for k in ("g", "known", "C", "S", "POS", "PASS", "N"))
use = (known | C["Indoors"]).to_numpy()
GROUP = {"pass": PASS, **{p: [p] for p in POS}}
Y = {k: (sum(S["pts"][p].to_numpy() for p in v)[use], sum(S["base"][p].to_numpy() for p in v)[use]) for k, v in GROUP.items()}

def solve(X, k, w):
    a, b = Y[k]; W = b * w; A = (X * W[:, None]).T @ X; r = X.T @ ((a - b) * w)
    return np.linalg.solve(A + 1e-9 * np.eye(len(A)), r)

def design(terms):
    return np.column_stack([np.ones(int(use.sum()))] + [m.to_numpy()[use].astype(float) for _, m in terms])

cold, bitter, hot = (known & m for m in ((g.temp_m > 20) & (g.temp_m <= 32), g.temp_m <= 20, g.temp_m > 85))
wk14 = known & (g.week <= 4)

def run_spec(label, terms, rng_seed=20261224):
    rng = np.random.default_rng(rng_seed)
    X = design(terms); n = len(X)
    draws = [np.bincount(rng.integers(0, n, n), minlength=n).astype(float) for _ in range(1000)]
    R = {}
    for k in GROUP:
        pt = solve(X, k, np.ones(n))
        B = np.array([solve(X, k, w) for w in draws])
        lo, hi = np.percentile(B, [5, 95], axis=0)
        R[k] = [(100 * pt[i], 100 * lo[i], 100 * hi[i]) for i in range(len(pt))]
    print(f"\n=== {label} (2000-2026 W15, outdoor={int(known.sum())}, indoor={int(C['Indoors'].sum())}) ===")
    print(f"{'part':12s} {'g':>5s} | {'pass':>7s} {'QB':>7s} {'RB':>7s} {'WR':>7s} {'TE':>7s} {'K':>7s} {'DST':>7s}")
    for i, (nm, m) in enumerate(terms):
        if nm in ("w10", "w15", "w20", "hot", "wk14", "snow", "deep", "rain", "heavy", "indoors"):
            cells = []
            for k in GROUP:
                v, lo, hi = R[k][i + 1]
                st = " " if lo <= 0 <= hi else "*"
                cells.append(f"{v:+5.1f}{st}")
            print(f"{nm:12s} {int(m.sum()):5d} | " + "  ".join(cells))
    # OOS 2010-2026 passing correlation & bucket check
    sea = g.season.to_numpy()[use]; out = known.to_numpy()[use]
    oos = np.full(n, np.nan)
    for y in range(2010, 2027):
        b = solve(X, "pass", (sea < y).astype(float))
        oos[sea == y] = 100 * (X[sea == y][:, 1:] @ b[1:])
    new = out & (sea >= 2010) & (Y["pass"][1] > 0)
    act = Y["pass"][0] / np.where(Y["pass"][1] > 0, Y["pass"][1], np.nan) - 1
    corr = np.corrcoef(oos[new], act[new])[0, 1]
    # Also compute weighted MSE on passing game
    base = np.average(act[new & (np.abs(oos) < 0.5)], weights=Y["pass"][1][new & (np.abs(oos) < 0.5)])
    wmse = np.average((act[new] - (base + oos[new] / 100.0)) ** 2, weights=Y["pass"][1][new])
    # Also check Kicker OOS weighted MSE
    koos = np.full(n, np.nan)
    for y in range(2010, 2027):
        b = solve(X, "K", (sea < y).astype(float))
        koos[sea == y] = 100 * (X[sea == y][:, 1:] @ b[1:])
    knew = out & (sea >= 2010) & (Y["K"][1] > 0)
    kact = Y["K"][0] / np.where(Y["K"][1] > 0, Y["K"][1], np.nan) - 1
    kbase = np.average(kact[knew & (np.abs(koos) < 0.5)], weights=Y["K"][1][knew & (np.abs(koos) < 0.5)])
    kmse = np.average((kact[knew] - (kbase + koos[knew] / 100.0)) ** 2, weights=Y["K"][1][knew])
    print(f"  OOS 2010-2026 (n={int(new.sum())} outdoor): pass corr={corr:.4f}, pass wMSE={wmse:.6f} | K wMSE={kmse:.6f}")

base_terms = [
    ("little", C["A little rain"]), ("rain", C["Rain"]), ("heavy", C["Heavy rain"]),
    ("snow", C["Snow"]), ("deep", C["Heavy snow"]),
    ("w10", known & (g.wind_m >= 10) & (g.wind_m < 20)), ("w20", C["Wind 20+"]),
    ("cold", cold), ("bitter", bitter), ("hot", hot), ("indoors", C["Indoors"]),
]
split_terms = [
    ("little", C["A little rain"]), ("rain", C["Rain"]), ("heavy", C["Heavy rain"]),
    ("snow", C["Snow"]), ("deep", C["Heavy snow"]),
    ("w10", known & (g.wind_m >= 10) & (g.wind_m < 15)),
    ("w15", known & (g.wind_m >= 15) & (g.wind_m < 20)),
    ("w20", C["Wind 20+"]),
    ("cold", cold), ("bitter", bitter), ("hot", hot), ("indoors", C["Indoors"]),
]
split_wk14_terms = split_terms + [("wk14", wk14)]

run_spec("LIVE (w10=10-19)", base_terms)
run_spec("SPLIT WIND (w10=10-14, w15=15-19, w20=20+)", split_terms)
run_spec("SPLIT WIND + wk14 CONTROL (checking hot >85F)", split_wk14_terms)

# Also print hot share in Weeks 1-4 in this exact 2000-2026 measured weather dataset!
print(f"\nExact 2000-2026 hot (>85F) games: {int(hot.sum())} | in Weeks 1-4: {int((hot & wk14).sum())} ({100*(hot & wk14).sum()/hot.sum():.1f}%)")
print(f"Exact 2000-2026 wind counts: 10-14={int((known & (g.wind_m>=10) & (g.wind_m<15)).sum())}, 15-19={int((known & (g.wind_m>=15) & (g.wind_m<20)).sum())}, 20+={int(C['Wind 20+'].sum())}")
