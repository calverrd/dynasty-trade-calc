// The made-up league at any moment of a season (for check_moments.mjs): the site is loaded with its clock set to `now`, and
// Sleeper, the weekly files and the NFL schedule all answer as they would then. Real NFL schedule (fixtures/sched-2026.json),
// made-up league (fixture.mjs), made-up points. No network.
import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';
const ALIAS = { LAR: 'LA' }, H = 36e5;
// kickoff in UTC: Sunday games split 1 p.m. / 4 p.m. / night Eastern (the file has dates only), other days at night, Saturday from 4:30
function kickoffs(ROOT, shift = 0) {
  const g = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/sched-2026.json'), 'utf8')).g.map(x => ({ week: x[0], date: x[1], away: x[2], home: x[3] }));
  const day = {}; g.forEach(x => { (day[x.date] = day[x.date] || []).push(x); });
  Object.entries(day).forEach(([d, L]) => { const wd = new Date(d + 'T12:00Z').getUTCDay(), base = Date.parse(d + 'T05:00Z') + shift * 864e5;   // Eastern midnight (standard time)
    L.forEach((x, i) => { x.ko = base + H * (wd === 0 ? (i === L.length - 1 ? 20.33 : i < L.length * 0.65 ? 13 : 16.25) : wd === 6 ? (i ? 20.25 : 16.5) : 20.25); x.date = new Date(Date.parse(d + 'T12:00Z') + shift * 864e5).toISOString().slice(0, 10); }); });
  return g;
}
const hash = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 2 ** 32; };
// (Dec 23) the forecast service (api.open-meteo.com), as it answers the Weather tab: one place by itself, several as a list. A place and an hour always get the same made-up weather: colder
// the farther from the equator, now and then wind, rain or snow. sky(lat, lon, ms) changes any part of an hour: { t °F, w mph, g gust, p chance %, mm, sn cm of snow, c sky code }
const FC = { temperature_2m: 't', wind_speed_10m: 'w', wind_gusts_10m: 'g', precipitation_probability: 'p', precipitation: 'mm', snowfall: 'sn', weather_code: 'c' };
export function forecast(url, sky = () => ({})) {
  const q = new URL(url).searchParams, la = q.get('latitude').split(',').map(Number), lo = q.get('longitude').split(',').map(Number), time = [], r1 = x => Math.round(x * 10) / 10; for (let t = Date.parse(`${q.get('start_date')}T00:00Z`); t <= Date.parse(`${q.get('end_date')}T23:00Z`); t += H) time.push(t);
  const one = (a, o, t) => { const d = `${a}|${o}|${Math.floor(t / 864e5)}`, T = r1(100 - 1.6 * Math.abs(a) + 24 * (hash(d + 't') - 0.5)), w = r1(3 + 22 * hash(d + 'w') ** 2), wet = hash(d + 'r') > 0.6, mm = wet ? r1(3 * hash(`${d}${t}`)) : 0; return { t: T, w, g: r1(w * 1.7), p: wet ? 60 : 5, mm, sn: T <= 34 ? r1(mm * 0.9) : 0, c: wet ? (T <= 34 ? 73 : 63) : 2, ...sky(a, o, t) }; };
  const L = la.map((a, i) => { const v = time.map(t => one(a, lo[i], t)); return { latitude: a, longitude: lo[i], hourly: { time: time.map(t => new Date(t).toISOString().slice(0, 16)), ...Object.fromEntries(q.get('hourly').split(',').map(k => [k, v.map(z => z[FC[k]])])) } }; }); return L.length === 1 ? L[0] : L;
}
// M: { now (ISO), week, type: regular / post / off / pre, season, field (playoff teams), fresh (a new league year), pws (first
//   playoff week, 15), reseed / twoWeek (Sleeper's playoff settings), div (4 divisions), kdef (a kicker and a D/ST start),
//   hurt (a starter in a game being played goes Out), tie (the 4 v 5 seeds' game ends level, not yet settled by Sleeper; 'settled': Sleeper has it for the lower seed, as after a commissioner's change),
//   consol (the losers bracket is a Consolation, playoff_type 1: winners go on; else a Toilet Bowl, where Sleeper sends the lower score on),
//   blank (Dec 22: the day or two after a round before Sleeper settles it: no results, the next round's teams blank unless they had a bye, nobody's opponent posted) }
export function buildMoment(ROOT, M) {
  const now = Date.parse(M.now), season = M.season || 2026, shift = season === 2026 ? 0 : 364, KO = kickoffs(ROOT, shift);
  const st = g => (now >= g.ko + 3.2 * H ? 'complete' : now >= g.ko ? 'in_game' : 'pre_game');
  const names = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/sleeper-names.json'), 'utf8')).p, proj0 = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/proj.json'), 'utf8'));
  const gameOf = (w, tm) => KO.find(g => g.week === w && (g.home === tm || g.away === tm)), tmOf = id => (names[id] || [])[2] || (/^[A-Z]{2,3}$/.test(id) ? id : '');
  const { L, body } = buildLeague(ROOT), n = 12, field = M.field || 6, regEnd = (M.pws || 15) - 1, league = body[`/league/${L}`], rosters = body[`/league/${L}/rosters`];
  // one player's points in week w as of now (a deterministic draw around his projection)
  const full = (id, w) => Math.round(100 * Math.max(0, ((proj0.p[id] || [6])[0]) * (0.3 + 1.4 * hash(`${id}|${w}`)))) / 100;
  const pts = (id, w) => { const g = gameOf(w, tmOf(id)); if (!g) return 0; const s = st(g); return s === 'complete' ? full(id, w) : s === 'in_game' ? Math.round(100 * full(id, w) * (now - g.ko) / (3.2 * H)) / 100 : 0; };
  // lineups: legal ones (the fixture's own starters are just the 9 most valuable), best projection first
  const OK = [['QB'], ['RB'], ['RB'], ['WR'], ['WR'], ['TE'], ['RB', 'WR', 'TE'], ['RB', 'WR', 'TE'], ['QB', 'RB', 'WR', 'TE']], ph = id => (proj0.p[id] || [0])[0];
  rosters.forEach(r => { const used = new Set(), L0 = r.players.slice().sort((a, b) => ph(b) - ph(a)); r.starters = OK.map(ps => { const id = L0.find(x => !used.has(x) && ps.includes((names[x] || [])[1])) || '0'; used.add(id); return id; }); });
  if (M.kdef) {   // one kicker and one D/ST a team, both starting
    const tms = [...new Set(KO.flatMap(g => [g.home, g.away]))].sort(), kOf = tm => Object.keys(names).find(id => names[id][1] === 'K' && names[id][2] === tm), ks = tms.map(kOf).filter(Boolean), pos0 = league.roster_positions;
    rosters.forEach((r, i) => { const k = ks[i], d = tms[tms.length - 1 - i]; r.players = [...r.players, k, d]; r.starters = [...r.starters, k, d]; });
    league.roster_positions = [...pos0.filter(x => !/^(BN|IR|TAXI)$/.test(x)), 'K', 'DEF', ...pos0.filter(x => /^(BN|IR|TAXI)$/.test(x))];
    Object.assign(league.scoring_settings, { fgm_0_19: 3, fgm_20_29: 3, fgm_30_39: 3, fgm_40_49: 4, fgm_50p: 5, xpm: 1, sack: 1, int: 2, fum_rec: 2, def_td: 6, safe: 2, pts_allow_0: 10, pts_allow_1_6: 7, pts_allow_7_13: 4, pts_allow_14_20: 1, pts_allow_28_34: -1, pts_allow_35p: -4 });
  }
  // roster 1 (you) starts a weak RB and WR, so the lineup check has work to do
  const mk = (rid, mid, w) => { const r = rosters[rid - 1], sp = r.starters.map(id => pts(id, w)), pp = {}; r.players.forEach(id => { pp[id] = pts(id, w); });
    return { roster_id: rid, matchup_id: mid, starters: r.starters, players: r.players, starters_points: sp, players_points: pp, points: Math.round(100 * sp.reduce((a, b) => a + b, 0)) / 100 }; };
  { const r = rosters[0], pos = id => (names[id] || [])[1], used = new Set(r.starters);
    r.starters = r.starters.map((id, i) => { if (i !== 1 && i !== 3) return id; const alt = r.players.filter(x => !used.has(x) && pos(x) === pos(id) && proj0.p[x]).sort((a, b) => proj0.p[a][0] - proj0.p[b][0])[0]; if (!alt) return id; used.add(alt); return alt; }); }
  // records from finished weeks
  const rec = Array.from({ length: n }, () => ({ w: 0, l: 0, pf: 0 })), lastReg = M.fresh ? 0 : Math.min(regEnd, M.type === 'regular' ? M.week - 1 : regEnd);
  for (let w = 1; w <= 18; w++) {
    const src = body[`/league/${L}/matchups/${((w - 1) % 13) + 1}`] || [];
    if (w > regEnd) continue;
    const rows = M.noSched ? [] : src.map(x => (M.fresh && M.week < w ? { ...mk(x.roster_id, x.matchup_id, w) } : mk(x.roster_id, x.matchup_id, w)));
    body[`/league/${L}/wk/${w}`] = rows;
    if (w <= lastReg) { const by = {}; rows.forEach(x => { (by[x.matchup_id] = by[x.matchup_id] || []).push(x); }); Object.values(by).forEach(([a, b]) => { const A = rec[a.roster_id - 1], B = rec[b.roster_id - 1]; A.pf += a.points; B.pf += b.points; if (a.points >= b.points) { A.w++; B.l++; } else { B.w++; A.l++; } }); }
  }
  const order = rec.map((r, i) => i + 1).sort((a, b) => rec[b - 1].w - rec[a - 1].w || rec[b - 1].pf - rec[a - 1].pf);
  rosters.forEach((r, i) => { r.settings = { wins: rec[i].w, losses: rec[i].l, ties: 0, fpts: Math.floor(rec[i].pf), fpts_decimal: 0, ppts: Math.floor(rec[i].pf * 1.12), ppts_decimal: 0, ...(M.div ? { division: (i % 4) + 1 } : {}) }; });
  // brackets in Sleeper's shape (its placement games in round 2 of an 8-team field carry no p)
  const wb = [], lb = [], seed = i => order[i - 1], e = (r, m, t1, t2, x = {}) => ({ r, m, t1, t2, w: null, l: null, ...x });
  if (!M.fresh) {
    if (field === 8) { wb.push(e(1, 1, seed(1), seed(8)), e(1, 2, seed(4), seed(5)), e(1, 3, seed(2), seed(7)), e(1, 4, seed(3), seed(6)), e(2, 5, null, null, { t1_from: { w: 1 }, t2_from: { w: 2 } }), e(2, 6, null, null, { t1_from: { w: 3 }, t2_from: { w: 4 } }),
      e(2, 7, null, null, { t1_from: { l: 1 }, t2_from: { l: 2 } }), e(2, 8, null, null, { t1_from: { l: 3 }, t2_from: { l: 4 } }), e(3, 9, null, null, { p: 1, t1_from: { w: 5 }, t2_from: { w: 6 } }), e(3, 10, null, null, { p: 3, t1_from: { l: 5 }, t2_from: { l: 6 } }), e(3, 11, null, null, { p: 5, t1_from: { w: 7 }, t2_from: { w: 8 } }), e(3, 12, null, null, { p: 7, t1_from: { l: 7 }, t2_from: { l: 8 } }));
      lb.push(e(1, 1, seed(9), seed(12)), e(1, 2, seed(10), seed(11)), e(2, 3, null, null, { p: 1, t1_from: { w: 1 }, t2_from: { w: 2 } }), e(2, 4, null, null, { p: 3, t1_from: { l: 1 }, t2_from: { l: 2 } })); }
    else { const six = (B, a) => B.push(e(1, 1, a(4), a(5)), e(1, 2, a(3), a(6)), e(2, 3, a(1), null, { t2_from: { w: 1 } }), e(2, 4, a(2), null, { t2_from: { w: 2 } }), e(2, 5, null, null, { p: 5, t1_from: { l: 1 }, t2_from: { l: 2 } }), e(3, 6, null, null, { p: 1, t1_from: { w: 3 }, t2_from: { w: 4 } }), e(3, 7, null, null, { p: 3, t1_from: { l: 3 }, t2_from: { l: 4 } })); six(wb, seed); six(lb, i => seed(i + 6));
      if (M.reseed) [wb, lb].forEach(B => B.filter(g => g.r === 2).forEach(g => { delete g.t1_from; delete g.t2_from; })); }   // Sleeper leaves a re-seeded league's round 2 blank
  }
  for (let w = regEnd + 1; w <= 18; w++) {
    const r = w - regEnd, rows = [], seen = new Set(); let mid = 0;
    if (M.type !== 'regular' || w <= M.week) [wb, lb].forEach(B => B.filter(g => g.r === r).forEach(g => {
      const res = (f, k) => { if (!f) return; const x = B.find(y => y.m === (f.w || f.l)); if (x && x.w != null) g[k] = f.w ? x.w : x.l; }; res(g.t1_from, 't1'); res(g.t2_from, 't2');
      if (M.reseed && B === wb && r === 2 && g.p == null) g.t2 = B.filter(x => x.r === 1).map(x => x.w).sort((a, b) => order.indexOf(a) - order.indexOf(b))[g.m === 3 ? 1 : 0];   // Sleeper's own pairing: the best seed left meets the worst
      if (g.t1 == null || g.t2 == null) return; mid++; const a = mk(g.t1, mid, w), b = mk(g.t2, mid, w); rows.push(a, b); seen.add(g.t1); seen.add(g.t2);
      if (M.type !== 'regular' || w < M.week) { const aw = (a.points >= b.points) === (B === wb || !!M.consol); g.w = aw ? g.t1 : g.t2; g.l = aw ? g.t2 : g.t1; } }));
    if (r <= 3 && rows.length) order.forEach(rid => { if (!seen.has(rid)) rows.push(mk(rid, null, w)); });
    body[`/league/${L}/wk/${w}`] = rows;
  }
  for (let w = 1; w <= 18; w++) { body[`/league/${L}/matchups/${w}`] = body[`/league/${L}/wk/${w}`] || []; delete body[`/league/${L}/wk/${w}`]; }
  body[`/league/${L}/winners_bracket`] = wb; body[`/league/${L}/losers_bracket`] = lb;
  if (M.blank) { const r = M.week - regEnd;
    [wb, lb].forEach(B => B.forEach(g => { if (g.r === r - 1) g.w = g.l = null; if (g.r >= r) ['t1', 't2'].forEach((k, i) => { if (g[`${k}_from`] || (M.reseed && g.r === 2 && i)) g[k] = null; }); }));
    for (let w = M.week; w <= 18; w++) body[`/league/${L}/matchups/${w}`] = order.map(rid => mk(rid, null, w)); }   // Sleeper has everyone's lineup for the weeks to come, with no opponent
  if (M.tie) { const rs = body[`/league/${L}/matchups/${M.week}`]; [seed(4), seed(5)].forEach(t => { rs.find(x => x.roster_id === t).custom_points = 111.1; }); const g = wb[0]; [g.t1, g.t2] = [seed(5), seed(4)]; if (M.tie === 'settled') { g.w = seed(5); g.l = seed(4); } }
  Object.assign(league, { season: String(season), status: M.fresh ? M.status || 'pre_draft' : M.type === 'regular' && M.week <= 17 ? (M.week > regEnd ? 'post_season' : 'in_season') : 'complete' });   // (Dec 24) post_season from the first playoff week: what Sleeper says, and what the page now asks
  Object.assign(league.settings, { playoff_teams: field, playoff_type: 0, playoff_round_type: M.twoWeek ? 2 : 0, playoff_seed_type: M.reseed ? 1 : 0, playoff_type: M.consol ? 1 : 0, playoff_week_start: regEnd + 1, leg: M.week });
  body['/state/nfl'] = { season: String(M.stateSeason || season), season_type: M.type, week: M.week, display_week: M.week, leg: M.week, league_season: String(season), previous_season: String(season - 1) };
  // the weekly files: week and season moved; a projections run lists the teams still to play at its last build (Sunday 3:57 p.m. Eastern at the latest)
  const pw = M.projWeek != null ? M.projWeek : Math.max(1, Math.min(18, M.type === 'regular' ? M.week : 18)), wkG = KO.filter(g => g.week === pw), sun = Math.max(...wkG.filter(g => new Date(g.date + 'T12:00Z').getUTCDay() === 0).map(g => g.ko)), built = Math.min(now, sun - 4.4 * H);
  const ps = M.projSeason || season, files = {
    'data/proj.json': ({ wx, ...b }) => ({ ...b, season: ps, week: pw, built: new Date(built).toISOString().slice(0, 16) + 'Z', teams: wkG.filter(g => g.ko > built).flatMap(g => [g.home, g.away]).map(t => ALIAS[t] || t).sort() }),   // without the real week's weather (Dec 23): these worlds are other weeks; check_weather.mjs puts a known one in
    'data/streamers.json': b => ({ ...b, season: ps, week: pw, run: new Date(built).toISOString().slice(0, 16) + 'Z', ko: Object.fromEntries(wkG.flatMap(g => [g.home, g.away].map(t => [ALIAS[t] || t, new Date(g.ko).toISOString().slice(0, 16) + 'Z']))) }),
    // the Weather tab's schedule, on this world's kickoffs: the 2026 file as it stood on Dec 23 2026 (the live one becomes the next season's); written by the same runs as proj.json
    'data/venues.json': () => { const v = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/venues-2026.json'), 'utf8')), at = r => KO.find(g => g.week === r[0] && (ALIAS[g.home] || g.home) === r[1]).ko + (ps - season) * 364 * 864e5; return { ...v, season: ps, g: v.g.map(r => [r[0], r[1], r[2], new Date(at(r)).toISOString().slice(0, 16) + 'Z', r[4]]) }; } };
  // season stats as they stood after the last Tuesday refresh
  const thru = M.season && M.season > 2026 ? 18 : M.type === 'regular' ? M.week - 1 : 18;
  files['data/stats/2026.json'] = b => { const o = { ...b, final: thru >= 18 && !!b.final, weeks: Math.min(b.weeks, thru), players: {} };   // (Dec 22) once the real season is over its file says final; at a moment inside it, it isn't
    Object.entries(b.players).forEach(([k, p]) => { const rows = p.rows.filter(r => r[0] <= thru); if (rows.length) o.players[k] = { ...p, rows }; });
    if (Array.isArray(b.k)) o.k = b.k.filter(r => r[0] <= thru); if (b.def && b.def.rows) o.def = { ...b.def, rows: b.def.rows.filter(r => r[0] <= thru) }; return o; };
  // hurt: a starter whose game is being played right now, tagged Out (your opponent's first, else anyone's)
  const hurt = M.hurt ? (() => { const rs = body[`/league/${L}/matchups/${M.week}`], me = rs[0] && rs.find(x => x.roster_id === 1), L1 = [...rs.filter(x => me && x.matchup_id === me.matchup_id && x !== me), ...rs];
    for (const x of L1) { const id = x.matchup_id != null && x.starters.find(i => { const g = gameOf(M.week, tmOf(i)); return g && st(g) === 'in_game' && ph(i) >= 5; }); if (id) return { id, rid: x.roster_id }; } return null; })() : null;
  const sleeperProj = url => { const u = new URL(url), pos = u.searchParams.getAll('position[]'), w = +u.pathname.split('/').pop();
    if (pos.includes('K')) return Object.keys(names).filter(id => names[id][1] === 'K' && gameOf(w, tmOf(id))).map(id => { const g = gameOf(w, tmOf(id)), tm = tmOf(id); return { player_id: id, team: tm, opponent: g.home === tm ? g.away : g.home, stats: { fgm: 1.7, fgm_30_39: 1.7, xpm: 2.2 }, player: { position: 'K', first_name: names[id][0].split(' ')[0], last_name: names[id][0].split(' ').slice(1).join(' '), injury_status: null, team: tm } }; });
    return Object.entries(proj0.p).filter(([id]) => names[id] && pos.includes(names[id][1]) && gameOf(w, tmOf(id))).map(([id, v]) => { const g = gameOf(w, tmOf(id)), tm = tmOf(id);
      return { player_id: id, team: tm, opponent: g.home === tm ? g.away : g.home, stats: { rec_yd: v[0] * 10, pts_ppr: v[0] }, player: { position: names[id][1], first_name: names[id][0].split(' ')[0], last_name: names[id][0].split(' ').slice(1).join(' '), injury_status: hurt && hurt.id === id ? 'Out' : null, team: tm } }; }); };
  const list = K => K.map((g, i) => ({ status: st(g), date: g.date, home: g.home, week: g.week, game_id: String(i), away: g.away }));
  return { L, body, files, sched: list(KO), schedOf: y => (y === 2026 || y === 2027 ? list(y === season ? KO : kickoffs(ROOT, y === 2026 ? 0 : 364)) : []),   // each season asked for gets its own
    sleeperProj, statusOf: (w, tm) => { const g = gameOf(w, tm); return g ? st(g) : ''; }, tmOf, names, order, seed, hurt };
}
// data/rookie-y2.json as the Tuesday after Week 18 writes it (y2_model.py, y2_stage2.py), made up from the committed one: last_done is this season; the
// class whose Year 3 it was is settled (best: his best Year 2 or 3 season of 8+ games; no live fields); a Year 2 man has hit or waits for Year 3
// a class still on the board, as if drafted: every prospect with odds at his projected spot, the others undrafted (the files drop them)
export const drafted = d => { const b = structuredClone(d), at = k => b.fields.indexOf(k); b.current.phase = 'final'; const proj = r => r[at('yr')] === b.current.season && r[at('st')] === 'proj'; b.rows = b.rows.filter(r => !proj(r) || r[at('tier')]);
  b.rows.filter(proj).forEach((r, i) => { const pk = (at('ep') >= 0 && r[at('ep')]) || r[at('bd')] || 200 + i; r[at('st')] = 'final'; r[at('pk')] = Math.round(pk); r[at('rd')] = Math.min(7, Math.ceil(pk / 32)); }); return b; };
export const finishY2 = d => { const b = structuredClone(d), S = b.season; if (b.last_done >= S) return b; b.last_done = S; b.through = 18;
  Object.values(b.pos).forEach(P => P.players.forEach(x => {
    if (x.yr === S - 2) { x.best = Math.max(x.y2 || 0, (x.s2_g || 0) >= 8 ? x.s2_ppg || 0 : 0); x.settled = true; Object.keys(x).filter(k => k.startsWith('s2')).forEach(k => delete x[k]); }
    else if (x.yr === S - 1 && x.s2 != null) { if ((x.s2_g || 0) >= 8 && x.s2_ppg >= P.mark) { x.y2 = x.s2_ppg; x.s2 = 100; x.s2_stage = 'settled'; } else x.s2_stage = 'offseason'; } }));
  return b; };
