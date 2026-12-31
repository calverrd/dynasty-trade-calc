"""QB prospect model, step 1 -> qb_inputs.csv. Target (owner, Dec 18 2026): his best single season of Years 1-3, 8+ games, PPR with 6-point passing touchdowns, not B2S, so a year on the bench doesn't count against him.
College inputs from FBS seasons with 5+ games: rush_share = final-season share of team rushing yards with sacks taken out (the site's file; classes it lacks use its own estimate, 0.795 x the sacks-in share + 0.079);
pass_eff = adjusted yards per attempt (yards + 20 x TD - 45 x INT) / attempts in his best and final season, credited 0.10 a point of schedule; starts = games with 15+ attempts; plus age, seasons, size, recruiting rank."""
import argparse, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import wr_build_inputs as B, pos_build_inputs as R, seasons
z0 = R.z0


def ppg(raw, last):
    k = pd.concat([raw.csv('', f'nfl_week_{y}.csv', usecols=['player_id', 'season', 'week', 'season_type', 'fantasy_points_ppr', 'passing_tds']) for y in range(1999, last + 1)]); k = k[k.season_type == 'REG']; k['p'] = z0(k.fantasy_points_ppr) + 2 * z0(k.passing_tds)
    k = k.groupby(['player_id', 'season']).agg(g=('week', 'nunique'), p=('p', 'sum')); return (k.p / k.g).where(k.g >= 8, 0.0).to_dict()


