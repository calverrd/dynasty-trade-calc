"""RB and TE prospect models, step 1: raw public files -> rb_inputs.csv, te_inputs.csv (one row per drafted player 1999-2026 plus the upcoming class's board).

    python3 pos_build_inputs.py --raw DIR --repo REPO [--out DIR]

Shares its readers, games-played estimate, schedule ratings, recruiting match and season rules with wr_build_inputs.py. Results are written last, from season_ppg() and outcome(),
and only for classes whose three years are over: best_two (B2S: his best two seasons of Years 1-3 averaged, 7+ games in weeks 1-17, a shorter season = 0; TE catches count 1.5), best_any
(his best season in any year so far, 8+ games) and its year. Nothing here reads a result of the 2024-2026 classes.

Hand-set numbers that aren't in wr_build_inputs.py (all set without NFL results, from the college pool: growth.py)
  RB schedule credit   0.037 a point on yards per team play, 0.013 on receiving; TE 0.030. From backs (553) and receivers (322) who changed schools.
  RB, TE age discount  0.15 a year, in log points. Within-player growth averages 0.10 (RB yards) to 0.15 (RB receiving, TE) a year over four college years.
  floors               0.02 / 0.10 / 0.15: added before each log so a season with none is finite (a few percent of a starter's rate).
  15 touches           a drafted back (TE: a drafted WR or TE with 15 catches) in the same team-season counts as a teammate; weight exp(-(pick-1)/60), as tested for WR.
"""
import argparse, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import wr_build_inputs as B
SOS_YDS, SOS_REC, SOS_TE, AGE = .037, .013, .030, .15
# draft-file name (class) -> college-file name; None = the only name match is a different player
NAMES = {('Beanie Wells', 2009): 'Chris Wells', ('Anthony Dixon', 2010): 'Boobie Dixon', ('LaMichael James', 2012): 'LaMike James', ('Dan Herron', 2012): 'Daniel Herron', ('Terrance Ganaway', 2012): 'Terrance Omar Ganaway',
         ('Matthew Dayes', 2017): 'Matt Dayes', ('Kenneth Gainwell', 2021): 'Kenny Gainwell', ('Brandon Jacobs', 2005): None, ('Isaiah Davis', 2024): None,
         ('Mike Merritt', 2008): 'Michael Merritt', ('Nate Byham', 2010): 'Nate Arthur Byham', ('Mickey Shuler', 2010): 'Mickey Charles Shuler', ('Zach Miller', 2009): None}
z0 = lambda s: s.fillna(0)


def link(C, P, pos):
    q = P[(z0(P.car) + z0(P.rec) > 0) if pos == 'RB' else (z0(P.rec) > 0)].copy(); q['yd'] = z0(q.ryd) + (z0(q.uyd) if pos == 'RB' else 0); q['nk'] = q.name.map(B.norm); by = dict(list(q.groupby('nk'))); out = []
    for r in C.itertuples():
        nm = NAMES.get((r.name, r.yr), r.name); c = by.get(B.norm(nm)) if nm else None
        if c is not None: c = c[(c.season < r.yr) & (c.season >= r.yr - 7)]
        if c is None or not len(c): out.append(np.nan); continue
        z = c.groupby('athlete_id').agg(yd=('yd', 'sum'), last=('season', 'max'), tm=('team', lambda x: list(x))); z['ok'] = [any(B.same_college(r.college, t) for t in q) for q in z.tm]
        out.append(z.sort_values(['ok', 'last', 'yd'], ascending=False).index[0])
    return out


