"""The results in <pos>_inputs.csv filled in again from the league's files, and nothing else: whether his three years are over, his best two seasons (QB: his best one), his best season so far and its year.

    python3 results.py RAW [--dry]      # RAW: nfl_week_<year>.csv from 1999, snaps_<year>.csv from 2013, players.csv (refresh.py's folder). --dry: say what would change, write nothing

After a season only these columns move for a man who has been drafted. The builders beside this file work them out too, but from the start, with twenty seasons of college files. The rules are theirs, called and not copied (wr_build_inputs.season_ppg and outcome, qb_build_inputs.ppg).
Which classes are open is seasons.py's THREE; every later class is left blank, whatever RAW has. Stops, with nothing written, if a man who had a result loses it."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import wr_build_inputs as B, qb_build_inputs as Q, seasons
RES = ["status", "best_two", "best_any", "best_any_year", "best_one"]


def fill(pos, raw):
    """the file's own rows with the result columns worked out again"""
    I = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_inputs.csv"), low_memory=False); last, tep, qb = seasons.DONE, pos == "TE", pos == "QB"; done = (I.yr <= seasons.THREE).values
    if qb: one = two = Q.ppg(raw, last)
    else: one, two = (B.season_ppg(raw, 1999, last, x, tep) for x in ("one", "two"))
    N = I.copy(); blank = lambda v: np.where(done, v, np.nan); N["best_two"] = blank(B.outcome(two, I.gsis, I.yr, "one" if qb else "two"))
    top = [max(((one.get((g, y), 0.0), -y) for y in range(int(d), last + 1)), default=(0.0, 0)) for g, d in zip(I.gsis, I.yr)]; N["best_any"] = blank([v for v, _ in top]); N["best_any_year"] = np.where(done & (N.best_any > 0), [-y for _, y in top], np.nan)
    if "best_one" in I: N["best_one"] = blank(B.outcome(one, I.gsis, I.yr, "one"))
    N["status"] = np.where(I.status == "projected", "projected", np.where(done, "finished", "drafted")); num = [c for c in RES if c in N and c != "status"]; N[num] = N[num].astype(float).round(4); return I, N


def main():
    raw, dry = B.Raw(sys.argv[1]), "--dry" in sys.argv; out = {}
    for pos in ("WR", "RB", "TE", "QB"):
        I, N = fill(pos, raw); had, has = I.best_two.notna(), N.best_two.notna(); lost = I[had & ~has]; assert not len(lost), f"{pos}: {len(lost)} results would go, classes {sorted(lost.yr.unique())}. Is seasons.py as it should be?"
        m = I.yr >= seasons.FLOOR; opened = sorted(int(y) for y in N.yr[has & ~had].unique()); both = had & has & m; d = (N.best_two - I.best_two).abs()[both]; e = (N.best_any - I.best_any).abs()[both]
        print(f"{pos}: classes to {seasons.THREE} have results, opened now: {opened or 'none'}. From {seasons.FLOOR} on, {both.sum()} had one: {(d > .0001).sum()} change ({(d >= .5).sum()} by half a point or more, most {d.max():.2f}); best season so far: {(e > .0001).sum()} change")
        assert not len(N[(N.yr > seasons.THREE) & has]), pos; out[pos] = N
    if not dry: [N.to_csv(os.path.join(HERE, f"{p.lower()}_inputs.csv"), index=False) for p, N in out.items()]      # all four or none
    print("nothing written" if dry else "written")


if __name__ == "__main__": main()
