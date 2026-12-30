"""J87 part 1: the guides' lists and the Pre-Season tab's, on the same results. Plan: PLAN.md.
   ~/draft_lab/venv/bin/python -W ignore bench.py [--selftest]
Reads ~/guide_lab (raw, cache, private/lists.json; repo = a copy of the redraft site). Prints totals, never a name from a guide, except names it can't find with --names."""
import json, os, sys, pickle, random
import numpy as np
LAB = os.path.expanduser('~/guide_lab'); sys.path.insert(0, f'{LAB}/repo/scripts/preseason')
import history, fit_model as F
from preseason import POS, norm, odds

STATS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data', 'stats')
BIG = 4.0        # a big hit: points a week over the price (judgement, report only; about one pick in ten is printed with it)
DRAWS = 5000

def load():
    p = f'{LAB}/cache/rows.pkl'
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    rows, totals = history.build(f'{LAB}/raw', STATS, f'{LAB}/cache'); F.mark_starters(rows, totals)
    ok = F.usable(rows); F.set_calls(ok, range(F.RECORD_FROM, 2027), lambda y: [r for r in ok if r['season'] < y], 'earlier')
    coef = {s: F.past_odds(ok, s) for s in range(F.RECORD_FROM, 2027)}
    pickle.dump((rows, ok, coef), open(p, 'wb')); return rows, ok, coef

def ours(t, coef):
    """The tab's lists of one season, by grade_lists' rules, as players."""
    out = dict(target=[], avoid=[])
    for name, lo, hi in F.POOLS:
        pool = sorted((r for r in t if lo < r['adp'] <= hi), key=lambda r: -r['earlier']); n = round(len(pool) * F.LIST_SHARE)
        out['target'] += [r for r in pool[:n] if r['earlier'] > 0]; out['avoid'] += [r for r in pool[-n:] if r['earlier'] < 0]
    late = [r for r in t if r['adp'] > 120]
    out['dart'] = [r for p in POS for r in sorted((r for r in late if r['pos'] == p), key=lambda r: -odds(r['pos'], r['adp'], r['earlier'], coef)['start'])[:F.DARTS[p]]]
    return out

def by_adp(t, darts):
    late = sorted((r for r in t if r['adp'] > 120), key=lambda r: r['adp'])
    return [r for p in POS for r in [x for x in late if x['pos'] == p][:sum(d['pos'] == p for d in darts)]]

def find(names, season_rows):
    ix = {}
    for r in season_rows: ix.setdefault((norm(r['name']), r['pos']), r)
    got, missing = [], []
    names = [[x, p] for n, p in names for x in n.split(' and ')]   # (after the first run) one heading can name two players; they were counted as not found
    for n, p in names:
        r = ix.get((norm(n), p)) or next((ix[a, p] for a in history.ALIAS.get(norm(n), []) if (a, p) in ix), None)
        (got.append(r) if r else missing.append(n))
    return got, missing

vs = lambda r: r['vs_price_ppr']
def rng(x, f=np.mean, seed=7):
    x = np.asarray(x, float)
    if len(x) < 3: return (float('nan'),) * 2
    g = np.random.default_rng(seed); return tuple(np.percentile([f(x[g.integers(0, len(x), len(x))]) for _ in range(DRAWS)], [5, 95]))
def line(label, q, kind):
    if not q: return print(f'  {label:<34} none')
    hit = [(vs(r) > 0) if kind == 'target' else (vs(r) < 0) if kind == 'avoid' else r['starter'] for r in q]; a, b = rng(hit)
    print(f'  {label:<34} n {len(q):>3} | {100 * np.mean(hit):5.1f}% [{100 * a:.0f}, {100 * b:.0f}] | against the price {np.mean([vs(r) for r in q]):+.2f} a week | big hits {100 * np.mean([vs(r) >= BIG for r in q]):.0f}%')
def diff(A, B, kind):
    h = lambda q: np.array([(vs(r) > 0) if kind == 'target' else (vs(r) < 0) if kind == 'avoid' else r['starter'] for r in q], float)
    a, b = h(A), h(B); g = np.random.default_rng(11); d = [a[g.integers(0, len(a), len(a))].mean() - b[g.integers(0, len(b), len(b))].mean() for _ in range(DRAWS)]
    lo, hi = np.percentile(d, [5, 95]); print(f'  ours less theirs: {100 * (a.mean() - b.mean()):+.1f} points [{100 * lo:.0f}, {100 * hi:.0f}] -> {"ours" if lo > 0 else "theirs" if hi < 0 else "can" + chr(39) + "t tell"}')

