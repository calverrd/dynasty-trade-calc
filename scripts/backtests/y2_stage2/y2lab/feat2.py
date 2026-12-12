"""Research frame for Year 2 model candidates: the site's own rows (same players, same team-game windows, same
'played' rule) plus extra rookie-season inputs. Offline; nothing here touches the site."""
import sys, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from site_model import run
g = run(out='/tmp/y2out/rookie-y2.json')
F, W, TW, SN, wk = g['F'], g['W'], g['TW'], g['SN'], g['wk']
pl = pd.read_csv('/tmp/nfl/players.csv', low_memory=False, usecols=['gsis_id', 'birth_date']).dropna().drop_duplicates('gsis_id').set_index('gsis_id').birth_date
# team totals per (season, team, week)
tt = wk.groupby(['season', 'team', 'week']).agg(t_att=('attempts', 'sum'), t_car=('carries', 'sum'), t_tgt=('targets', 'sum'), t_ay=('receiving_air_yards', 'sum')).reset_index()
TT = {(s, t, w): (a, c, tg, ay) for s, t, w, a, c, tg, ay in zip(tt.season, tt.team, tt.week, tt.t_att, tt.t_car, tt.t_tgt, tt.t_ay)}
NUM = ['targets', 'receptions', 'receiving_yards', 'receiving_tds', 'carries', 'rushing_yards', 'rushing_tds', 'receiving_air_yards', 'receiving_yards_after_catch', 'receiving_first_downs', 'rushing_first_downs', 'fantasy_points_ppr', 'tep']
for c in NUM: wk[c] = wk[c].fillna(0)
W = {gid: d for gid, d in wk.groupby('player_id')}
rows = []
ids = F[F.scored][['gid', 'yr', 'pos']].drop_duplicates()
for r in ids.itertuples():
    me = W.get(r.gid); me = me[me.season == r.yr]
    tm = me.team.mode().iloc[0]; weeks = TW.get((r.yr, tm), [])
    byw = {int(x.week): x for x in me.itertuples()}
    pts_col = 'tep' if r.pos == 'TE' else 'fantasy_points_ppr'
    for k in range(4, min(17, len(weeks)) + 1):
        ws = weeks[:k]
        G = [(w, byw[w]) for w in ws if w in byw and (byw[w].targets + byw[w].carries > 0 or SN.get((r.gid, r.yr, w), 0) > 0)]
        gp = len(G)
        if gp < 1: continue
        sm = lambda c, L=G: float(sum(getattr(x, c) for _, x in L))
        pts = [float(getattr(x, pts_col)) for _, x in G]
        tw = [TT.get((r.yr, tm, w), (0, 0, 0, 0)) for w, _ in G]   # team totals in the games he played
        t_att, t_car, t_tgt, t_ay = (sum(v[i] for v in tw) for i in range(4))
        snaps_played = [SN.get((r.gid, r.yr, w), 0) for w, _ in G]
        last4 = [(w, x) for w, x in G if w in ws[-4:]]; first = [(w, x) for w, x in G if w in ws[:max(2, k // 2)]]; second = [(w, x) for w, x in G if w not in ws[:max(2, k // 2)]]
        usage = lambda L: (2.2 * sm('targets', L) + sm('receptions', L) + .12 * sm('receiving_yards', L) + .5 * sm('receiving_tds', L))
        o = dict(gid=r.gid, k=k, gp2=gp,
                 tgt_pg=sm('targets') / gp, rec_pg=sm('receptions') / gp, ryd_pg=sm('receiving_yards') / gp, rtd_pg=sm('receiving_tds') / gp,
                 car_pg=sm('carries') / gp, ruyd_pg=sm('rushing_yards') / gp, rutd_pg=sm('rushing_tds') / gp, ay_pg=sm('receiving_air_yards') / gp,
                 fd_pg=(sm('receiving_first_downs') + sm('rushing_first_downs')) / gp, td_pg=(sm('receiving_tds') + sm('rushing_tds')) / gp,
                 ypt=sm('receiving_yards') / max(1, sm('targets')), ypc=sm('rushing_yards') / max(1, sm('carries')), catch=sm('receptions') / max(1, sm('targets')),
                 tsh=sm('targets') / max(1, t_tgt), aysh=sm('receiving_air_yards') / max(1, t_ay), rsh=sm('carries') / max(1, t_car),
                 wopp_pg=(sm('carries') + 2 * sm('targets')) / gp, touch_pg=(sm('carries') + sm('receptions')) / gp,
                 tm_att_pg=t_att / gp, tm_plays_pg=(t_att + t_car) / gp,
                 snp_played=float(np.mean(snaps_played)) if r.yr >= 2013 else np.nan,
                 mx=max(pts), top3=float(np.mean(sorted(pts)[-3:])), med=float(np.median(pts)), sd=float(np.std(pts)),
                 g15=sum(p >= 15 for p in pts) / gp, g10=sum(p >= 10 for p in pts) / gp, g20=sum(p >= 20 for p in pts) / gp,
                 best4=max(np.mean(pts[i:i + 4]) for i in range(max(1, len(pts) - 3))),
                 last4_ppg=float(np.mean([getattr(x, pts_col) for _, x in last4])) if last4 else 0.0, last4_gp=len(last4) / 4,
                 last4_U=usage(last4) / 4, last4_tgt=sm('targets', last4) / 4, last4_wopp=(sm('carries', last4) + 2 * sm('targets', last4)) / 4,
                 h2_ppg=float(np.mean([getattr(x, pts_col) for _, x in second])) if second else 0.0, h1_ppg=float(np.mean([getattr(x, pts_col) for _, x in first])) if first else 0.0,
                 h2_wopp=(sm('carries', second) + 2 * sm('targets', second)) / max(1, len(second)), h1_wopp=(sm('carries', first) + 2 * sm('targets', first)) / max(1, len(first)))
        rows.append(o)
X = pd.DataFrame(rows)
D = F[F.scored].merge(X, on=['gid', 'k'], how='left')
assert (D.gp == D.gp2).all(), 'played-games rule differs from the site'
bd = pd.to_datetime(D.gid.map(pl), errors='coerce'); D['age'] = (pd.to_datetime(D.yr.astype(str) + '-09-01') - bd).dt.days / 365.25
D['age'] = D.age.fillna(D.groupby('pos').age.transform('median'))
D['trend'] = D.h2_ppg - D.h1_ppg; D['trend_w'] = D.h2_wopp - D.h1_wopp
# the site's second prospect-model odds (WR 12+, RB 12+, TE 17+) for a wider read of the prospect model
import json
p2 = {}
for pos, f in [('WR', 'wr'), ('RB', 'rb'), ('TE', 'te')]:
    d = json.load(open(f'/tmp/y2out/predraft-{f}.json'))
    for rr in d['rows']:
        o = dict(zip(d['fields'], rr))
        if o.get('pk'): p2[(pos, o['yr'], o['pk'])] = (o.get('p12') if pos == 'WR' else o.get('p2'), o.get('ht'), o.get('wt'))
lg = lambda p: np.log(np.clip(p, .5, 99.5) / (100 - np.clip(p, .5, 99.5)))
D['pd2'] = [p2.get((a, b, c), (None, None, None))[0] for a, b, c in zip(D.pos, D.yr, D.pk)]; D['pd2l'] = lg(D.pd2.astype(float))
D['wt'] = [p2.get((a, b, c), (None, None, None))[2] for a, b, c in zip(D.pos, D.yr, D.pk)]
D.to_pickle('D.pkl'); print(D.shape, D.groupby('pos').gid.nunique().to_dict(), 'missing age', int(bd.isna().sum()))
print(D[D.k == 8][['pos', 'tgt_pg', 'tsh', 'aysh', 'rsh', 'wopp_pg', 'snp_played', 'mx', 'best4', 'last4_ppg', 'trend', 'age']].groupby('pos').mean().round(2).to_string())
