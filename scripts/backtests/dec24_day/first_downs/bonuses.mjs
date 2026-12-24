// 2026 Weeks 1-15 (not in the rates' fit): points from the extras alone in the owner's two leagues that score them, projected (before, after) against real
import fs from 'fs'; import vm from 'vm';
const h = fs.readFileSync('/home/claude/fd/index.html', 'utf8'), cut = (a, b) => h.slice(h.indexOf(a), h.indexOf(b, h.indexOf(a)));
const c = vm.createContext({}); vm.runInContext(cut('    function projPts(stats, sc) {', '    const PROJ_QB6 = {') + ';this.off=projOff;this.pts=projPts;this.K=[...XT_KEYS];', c);
const K = new Set(c.K), rd = f => JSON.parse(fs.readFileSync(`/home/claude/raw/sl26/${f}.json`)); const L = JSON.parse(fs.readFileSync('/home/claude/w/lgsc.json'));
for (const i of [0, 3]) { const sc = Object.fromEntries(Object.entries(L[i]).filter(([k, v]) => v && K.has(k))), full = L[i]; const T = {};
  for (let w = 1; w <= 15; w++) { const act = new Map(rd(`stats_2026_${w}`).map(r => [r.player_id, r.stats || {}]));
    for (const r of rd(`projections_2026_${w}`)) { const pos = r.player.position, a = act.get(r.player_id); if (!['QB', 'RB', 'WR', 'TE'].includes(pos) || !(r.stats.pts_ppr >= 8) || !a || !(a.gp || a.off_snp)) continue;
      const t = T[pos] ||= { n: 0, b: 0, a: 0, r: 0, eb: 0, ea: 0 }, real = c.pts(a, full), B = c.pts(r.stats, full), A = c.off(r.stats, full, pos);
      t.n++; t.b += c.pts(r.stats, sc); t.a += c.off(r.stats, sc, pos); t.r += c.pts(a, sc); t.eb += (B - real) ** 2; t.ea += (A - real) ** 2; } }
  console.log('league', i + 1, JSON.stringify(sc)); for (const p of ['QB', 'RB', 'WR', 'TE']) { const t = T[p]; console.log(`  ${p} n ${t.n}: extras a game, Sleeper's own ${(t.b / t.n).toFixed(2)}, ours ${(t.a / t.n).toFixed(2)}, real ${(t.r / t.n).toFixed(2)} | squared error ${(t.eb / t.n).toFixed(2)} -> ${(t.ea / t.n).toFixed(2)}`); } }
