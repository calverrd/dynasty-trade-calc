"""J102, once more, on a summer nobody has read: 2024 (PLAN8.md; filed Dec 31 2026 with its rule, its leagues and its lines locked, before any result of it was read).
  python summer24.py --prices RAW FPECR.parquet LAB     the summer's prices, as J73's (prices.py), with 2024 in -> LAB/prices.csv. Where men were taken, no result. LAB: ffc/, mfl/, ktc.json as prices.py wants them
  python summer24.py --leagues LAB                      27 made-up leagues a type -> LAB/leagues; then finder.mjs LAB PART OF runs the page in them -> LAB/finds
  python summer24.py --lines RAW TRADE_LAB              today's total as a chance, fitted on J74's nine summers beside the lines part 1 and part 3 filed -> out/summer24_lines.json; and how often one past summer would have passed. No test
  python summer24.py --lock LAB                         the sha256 of every league and every card the page said -> out/summer24_lock.txt. Made once
  python summer24.py --practice RAW LAB TRADE_LAB       the whole read, each man dealt the seasons 2021-2023 of the man at his position and place in the summer of 2021. Opens no season after 2023
  python summer24.py RAW LAB                            the read, once -> out/summer24.txt. Needs a final 2026 in RAW and everything as it was locked. After JANUARY_PLAN step 3, before March 1"""
