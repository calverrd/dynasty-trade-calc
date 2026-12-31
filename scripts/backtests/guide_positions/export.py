#!/usr/bin/env python3
"""The draft guide's own facts file, read out of the printed runs of J90 (guide_signals) and J91 (guide_positions).

    python3 scripts/backtests/guide_positions/export.py <redraft site>/data/preseason/positions.json

Nothing is worked out here and nothing is typed in: every number on the guide's Positions tab, and the two on Avoids and What changed
that aren't in preseason_model.json, is a number one of those two runs printed. A line that isn't where it is expected stops the script."""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
POS = ('QB', 'RB', 'WR', 'TE')
PARTS = ('rounds 1-2', 'rounds 3-4', 'rounds 5-7', 'rounds 8-10', 'round 11 on')


def one(pattern, text, what):
    found = re.findall(pattern, text, re.M)
    if len(found) != 1: raise SystemExit(f'{what}: found {len(found)} times, expected once')
    return found[0]


def main():
    lab = (HERE / 'out/lab.txt').read_text(); sig = (HERE.parent / 'guide_signals/out/lab.txt').read_text()
    first, last, seasons = map(int, one(r'(\d{4})-(\d{4}) \((\d+) seasons\)', lab.splitlines()[0], 'the seasons of J91'))
    out = {'source': 'dynasty repo, scripts/backtests/guide_positions/out/lab.txt (J91) and guide_signals/out/lab.txt (J90), both run once on Dec 30 2026; written by guide_positions/export.py',
           'basis': '12 teams, PPR, one quarterback, Weeks 1-15; points a week over a waiver player, a missed week counted as one', 'from': first, 'to': last, 'seasons': seasons,
           'calls': list(map(int, one(r"^D\. THE TAB'S CALLS BY POSITION, (\d{4})-(\d{4})", lab, 'the seasons of the calls'))), 'pos': {}}
    for p in POS:
        o = out['pos'][p] = {'parts': [], 'wait': []}
        for part in PARTS:
            n, v, starter, top, flop, missed = one(rf'^  {p} {part} +n +(\d+) \| ([-+][\d.]+) \[.*?starter +(\d+)% \| top +(\d+)% \| flop +(\d+)% \| missed 4\+ +(\d+)%', lab, f'{p} {part}')
            o['parts'].append({'part': part, 'n': int(n), 'ppw': float(v), 'starter': int(starter), 'top': int(top), 'flop': int(flop), 'missed': int(missed)})
        o['wait'] = [[int(a), float(b)] for a, b in re.findall(r'pick (\d+): ([\d.]+)', one(rf'^  {p} (pick 12:.*)$', lab, f'{p} waiting'))]
        if len(o['wait']) != 6: raise SystemExit(f'{p}: {len(o["wait"])} waits, expected 6')
        o['flops'] = dict(zip(('n', 'of', 'pct', 'missed'), map(int, one(rf'^  {p} (\d+) of (\d+) flopped \((\d+)%\): (\d+)%', lab, f'{p} flops'))))
        t = one(rf'^  {p} [-+][\d.]+ \[.*\n +targets beat their price (\d+) of (\d+).*?fell short (\d+) of (\d+).*?beat it (\d+) of (\d+)', lab, f'{p} calls')
        o['calls'] = dict(zip(('target', 'targets', 'avoid', 'avoids', 'typical', 'everyone'), map(int, t)))
    out['flop'] = {k: float(one(rf'^  {name} +n +\d+ \| flopped ([\d.]+)%', sig, name)) for k, name in (('avoid', "the tab's Avoids"), ('all', 'everyone in rounds 1-10'))}
    s = out['summer'] = {'from': 2020, 'to': 2026}
    if not re.search(rf"look 3: the summers of {s['from']}-{s['to']}", sig): raise SystemExit('the summers of J90')
    for k, name in (('up', 'rose a third or more'), ('mid', 'in between'), ('down', 'fell a quarter or more')):
        n, beat, flop = one(rf'^  {name}: (\d+) men, .*?beat it ([\d.]+)%, flopped ([\d.]+)%', sig, name); s[k] = {'n': int(n), 'beat': float(beat), 'flop': float(flop)}
    Path(sys.argv[1]).write_text(json.dumps(out, separators=(',', ':')) + '\n'); print('written', sys.argv[1], len(json.dumps(out)), 'bytes')


main()
