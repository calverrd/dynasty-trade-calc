// The redraft and keeper pages in their folder (redraft/), served as the web address serves them: the whole repo from its root. Their own checks (redraft/tests) serve the folder as if it were a
// site by itself; this one looks at the seam between the two.
//   F. the files: nothing both sites need has a second copy in redraft/data, no workflow file lies where GitHub would never read it, and redraft/where.mjs and scripts/onesite/move_in.py name the
//      same shared files
//   R. every tab at 1280 px, on a made-up league at a Saturday of Week 16: whatever the pages ask this site for is there, comes from redraft/ or data/ and nowhere else, and the shared files come from data/
// No network. Usage: node tests/site/check_redraft.mjs [repo root]   SELFTEST=1: the same with five things broken on purpose, one at a time. Env: PW_MODULE, CHROME_PATH
import http from 'node:http'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const ROOT = path.resolve(process.argv[2] || '.'), BOX = 'redraft', { chromium } = await import(process.env.PW_MODULE || 'playwright');
const sleep = ms => new Promise(r => setTimeout(r, ms)), walk = d => (fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).flatMap(e => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)])) : []);
const WANT = ['proj', 'lines', 'venues', 'weather-effect', 'sleeper-names', 'depth-chart'].map(x => `data/${x}.json`);      // asked for on some tab, every time; a finished season (data/stats) besides

/** the files' faults */
async function files(root) {
  const { SHARED } = await import(pathToFileURL(path.join(root, BOX, 'where.mjs'))), out = [], rel = d => walk(path.join(root, d)).map(f => path.relative(path.join(root, d === 'data' ? '' : BOX), f).split(path.sep).join('/'));
  const now = JSON.parse(fs.readFileSync(path.join(root, BOX, 'data/stats/index.json'), 'utf8')).current, own = rel(`${BOX}/data`);
  for (const f of own) if (SHARED.test(f) && f !== `data/stats/${now}.json`) out.push(`${BOX}/${f} is a second copy of ${f}`);
  if (fs.existsSync(path.join(root, BOX, '.github'))) out.push(`${BOX}/.github: GitHub reads workflows only at the top of the repo`);
  for (const f of [...WANT, `data/stats/${now - 1}.json`]) if (!fs.existsSync(path.join(root, f))) out.push(`${f} isn't here`);
  const py = fs.readFileSync(path.join(root, 'scripts/onesite/move_in.py'), 'utf8').match(/^SHARED = re\.compile\(r"(.+?)"\)/m), PY = py && new RegExp(py[1]);
  if (!PY) out.push("move_in.py's list of shared files can't be read"); else for (const f of new Set([...own, ...rel('data')])) if (PY.test(f) ? !SHARED.test(f) : SHARED.test(f) && !/^data\/stats\/\d{4}\.json$/.test(f)) out.push(`${f}: move_in.py and where.mjs don't agree`);
  return out;
}

