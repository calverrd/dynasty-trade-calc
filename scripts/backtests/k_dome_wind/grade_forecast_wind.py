#!/usr/bin/env python3
"""Forecast-wind grader for the kicker wind term (Dec 18 2026; PLAN.md "Forecast step", filed with this script).

The K dome / wind lab passed wind15 on wind as recorded for the game (an upper bound). This grades the version the site
could ship: the forecast wind the weather job logged before kickoff (data/weatherlog/<season>-w<week>.json, each game's
last pull before kickoff; weather.merge_log keeps it), for every logged kicker team-week with a final score.
  1. agreement: forecast mph vs recorded mph (games.csv `wind`): mean error, MAE, and agreement on the 15 mph line
  2. the wind15 term (coefficient refit walk-forward on recorded wind, every season before the graded one, as the lab)
     applied with forecast wind vs with recorded wind vs live (no wind), on the same rows: MAE and Spearman
A logged game with a failed / unknown-roof / missing wind status gets no term (counted). Report only until the bar in
PLAN.md is reached: a full logged season (2027 at the earliest). The coefficient and cut are the lab's (WIND_HI 15).
usage: python3 -I grade_forecast_wind.py REPO GAMES_CSV OUT_FILE [--wxlog DIR]
"""
import glob, importlib.util, json, os, shutil, sys, tempfile
import numpy as np, pandas as pd

REPO, GAMES, OUT = sys.argv[1:4]
WXDIR = sys.argv[sys.argv.index("--wxlog") + 1] if "--wxlog" in sys.argv else os.path.join(REPO, "data/weatherlog")
WIND_HI, FIT0 = 15, 1999   # the lab's cut (PLAN.md; no source) and first fit season
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def logged_wind(wxdir):
    """(season, week, team) -> forecast mph, or None with a reason; from every weather log on file."""
    out, n_files = {}, 0
    for f in sorted(glob.glob(os.path.join(wxdir, "*-w*.json"))):
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        n_files += 1
        for g in (d.get("games") or {}).values():
            st = str(g.get("status", ""))
            v = g.get("wind_mph") if st == "ok" and g.get("indoor") == 0 else None
            why = "ok" if v is not None else ("indoor" if g.get("indoor") == 1 else st or "no status")
            for t in (g.get("home"), g.get("away")):
                out[(int(d["season"]), int(d["week"]), t)] = (None if v is None else float(v), why, g.get("lead_hours"))
    return out, n_files


