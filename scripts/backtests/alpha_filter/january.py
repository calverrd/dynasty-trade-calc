"""J92's one read on the class of 2024 (PLAN.md, "January, the read"; filed Dec 31 2026 with its rule, its sizes and its odds locked, before any second or third season of that class was read).
  python january.py --lock                 the class's sizes (exact, from ~/alpha_raw/c24/tables.json) and the thirteen classes J92 read, as they stand -> out/locked_2024.csv, out/rows_2011_2023.csv. Made once; reads no result of 2024
  python january.py --chance               how often the rule says "goes on" with nothing in it, and with J92's lift. Made-up results on the locked odds
  python january.py --selftest
  python january.py --practice RAW OUT     made-up data only (RAW needs a PRACTICE.txt)
  python january.py RAW                    the read, once -> out/january.txt. Needs a final 2026 season in RAW and everything committed as filed
Hits: best two of Years 1-3 averaged at 14+, by short_career/january.py's results() (the rule the files are on until the rebuild). Odds: the locked ones there (short_career/out/locked_2024_both.csv)."""
import csv, hashlib, importlib.util, json, os, subprocess, sys
import numpy as np, pandas as pd
sys.dont_write_bytecode = True; ARGS, sys.argv = sys.argv[1:], sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__)); BACK = os.path.dirname(HERE); sys.path[:0] = [HERE, BACK]
import alpha as A
LOCK, ROWS, OUT, ODDS = (os.path.join(HERE, "out", "locked_2024.csv"), os.path.join(HERE, "out", "rows_2011_2023.csv"), os.path.join(HERE, "out", "january.txt"), os.path.join(BACK, "short_career", "out", "locked_2024_both.csv"))
CLASS, HEAD, HAIR = 2024, 14, .1      # HAIR: a BMI this close to the line is named, no rule (N319)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); bmi = lambda i, p: 703 * p / i ** 2


def lock():
    if os.path.exists(LOCK) or os.path.exists(ROWS): sys.exit("the locks are there: they are made once")
    sys.path.insert(0, os.path.expanduser("~/alpha_raw")); import sizes as Z
    T = json.load(open(os.path.expanduser("~/alpha_raw/c24/tables.json"))); Q = pd.read_csv(ODDS); out = []; W = json.load(open(os.path.join(HERE, "..", "..", "..", "data", "predraft-wr.json"))); W = {r["pk"]: r for r in (dict(zip(W["fields"], x)) for x in W["rows"]) if r["yr"] == CLASS}
    for p, n in zip(Q.pick, Q.name):
        h, w, ok = Z.read(T[str(p)][1]); assert ok == "ok" and W[p]["n"] == n and (not W[p]["ht"] or abs(h - W[p]["ht"]) <= .51 and abs(w - W[p]["wt"]) <= 12), (p, n, h, w); out.append((p, n, h, int(w), round(bmi(h, w), 2), int(A.alpha(h, w))))
    lab = {(int(r["yr"]), int(r["pk"])): r["alpha"] for r in csv.DictReader(open(os.path.join(BACK, "alpha_ceiling", "labels.csv")))}; R = A.rows(); assert len(R) == 414 and max(r["yr"] for r in R) == A.LAST
    pd.DataFrame(out, columns=["pick", "name", "inches", "pounds", "bmi", "alpha"]).to_csv(LOCK, index=False); pd.DataFrame([(r["yr"], int(r["pk"]), int(lab[r["yr"], int(r["pk"])]), r["an"], r["hit"]) for r in R], columns=["yr", "pick", "alpha", "odds", "hit"]).to_csv(ROWS, index=False)
    print(f"{len(out)} receivers of {CLASS}, {sum(x[5] for x in out)} alphas; a hair from the BMI line: {', '.join(Q.name[hair(pd.read_csv(LOCK))])}"); print("\n".join(f"{os.path.basename(f)} sha256 {sha(f)}" for f in (LOCK, ROWS)))


def hair(Q): return ((Q.bmi - A.BMI).abs() < HAIR).values & (Q.inches >= A.INCHES).values & (Q.pounds >= A.POUNDS).values      # men whose label turns on that hair
def excess(y, a, p): return float((y - p)[a == 1].sum() - (y - p)[a == 0].sum())      # hits above what was said, alphas less the rest


def verdict(y, a, p, R, draws=A.DRAWS):
    """goes on only if alphas beat the rest beside what 2.0 said in the class itself AND J92's look still passes with the class in"""
    e = excess(y, a, p); L = A.look(np.r_[R.hit.values, y].astype(float), np.r_[R.alpha.values, a].astype(float), np.r_[R.odds.values / 100, p], np.r_[R.yr.values, np.full(len(y), CLASS)].astype(float), draws); return e, L, bool(e > 0 and L["ok"])


