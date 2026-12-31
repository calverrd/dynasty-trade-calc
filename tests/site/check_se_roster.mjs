// Schedule Edge Roster column (Dec 18; the owner: "in the schedule edge section you have to click on a player to see who
// owns them ... can we remove that and add a roster column"). Headless Chromium on the made-up league (fixture.mjs), with
// a K and a DEF slot added, at 1280 and 390:
//   1. RB, QB, WR, TE, D/ST and K: every listed player has a roster line, and each line names the fantasy team that the
//      page's own ownership maps say (OWN for valued players, SID_OWNER for D/ST, kickers and starters outside the value
//      pool), FA when nobody has him; at least one row is owned and one is FA (so the check isn't empty)
//   2. 1280: a Roster header at the right end (as on Projections); each name sits level with its roster line (same top,
//      within 1 px)
//   3. failure injection: with no synced league (owners cleared) the Roster column is gone and the old name list is back
// Tailwind: live from the CDN in Actions; offline (OFFLINE=1) pass TW_JS=<a Tailwind browser build> for the layout
// checks, or they are skipped with a note (the classes they measure need Tailwind).
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] [OFFLINE=1 TW_JS=<file>] node tests/site/check_se_roster.mjs [repo root] [--index <page>]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const args = process.argv.slice(2);
const ROOT = path.resolve(args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--index') || '.');
const INDEX = args.includes('--index') ? path.resolve(args[args.indexOf('--index') + 1]) : path.join(ROOT, 'index.html');
const PORT = +(process.env.PORT || 8793), OFFLINE = process.env.OFFLINE === '1', TW = OFFLINE && process.env.TW_JS ? fs.readFileSync(process.env.TW_JS, 'utf8') : null;
const LAYOUT = !OFFLINE || !!TW;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], passes = [], notes = [];
const ok = (name, cond, detail = '') => (cond ? passes.push(name) : fails.push(`${name}${detail ? `  [${detail}]` : ''}`));

const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' || u === '/index.html' ? INDEX : path.join(ROOT, u);
  if (!f.startsWith(ROOT) && f !== INDEX || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let body = fs.readFileSync(f);
  if (f === INDEX) body = body.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'text/plain' }); r.end(body);
}).listen(PORT);

// a schedule from this season's stats file (as check_kdst.mjs): every (week, team, opponent) once; weeks to come: week 1's pairs
const IDX = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/stats/index.json'), 'utf8'));
const SFILE = JSON.parse(fs.readFileSync(path.join(ROOT, `data/stats/${IDX.current}.json`), 'utf8'));
const seen = new Set(), SCHED = [];
Object.values(SFILE.players).forEach(p => (p.rows || []).forEach(r => { const [w, a, b] = r; if (!a || !b) return; const [h, v] = [a, b].sort(), k = `${w}|${h}|${v}`;
  if (!seen.has(k)) { seen.add(k); SCHED.push({ week: w, home: h, away: v, date: '2026-09-10', status: 'complete' }); } }));
const lastW = Math.max(...SCHED.map(g => g.week));
for (let w = lastW + 1; w <= 18; w++) SCHED.filter(g => g.week === 1).forEach(g => SCHED.push({ ...g, week: w, status: 'pre_game' }));

const { L, body: SL } = buildLeague(ROOT);
// (Dec 18, Gemini) a stray "</td></td>" was left in the Team cell when the column moved; browsers drop it silently, so
// the rendered checks below can't see it: check the page source
ok('page source: no doubled closing cell tags (</td></td>)', !/<\/td>\s*<\/td>/.test(fs.readFileSync(INDEX, 'utf8')));
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
async function open(width, before) {
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  const errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg]) => { try {
    localStorage.setItem('dtv_hub_active_league_v2', lg);
    localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
      slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }]));
  } catch (e) { /* */ } }, [L]);
  await page.route(/^https?:\/\/(?!localhost)/, route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFFLINE ? route.fulfill({ body: TW || 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host) && /schedule\/nfl/.test(u.pathname)) return route.fulfill({ body: JSON.stringify(SCHED), contentType: 'application/json' });
    if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return route.fulfill({ status: 500, body: 'x' });
  });
  if (before) await before(page);
  await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 });
  await page.waitForFunction(() => window.__ev('owners.length >= 12 && P.length > 100'), null, { timeout: 60000 });
  return { page, errs };
}
const ev = (page, s) => page.evaluate(s => window.__ev(s), s);