def career(S, yr, birth, hs, pos):
    """college inputs from FBS seasons before the draft year (5+ games, or half the schedule in 2020)"""
    S = S[(S.season < yr) & S.fbs & (S.gp >= np.minimum(B.GAMES, .5 * S.tg))].sort_values('season')
    if not len(S): return {}
    base = dict(seasons_seen=S.season.nunique(), first_season=int(S.season.min()), last_college=S.team.iloc[-1])
    ply, att, cmp = ((S[c] / S.tg * S.gp) for c in ('t_ply', 't_att', 't_cmp'))                              # what his team ran, threw and completed while he played
    rec, ryd, uyd, td = z0(S.rec), z0(S.ryd), z0(S.uyd), z0(S.rtd) + z0(S.utd); d = base | dict(
        rs_best=float((rec / cmp).max()), rs_final=float((rec / cmp).iloc[-1]), ys_best=float((ryd / (S.t_yd / S.tg * S.gp)).max()), ys_final=float((ryd / (S.t_yd / S.tg * S.gp)).iloc[-1]),
        tds_best=float((td / ((S.t_rutd + S.t_retd) / S.tg * S.gp).clip(lower=1)).max()), best_ypg=float(((ryd + uyd) / S.gp).max()), rec_pg=float((rec / S.gp).max()), touches=float((z0(S.car) + rec).sum()))
    g6 = S[S.gp >= 5.5]; d['rs6'] = float((z0(g6.rec) / g6.gp / (g6.t_cmp / g6.tg)).iloc[-1]) if len(g6) else np.nan; d['ys6'] = float((z0(g6.ryd) / g6.gp / (g6.t_yd / g6.tg)).iloc[-1]) if len(g6) else np.nan      # the site's rule: last season with 6+ games
    d['td_pg'] = float(td.sum() / S.gp.sum()); d['wyd_car'] = float(np.log((uyd + 2 * ryd).sum() / ply.sum() + .15) + SOS_YDS * (np.average(S.sos, weights=ply) - 4)) if pos == 'RB' else np.nan
    if pd.isna(hs) and pd.isna(birth): return d | dict(age_unknown=1)
    if pd.isna(hs): hs = int(S.season.min())
    age = np.array([(pd.Timestamp(f'{s}-09-01') - birth).days / 365.25 if pd.notna(birth) else 18.6 + s - hs for s in S.season]); clock = .5 * (age - 18.6) + .5 * (S.season.values - hs); sos = S.sos.values - 4
    a = lambda x, f, s: np.log(x.clip(lower=0) + f).values + s * sos - AGE * clock; ppr = rec + .1 * (ryd + uyd) + 6 * td
    if pos == 'RB': v = dict(rec_adj=a(rec / cmp, .02, SOS_REC), ryd_adj=a(ryd / att, .10, SOS_REC), yds_adj=a((uyd + ryd) / ply, .15, SOS_YDS), wyd_adj=a((uyd + 2 * ryd) / ply, .15, SOS_YDS), pts_adj=a(ppr / ply, .03, SOS_YDS))
    else: v = dict(ryd_adj=a(ryd / att, .10, SOS_TE), pts_adj=a(ppr / att, .035, SOS_TE)); d['ryd_car'] = float(np.log((ryd / att * np.exp(SOS_TE * (S.sos - 4))).sum() / max(yr - hs, len(S)) + .10))     # a year out of high school without a season counts as 0
    return d | {k: float(x.max()) for k, x in v.items()} | dict(breakout_age=float(age[(ryd / (S.t_yd / S.tg * S.gp)).values >= .20].min()) if ((ryd / (S.t_yd / S.tg * S.gp)).values >= .20).any() else 24.0, hs_used=hs)


def recruit_rank(raw, P, last):
    """athlete id -> national recruiting rank of his class (by the service's grade; unrated = the bottom), matched as high_school_class matches the class itself"""
    R = []
    for y in range(2002, last + 1): d = pd.read_parquet(raw.path('', f'cfb_recruits_{y}.parquet'))[['season', 'team_id', 'player_name', 'grade']]; d['hr'] = d.grade.rank(ascending=False, method='min'); R.append(d)
    R = pd.concat(R, ignore_index=True); R['nk'] = R.player_name.map(B.norm); R = R.rename(columns={'season': 'hs'})
    A = P.sort_values('season').groupby('athlete_id').agg(first=('season', 'min'), name=('name', 'last'), t0=('team_id', 'first')).reset_index(); A['nk'] = A.name.map(B.norm); ok = lambda a: a[(a.hs <= a['first']) & (a.hs >= a['first'] - 3)]
    a = ok(A.merge(R[R.team_id.notna()].astype({'team_id': 'int64'}), left_on=['nk', 't0'], right_on=['nk', 'team_id'])).sort_values(['athlete_id', 'hs'], ascending=[True, False]).drop_duplicates('athlete_id')
    b = ok(A[~A.athlete_id.isin(a.athlete_id)].merge(R[['hs', 'nk', 'hr']], on='nk')); b = b[b.groupby('athlete_id').hs.transform('size') == 1]; return pd.concat([a, b]).set_index('athlete_id').hr.fillna(3000).to_dict()


