"""Read-only backtest of the Trade Chart's C: (contender) / R: (rebuilder) tags, superflex, 2020-2025.

Snapshots: the last DynastyProcess scrape before Week 5, 9 and 12 kick off (no peeking at that week's games).
  Dynasty value  : DynastyProcess ecr_2qb mapped onto today's KTC superflex player curve (same rank -> same KTC value),
                   so the site's value floors (1,500 / 2,000 / 2,500 / 3,500 / 4,500) mean the same thing.
  Redraft rank   : FantasyPros rest-of-season positional PPR rank (ecr_type 'rp') from that scrape.
  Out long-term  : dynasty value 2,500+ and no rest-of-season rank that week (the stand-in for FantasyCalc's redraft
                   value of 0; uses only that scrape).
  Age cliff      : the site's sellInfo table (data/age-curves.json) on that player's PPG at the time (current season
                   once 8 games are in, else last season; TEs +0.5 per catch, as ppg.json).
  Profile Bucket : the site's named buckets (data/bucket-stats.json) and tiers (index.html BUCKET_STATS); Year 1-2 only.
  Omitted        : WR BUY / Y2 JUMPED / rookie-odds signals (no point-in-time history for them).
Outcomes: PPR points per team game, Weeks W-17 and Weeks 15-17 (missed games count as 0); PPG in games played;
  dynasty value (same KTC mapping) 6 months later (the mid-May scrape after the NFL Draft) and 12 months later;
  a player who drops off the list counts as 0 (-100%).
Every tag is compared with HOLD players at the same position, starting value band and snapshot week.
"""
import bisect, glob, json, math, re, subprocess, sys, unicodedata
from collections import defaultdict
import numpy as np
import pandas as pd

DP, SITE, NFL, BT = '/home/claude/dpdata', '/home/claude/repo', '/tmp/nfl', '/tmp/bt'
SEASONS = range(2020, 2026)
WEEKS = (5, 9, 12)
rng = np.random.default_rng(11)

# ------------------------------------------------------------------ inputs
def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r"['’.]", '', s); s = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()

VPLOG = sorted((d, h) for h, d in (l.split() for l in open('/home/claude/t5/log-values-players.csv.txt')))
VPCACHE = {}
def vp_at(date):
    i = bisect.bisect_right([d for d, h in VPLOG], date) - 1
    d, h = VPLOG[max(i, 0)]
    if h not in VPCACHE:
        txt = subprocess.run(['git', '-C', DP, 'show', f'{h}:files/values-players.csv'], capture_output=True, text=True).stdout
        from io import StringIO
        x = pd.read_csv(StringIO(txt))
        x = x[x.pos.isin(['QB', 'RB', 'WR', 'TE'])].copy()
        x['fp_id'] = pd.to_numeric(x.fp_id, errors='coerce')
        VPCACHE[h] = (d, x)
    return VPCACHE[h]

# KTC superflex player curve (today's), rank -> value
kt = json.load(open(f'{SITE}/ktc.json'))['players']
KCURVE = sorted((p['superflexValues']['value'] for p in kt if p.get('position') in ('QB', 'RB', 'WR', 'TE')), reverse=True)
def ktc_of(ecr):
    if ecr is None or not (ecr == ecr): return 0.0
    i = max(0.0, ecr - 1); lo = int(i)
    if lo >= len(KCURVE) - 1: return float(KCURVE[-1])
    return KCURVE[lo] + (KCURVE[lo + 1] - KCURVE[lo]) * (i - lo)

rp = pd.concat([pd.read_csv(f'{BT}/rp_archive.csv')] + [pd.read_csv(f) for f in sorted(glob.glob(f'{BT}/rp25_*.csv'))])
rp = rp[rp.pos.isin(['QB', 'RB', 'WR', 'TE'])].copy()
rp['scrape_date'] = rp.scrape_date.astype(str).str[:10]
rp['id'] = pd.to_numeric(rp.id, errors='coerce')
RP_DATES = sorted(rp.scrape_date.unique())

ids = pd.read_csv(f'{BT}/playerids.csv', low_memory=False)
ids['fantasypros_id'] = pd.to_numeric(ids.fantasypros_id, errors='coerce')
FP2GSIS = dict(ids.dropna(subset=['fantasypros_id', 'gsis_id'])[['fantasypros_id', 'gsis_id']].values)

games = pd.read_csv(f'{NFL}/games.csv', low_memory=False)
games = games[games.game_type == 'REG']
TEAMFIX = {'LAR': 'LA', 'LVR': 'LV', 'JAC': 'JAX', 'KCC': 'KC', 'GBP': 'GB', 'NEP': 'NE', 'NOS': 'NO', 'SFO': 'SF', 'TBB': 'TB', 'WSH': 'WAS', 'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA'}
def team_games(season, team, w0, w1):
    t = TEAMFIX.get(team, team)
    g = games[(games.season == season) & (games.week >= w0) & (games.week <= w1) & ((games.home_team == t) | (games.away_team == t))]
    return len(g)