def career(S, yr, birth, hs):
    S = S[(S.season < yr) & S.fbs & (S.gp >= np.minimum(B.GAMES, .5 * S.tg)) & (z0(S.patt) + z0(S.car) > 0)].sort_values('season')
    if not len(S): return {}
    d = dict(seasons_seen=S.season.nunique(), last_college=S.team.iloc[-1], starts=float(z0(S.starts).sum())); g6 = S[S.g >= 6]; Q = S[z0(S.patt) >= 100]
    if len(g6): f = g6.iloc[-1]; d['share_in'] = float((np.nan_to_num(f.uyd) / f.gp) / (f.t_ruyd / f.tg)) if f.t_ruyd > 0 else np.nan; d['rush_pg'] = float(np.nan_to_num(f.uyd) / f.gp)
    if len(Q):
        a = (Q.pyd + 20 * Q.ptd - 45 * Q.pint) / Q.patt + .10 * (Q.sos - 4); d.update(aya_best=float(a.max()), aya_final=float(a.iloc[-1]), cmp_final=float((Q.cmp / Q.patt).iloc[-1]), td_final=float((Q.ptd / Q.patt).iloc[-1]), int_final=float((Q.pint / Q.patt).iloc[-1]), att_pg=float((Q.patt / Q.gp).max()))
    if pd.isna(hs): hs = int(S.season.min())
    return d | dict(hs_used=hs)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--raw', default='raw'); ap.add_argument('--repo', default='.'); ap.add_argument('--out', default='.'); ap.add_argument('--pool', default='pool.parquet'); a = ap.parse_args(); raw = B.Raw(a.raw); last_nfl, last_col = seasons.DONE, seasons.NOW
    P = pd.read_parquet(a.pool); fbs = set(P[P.fbs].team_id); P['link'] = (P.team_id.isin(fbs) | (P.tg > 1)) & P.team.notna() & ~P.team.astype(str).str.contains(r'All-Star|^National$|^American$'); R0 = P[P.team_id.isin(fbs) | (P.tg > 1)]; HS, HR = B.high_school_class(R0, B.recruits(raw, last_col)), R.recruit_rank(raw, R0, last_col)
    dp, pl = raw.csv('', 'draft_picks.csv'), raw.csv('', 'players.csv'); pf = pl[pl.pfr_id.notna()].drop_duplicates('pfr_id').set_index('pfr_id'); pg = pl.drop_duplicates('gsis_id').set_index('gsis_id')
    W = dp[(dp.position == 'QB') & (dp.season >= 1999)].rename(columns={'season': 'yr', 'round': 'rd', 'pfr_player_name': 'name', 'gsis_id': 'gsis', 'pfr_player_id': 'pfr'})[['name', 'yr', 'rd', 'pick', 'college', 'gsis', 'pfr']].sort_values(['yr', 'pick']).reset_index(drop=True)
    W['rank'] = W.groupby('yr').cumcount() + 1; W['gsis'] = W.gsis.fillna(W.pfr.map(pf.gsis_id)); W['birth'] = pd.to_datetime(W.gsis.map(pg.birth_date).fillna(W.pfr.map(pf.birth_date)), errors='coerce'); W['birth'] = [pd.Timestamp(B.mended.BIRTHDAYS.get(q, b)) for q, b in zip(zip(W.name, W.yr), W.birth)]; cb = raw.csv('', 'combine.csv'); c = cb[cb.pfr_id.notna()].drop_duplicates('pfr_id').set_index('pfr_id')
    W['wt'] = W.pfr.map(c.wt).fillna(W.gsis.map(pg.weight)).astype(float); W['ht'] = W.pfr.map(c.ht.astype(str).str.extract(r'(\d+)-(\d+)').astype(float).pipe(lambda x: x[0] * 12 + x[1])).fillna(W.gsis.map(pg.height)).astype(float); W['forty'] = W.pfr.map(c.forty).astype(float)
    C = W[W.yr >= 2005].copy(); q = P[P.link & (z0(P.patt) > 0)].copy(); q['nk'] = q.name.map(B.norm); by = dict(list(q.groupby('nk'))); out = []
    for r in C.itertuples():
        x = by.get(B.norm(r.name)); x = None if x is None else x[(x.season < r.yr) & (x.season >= r.yr - 7)]
        if x is None or not len(x): out.append(np.nan); continue
        z = x.groupby('athlete_id').agg(yd=('pyd', 'sum'), last=('season', 'max'), tm=('team', lambda v: list(v))); z['ok'] = [any(B.same_college(r.college, t) for t in v) for v in z.tm]; out.append(z.sort_values(['ok', 'last', 'yd'], ascending=False).index[0])
    C['aid'] = out; bi = dict(list(P.groupby('athlete_id'))); hb = C.birth.dt.year + 18 + (C.birth.dt.month >= 9); hr = C.aid.map(HS); C['hs'] = hr.where(hr.notna() & ((hr - hb).abs().fillna(0) < 2), hb).fillna(hr)
    C = pd.concat([C.reset_index(drop=True), pd.DataFrame([career(bi[int(r.aid)], r.yr, r.birth, r.hs) if pd.notna(r.aid) and int(r.aid) in bi else {} for r in C.itertuples()])], axis=1); C['age'] = (pd.to_datetime(C.yr.astype(str) + '-04-28') - C.birth).dt.days / 365.25; C['status'] = np.where(C.yr <= min(last_nfl - 2, seasons.THREE), 'finished', 'drafted')
    b = json.load(open(os.path.join(a.repo, 'data', 'qb-board.json'))); Y = int(b['season']); Q = P[(P.season == last_col) & P.fbs & (z0(P.patt) > 0)].assign(nk=lambda x: x.name.map(B.norm)); rows = []
    for r in sorted((r for r in b['players'] if r.get('rank')), key=lambda r: r['rank']):
        z = Q[Q.nk == B.norm(r['name'])].sort_values('pyd'); d = dict(name=r['name'], yr=Y, pick=float(r['rank']), rank=int(r['posrank']), status='projected')
        if len(z): d['aid'] = int(z.athlete_id.iloc[-1]); d['hs'] = HS.get(d['aid'], np.nan); d.update(career(bi[d['aid']], Y, pd.NaT, d['hs']))
        else: print('QB no college match:', r['name'])
        rows.append(d)
    C = pd.concat([W[W.yr < 2005].assign(status='finished'), C, pd.DataFrame(rows)], ignore_index=True); C['hs'] = C.hs.fillna(C.hs_used); C['seasons'] = np.clip(C.seasons_seen, 2, 5); C['ed3'] = ((C.yr - C.hs) <= 3).astype(float).where(C.hs.notna()); C['log_hs'] = -np.log(C.aid.map(HR).fillna(3000) + 20); C.loc[C.aid.isna(), 'log_hs'] = np.nan; C['log_starts'] = np.log(C.starts + 5)
    j = json.load(open(os.path.join(a.repo, 'data', 'predraft-qb.json'))); L = pd.DataFrame([dict(zip(j['fields'], r)) for r in j['rows']]); L['pick'] = L.pk.where(L.pk.notna(), L.bd).astype(float); L = L[L.pick.notna()]
    C = C.merge(L[['yr', 'pick', 'cs', 'ph', 'p2', 'tier']].rename(columns={'cs': 'site_cs', 'ph': 'site_ph', 'p2': 'site_p2', 'tier': 'site_tier'}).drop_duplicates(['yr', 'pick']), on=['yr', 'pick'], how='left'); C['site_cs'] = C.site_cs.astype(float) / 100; C['rush_share'] = C.site_cs.where(C.site_cs.notna() | (C.yr >= 2011), .795 * C.share_in + .079)
    done = (C.yr <= min(last_nfl - 2, seasons.THREE)).values; q1 = ppg(raw, last_nfl); C['best_two'] = np.where(done, B.outcome(q1, C.gsis, C.yr, 'one'), np.nan)          # the column every script grades on; for QBs it holds his best single season of Years 1-3
    peak = [max(((q1.get((g, y), 0.0), -y) for y in range(int(d), last_nfl + 1)), default=(0.0, 0)) for g, d in zip(C.gsis, C.yr)]; C['best_any'] = np.where(done, [x[0] for x in peak], np.nan); C['best_any_year'] = np.where(done & (C.best_any > 0), [-x[1] for x in peak], np.nan)
    C = C.drop(columns=['hs_used', 'birth']); n = C.select_dtypes('number').columns; C[n] = C[n].round(4); C.to_csv(os.path.join(a.out, 'qb_inputs.csv'), index=False); print('wrote qb_inputs.csv:', len(C), 'rows', C.status.value_counts().to_dict())


if __name__ == '__main__': main()