def selftest(rows, ok, coef):
    n = 0
    def check(c, w):
        nonlocal n; n += 1
        if not c: raise SystemExit('SELF-TEST FAILED: ' + w)
    for s in (2023, 2024, 2025):
        t = sorted((r for r in ok if r['season'] == s and r['adp'] <= 120), key=vs); check(all(vs(r) > 0 for r in t[-5:]) and all(vs(r) < 0 for r in t[:5]), 'best and worst five')
    t = [r for r in ok if 2023 <= r['season'] <= 2025 and r['adp'] <= 120]; R = random.Random(3); m = np.mean([np.mean([vs(r) > 0 for r in R.sample(t, 40)]) for _ in range(400)])
    check(abs(m - np.mean([vs(r) > 0 for r in t])) < .03, 'random lists land on everyone')
    got, miss = find([['Nobody Atall', 'WR'], [t[0]['name'], t[0]['pos']]], [r for r in rows if r['season'] == t[0]['season']]); check(miss == ['Nobody Atall'] and got == [t[0]] or got[0]['name'] == t[0]['name'], 'a made-up name is reported')
    # against the site's saved record
    rec = {e['season']: e for e in json.load(open(f'{LAB}/repo/data/preseason_model.json'))['record']}; off = []
    for s, e in rec.items():
        t = [r for r in ok if r['season'] == s]; g = F.grade_lists(t, 'earlier', coef[s])
        for k in ('target_early', 'target_mid', 'avoid_early', 'avoid_mid', 'dart', 'typical'):
            if g[k] != e[k]: off.append((s, k, e[k], g[k]))
        o = ours(t, coef[s]); check(len(o['target']) == g['target_early'][2] + g['target_mid'][2] and len(o['dart']) == g['dart'][1], 'ours() follows grade_lists')
    print(f'self-tests: {n} passed; against the saved record: {len(rec) * 6 - len(off)} of {len(rec) * 6} entries the same'); [print('   differs', *x) for x in off[:12]]
    return off

if __name__ == '__main__':
    rows, ok, coef = load(); print(f'{len(ok)} player seasons, {min(r["season"] for r in ok)}-{max(r["season"] for r in ok)}, picks 1-{F.MAXADP}; results Weeks 1-{F.WEEKS}')
    selftest(rows, ok, coef)
    if '--selftest' in sys.argv: sys.exit()
    L = {int(y): v for y, v in json.load(open(f'{LAB}/private/lists.json')).items()}
    mine = {s: ours([r for r in ok if r['season'] == s], coef[s]) for s in range(F.RECORD_FROM, 2027)}
    usable = {id(r) for r in ok}
    for title, seasons, books in (('guide A, 2023-2025', (2023, 2024, 2025), ('guide A',)), ('guide B, 2026', (2026,), ('guide B',)), ('guide C, 2026 (its top five)', (2026,), ('guide C',))):
        print(f'\n== {title}'); T = [r for r in ok if r['season'] in seasons]
        for kind in ('target', 'avoid', 'dart'):
            got, miss, out, wrong, deep = [], [], 0, 0, 0
            for s in seasons:
                for b in books:
                    g, m = find(L[s][b][kind], [r for r in rows if r['season'] == s]); miss += m
                    out += sum(id(r) not in usable and r['adp'] <= 200 for r in g)
                    keep = [r for r in g if id(r) in usable and (r['adp'] > 120) == (kind == 'dart')]; wrong += sum(id(r) in usable for r in g) - len(keep); deep += sum(r['adp'] > F.MAXADP for r in g); got += keep
            if not got: continue
            print(f' {kind}: named {sum(len(L[s][b][kind]) for s in seasons for b in books)}, not found {len(miss)}{" " + str(miss) if "--names" in sys.argv else ""}, out before Week 1 {out}, drafted in the other rounds {wrong}, after pick {F.MAXADP} {deep}, graded {len(got)}')
            line('theirs', got, kind); O = [r for s in seasons for r in mine[s][kind]]; line('ours, same seasons', O, kind)
            pool = [r for r in T if (r['adp'] > 120) == (kind == 'dart')]; line('everyone in those rounds', pool, kind)
            if kind == 'dart': line('straight off draft position', [r for s in seasons for r in by_adp([x for x in ok if x['season'] == s], [g for g in got if g['season'] == s])], kind)
            diff(O, got, kind); print(f'  named by both: {len({id(r) for r in O} & {id(r) for r in got})}')
    print('\n== ours, 2016-2026, for scale')
    for kind in ('target', 'avoid', 'dart'): line(kind, [r for s in mine for r in mine[s][kind]], kind)
