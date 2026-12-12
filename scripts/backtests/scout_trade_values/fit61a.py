"""Patch 61 research: risers whose newest game shows (a) a same-team, same-position teammate with a real role before
the window (5+ XFP a game, 2+ games) who missed both earlier window games and played the newest one ('returned'), or
(b) newest-game snap share 15+ points under his earlier window games ('fading'). Fit the XFP keep share on 2016-2022
(the report's own method, bt_fit.py) and test on 2023-2025 against the report's 0.46. Usage: python fit61.py REPO"""
import sys, os, importlib.util, numpy as np, statistics as st
spec = importlib.util.spec_from_file_location("br", os.path.join(sys.argv[1], "scripts/report/build_report.py")); br = importlib.util.module_from_spec(spec); spec.loader.exec_module(br)
ROOT = sys.argv[1]; rows = []
TC = None
def late(p, SK, W, m):
    past = [r for r in p["rows"] if r["w"] <= W]; now = past[-m["g_now"]:]
    if len(now) < 2: return False, None
    newest, earlier = now[-1], now[:-1]
    fade = newest["snpp"] <= st.mean(r["snpp"] for r in earlier) - 15
    ret = None
    if len(earlier) >= 2:
        tm = newest["tm"]
        for q in SK:
            if q is p or q["pos"] != p["pos"]: continue
            qr = [r for r in q["rows"] if r["tm"] == tm]
            qb = [r for r in qr if r["w"] < now[0]["w"]]
            if len(qb) < 2 or st.mean(r["xfp"] for r in qb) < 5: continue
            qw = {r["w"] for r in qr}
            if all(r["w"] not in qw for r in earlier) and newest["w"] in qw: ret = q["n"]; break
    rn = br.role(p["pos"], [newest], TC)["score"]; re_ = st.mean(br.role(p["pos"], [r], TC)["score"] for r in earlier)
    return fade or rn <= re_ - 15, ret
for season in range(2016, 2026):
    d, P = br.load_stats(ROOT, season); tcar = br.team_carries(P); globals()['TC'] = tcar; SK = [p for p in P.values() if p["pos"] in ("RB", "WR", "TE")]; name = {}
    for p in SK: name.setdefault((p["n"], p["pos"]), p)
    for W in range(5, 14):
        mov = br.movers(SK, W, tcar)
        up = sorted([m for m in mov if m["d"] >= 8], key=lambda m: -m["d"])[:15]
        for m in up:
            p = name[(m["n"], m["pos"])]; g = [r for r in p["rows"] if W < r["w"] <= W + 4][:3]
            if len(g) < 2: continue
            past = [r for r in p["rows"] if r["w"] <= W]; bef = past[:-m["g_now"]]
            xw = sum(r["xfp"] for r in bef) / len(bef)
            fade, ret = late(p, SK, W, m)
            rows.append([season, sum(r["fp"] for r in g) / len(g), xw, m["xfp_now"], int(fade), int(ret is not None)])
A = np.array(rows, dtype=float); y = A[:, 1]; xw, xn = A[:, 2], A[:, 3]; tr = A[:, 0] <= 2022; te = ~tr
flag = A[:, 4] > 0   # patch 61 final: A = fell off (snaps or role 15+ under)
mae = lambda p, m: float(np.mean(np.abs(y[m] - p[m])))
kx = lambda m: float(np.sum((y - xw)[m] * (xn - xw)[m]) / np.sum((xn - xw)[m] ** 2))
k_all, k_clean, k_flag = kx(tr), kx(tr & ~flag), kx(tr & flag)
print(f"risers: {len(A)} ({int(flag.sum())} flagged: fading {int(A[:, 4].sum())}, returned {int(A[:, 5].sum())}); train 2016-22 {int(tr.sum())}, test 2023-25 {int(te.sum())}")
print(f"fitted XFP keep share (train): all {k_all:.2f} (report uses 0.46) · clean {k_clean:.2f} · flagged {k_flag:.2f}")
for nm, m in (("flagged", flag), ("clean", ~flag)):
    q = te & m
    print(f"TEST {nm:8} n {int(q.sum()):3}: MAE with 0.46 {mae(xw + 0.46 * (xn - xw), q):.2f} · with its own fit {mae(xw + (k_flag if nm == 'flagged' else k_clean) * (xn - xw), q):.2f}"
          f" · bias with 0.46 {float(np.mean((xw + 0.46 * (xn - xw) - y)[q])):+.2f} PPG · bias with own fit {float(np.mean((xw + (k_flag if nm == 'flagged' else k_clean) * (xn - xw) - y)[q])):+.2f}")
for nm, lo, hi in (("2016-19", 2016, 2019), ("2020-22", 2020, 2022), ("2023-25", 2023, 2025)):
    q = flag & (A[:, 0] >= lo) & (A[:, 0] <= hi)
    print(f"  flagged {nm}: n {int(q.sum())}, bias with 0.46 {float(np.mean((xw + 0.46 * (xn - xw) - y)[q])):+.2f}, with {k_flag:.2f} {float(np.mean((xw + k_flag * (xn - xw) - y)[q])):+.2f}")
for nm, lo, hi in (("2016-19", 2016, 2019), ("2020-22", 2020, 2022), ("2023-25", 2023, 2025)):
    yr = (A[:, 0] >= lo) & (A[:, 0] <= hi); b = lambda q: float(np.mean((xw + 0.46 * (xn - xw) - y)[q]))
    print(f"  {nm}: bias with 0.46 · flagged {b(yr & flag):+.2f} (n {int((yr & flag).sum())}) · clean {b(yr & ~flag):+.2f} (n {int((yr & ~flag).sum())}) · gap {b(yr & flag) - b(yr & ~flag):+.2f}")