ST = {}
for y in list(SEASONS) + [2019]:
    s = pd.read_csv(f'{NFL}/stats_player_week_{y}.csv', low_memory=False)
    s = s[(s.season_type == 'REG') & s.position.isin(['QB', 'RB', 'WR', 'TE'])]
    s = s.copy(); s = s.assign(tep=s.fantasy_points_ppr + np.where(s.position == 'TE', 0.5 * s.receptions.fillna(0), 0))
    ST[y] = s[['player_id', 'player_display_name', 'position', 'week', 'team', 'fantasy_points_ppr', 'tep']]

# site rules inputs
AC = json.load(open(f'{SITE}/data/age-curves.json'))['sell']['table']
html = open(f'{SITE}/index.html', encoding='utf-8').read()
TIER = {m.group(1): m.group(2) for m in re.finditer(r"'([A-Za-z ]+)':\s*\{\s*hit:[^}]*tier: '(\w+)'", html)}
BK = json.load(open(f'{SITE}/data/bucket-stats.json'))['buckets']
NAMED = {}
for k, b in BK.items():
    pos, nm = k.split('|')
    for n, y in b.get('named', []):
        NAMED[(pos, norm(n))] = (nm, y)

def sell_info(pos, age, ppg):
    cfg = AC.get(pos)
    if cfg is None or ppg is None or ppg < 12 or age is None: return None
    if pos == 'RB': return 'now' if age >= 28 else 'window' if age >= 27 else None
    if pos == 'WR': return 'now' if age >= 31 else ('window' if age >= 29 and ppg < cfg['med'] else None)
    if pos == 'TE' and ppg < cfg['med']: return 'now' if age >= 32 else 'window' if age >= 31 else None
    return None

# ------------------------------------------------------------------ snapshots
def kickoff(season, week):
    g = games[(games.season == season) & (games.week == week)]
    return str(g.gameday.min())[:10]

CAP = {'QB': 24, 'RB': 36, 'WR': 48, 'TE': 18}; TH = {'QB': 5, 'TE': 5, 'RB': 6, 'WR': 6}
YOUNG_IR = {'WR': 27, 'TE': 27, 'QB': 29, 'RB': 24.5}; YOUNG = {'WR': 25.5, 'TE': 25.5, 'QB': 26.5, 'RB': 23.5}
def band(v): return '6000+' if v >= 6000 else '4000-5999' if v >= 4000 else '2500-3999' if v >= 2500 else '1500-2499'

