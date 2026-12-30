"""J81's trial: python3 -W ignore trial.py REPO PRICES SEEDS [empty].  empty: nothing planted, seeds from 1000, how often luck passes a look. Later prices are always the lab's own deal (Book with a seed), alone or with a planted lead, so no real later price is graded. How often each look passes (all its points):
nothing planted; a real edge that arrives evenly over the year; one half inside six weeks; a slow expert (all of it inside six weeks, nothing after), which has to fail. After Fable's trials of Dec 30."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import lab as L

REPO, FOLDER, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); EMPTY = sys.argv[4:] == ["empty"]; S0 = 1000 if EMPTY else 300; quiet = lambda s: None
HOW = {"even": {"6 weeks": 42 / 364, "6 months": .5, "12 months": 1, "late": 322 / 364}, "half in six weeks": {"6 weeks": .5, "6 months": .75, "12 months": 1, "late": .5}, "slow expert": {"6 weeks": 1, "6 months": 1, "12 months": 1, "late": 0}}


class Plant(L.Book):
    def __init__(self, days, seed, who, by, how): super().__init__(days, seed); self.who, self.by, self.how = who, by, how
    def change(self, d, name):
        new = (d, name) not in self.memo; a = super().change(d, name)
        if new and a is not None and self.by: a["ch"] = a.ch + self.by * self.how[name] * a.id.map(self.who).fillna(0.)
        return a


def run(seed):
    days = L.load(FOLDER); T = L.said(L.priced(L.odds(REPO), L.Book(days))); Q = L.risers(L.Book(days), REPO); gap = T.groupby("id").gap.mean() / 10; up = Q[Q.up].groupby("id").size() * 0 + 1.; o = {}
    for by, how in [(0, "even")] + [(b, h) for b in (() if EMPTY else (.10, .15, .25)) for h in HOW]:
        t = L.graded(T, Plant(days, seed, gap, by, HOW[how]))
        for s in ("BUY", "SELL"): v = L.look(t, s, quiet); o[(s, by, how)] = (v["rate"], v["late"], v["ok"])
        if how == "even": v = L.look3(Q, Plant(days, seed, up, by, HOW[how]), quiet); o[("RISER", by, how)] = (v["rate"], np.nan, v["ok"])
    return o


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(run, range(S0, S0 + N)))
    print(f"stamp: rookie_prices/trial.py, {N} deals of the later prices, seeds {S0} to {S0 + N - 1}; the lead planted is in log value (0.10 is 10%), a 10-point gap for rookies, a riser for the chip")
    for k in R[0]: v = np.array([r[k] for r in R], float); print(f"  {k[0]:5} {'nothing planted' if not k[1] else f'{k[1]:.2f} {k[2]}'}: right {v[:, 0].mean():.0%} (sd {100 * v[:, 0].std():.1f}){'' if k[0] == 'RISER' else f', six weeks later {v[:, 1].mean():.0%}'}; passes {int(v[:, 2].sum())} of {N}")