def read(Q, hit, R, draws=A.DRAWS):
    y = (hit >= HEAD - 1e-9).astype(float); a = Q.alpha.values; e, L, ok = verdict(y, a, Q.s14.values, R, draws); f = lambda q, c: f"{int(y[q].sum())} of {int(q.sum())} at {HEAD}+ (2.0 said {Q[c].values[q].sum():.1f}), {hit[q].mean():.1f} a game"; near = hair(Q)
    out = [f"{len(Q)} receivers of {CLASS}, best two of Years 1-3 averaged. Alphas {f(a == 1, 's14')}; the rest {f(a == 0, 's14')}.", f"  hits above what 2.0 said, alphas less the rest: {e:+.2f}; with the right count of college seasons (J107) {excess(y, a, Q.r14.values):+.2f}",
           f"J92's look with the class in (2011-{CLASS}, {len(R) + len(Q)} men): odds x{np.exp(L['b']):.2f} [95% {np.exp(L['blo']):.2f}, {np.exp(L['bhi']):.2f}], log loss {L['d']:+.4f}, better in {L['better']} of {L['of']}, walking forward {L['walk']:+.4f} -> {'passes' if L['ok'] else 'does not pass'}",
           "  -> " + ("THE LEAD GOES ON: nothing changes; read next on the class of 2025" if ok else "THE LEAD IS DROPPED: no more reads"), "Beside it, no rule:"]
    for n, q in (("picks 1-32", Q.pick <= 32), ("picks 33-105", (Q.pick > 32) & (Q.pick <= 105)), ("picks 106 on", Q.pick > 105)): out.append(f"  {n}: alphas {f((a == 1) & q.values, 's14')}; the rest {f((a == 0) & q.values, 's14')}" if ((a == 1) & q.values).any() and ((a == 0) & q.values).any() else f"  {n}: one kind only")
    b = np.where(near, 1 - a, a); out.append(f"  {' and '.join(Q.name[near])} sit within {HAIR} of the BMI line; with them the other way {excess(y, b, Q.s14.values):+.2f}"); return out, ok


def chance(worlds=1000):
    Q, R = load(); g = np.random.default_rng(11); a, p = Q.alpha.values, Q.s14.values; print(f"{len(Q)} men, {a.sum()} alphas; 2.0 says {p[a == 1].sum():.1f} hits among them and {p[a == 0].sum():.1f} among the rest. {worlds} made-up classes a line")
    for lift in (1, 1.5, 2.23, 3):
        q = A.sig(A.lo(np.clip(p, .002, .998)) + np.log(lift) * (a - a.mean())); v = [verdict((g.random(len(q)) < q).astype(float), a, p, R, 600) for _ in range(worlds)]; print(f"  alphas' odds x{lift}: ahead in the class {np.mean([x[0] > 0 for x in v]):.0%}, the look still passes {np.mean([x[1]['ok'] for x in v]):.0%}, both {np.mean([x[2] for x in v]):.0%}", flush=True)


def load(): Q = pd.read_csv(ODDS).merge(pd.read_csv(LOCK).drop(columns="name"), on="pick", validate="1:1"); R = pd.read_csv(ROWS); assert len(Q) == 35 and len(R) == 414 and R.yr.max() == A.LAST; return Q, R


def selftest():
    Q, R = load(); a = Q.alpha.values; assert (a == [int(A.alpha(i, w)) for i, w in zip(Q.inches, Q.pounds)]).all() and 10 < a.sum() < 25; hi = np.zeros(35); k = np.flatnonzero(a == 1)[:6]; hi[k] = 16.; out, ok = read(Q, hi, R, 600); assert ok and "GOES ON" in out[3]
    lo_ = np.zeros(35); lo_[np.flatnonzero(a == 0)[:6]] = 16.; out, ok = read(Q, lo_, R, 600); assert not ok and "DROPPED" in out[3]; assert abs(excess(np.array([1., 0, 0]), np.array([1, 0, 0]), np.array([.5, .2, .1])) - .8) < 1e-12
    e, L, ok = verdict((np.arange(35) == np.flatnonzero(a == 0)[0]) * 1., a, Q.s14.values, R.assign(hit=np.where(R.alpha == 1, R.hit, np.where(R.pick < 20, R.hit, 0))), 600); assert L["ok"] and e < 0 and not ok, "a class the wrong way round has to stop it though the look passes"
    print("self-test passes")


def main():
    if ARGS in (["--lock"], ["--chance"], ["--selftest"]): return dict(l=lock, c=chance, s=selftest)[ARGS[0][2]]()
    made = ARGS[:1] == ["--practice"]
    if len(ARGS) != (3 if made else 1): sys.exit(__doc__)
    raw = ARGS[1 if made else 0]; plan = open(os.path.join(HERE, "PLAN.md"), encoding="utf-8").read()
    if made != os.path.exists(os.path.join(raw, "PRACTICE.txt")): sys.exit("made-up data goes with --practice, and only that")
    from season_final import require_final, tell
    if made and os.path.realpath(ARGS[2]) == os.path.realpath(OUT): sys.exit("a practice printout doesn't go where the real one will")
    if any(sha(f) not in plan for f in (LOCK, ROWS)): sys.exit("the locks aren't the ones the plan filed")
    if sha(ODDS) not in open(os.path.join(BACK, "short_career", "PLAN.md"), encoding="utf-8").read(): sys.exit("the locked odds aren't the ones J107's plan filed")
    if not made:
        require_final(os.path.join(raw, "games.csv"), ("nfl_week|stats",))
        if os.path.exists(OUT): sys.exit("out/january.txt is there: the read is made once")
        for f in ("january.py", "PLAN.md", "alpha.py", "out/locked_2024.csv", "out/rows_2011_2023.csv"):
            if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f], cwd=HERE).returncode or subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=HERE, capture_output=True).returncode: sys.exit(f"{f} isn't committed")
    s = importlib.util.spec_from_file_location("j107", os.path.join(BACK, "short_career", "january.py")); J = importlib.util.module_from_spec(s); s.loader.exec_module(J); Q, R = load(); hit = J.results(raw, Q)
    if made: hit = np.random.default_rng(3).permutation(hit)
    out, _ = read(Q, hit, R); out = [f"J92 on the class of {CLASS}, once. Locks {sha(LOCK)[:12]} {sha(ROWS)[:12]}" + (". PRACTICE: made-up results, dealt to other men" if made else "")] + out; tell(ARGS[2] if made else OUT, out)


if __name__ == "__main__": main()
