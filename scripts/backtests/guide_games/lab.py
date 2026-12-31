"""J110. The pre-season guide's model taught on season files that leave out games without a touch, against the mended files. PLAN.md has the rule, filed first.
  python lab.py --extent OLD NEW     how many inputs and results are wrong; no call is graded
  python lab.py --selftest OLD NEW   the grader on made-up results
  python lab.py OLD NEW              the real run, once: out/lab.txt, out/lab.json
OLD, NEW: two data/stats folders (this branch's, and branch past-seasons'). Reads ~/guide_lab/raw and cache (saved public files: no download) and the redraft site's own code, SITE below."""
import contextlib, copy, io, json, os, random, subprocess, sys, urllib.request
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.expanduser("~/guide_lab"); SITE = os.path.expanduser("~/code/redraft-guide"); sys.path.insert(0, f"{SITE}/scripts/preseason"); import history, fit_model as F
from preseason import FLOP, ODDS, POS, SIGNALS, WEEKS, fit, odds, predict, signals
YEARS, SLACK, DRAWS = range(F.RECORD_FROM, 2026), .010, 20000      # NUMBERS.md N312: SLACK. 2026 isn't graded: it has the site's own files, which list every game, and Weeks 16 on stay shut
out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
def shut(*a, **k): raise SystemExit("this run may not download")


def rows(folder):
    urllib.request.urlopen = shut
    with contextlib.redirect_stdout(io.StringIO()): r, t = history.build(f"{LAB}/raw", folder, f"{LAB}/cache"); F.mark_starters(r, t)
    return [x for x in r if x["season"] <= 2025]


def calls(learn, ask):
    """each season 2016-2025 called and given odds from the seasons before it: learned on `learn`, asked about `ask`'s players as they really stood"""
    L, A = F.usable(learn), F.usable(ask); out = {}
    for y in YEARS: m = fit([r for r in L if r["season"] < y]); c = F.past_odds(L, y); T = [r for r in A if r["season"] == y]; e = [predict(r, m)[0] for r in T]; out[y] = (T, e, [odds(r["pos"], r["adp"], v, c) for r, v in zip(T, e)], c)
    return out


def marks(C):
    """by season: right order (season_corr), log loss of the three odds, and the lists"""
    got = {}
    for y, (T, e, o, c) in C.items():
        q = [dict(r, call=v) for r, v in zip(T, e)]; truth = dict(beat=[r["vs_price_ppr"] > 0 for r in q], flop=[r["vs_price_ppr"] <= -FLOP for r in q], start=[r["starter"] for r in q]); ll = lambda k: float(np.mean([-np.log(np.clip(p[k] if t else 1 - p[k], 1e-4, 1)) for p, t in zip(o, truth[k])])); g = F.grade_lists(q, "call", c)
        got[y] = dict(corr=F.season_corr(q, "call", "vs_price_ppr"), **{k: ll(k) for k in ODDS}, target=[g["target_early"][1] + g["target_mid"][1], g["target_early"][2] + g["target_mid"][2]], avoid=[g["avoid_early"][2] - g["avoid_early"][1] + g["avoid_mid"][2] - g["avoid_mid"][1], g["avoid_early"][2] + g["avoid_mid"][2]], dart=[g["dart"][0], g["dart"][1]])
    return got


def both(old, new):
    a, b = marks(calls(old, new)), marks(calls(new, new)); d = {k: np.array([b[y][k] - a[y][k] for y in YEARS]) for k in ("corr", *ODDS)}; g = np.random.default_rng(7).integers(0, len(YEARS), (DRAWS, len(YEARS)))
    return dict(corr_old=float(np.mean([a[y]["corr"] for y in YEARS])), corr_new=float(np.mean([b[y]["corr"] for y in YEARS])), **{k: dict(d=float(v.mean()), lo=float(np.percentile(v[g].mean(1), 5)), hi=float(np.percentile(v[g].mean(1), 95)), better=int((v > 0).sum() if k == "corr" else (v < 0).sum())) for k, v in d.items()}, lists={n: [[sum(m[y][n][i] for y in YEARS) for i in (0, 1)] for m in (a, b)] for n in ("target", "avoid", "dart")})
verdict = lambda r: "THE MENDED FILES GO IN" if r["corr"]["d"] >= -SLACK else "STOP AND LOOK: the mended files call worse"


