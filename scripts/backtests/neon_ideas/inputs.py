#!/usr/bin/env python3
"""Three inputs from Gemini Neon's research (PLAN.md): August draft price, trading up in Round 1, college punt returns. NO NFL RESULT IS READ: result columns are dropped as each file opens.
usage: RAW=<analysts' raw folder> DATA=<folder: adp_YYYY.json (fantasyfootballcalculator.com, PPR; std_YYYY.json, standard scoring), trades.csv and draft_picks.csv (nflverse)> python3 inputs.py -> out/inputs_{WR,RB}.csv, out/inputs.txt"""
import json, os, re, sys, unicodedata, importlib.util; sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("an_inputs", os.path.join(HERE, "..", "analysts", "inputs.py")); AN = importlib.util.module_from_spec(s); s.loader.exec_module(AN)
import numpy as np, pandas as pd; B, V3 = AN.B, AN.V3; DATA = os.path.expanduser(os.environ["DATA"]); L = []; say = lambda t="": (print(t, flush=True), L.append(str(t)))
CAP = 250      # a rookie not on the August list counts as pick 250 (N254)
ALIAS = {"hollywood brown": "marquise brown", "gabe davis": "gabriel davis", "joshua palmer": "josh palmer", "kenny gainwell": "kenneth gainwell"}      # the list's later names


def key(x): x = unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().lower(); x = re.sub(r"[^a-z ]", "", x); x = re.sub(r" (jr|sr|ii|iii|iv|v)$", "", x).strip(); return ALIAS.get(x, x)


def main():
    say("# Neon's ideas, inputs; no NFL result read"); D = {p: pd.read_csv(os.path.join(V3, f"{p.lower()}_inputs.csv")) for p in ("WR", "RB")}; D = {p: d.drop(columns=[c for c in d if c.startswith("best_") and c != "best_ypg"])[d.yr.between(2011, 2023)].reset_index(drop=True) for p, d in D.items()}
    for p, d in D.items():
        d["adp"] = np.nan; say(f"\n{p}: drafted players on the August list, by class")
        for y in range(2011, 2024):
            j = json.load(open(f"{DATA}/adp_{y}.json")); m = j["meta"]; lst = lambda f: {key(r["name"]): float(r["adp"]) for r in json.load(open(f"{DATA}/{f}_{y}.json"))["players"] if r["position"] == p}; a, b = lst("adp"), lst("std"); q = {**b, **a}      # the PPR list, and the standard-scoring list where that one has a hole (Le'Veon Bell 2013; most of 2012)
            i = d.yr == y; d.loc[i, "adp"] = d.name[i].map(key).map(q); fill = sum(k in b and k not in a for k in d.name[i].map(key))
            say(f"  {y}: {int(d.adp[i].notna().sum())} of {int(i.sum())}; {m['total_drafts']} drafts, {m['start_date']} to {m['end_date']}, {len(j['players'])} players listed, {fill} rookies from the standard list; Rounds 1-2 not on it: " + (", ".join(d.name[i & d.adp.isna() & (d.rd <= 2)]) or "none"))
        d["listed"], d["price"] = d.adp.notna() * 1.0, np.log(CAP) - np.log(d.adp.clip(upper=CAP).fillna(CAP)); say(f"  in all {int(d.listed.sum())} of {len(d)}; price against log pick {d.price.corr(np.log(d.pick)):+.2f}")
    W = D["WR"]; T = pd.read_csv(f"{DATA}/trades.csv"); dp = pd.read_csv(f"{DATA}/draft_picks.csv", usecols=["season", "pick", "team"]); T = T[(T.season == T.pick_season) & T.pick_number.notna() & T.trade_date.str[5:7].isin(["04", "05"])]; up = []
    for y, k, r in zip(W.yr, W.pick, W.rd):
        f = 0.0
        if r == 1:
            for g in T[(T.season == y) & (T.pick_number == k)].itertuples():      # the last word is the trade that ended with the pick being used: any April-May trade where the taker gave only later picks of that draft
                sent = T[(T.trade_id == g.trade_id) & (T.gave == g.received)].pick_number
                if len(sent) and sent.min() > k: f = 1.0 if g.Index == T[(T.season == y) & (T.pick_number == k)].index[-1] else f
        up.append(f)
    W["up1"] = up; say(f"\ntraded up for a Round 1 receiver: {int(W.up1.sum())} of {int((W.rd == 1).sum())}: " + ", ".join(f"{n} {y}" for n, y in zip(W.name[W.up1 == 1], W.yr[W.up1 == 1])))
    P, fbs = AN.pool(); PR = P[(P.team_id.isin(fbs) | (P.tg > 1)) & P.team.notna() & ~P.team.astype(str).str.contains(r"All-Star|^National$|^American$")]; W["aid"] = B.link(W, PR); R = []
    for y in range(2004, 2023): b = pd.read_csv(f"{AN.RAW}/player_box_{y}.csv", low_memory=False); b = b[(b.category == "puntReturns") & b.athlete_id.notna()]; R.append(b.assign(season=y, py=pd.to_numeric(b.puntReturnYards, errors="coerce"))[["season", "athlete_id", "py"]])
    R = pd.concat(R).astype({"athlete_id": "int64"}).groupby(["season", "athlete_id"]).py.sum().reset_index(); g = P.groupby(["season", "athlete_id"]).gp.sum().reset_index(); v = []
    for a, y in zip(W.aid, W.yr):
        if pd.isna(a): v.append(np.nan); continue
        n = g.gp[(g.athlete_id == int(a)) & (g.season < y)].sum(); v.append(np.log1p(max(R.py[(R.athlete_id == int(a)) & (R.season < y)].sum(), 0) / n) if n else np.nan)
    W["punt"] = v; say(f"punt returns: on file {W.punt.notna().mean():.0%}, any yards {(W.punt > 0).mean():.0%}, average {W.punt.mean():.2f}, sd {W.punt.std():.2f}, with log pick {W.punt.corr(np.log(W.pick)):+.2f}; most: " + ", ".join(W.nlargest(6, "punt").name))
    for p, c in (("WR", ["price", "listed", "up1", "punt"]), ("RB", ["price", "listed"])): D[p][["yr", "pick", "name"] + c].round(5).to_csv(os.path.join(HERE, "out", f"inputs_{p}.csv"), index=False)
    open(os.path.join(HERE, "out", "inputs.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__": main()
