#!/usr/bin/env python3
"""J162 (PLAN.md): a team's next first in a league that drafts by lowest Max PF, by its chance at every slot. usage: python3 lab.py ROWS.jsonl[,...] {--look GAPS|--trial OTHER.jsonl[,...]|--run OTHER.jsonl[,...]}
--look: the first set of leagues (J143's), from which the one number was read: how far off each GAP is. --trial: made-up finishes on the leagues to be scored. --run: what really happened there, once; out/run.txt"""
import importlib.util, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.join(HERE, ".."); sys.path.insert(0, BT); from stamp import stamp; from season_final import once
sp = importlib.util.spec_from_file_location("first", os.path.join(BT, "first_chance", "lab.py")); F = importlib.util.module_from_spec(sp); sp.loader.exec_module(F)      # J152's rules, trial and printout


def read(a):
    d = pd.concat([pd.read_json(x, lines=True).assign(f=i) for i, x in enumerate(a.split(","))], ignore_index=True); d["lg"] = d.f * 100000 + d.lg; return d


def first(d, gaps):
    """the first set: points off by week for the page, the played-out place and every GAP"""
    print(f"{d.lg.nunique()} league seasons, {len(d)} team-weeks"); d = d.assign(**{f"g{j + 1}": d["more"].str[j] for j in range(len(gaps) - 1)}, L=d.L); cols = ["S", "L", "A", "E", *[f"g{j + 1}" for j in range(len(gaps) - 1)]]; nm = ["today", "today, 1.01 at its own price", "played-out place", *[f"chances, gap {g}" for g in gaps]]
    t = pd.DataFrame({n: [F.rms(x, c) for x in [d[d.k > 3], d[d.k < 4], *[d[d.k == k] for k in sorted(d.k.unique())]]] for n, c in zip(nm, cols)}, index=["Weeks 4 to 12", "Weeks 1 to 3", *[f"Week {k}" for k in sorted(d.k.unique())]]).round(0).astype(int); print(t.to_string())
    for j in range(1, len(gaps)): g = F.gap(d[d.k > 3], "E", f"g{j}", 2000); print(f"  gap {gaps[0]} less gap {gaps[j]}, Weeks 4 to 12: {g[0]:+,.0f} [{g[1]:+,.0f}, {g[2]:+,.0f}]")


def trial(D):
    """J152's trial for leagues of any size: a finish drawn from the played-out seasons should pass, one equal to today's order or drawn by lot shouldn't"""
    W = D.groupby(["lg", "n", "fin"])["T"].first().groupby(["n", "fin"]).first(); r = np.random.default_rng(162); M = int(D.n.max()); worth = lambda d, f: d.assign(fin=f, T=[W[n, x] for n, x in zip(d.n, f)]); order = lambda d, key: d.assign(z=key).groupby(["lg", "k"]).z.rank(method="first").astype(int).values
    for nm, (a, b) in F.LOOKS.items():
        d = D[D.k.between(a, b)].copy(); q = np.cumsum(np.stack([np.pad(x, (0, M - len(x))) for x in d["at"]]), 1)
        like = [F.look(worth(d, np.minimum((r.random((len(d), 1)) * q[:, -1:] > q).sum(1) + 1, d.n.values)), 400) for _ in range(5)]; lot = [F.look(worth(d, order(d, r.random(len(d)))), 400)["ok"] for _ in range(20)]
        print(f"{nm}: a finish drawn from the played-out seasons passes {sum(x['ok'] for x in like)} of 5 ({', '.join('%.0f%%' % x['near'] for x in like)} closer); a finish equal to today's order passes {F.look(worth(d, d.now.values), 400)['ok']}; one drawn by lot {sum(lot)} of 20")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[2] not in ("--look", "--trial", "--run"): sys.exit(__doc__)
    D = read(sys.argv[1])
    if sys.argv[2] == "--look": first(D, sys.argv[3].split(","))
    else:
        K = [("THE SAME KIND: 10 to 14 teams, no divisions", D), ("THE OTHER KINDS: 15 to 32 teams, or 10 to 14 in divisions", read(sys.argv[3]))]
        if sys.argv[2] == "--trial":
            print(stamp(__file__))
            for nm, d in K: print(f"\n{nm}: {d.lg.nunique()} league seasons"); trial(d)
        else:
            with once(os.path.join(HERE, "out", "run.txt")):
                print(stamp(__file__))
                for (nm, d), F.LEAST in zip(K, (400, 150)):      # N339, N346
                    print(f"\n{nm}"); F.tell(d)
                    if d.kind.nunique() > 1:
                        for z, x in (("15 to 23 teams", d[d.n.between(15, 23)]), ("24 to 32 teams", d[d.n > 23]), ("10 to 14 teams in divisions", d[d.n < 15])): y = x[x.k > 3]; print(f"  {z}: {x.lg.nunique()} league seasons, Weeks 4 to 12: today {F.rms(y, 'S'):.0f}, by the chances {F.rms(y, 'E'):.0f}")