def program(dp, C):
    """draft capital his last college's RBs, WRs and TEs drew in the ten drafts before his: sum of exp(-(pick-1)/60), logged"""
    d = dp[dp.position.isin(['RB', 'WR', 'TE']) & dp.college.notna()].assign(v=lambda x: np.exp(-(x.pick - 1) / 60)); names = {n: B.norm(n) for n in d.college.unique()}; memo, out = {}, []
    for c, t, y in zip(C.college, C.last_college, C.yr):
        if not isinstance(c, str):                                                     # a prospect not drafted yet: the draft file's spelling of his college
            if not isinstance(t, str): out.append(np.nan); continue
            if t not in memo: k = [n for n in names if B.same_college(n, t)]; memo[t] = max(k, key=lambda n: (d.college == n).sum()) if k else None
            c = memo[t]
        out.append(float(np.log(.1 + d[(d.college == c) & (d.season < y) & (d.season >= y - 10)].v.sum())))
    return out


def ppg(raw, last, label, tep):
    """(player, season) -> points a game: 'two' = weeks 1-17 and 7+ games, 'any' = every regular-season week and 8+ games. A shorter season = 0."""
    k = pd.concat([raw.csv(f'{B.NFLV}/stats_player/stats_player_week_{y}.csv', f'nfl_week_{y}.csv', usecols=['player_id', 'season', 'week', 'season_type', 'fantasy_points_ppr', 'receptions']) for y in range(1999, last + 1)])
    k = k[(k.season_type == 'REG') & (k.week <= (17 if label == 'two' else 99))]; k['p'] = z0(k.fantasy_points_ppr) + (.5 * z0(k.receptions) if tep else 0); k = k.groupby(['player_id', 'season']).agg(g=('week', 'nunique'), p=('p', 'sum'))
    return (k.p / k.g).where(k.g >= (7 if label == 'two' else 8), 0.0).to_dict()