// what each row's roster lines should say, from the page's own maps (not from the rendered column)
const EXPECT = `(pos => { const F = STATS.files[STATS.index.current], nm = o => (o == null ? 'FA' : (T[o] && T[o].n) || o), out = {};
  if (pos === 'DST') { [...document.querySelectorAll('#streamPane [data-sfteam]')].forEach(b => { const tm = b.dataset.sfteam; out[tm] = [nm(SID_OWNER[tm] ?? SID_OWNER[{ LAR: 'LA' }[tm]] ?? null)]; }); return out; }
  if (pos === 'K') { Object.keys(KTEAM.data || {}).forEach(tm => { out[tm] = null; }); return out; }   // kickers: checked line by line below
  const crew = sfCrew(F, pos);
  Object.entries(crew).forEach(([tm, c]) => { const mine = P.map((p, i) => i).filter(i => P[i] && !P[i].pick && P[i].pos === pos && P[i].team && teamKey(P[i].team) === tm && OWN[i] === ME && !c.some(q => q.pid === i));
    out[tm] = c.map(q => (q.pid != null ? nm(OWN[q.pid] ?? null) : q.sid ? nm(SID_OWNER[q.sid] ?? null) : '—')).concat(mine.map(i => nm(ME))); });
  return out; })`;

// (Dec 30, Gemini) opened straight on receivers or tight ends, no other position looked at first: the injury tags' file is asked for, and the list is drawn again once it's in. Everyone in it is made Out here, and it comes only when the list is up
for (const pos of ['WR', 'TE']) {
  let asked = 0, go; const up = new Promise(r => { go = r; }); const { page, errs } = await open(390, p => p.route('**/data/depth-chart.json*', async route => { asked++; const d = await (await route.fetch()).json(), k = d.cols.indexOf('inj');
    Object.values(d.teams).flat().forEach(r => { r[k] = 'Out'; }); await up; await route.fulfill({ body: JSON.stringify(d), contentType: 'application/json' }).catch(() => {}); }));
  const early = asked; await ev(page, `(() => { SF.pos = '${pos}'; STV.sub = 'stream'; SF.preset = 'next4'; SF.open = null; SF.all = true; switchTab('stats'); })()`);
  const outs = `[...document.querySelectorAll('#streamPane [data-player]')].filter(b => /\\bOut\\b/i.test(b.closest('div').innerText)).length`, all = `document.querySelectorAll('#streamPane [data-player]').length`;
  await page.waitForFunction(q => window.__ev(q) > 0, all, { timeout: 20000 }).catch(() => {}); const first = await ev(page, outs); go();
  await page.waitForFunction(q => window.__ev(q) > 10, outs, { timeout: 8000 }).catch(() => {}); const then = await ev(page, outs), n = await ev(page, all);
  ok(`390 ${pos}: opened first, its injury tags come in on their own`, !early && asked === 1 && first < 10 && then > 10, JSON.stringify({ early, asked, first, then, n })); ok(`390 ${pos}: opened first, no page errors`, !errs.length, errs.join(' | ')); await page.close();
}
for (const width of [1280, 390]) {
  const { page, errs } = await open(width);
  await ev(page, `(() => { activeLeague.startSlots = [...new Set([...(activeLeague.startSlots || []), 'K', 'DEF'])]; switchTab('stats'); STV.sub = 'stream'; SF.preset = null; SF.from = 14; SF.to = 17; SF.open = null; SF.all = true; })()`);   // (Dec 31) four weeks, whatever today's week: one week alone is the list by position (check_se_week)
  const seenOwned = { owned: 0, fa: 0 };
  for (const pos of ['RB', 'QB', 'WR', 'TE', 'DST', 'K']) {
    await ev(page, `(() => { SF.pos = '${pos}'; SF.open = null; renderStats(); })()`);
    await page.waitForTimeout(pos === 'RB' ? 3500 : 800);
    const R = await ev(page, `(() => { renderStream(); const pane = document.getElementById('streamPane'), phone = window.innerWidth < 640, exp = ${EXPECT}('${pos}');
      const head = [...pane.querySelectorAll('thead th')].map(t => t.innerText.trim().toUpperCase());
      const rows = phone ? [...pane.querySelectorAll('[data-sfteam]')].map(b => b.closest('.rounded-lg')) : [...pane.querySelectorAll('tbody > tr')].filter(tr => tr.querySelector('[data-sfteam]'));
      const got = rows.map(el => { const tm = el.querySelector('[data-sfteam]').dataset.sfteam;
        if (phone) { const ls = [...el.querySelectorAll('.space-y-0\\\\.5 > div')]; return { tm, names: ls.map(d => d.children[0].innerText.trim()), own: ls.map(d => d.children[1].innerText.trim()), sids: ls.map(d => { const b = d.querySelector('[data-player]'); return b ? b.dataset.player : null; }) }; }
        const td = el.children; const nameEls = [...td[0].querySelectorAll('div.truncate')], ownEls = [...td[td.length - 1].querySelectorAll('div.truncate')];
        return { tm, names: nameEls.map(d => d.innerText.trim()), own: ownEls.map(d => d.innerText.trim()), tops: nameEls.map(d => Math.round(d.getBoundingClientRect().top)), otops: ownEls.map(d => Math.round(d.getBoundingClientRect().top)) }; });
      const kBad = [];
      if (${JSON.stringify(pos)} === 'K') got.forEach(g => g.names.forEach((n, i) => { const kk = ((KTEAM.data && KTEAM.data[g.tm]) || []).find(x => x.name === n);
        const want = !kk ? null : (SID_OWNER[kk.sid] == null ? 'FA' : (T[SID_OWNER[kk.sid]] || {}).n);
        if (want == null || g.own[i] !== want) kBad.push(g.tm + ':' + n + '=' + g.own[i] + '/' + want); }));
      const bad = ${JSON.stringify(pos)} === 'K' ? kBad : got.filter(g => JSON.stringify(g.own) !== JSON.stringify(exp[g.tm] || [])).map(g => g.tm + ' ' + JSON.stringify(g.own) + ' vs ' + JSON.stringify(exp[g.tm]));
      const th = [...pane.querySelectorAll('thead th')], rk = th.find(t => /^RANK$/i.test(t.innerText.trim())), ro = th.find(t => /^ROSTER$/i.test(t.innerText.trim()));
      return { head, n: got.length, lines: got.reduce((a, g) => a + g.own.length, 0), lineMismatch: got.filter(g => g.names.length !== g.own.length && ${JSON.stringify(pos)} !== 'DST').map(g => g.tm),
        bad, owned: got.reduce((a, g) => a + g.own.filter(o => o && o !== 'FA' && o !== '—').length, 0), fa: got.reduce((a, g) => a + g.own.filter(o => o === 'FA').length, 0),
        misalign: phone ? [] : got.filter(g => ${JSON.stringify(pos)} !== 'DST' && g.tops.some((t, i) => Math.abs(t - g.otops[i]) > 1)).map(g => g.tm),
        rankRight: !phone && rk && ro ? th[th.length - 1] === ro && ro.getBoundingClientRect().left >= rk.getBoundingClientRect().right - 1 : null }; })()`);
    seenOwned.owned += R.owned; seenOwned.fa += R.fa;
    ok(`${width} ${pos}: rows have roster lines`, R.n >= 12 && R.lines >= R.n, `${R.n} rows, ${R.lines} lines`);
    ok(`${width} ${pos}: every roster line matches the page's ownership maps`, !R.bad.length, R.bad.slice(0, 4).join(' | '));
    if (pos !== 'DST') ok(`${width} ${pos}: one roster line per listed player`, !R.lineMismatch.length, R.lineMismatch.slice(0, 6).join(','));
    if (width >= 640) {
      ok(`${width} ${pos}: a Roster column header`, R.head.includes('ROSTER'), R.head.join(','));
      if (LAYOUT) {
        ok(`${width} ${pos}: each name sits level with its roster line`, !R.misalign.length, R.misalign.slice(0, 6).join(','));
        ok(`${width} ${pos}: Roster is the last column, at the right end (owner, Dec 18: as on Projections)`, R.rankRight === true);
      }
    }
  }
  // (Dec 18, owner's screenshot: "SEA D/ST is on FrankTheTank." in the drawer) the drawer no longer says who has him
  const D = await ev(page, `(() => { const out = {}; for (const p of ['DST', 'K']) { SF.pos = p; SF.open = null; renderStream();
      const b = [...document.querySelectorAll('#streamPane [data-sfteam]')].find(x => x.offsetParent !== null); b.click();
      out[p] = document.getElementById('streamPane').innerText; SF.open = null; } renderStream(); return out; })()`);
  ok(`${width}: the D/ST drawer no longer says who rosters the D/ST, and still shows its range`, !/D\/ST is (on|available)/.test(D.DST) && /Floor · P20|No D\/ST range|Loading the range/i.test(D.DST), D.DST.slice(0, 200));
  ok(`${width}: the kicker drawer's roster line is gone`, !/\(\w{2,3} K\): /.test(D.K), D.K.slice(0, 200));
  ok(`${width}: some lines are owned and some FA (the comparison isn't empty)`, seenOwned.owned > 5 && seenOwned.fa > 5, JSON.stringify(seenOwned));
  // (Dec 30) everyone named wears the tag the rest of the site has for him, at every position: a receiver or tight end ruled out had none
  const I = await ev(page, `(() => { const F = STATS.files[STATS.index.current], out = {}, was = DC.data.updatedAt; for (const pos of ['QB', 'RB', 'WR', 'TE']) { SF.pos = pos; SF.open = null; renderStream();
      const crew = sfCrew(F, pos), hit = Object.values(crew).map(c => c.find(q => q.pid != null && !q.inj)).find(Boolean), sid = String(P[hit.pid].sid || P[hit.pid].sleeperId), z = Object.values(DC.data.teams).flat().filter(x => x.sid === sid), keep = z.map(x => x.inj);
      const d = DEPTH && Object.values(DEPTH.teams || {}).flat().filter(x => String(x.sid) === sid) || [], keepD = d.map(x => x.inj), row = () => { const b = document.querySelector('#streamPane [data-player="' + hit.pid + '"]'); return b ? b.closest('div').innerText.replace(/\\s+/g, ' ').trim() : 'not on the page'; };
      const r0 = row(); z.forEach(x => { x.inj = 'Out'; }); d.forEach(x => { x.inj = 'Out'; }); DC.data.updatedAt = was + pos; renderStream(); out[pos] = [z.length, r0, row()]; z.forEach((x, i) => { x.inj = keep[i]; }); d.forEach((x, i) => { x.inj = keepD[i]; }); DC.data.updatedAt = was; }
      const wrong = []; ['WR', 'TE'].forEach(pos => { SF.pos = pos; renderStream(); Object.values(sfCrew(F, pos)).flat().forEach(q => { if (q.pid != null && (q.inj || '') !== (injNow(P[q.pid]) || '')) wrong.push(q.name); }); }); out.wrong = wrong; return out; })()`);
  ok(`${width}: a man ruled out wears it beside his name at QB, RB, WR and TE`, ['QB', 'RB', 'WR', 'TE'].every(p => I[p][0] > 0 && !/\bOut\b/i.test(I[p][1]) && /\bOut\b/i.test(I[p][2])) && !I.wrong.length, JSON.stringify(I));
  // 3. failure injection: no synced league
  const N = await ev(page, `(() => { const keep = owners.slice(); owners.length = 0; SF.pos = 'RB'; renderStream(); const pane = document.getElementById('streamPane');
    const r = { head: [...pane.querySelectorAll('thead th')].map(t => t.innerText.trim().toUpperCase()), lines: pane.querySelectorAll('.space-y-0\\\\.5').length, names: !!pane.querySelector('[data-player]') };
    keep.forEach(o => owners.push(o)); renderStream(); return r; })()`);
  ok(`${width}: failure injection: with no synced league the Roster column is gone and the name list is back`, !N.head.includes('ROSTER') && !N.lines && N.names, JSON.stringify(N));
  ok(`${width}: no page errors`, !errs.filter(e => !/tailwind is not defined/.test(e)).length, errs.join(' | '));
  await page.close();
}
if (!LAYOUT) notes.push('layout checks skipped: offline with no TW_JS (they measure Tailwind classes)');

await browser.close(); srv.close();
console.log('## Schedule Edge roster column\n');
passes.forEach(p => console.log('ok   ' + p)); fails.forEach(f => console.log('FAIL ' + f)); notes.forEach(n => console.log('note ' + n));
console.log(`\n${fails.length ? `${fails.length} FAILED` : 'all passed'} (${passes.length} passed)`);
process.exit(fails.length ? 1 : 0);
