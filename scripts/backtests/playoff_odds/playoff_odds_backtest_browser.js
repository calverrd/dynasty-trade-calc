/* Brief 22 3a, the version that was actually run (Dec 10 2026): the playoff-odds backtest as one script to paste into the
   browser console on the hub page. It reads the leagues saved in this browser (localStorage dtv_hub_leagues_v2), follows
   each league's previous_league_id chain on Sleeper, and grades every finished season. It prints pooled numbers only:
   no league id, league name or team name, and it stores nothing.
   Same model and limits as playoff_odds_backtest.py (see that file's header): expected score = G / (G + 8) x points per
   game + the rest league average (the Win Now lineup term is left out), pooled weekly spread, the real remaining
   schedule, seeds by wins then points, byes, bracket or re-seeding, median games, two-week rounds. Division quotas are
   NOT modelled. Baseline "records only" = the same simulation with every team scoring the league average.
   Random numbers are not seeded, so the last digit moves from run to run. */
(async () => {
  const API = 'https://api.sleeper.app/v1', N = 3000;
  const get = u => fetch(API + '/' + u).then(r => (r.ok ? r.json() : null)).catch(() => null);
  const gauss = () => { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
  async function loadLeague(lid) {
    const lg = await get('league/' + lid); if (!lg) return null;
    const st = lg.settings || {}, regEnd = (+st.playoff_week_start || 15) - 1;
    const [ros, wb, ...weeks] = await Promise.all([get(`league/${lid}/rosters`), get(`league/${lid}/winners_bracket`), ...Array.from({ length: regEnd }, (_, i) => get(`league/${lid}/matchups/${i + 1}`))]);
    return { prev: lg.previous_league_id, status: lg.status, n: (ros || []).length, regEnd,
      weeks: weeks.map(w => (w || []).map(m => ({ r: +m.roster_id, m: m.matchup_id, p: m.custom_points != null ? +m.custom_points : (m.points != null ? +m.points : null) }))),
      wb: (wb || []).map(m => ({ r: m.r, t1: m.t1, t2: m.t2, w: m.w, p: m.p })), pt: +st.playoff_teams || 6, median: !!st.league_average_match,
      ptype: +st.playoff_round_type || 0, reseed: !!st.playoff_seed_type, div: +st.divisions || 0, rids: (ros || []).map(r => +r.roster_id).sort((a, b) => a - b) };
  }
  function outcome(L) {
    const wb = L.wb; if (!wb.length) return null;
    const isInt = Number.isInteger, inR1 = new Set(), byes = new Set();
    wb.filter(m => m.r === 1).forEach(m => { if (isInt(m.t1)) inR1.add(m.t1); if (isInt(m.t2)) inR1.add(m.t2); });
    wb.filter(m => m.r === 2).forEach(m => [m.t1, m.t2].forEach(t => { if (isInt(t) && !inR1.has(t)) byes.add(t); }));
    const last = Math.max(...wb.map(m => m.r)), fin = wb.filter(m => m.r === last && (m.p === 1 || m.p == null));
    return { made: new Set([...inR1, ...byes]), byes, champ: new Set(fin.length && fin[0].w ? [fin[0].w] : []) };
  }
  const med = v => { v = v.slice().sort((x, y) => x - y); return v.length % 2 ? v[(v.length - 1) / 2] : (v[v.length / 2 - 1] + v[v.length / 2]) / 2; };
  function simulate(L, G, flat) {
    const rids = L.rids, n = rids.length, ix = {}; rids.forEach((r, i) => { ix[r] = i; });
    const scores = rids.map(() => []), w0 = new Float64Array(n), pf0 = new Float64Array(n);
    for (const wk of L.weeks.slice(0, G)) {
      const by = {}, pts = [];
      for (const m of wk) { if (!(m.r in ix) || m.p == null) continue; const i = ix[m.r]; scores[i].push(m.p); pf0[i] += m.p; if (m.m) { (by[m.m] = by[m.m] || []).push([i, m.p]); pts.push([i, m.p]); } }
      for (const pr of Object.values(by)) if (pr.length === 2) { const [[a, pa], [b, pb]] = pr; if (pa > pb) w0[a]++; else if (pb > pa) w0[b]++; else { w0[a] += 0.5; w0[b] += 0.5; } }
      if (L.median && pts.length) { const mid = med(pts.map(x => x[1])); pts.forEach(([i, p]) => { if (p > mid) w0[i]++; }); }
    }
    const allp = scores.flat(), mean = allp.length ? allp.reduce((a, b) => a + b, 0) / allp.length : 110;
    let ss = 0; scores.forEach(s => { if (s.length) { const m = s.reduce((a, b) => a + b, 0) / s.length; s.forEach(x => { ss += (x - m) ** 2; }); } });
    const sd = allp.length > n + 10 ? Math.sqrt(ss / (allp.length - n)) : 22, wp = G / (G + 8);
    const mu = scores.map(s => ((flat || !s.length) ? mean : wp * (s.reduce((a, b) => a + b, 0) / s.length) + (1 - wp) * mean));
    const remaining = L.weeks.slice(G, L.regEnd).map(wk => { const by = {}; wk.forEach(m => { if (m.m && m.r in ix) (by[m.m] = by[m.m] || []).push(ix[m.r]); }); return Object.values(by).filter(p => p.length === 2); });
    const pt = Math.min(n, L.pt); let S = 1; while (S < pt) S *= 2;
    const byes = S - pt, R = Math.round(Math.log2(S)), wpr = Array.from({ length: R }, (_, r) => ((L.ptype === 2 || (L.ptype === 1 && r === R - 1)) ? 2 : 1));
    let order = [1]; while (order.length < S) { const m2 = order.length * 2 + 1; order = order.flatMap(x => [x, m2 - x]); }
    const po = new Float64Array(n), bye = new Float64Array(n), title = new Float64Array(n), w = new Float64Array(n), pf = new Float64Array(n), sc = new Float64Array(n);
    const idx = Array.from({ length: n }, (_, i) => i), seedOf = new Int32Array(n);
    for (let it = 0; it < N; it++) {
      w.set(w0); pf.set(pf0);
      for (const games of remaining) {
        const played = [];
        for (const [a, b] of games) { sc[a] = mu[a] + sd * gauss(); sc[b] = mu[b] + sd * gauss(); pf[a] += sc[a]; pf[b] += sc[b]; if (sc[a] > sc[b]) w[a]++; else w[b]++; played.push(a, b); }
        if (L.median && played.length) { const mid = med(played.map(t => sc[t])); played.forEach(t => { if (sc[t] > mid) w[t]++; }); }
      }
      idx.sort((a, b) => w[b] - w[a] || pf[b] - pf[a]);
      const seeds = idx.slice(0, pt); seedOf.fill(n + 1); seeds.forEach((t, s) => { seedOf[t] = s + 1; po[t]++; });
      for (let s = 0; s < byes; s++) bye[seeds[s]]++;
      const play = (a, b, r) => { let x = 0, y = 0; for (let q = 0; q < wpr[r]; q++) { x += mu[a] + sd * gauss(); y += mu[b] + sd * gauss(); } return x > y || (x === y && seedOf[a] < seedOf[b]) ? a : b; };
      if (L.reseed) {
        let alive = seeds.slice();
        for (let r = 0; r < R; r++) { const free = r === 0 ? alive.slice(0, byes) : [], pool = r === 0 ? alive.slice(byes) : alive, next = free.slice(); for (let a = 0, b = pool.length - 1; a < b; a++, b--) next.push(play(pool[a], pool[b], r)); alive = next.sort((a, b) => seedOf[a] - seedOf[b]); }
        title[alive[0]]++;
      } else {
        let slots = order.map(s => (s <= pt ? seeds[s - 1] : -1));
        for (let r = 0; r < R; r++) { const next = []; for (let q = 0; q < slots.length; q += 2) { const a = slots[q], b = slots[q + 1]; next.push(a < 0 ? b : b < 0 ? a : play(a, b, r)); } slots = next; }
        title[slots[0]]++;
      }
    }
    return { po: Array.from(po, x => x / N), bye: Array.from(bye, x => x / N), title: Array.from(title, x => x / N) };
  }
  let saved = []; try { saved = JSON.parse(localStorage.getItem('dtv_hub_leagues_v2') || '[]'); } catch (e) { saved = []; }
  const all = [];
  for (const l of saved) { let lid = String(l.id), depth = 0; const seen = new Set(); while (lid && lid !== '0' && !seen.has(lid) && depth < 12) { seen.add(lid); const x = await loadLeague(lid); if (!x) break; if (x.status === 'complete') all.push(x); depth++; lid = x.prev; } }
  const rows = [];
  all.forEach((L, li) => { const o = outcome(L); if (!o || L.n < 4 || !o.made.size) return;
    for (let G = 3; G < L.regEnd; G++) for (const flat of [0, 1]) { const s = simulate(L, G, !!flat); L.rids.forEach((r, i) => rows.push([L.regEnd - G, flat, s.po[i], s.bye[i], s.title[i], o.made.has(r) ? 1 : 0, o.byes.has(r) ? 1 : 0, o.champ.has(r) ? 1 : 0, li, L.div ? 1 : 0])); } });
  const brier = (R, p, y) => R.reduce((a, r) => a + (r[p] - r[y]) ** 2, 0) / R.length, out = [`finished league-seasons ${all.length}, team-weeks ${rows.length / 2}`];
  function report(label, R) {
    const mod = R.filter(r => r[1] === 0), base = R.filter(r => r[1] === 1); if (!mod.length) return;
    out.push(`-- ${label}: ${mod.length} team-weeks`);
    [['playoffs', 2, 5], ['bye', 3, 6], ['title', 4, 7]].forEach(([nm, p, y]) => { const bm = brier(mod, p, y), bb = brier(base, p, y), rate = mod.reduce((a, r) => a + r[y], 0) / mod.length, b0 = rate * (1 - rate);
      if (b0 > 0) out.push(`   ${nm}: model ${bm.toFixed(4)} | records only ${bb.toFixed(4)} | base rate ${b0.toFixed(4)} | skill over records only ${(100 * (1 - bm / bb)).toFixed(1)}% | over base rate ${(100 * (1 - bm / b0)).toFixed(1)}%`); });
    [[1, 3], [4, 7], [8, 11]].forEach(([lo, hi]) => { const m = mod.filter(r => r[0] >= lo && r[0] <= hi), b = base.filter(r => r[0] >= lo && r[0] <= hi); if (m.length) out.push(`   playoffs, ${lo}-${hi} games left: model ${brier(m, 2, 5).toFixed(4)} | records only ${brier(b, 2, 5).toFixed(4)} | ${m.length}`); });
    const cal = []; for (let lo = 0; lo < 0.95; lo += 0.2) { const m = mod.filter(r => r[2] >= lo && (r[2] < lo + 0.2 || lo > 0.75)); if (m.length) cal.push(`${Math.round(100 * lo)}-${Math.round(100 * lo) + 20}%: said ${(100 * m.reduce((a, r) => a + r[2], 0) / m.length).toFixed(0)} happened ${(100 * m.reduce((a, r) => a + r[5], 0) / m.length).toFixed(0)} (${m.length})`); }
    out.push('   calibration, playoffs: ' + cal.join(' | '));
    const per = {}; mod.forEach(r => { (per[r[8]] = per[r[8]] || [0, 0])[0] += (r[2] - r[5]) ** 2; }); base.forEach(r => { per[r[8]][1] += (r[2] - r[5]) ** 2; });
    out.push(`   league-seasons where the model beat records only (playoffs): ${Object.values(per).filter(v => v[0] < v[1]).length} of ${Object.keys(per).length}`);
  }
  report('all', rows); report('no divisions', rows.filter(r => r[9] === 0)); report('with divisions (quotas not modelled)', rows.filter(r => r[9] === 1));
  console.log(out.join('\n')); return out;
})();
