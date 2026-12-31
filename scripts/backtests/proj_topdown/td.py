"""Top-down check (a public ranker's idea): make each team's player projections add up to a team total taken from the betting
line. Uses the walk-forward projections from pl.py (test seasons 2022-2026). Team total model is fitted on earlier
seasons only. Miss = mean absolute error, PPR points."""
import pickle, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore'); rng = np.random.default_rng(17)
D = pd.read_pickle('D.pkl'); P = pickle.load(open('preds.pkl', 'rb')); base = (0.5 * P['base'][0] + 0.5 * P['base'][1]).clip(lower=0)
D['pred'] = base; T = D[D.season.isin(range(2022, 2027)) & D.pred.notna()].copy(); key = ['season', 'week', 'team']
tm = T.groupby(key).agg(act=('ppr', 'sum'), sp=('pred', 'sum'), imp=('implied_team_total', 'first'), n=('ppr', 'size')).reset_index()
# team target from the line, fitted on earlier seasons (all played rows, 2020 on)
allt = D.groupby(key).agg(act=('ppr', 'sum'), imp=('implied_team_total', 'first')).reset_index()
tm['t_line'] = np.nan; tm['t_mix'] = np.nan
for S in range(2022, 2027):
    tr = allt[allt.season < S]; b = np.polyfit(tr.imp, tr.act, 1); m = tm.season == S; tm.loc[m, 't_line'] = np.polyval(b, tm.imp[m])
    # best mix of the line-based total and the sum of player projections, fitted on earlier TEST seasons where both exist
    prev = tm[(tm.season < S) & tm.t_line.notna()]
    if len(prev) > 200:
        A = np.c_[np.ones(len(prev)), prev.t_line, prev.sp]; w = np.linalg.lstsq(A, prev.act, rcond=None)[0]; tm.loc[m, 't_mix'] = w[0] + w[1] * tm.t_line[m] + w[2] * tm.sp[m]
    if S == 2026: print('line -> team PPR points: %.1f + %.2f x implied total | mix weights (const, line-based, sum of players): %s' % (b[1], b[0], np.round(w, 2)))
print(f'team-games {len(tm)} | team total miss: sum of player projections {np.abs(tm.act - tm.sp).mean():.2f} | from the line alone {np.abs(tm.act - tm.t_line).mean():.2f} | fitted mix {np.abs(tm.act - tm.t_mix).dropna().mean():.2f} (2023+: players {np.abs(tm.act - tm.sp)[tm.t_mix.notna()].mean():.2f})')
print(f'how far apart they are: |sum of players - line total| averages {np.abs(tm.sp - tm.t_line).mean():.2f} points a team; correlation {np.corrcoef(tm.sp, tm.t_line)[0,1]:.2f}; bias of player sum {np.mean(tm.sp - tm.act):+.2f}')
T = T.merge(tm[key + ['sp', 't_line', 't_mix']], on=key, how='left'); wk = T.season * 100 + T.week
def score(name, pred, mask=None):
    m = pred.notna() if mask is None else mask & pred.notna(); e = (T.ppr - pred).abs()[m]; eb = (T.ppr - T.pred).abs()[m]; d = e - eb
    blk = d.groupby(wk[m]).mean(); bs = [blk.sample(len(blk), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(500)]; ys = d.groupby(T.season[m]).mean()
    bp = ' '.join(f'{p} {d[T.position[m] == p].mean():+.3f}' for p in ['QB', 'RB', 'WR', 'TE']); st = (T.baseline_ppr >= 8)[m]
    print(f'{name:52s} miss {e.mean():.3f} vs {eb.mean():.3f} ({d.mean():+.3f} [{np.percentile(bs,5):+.3f},{np.percentile(bs,95):+.3f}] better {int((ys<0).sum())}/{len(ys)}) | {bp} | starters {d[st].mean():+.3f}')
for a in (1.0, 0.5, 0.25):
    score(f'scale to the line total, strength {a}', T.pred * (T.t_line / T.sp) ** a)
for a in (1.0, 0.5):
    score(f'scale to the fitted mix, strength {a} (2023+)', T.pred * (T.t_mix / T.sp) ** a)
# only non-QBs scaled (the QB keeps his own number)
k = (T.t_line / T.sp) ** 0.5; score('scale only RB / WR / TE, strength 0.5', T.pred * np.where(T.position == 'QB', 1.0, k))
# only when the two disagree a lot (top fifth of gaps)
gap = (T.t_line - T.sp).abs(); big = gap >= gap.quantile(0.8); score('scale only when they disagree most (top fifth)', T.pred * np.where(big, T.t_line / T.sp, 1.0)); score('  ...judged on those games only', T.pred * (T.t_line / T.sp), mask=big)
# additive: spread the gap by projected share
score('add the gap by share, strength 0.5', T.pred + 0.5 * (T.t_line - T.sp) * T.pred / T.sp)