/** what the pages ask for: {path: status} and the page's own errors */
async function asked(root, browser) {
  const { buildSeason, forecast, LEAGUE_ID } = await import(pathToFileURL(path.join(ROOT, BOX, 'tests/site/moments.mjs'))), S = buildSeason(path.join(root, BOX), path.join(ROOT, BOX), { now: '2026-12-26T18:00Z' }), got = {}, errs = [], tabs = [];
  const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css' };
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(root, u.endsWith('/') ? `${u}index.html` : u); if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { got[u] = 404; r.writeHead(404); return r.end(); } got[u] ??= 200; r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const BASE = `http://127.0.0.1:${srv.address().port}/${BOX}/`, ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, timezoneId: 'America/Chicago', locale: 'en-US' }), page = await ctx.newPage();
  await page.clock.setFixedTime(new Date(S.now)); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  const js = (route, o) => route.fulfill({ body: JSON.stringify(o), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, route => { const url = route.request().url(), u = new URL(url), p = decodeURIComponent(u.pathname);
    if (u.hostname === '127.0.0.1') { const at = p.startsWith(`/${BOX}/`) ? p.slice(BOX.length + 2) : p.slice(1), there = fs.existsSync(path.join(root, p)), o = there && /^data\//.test(at) ? S.file(at, S.now) : undefined; if (o === undefined || o === null) return route.continue(); got[p] ??= 200; return js(route, o); }
    if (u.hostname === 'api.sleeper.com') return js(route, S.projections(url, S.now)); if (u.hostname === 'api.open-meteo.com') return js(route, forecast(url));
    if (u.hostname === 'api.sleeper.app') { if (/^\/schedule\//.test(p)) return js(route, S.schedule(+p.split('/').pop(), S.now)); const b = S.sleeper(S.now)[p.replace('/v1', '')]; return b === undefined ? route.fulfill({ status: 404, body: '' }) : js(route, b); }
    return route.abort(); });
  await page.goto(`${BASE}#league`); await page.fill('#f-league', LEAGUE_ID); await page.click('form button[type=submit]'); await page.waitForFunction(() => /League synced/.test(document.querySelector('#view')?.textContent || ''), null, { timeout: 15000 }).catch(() => errs.push('the league was not synced'));
  const names = await page.evaluate(() => [...document.querySelectorAll('#tabs a[data-tab]')].map(a => a.dataset.tab)), idle = async () => { let n = -1, same = 0; for (let i = 0; i < 60 && same < 4; i++) { const k = Object.keys(got).length; same = k === n ? same + 1 : 0; n = k; await sleep(120); } };
  const frame = () => page.frames().find(f => /stats\.html/.test(f.url()) && !/view=weather/.test(f.url()));
  for (const t of names) { await page.evaluate(h => { location.hash = h; }, t); await page.waitForFunction(n => document.querySelector(`#tabs a[data-tab="${n}"]`)?.getAttribute('aria-current') === 'page', t, { timeout: 8000 }).catch(() => errs.push(`${t} didn't open`)); await idle();
    if (t === 'stats') for (const s of await frame().evaluate(() => [...document.querySelectorAll('[data-statssub]')].map(b => b.dataset.statssub))) { await frame().evaluate(x => document.querySelector(`[data-statssub="${x}"]`).click(), s); await idle(); }
    if (t === 'stats') { const y = await frame().evaluate(() => { const s = [...document.querySelectorAll('select')].find(x => [...x.options].filter(o => /^20\d\d$/.test(o.value)).length > 1); if (!s) return null; s.value = [...s.options].map(o => o.value).filter(v => /^20\d\d$/.test(v)).sort().at(-2); s.dispatchEvent(new Event('change', { bubbles: true })); return s.value; }); if (y) await idle(); tabs.push(`season ${y}`); }
    tabs.push(t); }
  await ctx.close(); srv.close(); S.clean(); return { got, errs, tabs };
}
const requests = ({ got, errs }) => { const out = errs.map(e => `on the page: ${e}`), all = Object.keys(got).filter(p => p !== '/favicon.ico');
  for (const p of all) { if (got[p] !== 200) out.push(`${p} isn't there`); if (!/^\/(redraft|data)\//.test(p)) out.push(`${p}: neither the folder nor data/`); }
  for (const f of WANT) { if (!all.includes(`/${f}`)) out.push(`${f} was never asked for`); if (all.includes(`/${BOX}/${f}`)) out.push(`${f} was asked for in ${BOX}/`); }
  if (!all.some(p => /^\/data\/stats\/\d{4}\.json$/.test(p))) out.push('no finished season was asked for in data/stats'); return out; };

const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}); let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${c ? '' : ` :: ${JSON.stringify(x).slice(0, 900)}`}`); };
if (!process.env.SELFTEST) {
  const f = await files(ROOT); ok('F. one copy of every file both sites need, the workflows at the top of the repo, one list of shared files', !f.length, f);
  const a = await asked(ROOT, browser), r = requests(a), n = Object.keys(a.got); ok(`R. ${a.tabs.length} views opened, ${n.length} files asked for (${n.filter(p => p.startsWith('/data/')).length} of them in data/): every one is there and in its place`, !r.length && a.tabs.length > 10, r);
} else {
  // a copy of the folder beside links to the rest, one thing broken at a time
  const put = (t, f, a, b) => { const p = path.join(t, f), s = fs.readFileSync(p, 'utf8'); if (!s.includes(a)) throw new Error(`${f} has no ${a}`); fs.writeFileSync(p, s.split(a).join(b)); };
  const BREAKS = [['F', 'a second copy of the projections', t => fs.copyFileSync(path.join(ROOT, 'data/proj.json'), path.join(t, BOX, 'data/proj.json'))], ['F', 'a workflow file inside the folder', t => { fs.mkdirSync(path.join(t, BOX, '.github/workflows'), { recursive: true }); fs.writeFileSync(path.join(t, BOX, '.github/workflows/x.yml'), ''); }],
    ['F', 'a file off the list in where.mjs', t => put(t, `${BOX}/where.mjs`, 'venues|', '')], ['R', "the lines asked for in the folder's own data", t => put(t, `${BOX}/stats.html`, "fetch('../data/lines.json'", "fetch('./data/lines.json'")], ['R', 'a page asking for a file of the dynasty site', t => put(t, `${BOX}/stats.html`, "fetch('../data/lines.json'", "fetch('../depth.json').catch(() => 0), fetch('../data/lines.json'")]];
  for (const [part, name, brk] of BREAKS) { const t = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'redraft-self-'))); fs.symlinkSync(path.join(ROOT, 'data'), path.join(t, 'data')); fs.symlinkSync(path.join(ROOT, 'depth.json'), path.join(t, 'depth.json')); fs.symlinkSync(path.join(ROOT, '.github'), path.join(t, '.github')); fs.mkdirSync(path.join(t, 'scripts')); fs.symlinkSync(path.join(ROOT, 'scripts/onesite'), path.join(t, 'scripts/onesite'));
    fs.cpSync(path.join(ROOT, BOX), path.join(t, BOX), { recursive: true, filter: f => !/node_modules/.test(f) }); brk(t); const f = part === 'F' ? await files(t) : requests(await asked(t, browser)); ok(`the check finds ${name}: ${f[0] || 'nothing'}`, f.length > 0, f); fs.rmSync(t, { recursive: true, force: true }); }
}
await browser.close(); console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