def tag_snapshot(season, week, th_override=None):
    ko = kickoff(season, week)
    rd = [d for d in RP_DATES if d < ko][-1]
    vd, vp = vp_at(rd)
    rps = rp[rp.scrape_date == rd]
    ros = {}
    for r in rps.itertuples():
        if r.id == r.id: ros[int(r.id)] = r.ecr
    rows = []
    for r in vp.itertuples():
        if r.fp_id != r.fp_id: continue
        fid = int(r.fp_id); v = ktc_of(r.ecr_2qb)
        if v <= 0: continue
        lo = fid not in ros and v >= 2500
        if fid not in ros and not lo: continue
        rows.append(dict(fid=fid, name=r.player, pos=r.pos, team=r.team, age=float(r.age) if r.age == r.age else None,
                         dy=int(r.draft_year) if r.draft_year == r.draft_year else None, v=v, ros=ros.get(fid), lo=lo))
    df = pd.DataFrame(rows)
    out = []
    for pos, g in df.groupby('pos'):
        g = g.sort_values('v', ascending=False).assign(dr=range(1, len(g) + 1))
        n_r = g.ros.notna().sum()
        g = g.sort_values('ros', na_position='last').assign(rr=[i + 1 if x == x else n_r + 1 for i, x in enumerate(g.sort_values('ros', na_position='last').ros)])
        out.append(g)
    df = pd.concat(out)
    # PPG for the age-cliff rule: this season through Week W-1 once 8 games are in, else last season (8+ games)
    def ppg_of(gsis):
        cur = ST[season]; cur = cur[(cur.player_id == gsis) & (cur.week < week)]
        if len(cur) >= 8: return cur.tep.sum() / len(cur)
        prv = ST[season - 1]; prv = prv[prv.player_id == gsis]
        return prv.tep.sum() / len(prv) if len(prv) >= 8 else None
    res = []
    for p in df.itertuples():
        th = (th_override or TH)[p.pos]
        cap, gap, v, rr, dr, age = CAP[p.pos], p.dr - p.rr, p.v, p.rr, p.dr, p.age
        if v < 1500 and rr > cap: continue
        c, whyC = 'HOLD', ''
        if p.lo and v >= 2500: c, whyC = 'SELL', 'IR / out long-term'
        elif v >= 2000 and (gap <= -th or (dr <= cap and rr > cap)): c, whyC = 'SELL', 'Healthy, dynasty ahead of redraft'
        elif not p.lo and rr <= cap and (gap >= th or (rr <= 8 and gap >= 4) or (rr <= 12 and dr >= 16)):
            c = 'BUY'; whyC = 'Top-8 redraft, gap 4-5' if (gap < th and rr <= 8 and gap >= 4) else 'Gap at threshold' if gap >= th else 'Top-12 redraft, dynasty 16+'
        nb = NAMED.get((p.pos, norm(p.name)))
        bname, bdy = (nb if nb else (None, None))
        tier = TIER.get(bname) if bname else None
        yrs = season - (bdy or p.dy or season) + 1
        lowB = tier == 'low'
        qWhy = 'bucket' if tier == 'high' and yrs <= 2 else ''   # trimmed: no value pass
        q = bool(qWhy)
        gsis = FP2GSIS.get(p.fid)
        flag = sell_info(p.pos, age, ppg_of(gsis)) if gsis else None
        r, whyR = 'HOLD', ''
        if p.lo and age is not None and age <= YOUNG_IR[p.pos] and v >= 3500: r, whyR = 'BUY', 'IR star dip'
        elif age is not None and age <= YOUNG[p.pos] and gap <= -4 and q: r, whyR = 'BUY', 'Youth gap (bucket)' if qWhy == 'bucket' else 'Youth gap (value pass)'
        elif flag: r, whyR = 'SELL', 'Age cliff'
        elif gap >= th and ((p.pos in ('WR', 'TE') and (age or 0) >= 26) or (p.pos == 'QB' and (age or 0) >= 29)): r, whyR = 'SELL', 'Older win-now gap'
        elif c == 'SELL' and not p.lo and not q and yrs >= 3: r, whyR = 'SELL', 'Failed quality gate'
        res.append(dict(season=season, week=week, date=rd, vdate=vd, fid=p.fid, gsis=gsis, name=p.name, pos=p.pos, team=p.team,
                        age=age, v=v, dr=dr, rr=rr, gap=gap, lo=p.lo, c=c, r=r, whyC=whyC, whyR=whyR, yrs=yrs, tier=tier, band=band(v),
                        q=q, qWhy=qWhy, young=age is not None and age <= YOUNG[p.pos], flag=flag or ''))
    return pd.DataFrame(res)

def value_later(fids, date):
    d, vp = vp_at(date)
    m = {int(r.fp_id): ktc_of(r.ecr_2qb) for r in vp.itertuples() if r.fp_id == r.fp_id}
    return [m.get(f, 0.0) for f in fids], d

def outcomes(df):
    season, week = int(df.season.iloc[0]), int(df.week.iloc[0])
    s = ST[season]
    ros = s[(s.week >= week) & (s.week <= 17)].groupby('player_id').fantasy_points_ppr.agg(['sum', 'count'])
    po = s[(s.week >= 15) & (s.week <= 17)].groupby('player_id').fantasy_points_ppr.agg(['sum', 'count'])
    out = []
    for p in df.itertuples():
        a = ros.loc[p.gsis] if p.gsis in ros.index else None
        b = po.loc[p.gsis] if p.gsis in po.index else None
        tg = team_games(season, p.team, week, 17) or (17 - week + 1)
        tgp = team_games(season, p.team, 15, 17) or 3
        out.append(dict(ros_ptg=(a['sum'] if a is not None else 0) / tg, ros_ppg=(a['sum'] / a['count']) if a is not None and a['count'] else np.nan,
                        po_ptg=(b['sum'] if b is not None else 0) / tgp))
    o = pd.DataFrame(out, index=df.index)
    d0 = pd.Timestamp(df.date.iloc[0])
    v6, d6 = value_later(df.fid, f'{season + 1}-05-20')
    v12, d12 = value_later(df.fid, str((d0 + pd.Timedelta(days=364)).date()))
    o['v6'] = np.array(v6) / df.v.values - 1; o['v12'] = np.array(v12) / df.v.values - 1
    o['d6'], o['d12'] = d6, d12
    return df.join(o)

if __name__ == '__main__':
    frames = []
    for y in SEASONS:
        for w in WEEKS:
            t = tag_snapshot(y, w)
            t = outcomes(t)
            frames.append(t)
            print(y, w, t.date.iloc[0], 'values', t.vdate.iloc[0], 'n', len(t), '6m', t.d6.iloc[0], '12m', t.d12.iloc[0], file=sys.stderr)
    all_ = pd.concat(frames, ignore_index=True)
    all_.to_pickle(f'{BT}/ctags_trim.pkl')
    print(all_.groupby(['c', 'r']).size())