def main():
    LW, nfiles = logged_wind(WXDIR)
    say(f"# Forecast wind grader (kicker wind15), run {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%MZ')}")
    say(f"weather logs: {nfiles} files in {os.path.relpath(WXDIR, REPO)}; logged team-weeks: {len(LW)}")
    if not LW:
        say("nothing logged yet"); open(OUT, "w").write("\n".join(lines) + "\n"); return
    G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]
    sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
    src = open(os.path.join(REPO, "scripts/proj/kdst_log.py")).read()
    a = 'out[t] = [None if k is None else round(k, 2), None if d is None else round(d, 2), ln["src"]]'
    assert src.count(a) == 1
    td = tempfile.mkdtemp(); open(os.path.join(td, "kl_var.py"), "w").write(src.replace(a, a[:-1] + ', sK, 1 if ln["dome"] else 0]'))
    KV = load_mod(os.path.join(td, "kl_var.py"), "kl_var")
    tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats"))
    for f in os.listdir(os.path.join(REPO, "data/stats")):
        if f[:4].isdigit(): shutil.copy(os.path.join(REPO, "data/stats", f), os.path.join(tmp, "stats", f))
    KV.DATA = tmp
    seasons = sorted({s for (s, _, _) in LW}); rows = []
    for y in range(FIT0, max(seasons) + 1):
        gy = G[G.season == y]
        K_, _ = KV.load_stats(y)
        ak = {}
        for r in K_: ak[(r["w"], r["tm"])] = ak.get((r["w"], r["tm"]), 0.0) + KV.k_points(r)
        rec = {}
        for r in gy.itertuples():
            wv = float(r.wind) if r.roof in ("outdoors", "open") and not pd.isna(r.wind) else (0.0 if r.roof in ("dome", "closed") else np.nan)
            for t in (KV.tk(r.home_team), KV.tk(r.away_team)): rec[(int(r.week), t)] = wv
        gl = [[int(r.week), KV.tk(r.home_team), KV.tk(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line),
               None if pd.isna(r.total_line) else float(r.total_line), r.roof if r.roof in ("dome", "outdoors") else None, None, None] for r in gy.itertuples()]
        json.dump({"season": y, "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": gl}, open(os.path.join(tmp, "lines.json"), "w"))
        for wk in sorted({w for (w, _) in ak}):
            if wk < 3: continue
            for t, x in KV.ours(y, wk).items():
                if (wk, t) not in ak or x[0] is None: continue
                fw = LW.get((y, wk, t))
                rows.append(dict(season=y, week=wk, team=t, actual=ak[(wk, t)], live=x[0], s=x[3], rec=rec.get((wk, t), np.nan),
                                 logged=fw is not None, fc=(fw[0] if fw else np.nan), why=(fw[1] if fw else ""), lead=(fw[2] if fw else np.nan)))
    shutil.rmtree(tmp, ignore_errors=True); shutil.rmtree(td, ignore_errors=True)
    A = pd.DataFrame(rows); A["xh"] = A.s * (A.rec >= WIND_HI).astype(float)
    L = A[A.logged].copy()
    say(f"logged kicker team-weeks with a final score: {len(L)} ({', '.join(f'{s} Weeks {L[L.season == s].week.min()}-{L[L.season == s].week.max()}' for s in sorted(L.season.unique()))})")
    say("statuses: " + ", ".join(f"{k} {v}" for k, v in L.why.value_counts().items()))
    if not len(L):
        say("no logged week has a final score yet"); open(OUT, "w").write("\n".join(lines) + "\n"); return
    for y in sorted(L.season.unique()):
        tr = A[A.season < y]; b = float((tr.xh * (tr.actual - tr.live)).sum() / (tr.xh ** 2).sum())
        m = L.season == y
        L.loc[m, "b"] = b
        L.loc[m, "w_fc"] = L.live[m] + b * L.s[m] * (L.fc[m] >= WIND_HI).astype(float)     # NaN forecast: no term
        L.loc[m, "w_rec"] = L.live[m] + b * L.s[m] * (L.rec[m] >= WIND_HI).astype(float)
        say(f"{y}: wind15 coefficient (fit on {FIT0}-{y - 1}, recorded wind): {b:+.3f} x scale")
    both = L[L.fc.notna() & L.rec.notna() & (L.why == "ok")]
    if len(both):
        e = both.fc - both.rec
        agree = ((both.fc >= WIND_HI) == (both.rec >= WIND_HI)).mean()
        say(f"\nforecast vs recorded wind, {len(both)} outdoor team-weeks: mean error {e.mean():+.1f} mph, MAE {e.abs().mean():.1f}, "
            f"same side of {WIND_HI} mph {agree:.0%}; forecast >= {WIND_HI}: {int((both.fc >= WIND_HI).sum())}, recorded >= {WIND_HI}: {int((both.rec >= WIND_HI).sum())}; "
            f"median lead {both.lead.median():.0f} h")
    else:
        say("\nforecast vs recorded wind: no outdoor team-week has both yet (games.csv fills wind after the game)")
    say("\nMAE (logged rows)" + "".join(f"\n  {c:<6} {(L[c] - L.actual).abs().mean():.4f}" for c in ("live", "w_fc", "w_rec")))
    nmoved = int((L.w_fc != L.live).sum())
    say(f"rows the forecast term moves: {nmoved}; report only (PLAN.md: the pass test waits for a full logged season)")
    say("\n## Where I'd look hardest for my own error")
    say("- The logged forecast is the last pull before kickoff; its lead time varies by run (printed above).")
    say("- A retractable roof is blank before kickoff, so those games log no wind and get no term, as on the site.")
    say("- Recorded wind can be missing (2022, 2023, 2026 had gaps); those rows count in MAE but not in the agreement line.")
    open(OUT, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