def build(pos, raw, P, HS, HR, repo, last_college, last_nfl):
    dp, pl = raw.csv('', 'draft_picks.csv'), raw.csv('', 'players.csv'); pf = pl[pl.pfr_id.notna()].drop_duplicates('pfr_id').set_index('pfr_id'); pg = pl.drop_duplicates('gsis_id').set_index('gsis_id')
    W = dp[(dp.position == pos) & (dp.season >= 1999)].rename(columns={'season': 'yr', 'round': 'rd', 'pfr_player_name': 'name', 'gsis_id': 'gsis', 'pfr_player_id': 'pfr'})[['name', 'yr', 'rd', 'pick', 'college', 'gsis', 'pfr']].sort_values(['yr', 'pick']).reset_index(drop=True)
    W['rank'] = W.groupby('yr').cumcount() + 1; W['gsis'] = W.gsis.fillna(W.pfr.map(pf.gsis_id)); W['birth'] = pd.to_datetime(W.gsis.map(pg.birth_date).fillna(W.pfr.map(pf.birth_date)), errors='coerce')
    # KNOWN FAULT, left as locked (Fable's third review, Dec 22 2026): this finds a player's Combine row by id, and the file has no id for some, so 13 Day 3 backs who ran are flagged no_forty and a few weights come
    # from rosters. Match those rows by name and class before any rebuild. Size of it: looks/combine_ids.txt; plans/EXAM_AMENDMENT.md, Amendment 3.
    cb = raw.csv('', 'combine.csv'); c = cb[cb.pfr_id.notna()].drop_duplicates('pfr_id').set_index('pfr_id')
    W['combine'], W['wt'], W['forty'] = W.pfr.isin(c.index), W.pfr.map(c.wt).fillna(W.gsis.map(pg.weight)).astype(float), W.pfr.map(c.forty).astype(float); W['ht'] = W.pfr.map(c.ht.astype(str).str.extract(r'(\d+)-(\d+)').astype(float).pipe(lambda x: x[0] * 12 + x[1])).fillna(W.gsis.map(pg.height)).astype(float)
    W['no_forty'] = W.forty.isna() * 1.0; C = W[W.yr >= 2005].copy(); PR = P[P.link]; C['aid'] = link(C, PR, pos); by = dict(list(P.groupby('athlete_id')))
    hb = C.birth.dt.year + 18 + (C.birth.dt.month >= 9); hr = C.aid.map(HS); C['hs'] = hr.where(hr.notna() & ((hr - hb).abs().fillna(0) < 2), hb).fillna(hr)
    C = pd.concat([C.reset_index(drop=True), pd.DataFrame([career(by[int(r.aid)], r.yr, r.birth, r.hs, pos) if pd.notna(r.aid) and int(r.aid) in by else {} for r in C.itertuples()])], axis=1)
    C['hs'] = C.hs.fillna(C.hs_used); C['age'] = (pd.to_datetime(C.yr.astype(str) + '-04-28') - C.birth).dt.days / 365.25; C['status'] = np.where(C.yr + 2 <= last_nfl, 'finished', 'drafted')
    # the upcoming class: his consensus-board rank as his pick
    b = json.load(open(os.path.join(repo, 'data', f'{pos.lower()}-board.json'))); Y = int(b['season']); Q = P[(P.season == last_college) & P.fbs].assign(nk=lambda x: x.name.map(B.norm), yd=lambda x: z0(x.ryd) + (z0(x.uyd) if pos == 'RB' else 0)); rows = []
    for r in sorted((r for r in b['players'] if r.get('rank')), key=lambda r: r['rank']):
        z = Q[Q.nk == B.norm(r['name'])].sort_values('yd'); d = dict(name=r['name'], yr=Y, pick=float(r['rank']), rank=int(r['posrank']), status='projected')
        if len(z): d['aid'] = int(z.athlete_id.iloc[-1]); d['hs'] = HS.get(d['aid'], np.nan); d.update(career(by[d['aid']], Y, pd.NaT, d['hs'], pos)); d['hs'] = d['hs'] if pd.notna(d['hs']) else d.get('hs_used')
        else: print(pos, 'no college match:', r['name'])
        rows.append(d)
    C = pd.concat([C, pd.DataFrame(rows)], ignore_index=True); C['seasons'] = np.clip(C.seasons_seen, 2, 5)
    # drafted teammates at his position group, seen in the same team-season with 15+ touches (TE: 15+ catches, WRs and TEs)
    ids = {}
    for p2 in ({'RB': ['RB'], 'TE': ['TE', 'WR']}[pos]):
        if p2 == pos: L = C[C.aid.notna()]
        else: L = dp[(dp.position == p2) & (dp.season >= 2005)].rename(columns={'season': 'yr', 'pfr_player_name': 'name'})[['name', 'yr', 'pick', 'college']]; L['aid'] = B.link(L, P[P.link]); L = L[L.aid.notna()]
        ids.update({int(a): (int(y), float(k)) for a, y, k in zip(L.aid, L.yr, L.pick)})
    G = P[P.athlete_id.isin(ids)]; G = G[(z0(G.rec) + (z0(G.car) if pos == 'RB' else 0)) >= 15]; tm = {k: set(v) for k, v in G.groupby(['season', 'team_id']).athlete_id}; mine = {k: list(zip(v.season, v.team_id)) for k, v in G.groupby('athlete_id')}; m = []
    for a, y in zip(C.aid, C.yr):
        if pd.isna(a): m.append(np.nan); continue
        s = {q for k in mine.get(int(a), []) for q in tm[k] if q != int(a) and ids[q][0] <= y}; m.append(sum(np.exp(-(ids[q][1] - 1) / 60) for q in s))
    C['mates'] = m; C['prog'] = program(dp, C); C['log_hs'] = -np.log(C.aid.map(HR).fillna(3000) + 20); C.loc[C.aid.isna(), 'log_hs'] = np.nan                      # not in the recruiting file = unrated
    C['ed3'] = ((C.yr - C.hs) <= 3).astype(float).where(C.hs.notna()); C['ss'] = C.wt * 200 / C.forty ** 4 if 'forty' in C else np.nan; C = pd.concat([W[W.yr < 2005].assign(status='finished'), C], ignore_index=True)
    # the site's own inputs for this position, as its files have them
    j = json.load(open(os.path.join(repo, 'data', f'predraft-{pos.lower()}.json'))); L = pd.DataFrame([dict(zip(j['fields'], r)) for r in j['rows']]); L['pick'] = L.pk.where(L.pk.notna(), L.bd).astype(float); L = L[L.pick.notna()]
    C = C.merge(L[['yr', 'pick', 'rs', 'ms', 'nf', 'wt', 'ph', 'p2', 'tier']].rename(columns={'rs': 'site_rs', 'ms': 'site_ms', 'nf': 'site_nf', 'wt': 'site_wt', 'ph': 'site_ph', 'p2': 'site_p2', 'tier': 'site_tier'}).drop_duplicates(['yr', 'pick']), on=['yr', 'pick'], how='left'); C['site_rs'] = C.site_rs.astype(float) / 100
    done = (C.yr + 2 <= last_nfl).values; q2, q1 = ppg(raw, last_nfl, 'two', pos == 'TE'), ppg(raw, last_nfl, 'any', pos == 'TE'); C['best_two'] = np.where(done, B.outcome(q2, C.gsis, C.yr, 'two'), np.nan)
    peak = [max(((q1.get((g, y), 0.0), -y) for y in range(int(d), last_nfl + 1)), default=(0.0, 0)) for g, d in zip(C.gsis, C.yr)]; C['best_any'] = np.where(done, [c[0] for c in peak], np.nan); C['best_any_year'] = np.where(done & (C.best_any > 0), [-c[1] for c in peak], np.nan)
    return C.drop(columns=['hs_used', 'birth'], errors='ignore')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--raw', default='raw'); ap.add_argument('--repo', default='.'); ap.add_argument('--out', default='.'); ap.add_argument('--pool', default='pool.parquet'); ap.add_argument('--last-college', type=int, default=2026); ap.add_argument('--last-nfl', type=int, default=2025); a = ap.parse_args(); raw = B.Raw(a.raw)
    P = pd.read_parquet(a.pool); fbs = set(P[P.fbs].team_id); P['t_ply'] = P.t_att + P.t_car; P['link'] = (P.team_id.isin(fbs) | (P.tg > 1)) & P.team.notna() & ~P.team.astype(str).str.contains(r'All-Star|^National$|^American$')
    HS = B.high_school_class(P[P.team_id.isin(fbs) | (P.tg > 1)], B.recruits(raw, a.last_college))
    HR = recruit_rank(raw, P[P.team_id.isin(fbs) | (P.tg > 1)], a.last_college)
    for pos in ('RB', 'TE'):
        C = build(pos, raw, P, HS, HR, a.repo, a.last_college, a.last_nfl); f = os.path.join(a.out, f'{pos.lower()}_inputs.csv'); num = C.select_dtypes('number').columns; C[num] = C[num].round(4); C.to_csv(f, index=False)
        print(f'wrote {f}: {len(C)} rows', C.status.value_counts().to_dict(), f"| FBS seasons found, drafted 2005 on: {C[(C.yr >= 2005) & (C.status != 'projected')].seasons_seen.notna().mean():.1%}")


if __name__ == '__main__': main()
