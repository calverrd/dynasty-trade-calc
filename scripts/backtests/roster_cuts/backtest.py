# Who managers really drop (Dec 24 2026; README.md beside this). When a team in the built-in leagues that has somebody of no trade value on its roster drops a player to add one, is it him?
# Weeks 8 to the current one, Sleeper's waiver and free-agent moves; the roster is the week's own (matchups). No value = on neither KeepTradeCut's nor FantasyCalc's list today, or a kicker or a
# defense past the league's starting slots. Prints counts by League A-D: no league id, league, team or player name. Usage: python3 scripts/backtests/roster_cuts/backtest.py [first week]
import json, os, re, subprocess, sys
from collections import Counter
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); W0 = int(sys.argv[1]) if len(sys.argv) > 1 else 8
def get(p):
    for _ in range(3):
        r = subprocess.run(['curl', '-sS', '-f', '-m', '40', 'https://api.sleeper.app/v1/' + p], capture_output=True)
        if r.returncode == 0: return json.loads(r.stdout)
    raise SystemExit('Sleeper kept failing')   # no path printed: it carries a league id
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read(); i = html.index('const DEFAULT_LEAGUES = ['); IDS = re.findall(r"id: '(\d+)'", html[i:html.index('];', i)])
names = json.load(open(os.path.join(ROOT, 'data/sleeper-names.json'), encoding='utf-8'))['p']; pos = lambda s: (names.get(s) or ['', 'DEF' if re.fullmatch('[A-Z]{2,3}', s) else ''])[1]
ktc = json.load(open(os.path.join(ROOT, 'ktc.json'), encoding='utf-8'))['players']; wk = get('state/nfl')['week']; T = Counter()
def value(p, sf): return ((p.get('superflexValues' if sf else 'oneQBValues') or {}).get('value')) or 0
for k, lid in zip('ABCD', IDS):
    L = get(f'league/{lid}'); slots = L['roster_positions']; sf = 'SUPER_FLEX' in slots or L['total_rosters'] >= 20; val = {str(p['sleeperId']): value(p, sf) for p in ktc if p.get('sleeperId')}; c = Counter()
    for f in os.listdir(os.path.join(ROOT, 'data/fc')):
        if f.startswith('fc-'):
            for p in json.load(open(os.path.join(ROOT, 'data/fc', f), encoding='utf-8'))['players']: val.setdefault(str(p[0]), 0)   # FantasyCalc has him: he has a value on the page too
    for w in range(W0, wk + 1):
        ros = {m['roster_id']: m.get('players') or [] for m in get(f'league/{lid}/matchups/{w}') or []}
        for t in get(f'league/{lid}/transactions/{w}') or []:
            if t['status'] != 'complete' or t['type'] not in ('waiver', 'free_agent') or not t.get('drops') or not t.get('adds'): continue
            for s, r in t['drops'].items():
                R = (set(ros.get(r, [])) | {s}) - set(t['adds']); none = [x for x in R if x not in val]
                free = {x for x in none if pos(x) in ('QB', 'RB', 'WR', 'TE')} | {x for q in ('K', 'DEF') if sum(pos(y) == q for y in none) > slots.count(q) for x in none if pos(x) == q}
                c['drops'] += 1
                if not free: continue
                have = sorted(val[x] for x in R if x in val and val[x]); c['had one'] += 1; c['him'] += s in free; c['by chance'] += round(1000 * len(free) / len(R)); c['lowest'] += bool(have) and val.get(s, 0) == have[0]
    T += c; h = max(1, c['had one']); print(f"League {k}: {c['drops']} drops, {c['had one']} by a team with a no-value player: dropped him {c['him']}, the lowest-valued man {c['lowest']}")
h = T['had one']; print(f"All: {T['drops']} drops, {h} by such a team. Dropped the no-value man {T['him']} times ({T['him'] / h:.0%}; {T['by chance'] / 1000 / h:.0%} if it were anyone on the roster), the lowest-valued man, the page's pick before, {T['lowest']} ({T['lowest'] / h:.0%})")
