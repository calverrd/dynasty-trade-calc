"""After run 2, with its result known: the same question on KTC's prices, the scale the owner trades on. python3 -I picks_ktc.py RAW DP -> out/picks_ktc.txt
Cost: KTC's 2027 pick prices in ktc.json (Early / Mid / Late at slots 2.5 / 6.5 / 10.5 of a round, a straight line in log price between and past them). Even trades by KTC's own calculator (index.html's evalValues, read
verbatim, strength 1). Return: points over a replacement in Years 1-3 of the man the market took there, classes 2011-2023, a smooth curve (lab.py curve()); ranges resample the classes. Two men count as the sum of the two.
KTC doesn't price single slots, so 1.01 and 1.02 are a guess there. Second price, slot by slot: where DynastyProcess ranked each pick before the NFL drafts of 2021-2025 and each class's own men in the June after (2019-2026;
prices only), among all players (superflex, or one QB for League C), read off today's KTC values at the same rank"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); ROOT = os.path.abspath(os.path.join(UP, "..", "..", "..")); sys.path[:0] = [HERE, UP, os.path.dirname(UP)]
import numpy as np, pandas as pd, lab as Z
import run as Q
from stamp import stamp
L = []
def say(s=""): print(s, flush=True); L.append(s)
say(stamp(__file__)); K = json.load(open(os.path.join(ROOT, "ktc.json"))); P = {x["playerName"]: x for x in K["players"] if x["position"] == "RDP"}; A = Z.Lab(sys.argv[1], 2025); C = list(range(2011, 2024)); nm = lambda s: f"{(s - 1) // 12 + 1}.{(s - 1) % 12 + 1:02d}"
JS = """const fs=require('fs'),src=fs.readFileSync(process.argv[2],'utf8'),grab=(s,e)=>{const i=src.indexOf(s),j=src.indexOf(e,i);return src.slice(i,j)};const f=new Function('st','topValueOverall',grab('const KTC_ADJ','let V_MAX')+grab('function evalValues','\\n    }\\n')+'\\n    }\\n; return evalValues;')({adj:1},()=>9999);
const V=JSON.parse(fs.readFileSync(0,'utf8')),out=[];for(let s=1;s<=24;s++)for(let a=s+1;a<=36;a++){for(let b=a+1;b<=48;b++){const r=f([V[s]],[V[a],V[b]],1,9999);out.push([s,a,b,r.effA,r.effB])}}console.log(JSON.stringify(out))"""
def slots_ktc(col):
    x = np.array([12 * (r - 1) + m for r in (1, 2, 3, 4) for m in (2.5, 6.5, 10.5)]); y = np.log([P[f"2027 {t} {r}"][col]["value"] for r in ("1st", "2nd", "3rd", "4th") for t in ("Early", "Mid", "Late")]); v = np.exp(np.interp(np.arange(0, 49), x, y)); lo = (y[1] - y[0]) / 4; v[1] = np.exp(y[0] - 1.5 * lo); v[2] = np.exp(y[0] - .5 * lo); return v
def by_rank(rank, col="superflexValues"): k = np.sort([q[col]["value"] for q in K["players"] if q["position"] != "RDP"])[::-1]; return np.interp(rank, np.arange(1, len(k) + 1), k)
def smooth(r, col="superflexValues"): s = np.arange(1, 49); ok = ~np.isnan(r); b = np.polyfit(np.log(s[ok]), np.log(r[ok]), 2); return np.r_[0., by_rank(np.maximum(np.exp(np.polyval(b, np.log(s))), 1), col)]      # a smooth line of overall rank on slot, then KTC's value at that rank
def slots_pre(e="ecr_2qb", col="superflexValues"):
    R = []
    for c in range(2021, 2026): x, d = Q.dp(sys.argv[2], "files/values-picks.csv", f"{c}-04-24"); q = x[x.player.str.startswith(f"{c} Pick")].drop_duplicates("pick").set_index("pick")[e].astype(float); R.append(q.reindex(range(1, 49)).values)
    return smooth(np.nanmedian(np.array(R), axis=0), col)
def slots_june():
    R = []; O = A.orders("sf"); m = pd.read_csv(os.path.join(UP, "market_orders.csv")); D = A.D
    for c in range(2019, 2025):
        x, d = Q.dp(sys.argv[2], "files/values-players.csv", f"{c}-06-10"); z = x.dropna(subset=["v"]).assign(k=x.player.map(Q.norm)).groupby("k").ecr_2qb.min(); r = np.full(48, np.nan)
        for n, i in enumerate(O[c][:48]): k = next((k for k in (Q.norm(D.name[i]), Q.ALIAS.get(Q.norm(D.name[i]), "")) if k in z.index), None); r[n] = np.nan if k is None else z[k]
        R.append(r)
    return smooth(np.nanmedian(np.array(R), axis=0))
for lg, name, v in (("A", "KTC's own Early / Mid / Late", slots_ktc("superflexValues")), ("A", "each slot's rank before the NFL draft, at KTC's value for that rank", slots_pre()), ("A", "the men themselves in June, at KTC's value for their rank", slots_june()), ("C", "KTC's own Early / Mid / Late", slots_ktc("oneQBValues")), ("C", "each slot's rank before the NFL draft, at KTC's value for that rank", slots_pre("ecr_1qb", "oneQBValues"))):
    l, fmt, R = Z.LEAGUES[lg]; O = {c: o for c, o in A.orders(fmt).items() if c in C}; w = A.worth(l, 3, C); s = np.arange(1, 49); full = Z.F(A.curve(w, O), s); rng = np.random.default_rng(1); B = []
    for _ in range(300): q = rng.integers(0, 13, 13); B.append(Z.F(A.curve(w, {i: O[C[j]] for i, j in enumerate(q)}), s))
    B = np.array(B); say(f"\nLeague {lg} ({'superflex' if lg == 'A' else 'one QB'}; {name}; KTC of {K['updatedAt'][:10]}). Slot: KTC price, points it has returned, points per 1,000 of price"); say("  " + "; ".join(f"{nm(i)} {v[i]:.0f}, {full[i - 1]:.0f}, {1000 * full[i - 1] / v[i]:.1f}" for i in (1, 2, 3, 4, 6, 8, 10, 12, 15, 18, 21, 24, 30, 36, 42, 48)))
    f = os.path.join(tempfile.mkdtemp(), "e.js"); open(f, "w").write(JS); T = json.loads(subprocess.run(["node", f, os.path.join(ROOT, "index.html")], input=json.dumps([float(z) for z in v]), capture_output=True, text=True, check=True).stdout); T = [t for t in T if abs(t[3] / t[4] - 1) <= .02]
    say(f"  one pick for two, even by KTC's calculator (within 2%): {len(T)} trades. Points of the two over points of the one")
    for a, b in ((1, 2), (3, 6), (7, 12), (13, 18), (19, 24)):
        g = [t for t in T if a <= t[0] <= b]
        if not g: say(f"    giving {nm(a)}-{nm(b)}: none"); continue
        r = np.mean([(full[i - 1] + full[j - 1]) / full[k - 1] for k, i, j, *_ in g]); rb = [np.mean([(q[i - 1] + q[j - 1]) / q[k - 1] for k, i, j, *_ in g]) for q in B]; e = sorted(g, key=lambda t: abs(t[3] / t[4] - 1))[:3]; say(f"    giving {nm(a)}-{nm(b)} ({len(g)}): x{r:.2f} [{np.percentile(rb, 5):.2f}, {np.percentile(rb, 95):.2f}]; for example " + ", ".join(f"{nm(k)} for {nm(i)} + {nm(j)} ({full[k - 1]:.0f} for {full[i - 1] + full[j - 1]:.0f})" for k, i, j, *_ in e))
say("\nIs the top of the curve real? Points by slot as they fell, not smoothed (and the 2019-2023 classes alone, the ones with real prices)")
for lg in "AC":
    l, fmt, R = Z.LEAGUES[lg]; O = A.orders(fmt); w = A.worth(l, 3, C); M = np.array([w[O[c][:24]].values for c in C]); f = lambda m, a, b: m[:, a - 1:b].mean(); say(f"  League {lg}: " + "; ".join(f"{nm(a)}-{nm(b)} {f(M, a, b):.0f} ({f(M[8:], a, b):.0f})" for a, b in ((1, 1), (2, 2), (3, 6), (7, 12), (13, 18), (19, 24))) + "; the men at 1.01 and 1.02: " + ", ".join(f"{c} {A.D.name[O[c][0]]} {w[O[c][0]]:.0f}, {A.D.name[O[c][1]]} {w[O[c][1]]:.0f}" for c in C))
open(os.path.join(HERE, "out", "picks_ktc.txt"), "w").write("\n".join(L) + "\n")