def extent(old, new):
    P = [(x, y) for x, y in zip(old, new) if x["adp"] <= 250 and x["season"] >= 2016]; S = [(x, y) for x, y in P if x["season"] >= 2017 and x["adp"] <= 200 and y["prev"]]; assert all(x["name"] == y["name"] for x, y in P); g = [y["prev"]["g"] - (x["prev"] or {}).get("g", 0) for x, y in S]; n = lambda r: sum(w <= WEEKS for w in r["wk"])
    ch = {s: sum((u is None) != (v is None) or (u is not None and abs(u - v) > 1e-9) for u, v in ((signals(x).get(s), signals(y).get(s)) for x, y in S)) for s in SIGNALS}
    say(f"The top 200 of 2017-2025 who played the year before: {len(S)}. Games that year wrong for {sum(v != 0 for v in g)} (two or more for {sum(v > 1 for v in g)}). Signals changed: " + ", ".join(f"{k} {v}" for k, v in ch.items() if v))
    say(f"Results, the top 250 of 2016-2025: {len(P)}; more games now for {sum(n(y) > n(x) for x, y in P)}, fewer for {sum(n(y) < n(x) for x, y in P)}; a roster spot's points a week {np.mean([y['spot_ppr'] - x['spot_ppr'] for x, y in P]):+.2f} on average, {min(y['spot_ppr'] - x['spot_ppr'] for x, y in P):+.1f} at most"); return P


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; old, new = rows(a[0]), rows(a[1]); say(f"J110, the pre-season guide's files. {len(new)} drafted players, 2012-2025.")
    if "--extent" in sys.argv: extent(old, new); return
    if "--selftest" in sys.argv:
        P = extent(old, new); assert any(len(x["wk"]) != len(y["wk"]) for x, y in P)
        r = both(new, new); assert r["corr"]["d"] == 0 == r["beat"]["d"]; g = random.Random(4); N, O = copy.deepcopy(new), copy.deepcopy(old)      # results that follow the games he really missed: only the mended files can teach it
        for q in (N, O):
            for r_, t in zip(q, new): m = signals(t).get("missed"); v = (0 if m is None else (3 - m) * .8) + random.Random(f"{t['gsis']}{t['season']}").gauss(0, 1.5); r_["vs_price_ppr"], r_["vs_price_half"], r_["starter"] = v, v, v > 2
        r = both(O, N); print("results that follow true games missed:", {k: round(r[k]["d"], 4) for k in ("corr", *ODDS)}, r["lists"]); assert r["corr"]["d"] > 0 and r["beat"]["d"] < 0
        r = both(N, N); s = [dict(x, vs_price_ppr=-x["vs_price_ppr"], vs_price_half=-x["vs_price_half"]) for x in N]; r = both(N, s); assert abs(r["corr"]["d"]) > .1; r = both(s, N); assert verdict(r).startswith("THE MENDED"); r = both(N, N); r["corr"]["d"] = -.02; assert verdict(r).startswith("STOP"); print("self-test passes"); return
    for f in ("lab.py", "PLAN.md"):
        if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
    if os.path.exists(f"{HERE}/out/lab.json"): sys.exit("this has been run: out/lab.json is there")
    extent(old, new); r = both(old, new); r["verdict"] = verdict(r); c = r["corr"]; say(f"\nEach season 2016-2025 called from the seasons before it, about players as they really stood, against what they really did. Taught on the old files, then on the mended ones:")
    say(f"  calls and results in step (correlation, the site's own measure): {r['corr_old']:.3f} -> {r['corr_new']:.3f}, {c['d']:+.4f} [{c['lo']:+.4f}, {c['hi']:+.4f}], better in {c['better']} of {len(YEARS)} seasons")
    for k, t in (("beat", "beats his price"), ("flop", "flops"), ("start", "starter's points")): say(f"  odds he {t}: log loss {r[k]['d']:+.4f} [{r[k]['lo']:+.4f}, {r[k]['hi']:+.4f}], better in {r[k]['better']}")
    for n, t in (("target", "targets that beat their price"), ("avoid", "avoids that didn't"), ("dart", "dart throws that became starters")): (x, m), (y, k) = r["lists"][n]; say(f"  {t}: {x} of {m} ({100 * x / m:.0f}%) -> {y} of {k} ({100 * y / k:.0f}%)")
    A = marks(calls(old, old)); say("  the record as the site has it now, old files graded on old files: correlation " + f"{np.mean([A[y]['corr'] for y in YEARS]):.3f}; " + ", ".join(f"{n} {sum(A[y][n][0] for y in YEARS)} of {sum(A[y][n][1] for y in YEARS)}" for n in ("target", "avoid", "dart"))); say(f"  -> {r['verdict']}")
    os.makedirs(f"{HERE}/out", exist_ok=True); json.dump(r, open(f"{HERE}/out/lab.json", "w"), indent=1); open(f"{HERE}/out/lab.txt", "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
