"""Trade 1 (plan item 8): the KTC and FantasyCalc blend for every player on the Trade Chart, in six leagues' formats, from ktc.json and data/fc/. usage: python3 tr8_blend.py"""
import re
from common import *
import market as K
n_ = lambda s: float(s.replace(",", "").replace("−", "-").replace("%", "").replace("+", "")) if re.search(r"\d", s) else None

if __name__ == "__main__":
    for tag in "ABCDEF":
        C = priv(f"cap/chart_{tag}.json")["rows"]; f = K.fmt(tag); M = K.market(*f); N = K.named(M); lab = f"League {tag} ({'superflex' if f[0] else '1QB'} values, {f[1]:g} a catch, TE +{f[2]:g})"
        shown = {p: [fix(m["v"], 0) for m in M.values() if m["pos"] == p] for p in ("QB", "RB", "WR", "TE")}                       # ranked on the value as printed; players who print the same value can stand in either order
        def rank(m, page): v = fix(m["v"], 0); lo = sum(x > v for x in shown[m["pos"]]) + 1; hi = lo + shown[m["pos"]].count(v) - 1; return min(max(page, lo), hi)
        V, S, KF, R, miss = [], [], [], [], []
        for r in C:
            p = re.match(r"[A-Z]+", r["chip"]); p = p.group(0) if p else ""
            if p not in ("QB", "RB", "WR", "TE"): continue
            m = N.get((p, K.key(r["name"])))
            if not m: miss.append(r["name"]); continue
            V.append((r["name"], m["v"], n_(r["val"]))); a, b = [n_(x) for x in r["src"].split("/")]
            KF += [(r["name"] + " KTC", m["k"], a), (r["name"] + " FantasyCalc", m["f"], b)]; c_ = float(r["chip"][len(p):]); R.append((r["name"], rank(m, c_), c_))
            g = n_(r["gap"])
            if g is not None and m["k"] and m["fk"]: S.append((r["name"], 100 * (m["k"] - m["fk"]) / max(m["k"], m["fk"]), g))
        print(f"   {lab}: {len(V)} players on the chart, not found in the files {miss[:5]}, in the files but not on the chart {[m['name'] for q, m in M.items() if not ({q} | m['also']) & {(re.match('[A-Z]+', r['chip']).group(0), K.key(r['name'])) for r in C if re.match('[A-Z]+', r['chip'])}][:5]}")
        compare("8 the blend", lab + ": the blend", V, 0, exact=True, dec=0, show=6); compare("8 the blend", lab + ": KTC and FantasyCalc as printed", KF, 0, exact=True, dec=0); compare("8 the blend", lab + ": KTC against FantasyCalc, percent", S, 0, exact=True, dec=0); compare("8 the blend", lab + ": position rank", R, 0, exact=True, dec=0)
    save("tr8")
