"""Re-check of SIGNAL_AUDIT.md market verdicts without the short-list snapshots (2024 W5 / W9, 2025 W5), where the
12-month DynastyProcess file listed ~340 players and missing players were scored -100%. Same mkt() as gemini_checks.py."""
import numpy as np, pandas as pd
src = open('/home/claude/sigbt/gemini_checks.py').read(); exec(src[:src.index("out = ['== 1-2.")])
FULL = M.copy(); FULL['short'] = ((FULL.season == 2024) & FULL.week.isin([5, 9])) | ((FULL.season == 2025) & (FULL.week == 5))
YOUNG = {'WR': 25.5, 'TE': 25.5, 'QB': 26.5, 'RB': 23.5}
out = ['signal | as run | without short-list snapshots']
def both(fn, lab):
    global M
    r = []
    for D in (FULL, FULL[~FULL.short].copy()):
        M = D; r.append(fn(D).split('|', 1)[1].strip() if '|' in fn(D) else fn(D))
    out.append(f'{lab}\n   as run:  {r[0]}\n   without: {r[1]}')
both(lambda D: mkt(D.fx == 'under', 'buy', label='x'), 'xFP under as BUY')
both(lambda D: mkt(D.fx == 'over', 'sell', label='x'), 'xFP over as SELL')
both(lambda D: mkt(D.flag == 'now', 'sell', label='x'), 'AGE SELL NOW')
both(lambda D: mkt(D.flag == 'window', 'sell', label='x'), 'AGE SELL WINDOW')
for k in ('Age cliff', 'Older win-now gap', 'Failed quality gate'):
    both(lambda D, k=k: mkt(D.whyR == k, 'sell', label='x'), f'R tag: {k}')
both(lambda D: mkt(D.pt_rookie == 'low', 'buy', label='x'), 'Y2R priced LOW')
both(lambda D: mkt(D.pt_rookie == 'high', 'sell', label='x'), 'Y2R priced HIGH')
def gate(D, ok):
    young = D.age.notna() & (D.age <= D.pos.map(YOUNG)); odds = D.o_rookie.fillna(D.o_year2)
    m = young & (D.gap <= -4) & ((odds >= 50) if ok else (odds.notna() & (odds < 50)))
    return mkt(m, 'buy', D.r == 'HOLD', label='x')
both(lambda D: gate(D, True), 'Rebuilder BUY gate, Year 2 odds 50%+')
both(lambda D: gate(D, False), 'Rebuilder BUY gate, odds under 50% (kept out)')
print('\n'.join(out)); open('/home/claude/sigbt/seam_recheck.txt', 'w').write('\n'.join(out))
