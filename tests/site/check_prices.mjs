// The site checks' own prices (prices.mjs, Dec 24 2026, owner): a push is checked on one saved day's, the daily run on the day's own. This checks the switch itself, in a
// small made-up repo where the two disagree on purpose (saved 111, live 999), so a file read from the wrong side shows:
//   A. on saved prices the folder a check is given, the folder it sits in, the one it runs in and a Python helper's all hold the saved ones, for all four price files; on
//      live prices all hold the day's; no setting = saved; a setting that's neither stops; the data check reads the real files either way; nothing is left behind or changed
//   B. a price file the site has and the saved day doesn't (or the other way round), no saved day, two of them: it stops and says so
//   C. `again` after a live run: a check that leans on a price, a broken one, one that fails for two reasons, a slow one, a flaky one, no time left, a run on saved prices
//   D. `save`: today's, a commit's, twice; files from two days, too few players, a stale format: nothing changes
//   E. site-checks.yml: every page check goes through prices.mjs, the two that read the real files don't, the daily run is live with a group of its own, each job's limit
//      is the one its last step reckons with; and the real saved day: the site's own files, one day, read as they should
//   G. the last board before the draft (BOARD): the four draft checks read the site's own files until the class has a real pick, then the saved ones, on either kind of prices; every other check never does; no saved board stops them;
//      `board` refuses once the draft is on; and the real one is there, for the class on the site and built like today's files
// No browser, no network. Usage: node tests/site/check_prices.mjs [repo root]
import fs from 'fs'; import os from 'os'; import path from 'path'; import { spawnSync } from 'child_process'; import { fileURLToPath } from 'url';
import { PRICE_FILES, REAL, STEP_ENV, MARK, BOARD } from './prices.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(process.argv[2] || '.');
let pass = 0, fail = 0; const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 600) : ''}`); };
const T = fs.mkdtempSync(path.join(os.tmpdir(), 'check-prices-')), R = path.join(T, 'repo'), RUN = path.join(T, 'run'), FIX = path.join(R, 'tests/site/fixtures'), put = (f, s) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, typeof s === 'string' ? s : JSON.stringify(s)); };
// one day's price files in a folder, every number in them v
const prices = (dir, day, v, o = {}) => { const at = `${day}T12:00:00.000Z`, fc = { 'fc-sf-ppr1-none.json': { updated: at, numQbs: 2 }, 'fc-1qb-ppr1-none.json': { updated: at, numQbs: 1, ...o.fc } };
  put(`${dir}/ktc.json`, { updatedAt: at, players: Array.from({ length: o.n || 320 }, (_, i) => ({ playerName: `P${i + (o.from || 0)}`, v })) }); ['ktc', 'fc'].forEach(k => put(`${dir}/${k}-history.json`, { updatedAt: at, v, days: { '2026-01-01': {}, [o.hist || day]: {} } }));
  put(`${dir}/data/fc/manifest.json`, { updated: at, files: fc }); Object.keys(fc).forEach(k => put(`${dir}/data/fc/${k}`, { updated: at, v })); };
const cli = (args, env = {}) => { fs.mkdirSync(RUN, { recursive: true }); const e = { ...process.env, RUNNER_TEMP: RUN, TMPDIR: RUN, GITHUB_STEP_SUMMARY: path.join(T, 'summary.md'), GITHUB_ACTIONS: '', ...env }; ['PRICES', 'JOB_START', 'JOB_MINUTES', ...STEP_ENV].forEach(k => { if (!(k in env)) delete e[k]; });
  const r = spawnSync(process.execPath, [path.join(R, 'tests/site/prices.mjs'), ...args], { cwd: R, env: e }); return { code: r.status, out: `${r.stdout}${r.stderr}` }; };
const summary = () => { const f = path.join(T, 'summary.md'), s = fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : ''; fs.rmSync(f, { force: true }); return s; };
const snap = () => { const o = {}; (function walk(d) { fs.readdirSync(d, { withFileTypes: true }).forEach(e => { const f = path.join(d, e.name); if (e.name === '.git') return; if (e.isDirectory()) walk(f); else o[path.relative(R, f)] = fs.readFileSync(f, 'utf8'); }); })(R); return JSON.stringify(Object.entries(o).sort()); };

try {
  prices(R, '2026-01-09', 999); prices(path.join(FIX, 'prices-2026-01-02'), '2026-01-02', 111); put(`${R}/data/other.json`, { v: 5 });
  ['prices.mjs', 'look.mjs'].forEach(f => fs.copyFileSync(path.join(HERE, f), path.join(R, 'tests/site', f)));
  const get = `const g = d => [J(d + '/ktc.json').players[0].v, J(d + '/ktc-history.json').v, J(d + '/fc-history.json').v, J(d + '/data/fc/fc-sf-ppr1-none.json').v].join()`;
  put(`${R}/tests/site/check_reads.mjs`, `import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process'; const J = f => JSON.parse(fs.readFileSync(f, 'utf8')); ${get};
    const py = "import json,os,sys;sys.stdout.write(str(json.load(open('ktc.json'))['players'][0]['v']))";
    console.log(['given ' + g(path.resolve(process.argv.slice(2).find(a => !a.startsWith('-')) || '.')), 'own ' + g(path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..')), 'cwd ' + g(process.cwd()), 'py ' + execFileSync('python3', ['-c', py]), 'other ' + J('data/other.json').v, 'arg ' + process.argv.slice(2)].join(' | '));`);
  const PY = `import json, os, sys\nd = os.path.dirname(os.path.realpath(__file__)) + '/../..'\nprint('py own', json.load(open(d + '/ktc.json'))['players'][0]['v'], 'cwd', json.load(open('ktc.json'))['players'][0]['v'], 'mark', os.path.exists('${MARK}'))\n`;
  put(`${R}/tests/site/check_reads.py`, PY); REAL.forEach(f => put(`${R}/${f}`, PY)); put(`${R}/scripts/lab.mjs`, fs.readFileSync(`${R}/tests/site/check_reads.mjs`, 'utf8').replace("'../..'", "'..'"));

  // A
  const all = v => new RegExp(`given ${v},${v},${v},${v} \\| own ${v},${v},${v},${v} \\| cwd ${v},${v},${v},${v} \\| py ${v} \\| other 5`), before = snap();
  for (const [nm, env, v] of [['saved', { PRICES: 'saved' }, 111], ['no setting', {}, 111], ['live', { PRICES: 'live' }, 999]]) {
    let r = cli(['run', 'check_reads.mjs', '--x'], env); ok(`A ${nm}: every way a check can reach a price file gives ${v}`, r.code === 0 && all(v).test(r.out) && /arg --x/.test(r.out), r.out);
    r = cli(['run', 'check_reads.py'], env); ok(`A ${nm}: and in Python${v === 111 ? ', and the copy is marked as one' : ''}`, r.code === 0 && r.out.includes(`py own ${v} cwd ${v} mark ${v === 111 ? 'True' : 'False'}`), r.out);
    r = cli(['run', 'scripts/lab.mjs'], env); ok(`A ${nm}: and in a lab's script, by its path`, r.code === 0 && all(v).test(r.out), r.out);
    ok(`A ${nm}: the log says which prices`, new RegExp(v === 111 ? 'Prices: saved, Jan 2, 2026' : 'Prices: live, 2026-01-09').test(r.out), r.out);
    REAL.forEach(f => { const x = cli(['run', path.basename(f)], env); ok(`A ${nm}: ${path.basename(f)} reads the real files`, x.out.includes('py own 999 cwd 999 mark False') && /real files/.test(x.out), x.out); });
  }
  { const r = cli(['run', 'check_reads.mjs'], { PRICES: 'Live' }); ok('A a setting that is neither stops before the check', r.code === 2 && /it can be saved or live/.test(r.out) && !/given/.test(r.out), r.out); }
  { const r = cli(['run', 'check_reads.mjs', R], {}); ok('A the repo\'s own folder, given by habit, becomes the copy', r.code === 0 && all(111).test(r.out), r.out); const q = cli(['run', 'check_reads.mjs', T], {}); ok('A another folder is refused', q.code === 2 && !/given/.test(q.out), q.out); }
  ok('A no copy is left behind', !fs.readdirSync(RUN).some(x => /^saved-prices-/.test(x)), fs.readdirSync(RUN)); ok('A no file in the repo changed', snap() === before);
  ok('A which prices, in the Summary: how far behind the saved ones are', (summary(), cli([]), /the saved ones \(Jan 2, 2026\)[\s\S]*7 days behind today's/.test(summary())));
  { put(`${R}/ktc.json`, fs.readFileSync(`${R}/ktc.json`, 'utf8').replace('2026-01-09', '2025-12-30')); cli([]); const m = summary(); prices(R, '2026-01-09', 999); ok('A a site older than the saved day isn\'t called behind', !/behind/.test(m), m); }
  { const f = path.join(T, 'marked'); put(`${f}/${MARK}`, 'x'); const r = spawnSync('python3', [path.join(HERE, 'check_data.py'), f]); ok('A the data check itself refuses a folder with saved prices', r.status === 1 && /real files/.test(String(r.stderr)), String(r.stderr)); }

  // B
  const F2 = `${R}/data/fc/fc-new.json`, S = path.join(FIX, 'prices-2026-01-02'); const stops = (m, re) => { const r = cli(['run', 'check_reads.mjs']); ok(m, r.code === 2 && re.test(r.out) && !/given/.test(r.out), r.out); };
  put(F2, { v: 1 }); stops('B a file the site has and the saved day doesn\'t', /fc-new\.json is not saved.*Save them again/); ok('B live prices don\'t mind', cli(['run', 'check_reads.mjs'], { PRICES: 'live' }).code === 0); fs.rmSync(F2);
  put(`${S}/data/fc/fc-old.json`, { v: 1 }); stops('B a saved file the site no longer has', /fc-old\.json is saved but gone/); fs.rmSync(`${S}/data/fc/fc-old.json`);
  fs.cpSync(S, path.join(FIX, 'prices-2026-01-03'), { recursive: true }); stops('B two saved days', /2 days of saved prices/); fs.rmSync(path.join(FIX, 'prices-2026-01-03'), { recursive: true });
  fs.renameSync(S, `${S}x`); stops('B none', /no saved prices/); fs.renameSync(`${S}x`, S);

  // C
  const chk = (n, body) => put(`${R}/tests/site/check_${n}.mjs`, `import fs from 'fs'; const v = JSON.parse(fs.readFileSync('ktc.json', 'utf8')).players[0].v, F = []; ${body}; F.forEach(f => console.log('FAIL ' + f)); process.exit(F.length ? 1 : 0);`);
  chk('leans', `if (v > 500) F.push('a price :: is ' + v)`); chk('broken', `F.push('always wrong :: ' + v)`); chk('both', `F.push('always wrong'); if (v > 500) F.push('and a price')`); chk('fine', ''); chk('swap', `F.push(v > 500 ? 'a price' : 'something else')`);
  chk('flaky', `const f = ${JSON.stringify(path.join(T, 'flaky'))}; if (v > 500 && !fs.existsSync(f)) { fs.writeFileSync(f, ''); F.push('too slow'); }`); chk('env', `if (v > 500 || process.env.SHARD !== '1/2' || process.env.OFFLINE !== '1') F.push('half ' + process.env.SHARD)`);
  chk('list', `if (v > 500) { console.log('### Failed\\n- **a name**: it is ' + v + '\\n\\n### Passed\\n- another'); process.exit(1); }`); chk('dies', `if (v > 500) throw new Error('no such player')`); chk('lab', `if (v > 500) { console.log('SELFTEST FAILED: a move that moved nothing'); process.exit(1); }`);
  const live = { PRICES: 'live' }, row = (md, n) => (md.split('\n').find(l => l.startsWith(`| ${n}`)) || '');
  for (const [n, e] of [['leans'], ['broken'], ['both'], ['fine'], ['flaky'], ['env', { SHARD: '1/2', OFFLINE: '1' }], ['list'], ['dies'], ['lab'], ['swap']]) { const r = cli(['run', `check_${n}.mjs`], { ...live, ...e }); ok(`C ${n}: the step's own answer stands`, r.code === (n === 'fine' ? 0 : 1), r.out); }
  cli(['run', 'check_leans.mjs'], live); summary(); const a = cli(['again'], live), md = summary();
  ok('C leans on a price: passes on the saved ones, fails twice on the day\'s', /1 failed \| passes \| \*\*Today's prices bring it out \(twice\)/.test(row(md, 'check_leans.mjs')), md); ok('C and it is not called harmless', /or the page has a fault that only these prices show/.test(row(md, 'check_leans.mjs')));
  ok('C broken: not the prices', /1 failed \| 1 failed \| \*\*Not the prices/.test(row(md, 'check_broken.mjs')), md); ok('C two reasons: the one that\'s only today\'s is marked', /2 failed \| 1 failed \| \*\*Not the prices.*1 of the 2 fail/.test(row(md, 'check_both.mjs')) && /- and a price \*\*\(today's prices only\)/.test(md) && /- always wrong\n/.test(md), md);
  ok('C another line fails on the saved ones: not called "not the prices", and both are listed', /1 failed \| 1 failed \| \*\*Not the same failure/.test(row(md, 'check_swap.mjs')) && /- today's prices: a price\n- saved prices: something else\n/.test(md), md);
  ok('C flaky: timing', /passes \| \*\*Timing, not prices/.test(row(md, 'check_flaky.mjs')), md); ok('C the step\'s own settings go with it', /passes/.test(row(md, 'check_env.mjs (half 1/2)')), md); ok('C a Failed list and a crash count too', /- a name\n/.test(md.replace('a name: it is 999', 'a name')) && /passes/.test(row(md, 'check_dies.mjs')) && /stopped without naming a line/.test(md) && /- a move that moved nothing\n/.test(md), md);
  ok('C one that passed isn\'t there, one that failed twice is there once', !md.includes('check_fine') && md.split('\n').filter(l => l.startsWith('| check_leans')).length === 1, md); ok('C it doesn\'t change the run\'s result', a.code === 0);
  ok('C asked again, there is nothing left', /No check that reads prices has failed/.test(cli(['again'], live).out));
  { cli(['run', 'check_leans.mjs'], live); summary(); const t0 = Date.now(), r = cli(['again'], { ...live, JOB_START: String(Math.floor(Date.now() / 1000) - 39 * 60), JOB_MINUTES: '40' }), m = summary(); ok('C no time left: said, not started', /not run \| No time left/.test(row(m, 'check_leans.mjs')) && !/=== check_leans/.test(r.out) && Date.now() - t0 < 5000, m); }
  { cli(['run', 'check_leans.mjs'], live); summary(); cli(['again'], { ...live, JOB_START: String(Math.floor(Date.now() / 1000)), JOB_MINUTES: '40' }); ok('C time enough: run', /passes/.test(row(summary(), 'check_leans.mjs'))); }
  { chk('slow', `const t = Date.now(); while (Date.now() - t < 8000); if (v > 500) F.push('a price')`); cli(['run', 'check_slow.mjs'], live); summary(); cli(['again'], { ...live, JOB_START: String(Math.floor(Date.now() / 1000) - 40 * 60 + 201), JOB_MINUTES: '40' }); const m = summary();
    ok('C time for the saved run only: today\'s prices or timing, not one of them', /passes \| \*\*Today's prices, or timing/.test(row(m, 'check_slow.mjs')), m); }
  { const r = cli(['run', 'check_broken.mjs'], {}); ok('C on saved prices a failure is a failure', r.code === 1); ok('C and there\'s nothing to compare', /not a price move/.test(cli(['again'], {}).out)); }

  // (Dec 29) a red run says why without a login: each failed line is a GitHub note, with its details, only on GitHub and only when a check fails
  put(path.join(R, 'tests/site/check_two_reds.mjs'), "console.log('ok fine'); console.log('FAIL one thing :: [1, 50%]'); console.log('  - FAIL another'); process.exit(1);"); put(path.join(R, 'tests/site/check_silent_red.mjs'), "console.log('last words'); process.exit(1);");
  { const at = (f, env) => cli(['run', f], env).out.split('\n').filter(l => l.startsWith('::error')), gh = { GITHUB_ACTIONS: 'true' }, two = at('check_two_reds.mjs', gh);
    ok('C a failed check on GitHub: a note for each failed line, details and all', two.length === 2 && two[0] === '::error title=check_two_reds.mjs::one thing :: [1, 50%25]' && two[1].endsWith('::another'), two); ok('C one that dies without a FAIL line: its last words', at('check_silent_red.mjs', gh).join().includes('last words'), at('check_silent_red.mjs', gh));
    ok('C none off GitHub, none from a check that passes', !at('check_two_reds.mjs', {}).length && !at('check_reads.mjs', gh).length); }
  ['check_two_reds.mjs', 'check_silent_red.mjs'].forEach(f => fs.rmSync(path.join(R, 'tests/site', f)));

  // D
  const git = (...x) => spawnSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@example.com', '-c', 'commit.gpgsign=false', ...x], { cwd: R }), days = () => fs.readdirSync(FIX).filter(x => x.startsWith('prices-') || x.startsWith('.saving')).join();
  git('init', '-q'); git('add', '-A'); git('commit', '-qm', 'one'); prices(R, '2026-02-18', 777, { from: 10 });
  let r = cli(['save']); ok('D save: today\'s are the saved ones, the old day is gone', r.code === 0 && days() === 'prices-2026-02-18' && /10 players are new and 10 gone/.test(r.out), r.out + days()); ok('D and the checks read them', /given 777,777,777,777 \| own 777/.test(cli(['run', 'check_reads.mjs']).out));
  ok('D the same day twice', cli(['save']).code === 0 && days() === 'prices-2026-02-18', days());
  r = cli(['save', 'HEAD']); ok('D a commit\'s', r.code === 0 && days() === 'prices-2026-01-09' && /given 999,999/.test(cli(['run', 'check_reads.mjs']).out), r.out + days());
  for (const [nm, o, re] of [['a history from another day', { hist: '2026-02-17' }, /ktc-history\.json is from 2026-02-17/], ['too few players', { n: 40 }, /only 40 players/], ['a stale format', { fc: { stale: true } }, /fc-1qb-ppr1-none\.json/]]) { prices(R, '2026-02-18', 5, o); r = cli(['save']); ok(`D ${nm}: refused, nothing changed`, r.code === 2 && re.test(r.out) && days() === 'prices-2026-01-09', r.out + days()); }
  r = cli(['save', 'nosuch']); ok('D a commit that isn\'t there: refused, nothing changed', r.code === 2 && days() === 'prices-2026-01-09', r.out + days());

  // E
  const Y = fs.readFileSync(path.join(ROOT, '.github/workflows/site-checks.yml'), 'utf8'), runs = Y.split('\n').filter(l => !/^\s*#/.test(l)).flatMap(l => l.replace(/\s#.*$/, '').split('&&')).map(l => l.replace(/^\s*(run: )?/, '').trim()).filter(l => /^(node|python3) /.test(l));
  const direct = runs.filter(l => /^node /.test(l) && !/^node tests\/site\/prices\.mjs( run \S+( --selftest)?| again)?$/.test(l) && !/^node tests\/site\/check_prices\.mjs/.test(l)); ok(`E every page check goes through prices.mjs (${runs.filter(l => / run /.test(l)).length} steps)`, runs.filter(l => / run /.test(l)).length >= 38 && !direct.length, direct);
  const py = runs.filter(l => /^python3 /.test(l)).map(l => l.match(/\S+\.py/)[0]).filter(f => !REAL.includes(f)), leaning = py.filter(f => PRICE_FILES.some(p => fs.readFileSync(path.join(ROOT, f), 'utf8').includes(p))); ok('E no other Python check run by itself reads a price file', py.length >= 7 && !leaning.length, leaning);
  ok('E the two that read the real files run by themselves', REAL.every(f => runs.some(l => l.startsWith(`python3 ${f}`))), runs.filter(l => /^python3/.test(l)));
  ok('E PRICES is set once: live for the daily run, saved for a push', (Y.match(/^\s*PRICES:/gm) || []).length === 1 && /^env:\n  PRICES: \$\{\{ github\.event_name == 'schedule' && 'live' \|\| inputs\.prices \|\| 'saved' \}\}$/m.test(Y)); ok('E the daily run has its own group', /^concurrency:\n  group: site-checks-\$\{\{ github\.event_name \}\}$/m.test(Y));
  const read = fs.readdirSync(HERE).filter(f => /\.(mjs|py)$/.test(f) && !['prices.mjs', 'check_prices.mjs'].includes(f)).filter(f => /env(iron)?[.[(]+(get\()?['"]?PRICES\b/.test(fs.readFileSync(path.join(HERE, f), 'utf8'))); ok('E only prices.mjs reads PRICES', !read.length, read);
  const jobs = Y.slice(Y.indexOf('\njobs:')).split(/\n(?=  [a-z]+:\n)/).slice(1); ok(`E each of the ${jobs.length} jobs: its limit, when it began, and the last step`, jobs.length === 5 && jobs.every(j => { const a = j.match(/timeout-minutes: (\d+)/), b = j.match(/JOB_MINUTES: (\d+)/); return a && b && a[1] === b[1] && j.includes('JOB_START=$(date +%s)') && /if: failure\(\)\n        run: node tests\/site\/prices\.mjs again\s*(\n  #[^\n]*)*\s*$/.test(j); }), jobs.map(j => j.slice(0, 20)));
  const names = [...new Set([...Y.matchAll(/^          ([A-Z_]+): /gm)].map(m => m[1]))]; ok(`E a step's own settings are ones \`again\` keeps (${names.join(', ')})`, names.length >= 4 && names.every(n => STEP_ENV.includes(n)), names);
  const rf = path.join(ROOT, 'tests/site/fixtures'), sd = fs.readdirSync(rf).filter(x => x.startsWith('prices-')), at = path.join(rf, sd[0] || ''), files = d => PRICE_FILES.flatMap(p => (fs.statSync(path.join(d, p)).isDirectory() ? fs.readdirSync(path.join(d, p)).sort().map(x => `${p}/${x}`) : [p])); ok('E one saved day', sd.length === 1, sd);
  ok(`E it has every price file the site has (${files(at).length})`, files(at).join() === files(ROOT).join(), files(ROOT).filter(f => !files(at).includes(f)));
  const D = f => JSON.parse(fs.readFileSync(path.join(at, f), 'utf8')), d = sd[0].slice(7), last = h => Object.keys(h.days).sort().pop(); ok('E all from the day in its name', D('ktc.json').updatedAt.startsWith(d) && last(D('ktc-history.json')) === d && last(D('fc-history.json')) === d && files(at).filter(f => /fc-(sf|1qb)/.test(f)).every(f => D(f).updated.startsWith(d) && D(f).players.length > 300) && D('ktc.json').players.length >= 300);
  // the pages' own fetches: a price file they ask for that isn't in the list would stay the day's own on a push
  const P = [...new Set(fs.readdirSync(ROOT).filter(f => /\.(html|js)$/.test(f)).flatMap(f => [...fs.readFileSync(path.join(ROOT, f), 'utf8').matchAll(/\.\/((?:[\w-]+\/)*[\w-]*(?:ktc|fc)[\w-]*(?:\.json|\/)?)/g)].map(m => m[1])))], out = P.filter(u => !PRICE_FILES.some(p => u === p || u.startsWith(`${p}/`))); ok(`E every KTC and FantasyCalc file a page asks for is in the list (${P.join(', ')})`, P.length >= 4 && !out.length, out);

  // F (Dec 30) the look a check opens the pages in (look.mjs), with a stand-in for Playwright that writes down what each page was told before it loaded
  put(`${T}/pw/index.mjs`, `const ctx = () => { const told = []; return { told, addInitScript: async f => { told.push(String(f)); }, newPage: async () => page(ctx0) }; let ctx0; }, page = c => ({ context: () => c });
    const kind = () => ({ launch: async () => ({ newContext: async () => ctx(), async newPage() { return page(await this.newContext()); } }) }); export const chromium = kind(), webkit = kind();`);
  const SEEN = `const pw = await import(process.env.PW_MODULE || 'playwright'); for (const k of ['chromium', 'webkit']) { const b = await pw[k].launch(), c = await b.newContext(), p = await b.newPage(); for (const t of [c.told, p.context().told]) {
    const run = was => { const m = new Map(was), localStorage = { getItem: k => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, v) }; t.forEach(f => new Function('localStorage', '(' + f + ')()')(localStorage)); return m.get('dtc_tidy') ?? 'nothing'; };
    console.log('told', t.length, 'fresh', run([]), 'saved on', run([['dtc_tidy', '1']])); } }`;
  put(`${R}/tests/site/check_look.mjs`, SEEN); const pwm = { PW_MODULE: `${T}/pw/index.mjs` }, four = (o, l) => (o.match(/^told .*$/gm) || []).join('|') === Array(4).fill(l).join('|');
  for (const p of ['saved', 'live']) {
    let r = cli(['run', 'check_look.mjs'], { ...pwm, PRICES: p }); ok(`F ${p}: a check gets the pages as a visitor does, nothing said to them`, r.code === 0 && four(r.out, 'told 0 fresh nothing saved on 1') && !/Look:/.test(r.out), r.out);
    r = cli(['run', 'check_look.mjs'], { ...pwm, PRICES: p, LOOK: 'old' }); ok(`F ${p}: LOOK=old switches the new layout off in both engines, however the page is made, and a choice the check saved wins`, r.code === 0 && four(r.out, 'told 1 fresh off saved on 1') && /Look: the old one/.test(r.out), r.out);
  }
  { const r = cli(['run', 'check_look.mjs'], { ...pwm, LOOK: 'classic' }); ok('F a look there isn\'t stops before the check', r.code === 2 && /it can be new or old/.test(r.out) && !/told/.test(r.out), r.out); }
  // G (Dec 31) the draft checks' board: 5 on the site's own files, 7 on the saved ones
  const set = (year, phase, drafted, v) => { BOARD.files.forEach(x => put(`${R}/${x}`, { v })); put(`${R}/data/predraft-wr.json`, { v, current: { season: year, phase } }); put(`${R}/draft_latest.json`, { v, season: drafted }); }, one = path.basename(BOARD.checks[0]);
  const SAY = `import fs from 'fs'; console.log('board ' + ${JSON.stringify(BOARD.files)}.map(f => JSON.parse(fs.readFileSync(f, 'utf8')).v).join('') + ' price ' + JSON.parse(fs.readFileSync('ktc.json', 'utf8')).players[0].v + ' mark ' + fs.existsSync('${MARK}'));`; [...BOARD.checks, 'tests/site/check_other.mjs'].forEach(x => put(`${R}/${x}`, SAY));
  const n = BOARD.files.length, has = v => new RegExp(`board ${String(v).repeat(n)} `), ask = (nm, env) => cli(['run', nm], env), both = [{}, { PRICES: 'live' }];
  set(2031, 'projected', 2030, 7); ok('G before the draft, with no saved board: the site\'s own files', both.every(e => has(7).test(ask(one, e).out)), ask(one).out); let g = cli(['board']); ok('G `board` keeps it', g.code === 0 && BOARD.files.every(x => fs.existsSync(`${FIX}/board-2031/${x}`)), g.out);
  set(2031, 'projected', 2030, 5); ok('G before the draft: still the site\'s own', both.every(e => has(5).test(ask(one, e).out) && !/Board:/.test(ask(one, e).out)));
  for (const [nm, phase, year] of [['the draft is on', 'projected', 2031], ['the draft is over', 'final', 2031], ['the graded files came first', 'final', 2030]]) {
    set(2031, phase, year, 5); const was = snap(), L = both.map(e => BOARD.checks.map(c => ask(path.basename(c), e))); ok(`G ${nm}: all four run on the saved board, on saved prices and on live ones, and say so`, L.flat().every(r => r.code === 0 && has(7).test(r.out) && /Board: the 2031 class/.test(r.out)), L.flat().map(r => r.out).find(o => !has(7).test(o)));
    ok(`G ${nm}: the prices are the ones asked for, and only the saved ones leave the mark`, L[0].every(r => /mark true/.test(r.out)) && L[1].every(r => /mark false/.test(r.out) && /Prices: live/.test(r.out)), L[1][0].out); ok(`G ${nm}: any other check reads the site's files`, both.every(e => has(5).test(ask('check_other.mjs', e).out)));
    g = cli(['board']); ok(`G ${nm}: too late to save it, and nothing changes`, g.code === 2 && /before the draft/.test(g.out) && snap() === was, g.out); ok(`G ${nm}: no copy is left`, !fs.readdirSync(RUN).some(x => /^saved-prices-/.test(x))); }
  fs.rmSync(`${FIX}/board-2031/data/draft-list.json`); { const L = both.map(e => ask(one, e)); ok('G a file missing from it: stops before the check and says which', L.every(r => r.code === 2 && /board-2031\/data\/draft-list\.json/.test(r.out) && !/board \d/.test(r.out)), L[0].out); }
  set(2032, 'projected', 2031, 5); ok('G the next class\'s boards end it', both.every(e => has(5).test(ask(one, e).out))); g = cli(['board']); ok('G and its board takes the old one\'s place', g.code === 0 && fs.readdirSync(FIX).filter(x => /^board-/.test(x)).join() === 'board-2032', g.out);
  { // the real one: for the class on the site, every file, made the way today's are (a rebuild of the 2.0 files that forgets it would come out on draft weekend)
    const J = x => JSON.parse(fs.readFileSync(x, 'utf8')), year = J(path.join(ROOT, 'data/predraft-wr.json')).current.season, at = path.join(ROOT, `tests/site/fixtures/board-${year}`), keys = d => [Object.keys(d).join(), ...Object.values(d.pos || {}).map(v => [Object.keys(v).join(), (v.fields || []).join()].join('|')), (d.fields || []).join()].join('/');
    ok(`G the real one is saved for the class on the site (${year}): node tests/site/prices.mjs board`, BOARD.files.every(x => fs.existsSync(path.join(at, x))), BOARD.files.filter(x => !fs.existsSync(path.join(at, x))));
    const odd = fs.existsSync(at) ? BOARD.files.filter(x => keys(J(path.join(at, x))) !== keys(J(path.join(ROOT, x)))) : []; const ver = d => J(path.join(d, 'data/prospects-beta.json')).version.split(' ').slice(0, 2).join(' '); ok('G and it has the columns and the classes today\'s files have (else save it again)', !odd.length && ver(at) === ver(ROOT), [odd, ver(ROOT)]);
    const Y = fs.readFileSync(path.join(ROOT, '.github/workflows/site-checks.yml'), 'utf8'); ok('G the four go through prices.mjs', BOARD.checks.every(c => new RegExp(`run: node tests/site/prices\\.mjs run ${path.basename(c).replace('.', '\\.')}`).test(Y)));
    const B = J(path.join(at, 'data/predraft-wr.json')).current; ok('G the saved board is from before the draft', B.phase === 'projected' && J(path.join(at, 'draft_latest.json')).season < year, B); }
} finally { fs.rmSync(T, { recursive: true, force: true }); }
console.log(`${fail ? `${fail} FAILED` : 'all passed'} (${pass} passed)`); process.exit(fail ? 1 : 0);
