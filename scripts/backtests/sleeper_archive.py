"""Save Sleeper's archived weekly projections for past seasons, for backtests that need the real blend.

The page blends our projection with Sleeper's (scripts/proj/build_proj.py, BLEND). Backtests run in a sandbox can't
reach api.sleeper.com, so their walk-forward numbers are "ours alone". This writes one small file per season that a
backtest can join on sleeper_id + week:

    data/archive/sleeper-proj-<season>.csv.gz
    week, sleeper_id, pos, team, opp, pts_ppr, pts_half_ppr, pts_std, pass_td, rec, pass_int

Rows: QB / RB / WR / TE / K / DEF (a defense's sleeper_id is its team code), regular season, every player Sleeper
projected for more than 0 points. Sleeper's 6-point passing TD projection (the site's sl_qb6) is pts_ppr + 2 * pass_td.

QB rows are scored from their own stat line at Sleeper's default rules (interception -1), the scale the live feed
uses. Fable, Dec 11 (R30-01): in 2022-2025 the stored pts_ppr counts a projected interception as +2 (from Week 5 of
2022 on; the first weeks of 2022 fit neither +2 nor -1), while every 2026 week counts -1. So the stored totals ran
about 2.4 points a QB above the live scale, and a fixed subtraction would be wrong for early 2022. A QB row with no
passing line keeps Sleeper's stored totals. The log prints, per season, how many QB rows' stored total matched the
line at -1 and at +2.
A season with any week that failed to load is not written (its old file stays). The gzip header carries no timestamp, so a rerun with unchanged data changes nothing in git.

Usage: python3 scripts/backtests/sleeper_archive.py <out dir> <season> [<season> ...]
Run by .github/workflows/sleeper-archive.yml (manual).

Timing (Fable, Dec 10): Sleeper most likely stores a past week's projection as its last update before kickoff, with
Sunday's inactives already known. A backtest on these numbers is then a best case next to a Wednesday or Thursday list
(the Streamers list is built midweek and refreshed through Sunday); say so when quoting one.
"""
import csv, gzip, io, json, os, sys, time, urllib.request

URL = ("https://api.sleeper.com/projections/nfl/{s}/{w}?season_type=regular"
       "&position[]=QB&position[]=RB&position[]=WR&position[]=TE&position[]=K&position[]=DEF")
COLS = ["week", "sleeper_id", "pos", "team", "opp", "pts_ppr", "pts_half_ppr", "pts_std", "pass_td", "rec", "pass_int"]
POS = {"QB", "RB", "WR", "TE", "K", "DEF"}


def fetch(season, week, tries=3):
    req = urllib.request.Request(URL.format(s=season, w=week), headers={"User-Agent": "dynasty-trade-calc-archive"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            return d if isinstance(d, list) else []
        except Exception as e:  # network hiccup: wait and retry; a week that never loads is reported, not fatal
            if i == tries - 1:
                print(f"  {season} week {week}: failed ({e})")
                return None
            time.sleep(5 * (i + 1))


def num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return ""
    return f"{v:.2f}".rstrip("0").rstrip(".")


def f0(st, k):
    try:
        return float(st.get(k) or 0)
    except (TypeError, ValueError):
        return 0.0


def line_pts(st, per_rec, int_pts=-1.0):
    """Sleeper's default scoring of a projected stat line (no bonuses): 0.04 / 4 / INT / 2 passing, 0.1 / 6 / 2 rushing,
    per_rec / 0.1 / 6 / 2 receiving, fumble lost -2."""
    g = lambda k: f0(st, k)
    return (0.04 * g("pass_yd") + 4 * g("pass_td") + int_pts * g("pass_int") + 2 * g("pass_2pt")
            + 0.1 * g("rush_yd") + 6 * g("rush_td") + 2 * g("rush_2pt")
            + per_rec * g("rec") + 0.1 * g("rec_yd") + 6 * g("rec_td") + 2 * g("rec_2pt")
            - 2 * g("fum_lost"))


QB_CHECK = {}   # season -> [QB rows with a line, stored matched INT -1, stored matched INT +2]


def rows_of(payload, week, season=None):
    out = []
    for x in payload:
        if not isinstance(x, dict) or not x.get("player_id"):
            continue
        st, pl = x.get("stats") or {}, x.get("player") or {}
        pos = pl.get("position") or x.get("position") or ""
        if pos not in POS:
            continue
        if not any(float(st.get(k) or 0) > 0 for k in ("pts_ppr", "pts_half_ppr", "pts_std")):
            continue
        ppr, half, std = st.get("pts_ppr"), st.get("pts_half_ppr"), st.get("pts_std")
        if pos == "QB" and (f0(st, "pass_yd") > 0 or f0(st, "pass_att") > 0):
            c = QB_CHECK.setdefault(season, [0, 0, 0])
            c[0] += 1
            c[1] += abs(f0(st, "pts_ppr") - line_pts(st, 1)) <= 0.10
            c[2] += abs(f0(st, "pts_ppr") - line_pts(st, 1, 2.0)) <= 0.10
            ppr, half, std = line_pts(st, 1), line_pts(st, 0.5), line_pts(st, 0)
        out.append([week, str(x["player_id"]), pos, x.get("team") or pl.get("team") or "", x.get("opponent") or "",
                    num(ppr), num(half), num(std),
                    num(st.get("pass_td")), num(st.get("rec")), num(st.get("pass_int"))])
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out_dir, seasons = sys.argv[1], [int(s) for s in sys.argv[2:]]
    os.makedirs(out_dir, exist_ok=True)
    bad = 0
    for s in seasons:
        rows, weeks, miss = [], 0, 0
        for w in range(1, 19):
            p = fetch(s, w)
            if p is None:
                miss += 1
                continue
            r = rows_of(p, w, s)
            if r:
                weeks += 1
            rows += r
            time.sleep(0.5)
        if miss or not rows:   # never replace a season's file with a partial one
            print(f"{s}: {miss} week(s) failed{'' if rows else ', nothing returned'}; no file written")
            bad += 1
            continue
        rows.sort(key=lambda r: (r[0], r[2], r[1]))
        buf = io.StringIO()
        wr = csv.writer(buf, lineterminator="\n")
        wr.writerow(COLS)
        wr.writerows(rows)
        f = os.path.join(out_dir, f"sleeper-proj-{s}.csv.gz")
        tmp = f + ".tmp"
        with open(tmp, "wb") as fh, gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=0) as gz:
            gz.write(buf.getvalue().encode("utf-8"))
        os.replace(tmp, f)
        by = {}
        for r in rows:
            by[r[2]] = by.get(r[2], 0) + 1
        print(f"{s}: {len(rows)} rows over {weeks} weeks ({', '.join(f'{k} {v}' for k, v in sorted(by.items()))}) -> {f}")
        c = QB_CHECK.get(s, [0, 0, 0])
        print(f"  {s} QB rows scored from their line: {c[0]}; Sleeper's stored total matched the line with the interception "
              f"at -1 for {c[1]}, at +2 for {c[2]}")
    if bad:
        # a warning, not a failure: the seasons that did load still get committed
        print(f"::warning::{bad} season(s) not written; rerun to fill them")


if __name__ == "__main__":
    main()
