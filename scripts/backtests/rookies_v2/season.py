"""This season's class alone, for the Tuesday job (refresh.py --weekly): its rows built again from this season's files and put in place of last week's.

    python3 season.py RAW_DIR      # <pos>_rookies.csv and <pos>_weeks.csv, this season's rows only. RAW_DIR has refresh.py's downloads

The builder is build.py, unchanged: its hash was filed before the models were graded (PLAN.sha256). Here its loops over seasons see this one only. Every other class keeps its rows, character for character: their rookie years are over, and a
correction to an old season would move the rows the models are fit on without anyone looking.
When the weeks a hit counts are over (17 for WR, RB and TE; 18 for QB), his Year 1 is filled in, the way build.py does it a year later. The career rule counts Week 18 at every position, so that season (l1) waits for it.
"""
import builtins, importlib.util, io, os, sys, tempfile
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location("rookies_build", os.path.join(HERE, "build.py")); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B); NOW, DONE = B.NOW, B.DONE      # by its path: scripts/predraft has a build.py too


def put(path, D):
    """this season's rows replaced in a file; the others stay as they are. A column only last week's rows had (a quarterback's game 16) goes with them"""
    text = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False); old, new = text(path), text(io.StringIO(D.to_csv(index=False))); old = old[old.yr != str(NOW)]
    old = old.drop(columns=[c for c in old if c not in new and (old[c] == "").all()]); pd.concat([old, new]).fillna("").to_csv(path, index=False)


def through(raw):
    """the last week with every game up to it final"""
    g = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False); g = g[(g.game_type == "REG") & (g.season == NOW)]; done = g.groupby("week").home_score.apply(lambda s: s.notna().all()); return max([int(w) for w in done.index if done.loc[:w].all()], default=0)


def main():
    raw = os.path.abspath(sys.argv[1]); week = through(raw); tmp = tempfile.mkdtemp(); os.symlink(os.path.join(HERE, "..", "prospects_v3"), os.path.join(tmp, "prospects_v3")); B.HERE = os.path.join(tmp, "rookies_v2"); os.mkdir(B.HERE)
    B.FIRST, B.DONE, B.range = NOW, NOW if week >= 17 else DONE, lambda a, *b: [NOW] if a > 1900 else builtins.range(a, *b)      # this season is done, so Year 1 is known
    sys.argv = ["build.py", raw]; B.main()
    for p in ("wr", "rb", "te", "qb"):
        R, W = (pd.read_csv(os.path.join(B.HERE, f"{p}_{n}.csv")) for n in ("rookies", "weeks")); assert len(R) and (R.yr == NOW).all() and (W.yr == NOW).all(), p
        if week < (18 if p == "qb" else 17): R["y1"] = None
        if week < 18: R["l1"] = None
        put(os.path.join(HERE, f"{p}_rookies.csv"), R); put(os.path.join(HERE, f"{p}_weeks.csv"), W)
    print(f"{NOW} class: built through week {week}")


if __name__ == "__main__": main()