import hashlib, importlib.util, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import calls as C, chance as H  # noqa: E402
W, J, M = C.W, C.J, C.M; Y = 2024; DRAFTS = 27; FIFTH = 8.; WORSE = H.WORSE; MAIN = [k for k in J.LG if J.LG[k]["teams"] < 20]; COLS = dict(now=8, fit=9, fut=10, age=11)      # DRAFTS, FIFTH: PLAN8.md, "Once more"; both judgement (N305)
LINES, LOCK, TEXT = (os.path.join(OUT, f"summer24{x}") for x in ("_lines.json", "_lock.txt", ".txt")); own = {h: H.KINDS.index(next(k for k, v in W.KIND.items() if v == h)) for h in J.HOR}
LOUD = True; out_ = []; LEAD = {}; T10 = 2.262      # Student's t, 9 degrees of freedom, one-sided 97.5%
def say(s=""): out_.append(s); LOUD and print(s, flush=True)      # the real read is shown when it is whole and on file (season_final.tell)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
def mod(n): s = importlib.util.spec_from_file_location(n, os.path.join(HERE, n + ".py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def prices(raw, fp, lab):
    P = mod("prices"); P.YEARS, P.REAL = range(2011, Y + 1), range(2015, Y + 1); t = tempfile.mkdtemp(); os.makedirs(os.path.join(t, "out")); P.HERE = t; P.main(raw, f"{lab}/mfl", f"{lab}/ffc", fp, f"{lab}/ktc.json", t); d = pd.read_csv(f"{t}/prices.csv"); d[d.yr == Y].to_csv(f"{lab}/prices.csv", index=False); open(f"{lab}/prices.txt", "w").write(open(f"{t}/out/prices.txt").read())
    return d


def leagues(lab):
    L = mod("leagues"); D = pd.read_csv(f"{lab}/prices.csv"); assert set(D.yr) == {Y}; os.makedirs(f"{lab}/leagues", exist_ok=True); q = [L.write(k, Y, 100 * i, D, f"{lab}/leagues") for k in "ABCD" for i in range(DRAFTS)]      # seeds 100 apart: leagues.py's own spacing leaves room for ten a type
    a, t = (np.concatenate([x[j] for x in q]) for j in (0, 1)); print(f"{len(q)} leagues of the summer of {Y}; a team's average age {a.mean():.1f}, from {np.percentile(a, 5):.1f} to {np.percentile(a, 95):.1f}; with its taste {np.corrcoef(a, t)[0, 1]:.2f}")


def fits(rows):
    """today's total before its caps (the better of the two in part 1, both horizons) as a chance, on the nine summers; and part 1's and part 3's own"""
    ks = np.concatenate([[k] * len(r) for k, r in rows.items()]); A = np.concatenate([np.array(r, float) for r in rows.values()]); one, three = (json.load(open(os.path.join(OUT, f))) for f in ("lines.json", "chance.json")); o = {}
    for j, h in enumerate(J.HOR):
        q = (A[:, 4] == own[h]) & np.isin(ks, MAIN); _, inv, n = np.unique([f"{y:.0f}{k}" for y, k in zip(A[q, 0], ks[q])], return_inverse=True, return_counts=True); f, b = C.fitted(A[q][:, [7]], C.won(A[q, 12 + j]), 1. / n[inv]); p0 = float(f(np.zeros((1, 1)))[0])
        o[h] = dict(total=[float(np.log(p0 / (1 - p0))), float(b[0])], longer=[one[h]["base"], *(one[h][c] for c in C.READS[h])], simple=three["line"][h])
    return o


def said(A, h, L):
    """the three chances for every row"""
    g = lambda b, X: 1 / (1 + np.exp(-(b[0] + X @ np.array(b[1:])))); return dict(total=g(L[h]["total"], A[:, [7]]), longer=g(L[h]["longer"], A[:, [COLS[c] for c in C.READS[h]]]), simple=g(L[h]["simple"], H.root(A[:, list(H.INPUT[h])])))


def verdict(rows, L, talk=True):
    """part 1's forms hold: below today's total in both horizons, no fifth more than FIFTH off; stopped: above it in both; in between the owner decides. Part 3's form takes their place if they pass, it is at most WORSE behind in both, and its six rows hold"""
    p_ = say if talk else (lambda *_: None); ks = np.concatenate([[k] * len(r) for k, r in rows.items()]); A = np.concatenate([np.array(r, float) for r in rows.values()]); inm = np.isin(ks, MAIN); a_, b_ = [], []; mean = lambda v, q, K: float(np.mean([v[q & (ks == k)].mean() for k in K]))
    def fifths(p, y, q):
        f = np.digitize(p, np.quantile(p[q & inm], [.2, .4, .6, .8])); return [tuple(float(np.mean([100 * v[q & (f == i) & (ks == k)].mean() for k in MAIN if (q & (f == i) & (ks == k)).any()])) for v in (p, y)) for i in range(5)]
    for j, h in enumerate(J.HOR):
        y = C.won(A[:, 12 + j]); P = said(A, h, L); q = A[:, 4] == own[h]; m = {n: 100 * mean((p - y) ** 2, q, MAIN) for n, p in P.items()}; cal = fifths(P["longer"], y, q); off = max(abs(a - b) for a, b in cal); LEAD[h] = m["total"] - m["longer"]; a_ += [m["longer"] < m["total"], off <= FIFTH]; b_ += [m["simple"] <= m["longer"] + WORSE]
        p_(f"\n{W.NAME[h]}: {int(q.sum()):,} sides of trades, {len(set(zip(ks[q], A[q, 1], A[q, 2]))):,} teams; {100 * np.mean(A[q, 12 + j] == 0):.0f}% change nothing (half a yes)\n  the miss (Brier, x100; 25 = a coin): today's total {m['total']:.2f}, part 1's form {m['longer']:.2f} ({m['total'] - m['longer']:+.2f}), part 3's form {m['simple']:.2f}; part 1's over today's by type " + ", ".join(f"{k} {100 * (mean((P['total'] - y) ** 2, q, [k]) - mean((P['longer'] - y) ** 2, q, [k])):+.2f}" for k in rows))
        p_("  part 1's form, said and happened in fifths: " + "; ".join(f"{a:.0f}% {b:.0f}%" for a, b in cal) + f"   (furthest apart {off:.1f})"); wd = np.array([C.word(s) for s in A[:, 7]]); p_("  today's words, by the total before its caps, how often it helped: " + ", ".join(f"{n} {100 * np.mean([y[q & inm & (wd == i) & (ks == k)].mean() for k in MAIN if (q & (wd == i) & (ks == k)).any()]):.0f}%" for i, n in enumerate(C.WORDS) if (q & inm & (wd == i)).any()))
        for i, k in enumerate(H.KINDS): cal = fifths(P["simple"], y, A[:, 4] == i); off = max(abs(a - b) for a, b in cal); b_.append(off <= FIFTH); p_(f"  part 3's form, {k:9s} " + "; ".join(f"{a:.0f}% {b:.0f}%" for a, b in cal) + f"   (furthest apart {off:.1f})")
    one, three = all(a_), all(a_) and all(b_); worse = not a_[0] and not a_[2]; p_("\n=> part 1's forms " + ("HOLD" if one else "ARE STOPPED: worse than today's total in both horizons" if worse else "NEITHER HOLD NOR ARE STOPPED: the owner decides, on the ten summers below") + (f"; part 3's form {'TAKES THEIR PLACE' if three else 'does not take their place'}" if one else ""))
    past = json.load(open(os.path.join(OUT, "calls.json"))) if talk else {}
    for j, h in enumerate(J.HOR if talk else []): v = np.array(past[h]["lead"] + [LEAD[h]]); p_(f"  {W.NAME[h]}, part 1's form over today's total on ten summers: {v.mean():+.2f} [one-sided 97.5% low end {v.mean() - T10 * v.std(ddof=1) / 10 ** .5:+.2f}], {int((v > 0).sum())} of 10 (the first nine chose its parts)")
    return one, three


def lines(raw, lab):
    with ProcessPoolExecutor(3) as ex: R = dict(ex.map(H.one, [(raw, lab, k, False) for k in J.LG]))
    L = fits(R); json.dump(L, open(LINES, "w")); print(json.dumps(L)); w = []
    for z in J.YEARS:      # one past summer at a time, by lines learned on the summers that share no season with it: how often would this rule have let it through?
        far = {k: [r for r in v if r[0] in W.far(z)] for k, v in R.items()}; D = {k: [r for r in v if r[0] == z] for k, v in R.items()}; ks = np.concatenate([[k] * len(r) for k, r in far.items()]); A = np.concatenate([np.array(r, float) for r in far.values()]); inm = np.isin(ks, MAIN); L1 = fits(far)
        for j, h in enumerate(J.HOR):
            for n, X, t in (("longer", A[:, [COLS[c] for c in C.READS[h]]], inm & (A[:, 4] == own[h])), ("simple", H.root(A[:, list(H.INPUT[h])]), inm)): _, inv, c = np.unique([f"{y:.0f}{k}" for y, k in zip(A[t, 0], ks[t])], return_inverse=True, return_counts=True); f, b = C.fitted(X[t], C.won(A[t, 12 + j]), 1. / c[inv]); p0 = float(f(np.zeros((1, X.shape[1])))[0]); L1[h][n] = [float(np.log(p0 / (1 - p0))), *map(float, b)]
        w.append((z, *verdict(D, L1, False)))
    print("one past summer at a time (3 leagues a type, not 27): part 1's forms hold in " + f"{sum(x[1] for x in w)} of {len(w)}, part 3's takes their place in {sum(x[2] for x in w)}: " + ", ".join(f"{z} {'both' if b else 'part 1' if a else 'no'}" for z, a, b in w))


def files(lab): return [f"{lab}/{d}/{f}" for d in ("leagues", "finds") for f in sorted(os.listdir(f"{lab}/{d}")) if f.endswith(".json")]
def locked(lab): return "".join(f"{sha(f)}  {'/'.join(f.split('/')[-2:])}\n" for f in [f"{lab}/prices.csv"] + files(lab)).replace(f"{os.path.basename(os.path.abspath(lab))}/", "")


def stand(d24, tl):
    """practice: each man of 2024 gets the man at his position and place in the summer of 2021"""
    d = pd.read_csv(f"{tl}/prices.csv"); d = d[d.yr == 2021]; m = {}
    for p in J.POS: a, b = d24[d24.pos == p].sort_values("p1").id.values, d[d.pos == p].sort_values("p1").id.values; m.update({i: b[k] if k < len(b) else None for k, i in enumerate(a)})
    return m


def one(a):
    raw, lab, k, back, tl = a; d = pd.read_csv(f"{lab}/prices.csv"); l = J.LG[k]; wk = M.Weekly(J.Seasons(raw, 2023 if back else 2026), l); ids = d.id.values; m = stand(d, tl) if back else None; who = [m[i] if back else i for i in ids]; pn = [J.POS.index(p) for p in d.pos]; res = []
    for f in sorted(f for f in os.listdir(f"{lab}/finds") if f[0] == k and f.endswith(".json")):
        G, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds")); assert G["yr"] == Y; row, teams, free, val = W.league(G, F)
        def points(t): p = [wk.points([(who[row[i]], pn[row[i]]) for i in t], z - back) for z in (Y, Y + 1, Y + 2)]; return p[0], p[1] + p[2]
        res += H.rows(F, teams, free, val, points, Y, G["seed"])
    return k, res


def main():
    a = sys.argv[1:]; t0 = time.time()
    if a[:1] == ["--prices"] and len(a) == 4: prices(*a[1:]); return
    if a[:1] == ["--leagues"] and len(a) == 2: return leagues(a[1])
    if a[:1] == ["--lines"] and len(a) == 3: return lines(*a[1:])
    if a[:1] == ["--lock"] and len(a) == 2:
        if os.path.exists(LOCK): sys.exit("the lock is there: it is made once")
        n = len(files(a[1])); assert n == 2 * 4 * DRAFTS, f"{n} files, not {2 * 4 * DRAFTS}"; open(LOCK, "w").write(locked(a[1])); print(f"{n + 1} files locked; the lock's own sha256 {sha(LOCK)}"); return
    made = a[:1] == ["--practice"]
    if len(a) != (4 if made else 2) or a[1 if made else 0].startswith("-"): sys.exit(__doc__)
    global LOUD; LOUD = made; raw, lab = a[1:3] if made else a; plan = open(os.path.join(HERE, "PLAN8.md"), encoding="utf-8").read()
    if not made:
        from season_final import require_final, tell
        require_final(os.path.join(raw, "games.csv"), ("stats",))
        if os.path.exists(TEXT): sys.exit("out/summer24.txt is there: the read is made once")
        for f in ("summer24.py", "PLAN8.md", "calls.py", "chance.py", "whole.py", "team.py", "lineup.c", "lab.py", "out/summer24_lines.json", "out/summer24_lock.txt", "out/lines.json", "out/chance.json"):
            if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
    if not made or os.path.exists(LOCK):
        if sha(LOCK) not in plan or sha(LINES) not in plan: sys.exit("the lock or the lines aren't the ones the plan filed")
        if locked(lab) != open(LOCK).read(): sys.exit(f"the leagues or the cards in {lab} aren't the ones that were locked")
    say(f"J102 on the summer of {Y}, once: {DRAFTS} leagues a type, seasons {Y}, {Y + 1} and {Y + 2}; players only; no line fitted again" + (". PRACTICE: every man plays the seasons 2021-2023 of the man at his position and place in the summer of 2021" if made else ""))
    with ProcessPoolExecutor(3) as ex: R = dict(ex.map(one, [(raw, lab, k, 3 if made else 0, a[3] if made else None) for k in J.LG]))
    verdict(R, json.load(open(LINES))); say(f"\n{time.time() - t0:.0f} seconds")
    if not made: tell(TEXT, out_)


if __name__ == "__main__": main()
