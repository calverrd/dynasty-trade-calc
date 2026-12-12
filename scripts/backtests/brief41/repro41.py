"""Fable brief 41, part 2c: what can be re-counted from the repo's own files.
(3) Year 2-3 odds: AUC at season end from data/rookie-y2.json's held-out odds, against the report card's numbers.
(4) Rookie tabs: BUY, MISSED TIME, JUMPED rates re-counted from each page's DATA, against the numbers printed on the page.
Usage: python3 repro41.py REPO"""
import sys, json, re, numpy as np
from sklearn.metrics import roc_auc_score
ROOT = sys.argv[1]
d = json.load(open(f"{ROOT}/data/rookie-y2.json"))
print("(3) YEAR 2-3 ODDS: AUC of the end-of-rookie-year odds ('now', held out by class) against a hit in Year 2 or 3")
CARD = {"WR": 0.91, "TE": 0.89, "QB": 0.80, "RB": 0.79}
for pos, X in d["pos"].items():
    lo, hi = X["classes"]; pl = [p for p in X["players"] if lo <= p["yr"] <= hi and p.get("settled") and p.get("now") is not None]
    for lab, rows in (("all settled", pl), ("not thin", [p for p in pl if not p.get("thin")]), ("played (gp > 0)", [p for p in pl if (p.get("gp") or 0) > 0])):
        y = np.array([1 if (p.get("best") or 0) >= X["mark"] else 0 for p in rows]); s = np.array([p["now"] for p in rows])
        print(f"   {pos} {lab:16s} n {len(rows):3d} hits {int(y.sum()):2d} AUC {roc_auc_score(y, s):.3f}   (file says n_train {X['n_train']}, hits {X['hits']}; report card {CARD[pos]})")
def data(page):
    s = open(f"{ROOT}/{page}").read(); return json.loads(re.search(r"const DATA = (\[.*?\]);\n", s, re.S).group(1))
def rate(rows, hit): k = sum(1 for r in rows if hit(r)); return f"{k} of {len(rows)}" + (f" ({100 * k / len(rows):.0f}%)" if rows else "")
print("\n(4) ROOKIE TABS, re-counted from each page's DATA (classes with a settled tier; hit = green or yellow tier = a 12+ season)")
hit = lambda r: r["tier"] in ("green", "yellow"); elite = lambda r: r["tier"] == "green"
W = [r for r in data("rookie-wr-tracker.html") if r["tier"] != "tbd"]; W15 = [r for r in W if 2015 <= r["yr"] <= 2024]
print(f"   WR page says: BUY 13 of 21 hit (62%; 33% at 14+); MISSED TIME Round 1-3 14%; baseline 25% Games 1-4")
print(f"   WR recount 2015-2024: BUY {rate([r for r in W15 if 'buy' in r['tags']], hit)}, 14+ {rate([r for r in W15 if 'buy' in r['tags']], elite)}; MISSED TIME Round 1-3 {rate([r for r in W15 if 'missed' in r['tags'] and r['rd'] and r['rd'] <= 3], hit)}; everyone who played {rate([r for r in W15 if r['g'] > 0], hit)}")
print(f"      BUY tags on players not yet settled: {sum(1 for r in data('rookie-wr-tracker.html') if r['tier'] == 'tbd' and 'buy' in r['tags'])}")
R = [r for r in data("rookie-rb-tracker.html") if r["tier"] != "tbd"]; R15 = [r for r in R if 2015 <= r["yr"] <= 2024]; R23 = [r for r in R if 2015 <= r["yr"] <= 2023]
print(f"   RB page says: MISSED TIME Round 1-3: 37% hit 12+ and 11% 15+, 19 players; JUMPED (under 14 as a rookie, 20+ in Year 2): 11 of 14")
print(f"   RB recount: MISSED TIME Round 1-3 {rate([r for r in R15 if 'missed' in r['tags'] and r['rd'] and r['rd'] <= 3], hit)}, 15+ {rate([r for r in R15 if 'missed' in r['tags'] and r['rd'] and r['rd'] <= 3], elite)}; JUMPED tag (2015-2023) {rate([r for r in R23 if 'jump' in (r.get('y2t') or [])], hit)}; by the stated cut (u < 14, u2 >= 20, 1+ Year 2 game) {rate([r for r in R23 if r.get('u2') is not None and (r.get('g2') or 0) >= 1 and (r['u'] or 0) < 14 and r['u2'] >= 20], hit)}")
T = [r for r in data("rookie-te-tracker.html") if r["tier"] != "tbd"]; T15 = [r for r in T if 2015 <= r["yr"] <= 2024]; T23 = [r for r in T if 2015 <= r["yr"] <= 2023]
tiers = sorted({r["tier"] for r in T}); thit = lambda r: r["tier"] not in ("red", "tbd", "gray")
print(f"   TE page says: MISSED TIME Round 1-3: 0 of 13; JUMPED (under 6 as a rookie, 9+ in Year 2): 5 of 15   (TE tiers in DATA: {tiers})")
print(f"   TE recount: MISSED TIME Round 1-3 {rate([r for r in T15 if 'missed' in r['tags'] and r['rd'] and r['rd'] <= 3], thit)}; JUMPED tag (2015-2023) {rate([r for r in T23 if 'jump' in (r.get('y2t') or [])], thit)}; by the stated cut {rate([r for r in T23 if r.get('u2') is not None and (r.get('g2') or 0) >= 1 and (r['u'] or 0) < 6 and r['u2'] >= 9], thit)}")
