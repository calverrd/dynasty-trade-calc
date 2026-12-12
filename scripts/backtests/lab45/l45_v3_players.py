"""What V3 would change for the current WR classes (2025, 2026 drafted; 2027 board): full fit on the 449 settled
WRs, shipped (log_rank + early_declare + early_breakout) against V3 in place of early_breakout. Inputs for current
rows from data/predraft-wr.json (rk, ed, bo); bo blank = none found or no college data (both 0 under V3)."""
import json, os
import numpy as np, pandas as pd
import l45_run as L

w = L.w
d = json.load(open(os.path.join(L.ROOT, "data", "predraft-wr.json"))); fi = d["fields"]
cur = pd.DataFrame([dict(zip(fi, r)) for r in d["rows"] if r[fi.index("oof")] == 0])
cur["log_rank"] = np.log(cur.rk.astype(float) + 2)
ba = w.breakout_age.astype(float).values
found = ~np.isnan(ba) & (ba < 23.9)
a = np.clip(ba, 18.5, 22.5); mu = a[found].mean()
v3_tr = np.where(found, mu - a, 0.0)
cb = cur.bo.astype(float).values
v3_cur = np.where(~np.isnan(cb) & (cb < 23.9), mu - np.clip(cb, 18.5, 22.5), 0.0)
out = {}
for name, Xtr, Xcu in (("shipped", np.column_stack([w.log_rank, w.early_declare, w.eb]), np.column_stack([cur.log_rank, cur.ed, cur.eb])),
                       ("V3", np.column_stack([w.log_rank, w.early_declare, v3_tr]), np.column_stack([cur.log_rank, cur.ed, v3_cur]))):
    p = {}
    for t in ("up", "safe"):
        m, mu_, sd = L.WR.fit(Xtr.astype(float), w[t].astype(int).values)
        p[t] = m.predict_proba((Xcu.astype(float) - mu_) / sd)[:, 1] * 100
    out[name] = np.minimum(p["up"], p["safe"])
cur["ship"], cur["v3"] = out["shipped"], out["V3"]
print(f"check: shipped refit reproduces the file's p14 for current rows: max diff {np.max(np.abs(cur.ship.round(1) - cur.p14)):.2f}")
cur["d"] = cur.v3 - cur.ship
for y in (2025, 2026, 2027):
    c = cur[cur.yr == y].sort_values("rk")
    print(f"\n{y} ({'board, projected' if y == 2027 else 'drafted'}): average |move| {c.d.abs().mean():.1f} points at 14+; biggest:")
    for r in c.reindex(c.d.abs().sort_values(ascending=False).index).head(6).itertuples():
        print(f"  {r.n} (WR{int(r.rk)}, breakout {r.bo if r.bo == r.bo and r.bo is not None else 'none / no data'}): {r.ship:.1f} -> {r.v3:.1f}")
    top = c.head(6)
    print("  top of the class: " + "; ".join(f"{r.n} {r.ship:.0f}->{r.v3:.0f}" for r in top.itertuples()))
