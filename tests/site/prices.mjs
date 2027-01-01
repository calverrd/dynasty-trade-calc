// Which prices the site checks run on (Dec 24 2026, owner). The checks draft made-up leagues from the price files, so a price move could fail a check when the page was
// fine: several times on Dec 24. The same prices also turned up a real fault (a starter on his bye who was never benched), so both kinds of run stay:
//   PRICES=saved   one day's prices, kept in tests/site/fixtures/prices-<day>: every push, and any run that doesn't say
//   PRICES=live    the site's own files of the day: the daily run
// PRICES is read here and nowhere else (`which` below). The checks don't know about it: they read whatever folder they run in.
//
//   node tests/site/prices.mjs                        which prices this run uses, and how far the saved ones are behind today's
//   node tests/site/prices.mjs run <check> [args]     one check (check_mine.mjs, or a path from the repo's top folder) on those prices
//   node tests/site/prices.mjs again                  after a live run: each check that failed, once more on the saved prices. A price move, or something else?
//   node tests/site/prices.mjs save [commit]          make today's prices (or a commit's) the saved ones. One day is kept; git has the older ones
//   node tests/site/prices.mjs board                  keep today's draft board for the draft checks (BOARD below); by April 10, and whenever the 2.0 files are rebuilt before the draft
//
// How the page and a check's own arithmetic can't end up on different prices: on saved prices the check runs inside a full copy of the repo in which the price files have
// been swapped, itself included. The copy has no other prices in it. Only handing the check another folder would not do: four checks build their league from the folder they
// themselves sit in and serve the page from the one they're given, and r44.mjs takes no folder at all.
import fs from 'fs'; import os from 'os'; import path from 'path'; import { spawn, execFileSync } from 'child_process'; import { fileURLToPath, pathToFileURL } from 'url'; import { LOOKS } from './look.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '../..'), FIX = path.join(ROOT, 'tests/site/fixtures');
// every price file the pages load: KeepTradeCut's and FantasyCalc's values, and the history of each. A folder counts with everything in it
export const PRICE_FILES = ['ktc.json', 'ktc-history.json', 'fc-history.json', 'data/fc'];
// these two always read the site's real files, whatever PRICES says: the data check is about those files (their age, their size), and the draft one runs it on a copy of the repo
export const REAL = ['tests/site/check_data.py', 'tests/site/check_postdraft.py'];
// (Dec 31 2026) these four type picks into a board nobody has drafted from yet. From the first real pick on the site's files are past that, and the daily run would be red on all four with nothing wrong. So then they run on the last
// board before the draft, kept in fixtures/board-<year>, whatever PRICES says. The next class's boards end it by themselves
export const BOARD = { files: [...['wr', 'rb', 'te', 'qb', 'b2s'].map(p => `data/predraft-${p}.json`), ...['wr', 'rb', 'te', 'qb'].map(p => `data/${p}-board.json`), 'data/board-consensus.json', 'data/prospects-beta.json', 'data/prospects-beta-fit.json', 'data/draft-list.json', 'draft_latest.json', 'tests/site/fixtures/beta_odds.json'],
  checks: ['check_draft_live', 'check_draft_night', 'check_draft_board', 'check_prospects'].map(c => `tests/site/${c}.mjs`) };
export const MARK = '.saved-prices';   // lies in the copy only; check_data.py refuses a folder that has it
// a step's own settings, kept with a failure so `again` runs the check the way the step did (check_prices.mjs holds this list against site-checks.yml)
export const STEP_ENV = ['OFFLINE', 'PART', 'SHARD', 'JOBS', 'LIVE', 'BROWSER', 'ONLY', 'SELFTEST', 'LOOK'];
const FAILED = path.join(process.env.RUNNER_TEMP || os.tmpdir(), 'site-checks-failed.jsonl');

const die = m => { console.error(`prices.mjs: ${m}`); process.exit(2); };
const day = d => new Date(`${d}T12:00Z`).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC' });
const J = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const list = dir => PRICE_FILES.flatMap(p => { const f = path.join(dir, p); return !fs.existsSync(f) ? [] : fs.statSync(f).isDirectory() ? fs.readdirSync(f).sort().map(x => `${p}/${x}`) : [p]; });

export function which() {
  const p = process.env.PRICES || 'saved';
  if (p !== 'saved' && p !== 'live') die(`PRICES is "${p}"; it can be saved or live`);
  return p;
}
export function savedDay() {
  const d = fs.readdirSync(FIX).filter(x => /^prices-\d{4}-\d\d-\d\d$/.test(x));
  if (d.length !== 1) die(`${d.length ? `${d.length} days of saved prices (${d.join(', ')})` : 'no saved prices'} in tests/site/fixtures; there should be one. node tests/site/prices.mjs save`);
  return d[0].slice(7);
}

// the class on the site's boards, and whether anybody of it has a real pick
function klass() { const c = J(path.join(ROOT, 'data/predraft-wr.json')).current, d = path.join(ROOT, 'draft_latest.json'); return { year: c.season, gone: c.phase !== 'projected' || (fs.existsSync(d) && J(d).season === c.season) }; }
function boardFor(file) {
  if (!BOARD.checks.includes(file)) return null;
  const k = klass(), dir = path.join(FIX, `board-${k.year}`); if (!k.gone) return null;
  const lost = BOARD.files.filter(x => !fs.existsSync(path.join(dir, x))); if (lost.length) die(`the class of ${k.year} is being drafted, or has been, and its last board isn't saved (${path.relative(ROOT, dir)}/${lost[0]}). git has it: check out the last commit before the draft and run "prices.mjs board" there`);
  return { dir, year: k.year };
}
function saveBoard() {
  const k = klass(); if (k.gone) die(`the class of ${k.year} has real picks already: its board has to be saved before the draft. Nothing was changed`);
  const lost = BOARD.files.filter(x => !fs.existsSync(path.join(ROOT, x))); if (lost.length) die(`there's no ${lost[0]}. Nothing was changed`);
  fs.readdirSync(FIX).filter(x => /^board-\d{4}$/.test(x)).forEach(x => fs.rmSync(path.join(FIX, x), { recursive: true }));
  const to = path.join(FIX, `board-${k.year}`); BOARD.files.forEach(x => fs.cpSync(path.join(ROOT, x), path.join(to, x))); console.log(`Saved the ${k.year} board in ${path.relative(ROOT, to)} (${BOARD.files.length} files). Next: commit that folder.`);
}

// the folder a check runs in: the repo itself on live prices, else a copy with the saved prices in place of the day's
function folder(p, B = null) {
  if (p === 'live' && !B) return { dir: ROOT, done: () => {} };
  if (p === 'live') return copy(B);
  const from = path.join(FIX, `prices-${savedDay()}`), a = list(ROOT), b = list(from), gap = [...a.filter(x => !b.includes(x)).map(x => `${x} is not saved`), ...b.filter(x => !a.includes(x)).map(x => `${x} is saved but gone from the site`)];
  if (gap.length) die(`the saved prices aren't the files the site has now (${gap.slice(0, 4).join('; ')}). Save them again: node tests/site/prices.mjs save`);
  return copy(B, from);
}
function copy(B, from = null) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'saved-prices-')), done = () => fs.rmSync(dir, { recursive: true, force: true });
  const skip = new Set(['.git', 'node_modules', ...(from ? PRICE_FILES : [])].map(x => path.join(ROOT, x)));
  try {
    fs.cpSync(ROOT, dir, { recursive: true, filter: s => !skip.has(s) });
    if (from) PRICE_FILES.forEach(x => fs.cpSync(path.join(from, x), path.join(dir, x), { recursive: true }));
    if (B) BOARD.files.forEach(x => fs.cpSync(path.join(B.dir, x), path.join(dir, x)));
    ['.git', 'node_modules'].forEach(x => { if (fs.existsSync(path.join(ROOT, x))) fs.symlinkSync(path.join(ROOT, x), path.join(dir, x)); });   // read only: `git show` in two checks, and Playwright
    if (from) fs.writeFileSync(path.join(dir, MARK), savedDay());
  } catch (e) { done(); throw e; }
  return { dir, done };
}

// what failed, by name: a FAIL line, or a line of a Failed list, without the details after it (they hold the day's numbers)
export const failLines = txt => [...new Set(failFull(txt).map(s => s.split(' :: ')[0].replace(/\*\*/g, '').trim().slice(0, 200)))];
function failFull(txt) {
  const out = []; let on = false;
  for (const l of txt.split('\n')) {
    const m = l.match(/^\s*(?:- )?FAIL\s+(.*)/) || l.match(/\bFAILED: (.*)/);
    if (m) out.push(m[1]); else if (/^#+ fail(ed)?\s*$/i.test(l)) on = true; else if (/^(#|\s*$)/.test(l)) on = false; else if (on && /^- /.test(l)) out.push(l.slice(2));
  }
  return out;
}

async function go(p, x) {
  const real = REAL.includes(x.file), B = boardFor(x.file), w = folder(real ? 'live' : p, B), t0 = Date.now(); let txt = '';
  console.log(`Prices: ${real ? 'the site\'s real files (this check always reads those)' : p === 'saved' ? `saved, ${day(savedDay())}` : `live, ${String(J(path.join(ROOT, 'ktc.json')).updatedAt).slice(0, 16)}Z`}`);
  if (B) console.log(`Board: the ${B.year} class as it stood before its draft (this check types the picks in itself)`);
  const py = x.file.endsWith('.py'), old = !py && { ...process.env, ...x.env }.LOOK === 'old'; if (old) console.log('Look: the old one, New layout switched off');
  const kid = spawn(py ? 'python3' : process.execPath, [...(old ? ['--import', pathToFileURL(path.join(w.dir, 'tests/site/look.mjs')).href] : []), path.join(w.dir, x.file), ...x.args], { cwd: w.dir, env: { ...process.env, ...x.env, PRICES: p, LOOK_FOR: old ? x.file : '' }, stdio: ['ignore', 'pipe', 'pipe'] });
  kid.stdout.on('data', b => { txt += b; process.stdout.write(b); }); kid.stderr.on('data', b => { txt += b; process.stderr.write(b); });
  const stop = () => { kid.kill('SIGKILL'); w.done(); process.exit(1); }; process.once('SIGINT', stop); process.once('SIGTERM', stop);
  const code = await new Promise(r => { kid.on('error', e => { txt += e; console.error(String(e)); r(1); }); kid.on('close', c => r(c ?? 1)); });
  process.off('SIGINT', stop); process.off('SIGTERM', stop); w.done();
  return { code, real, secs: (Date.now() - t0) / 1000, fails: code ? failLines(txt) : [], txt };
}

// (Dec 29) GitHub shows a job's log only to people signed in, but its error notes to everyone. So each line a check failed on becomes a note too, and a red run says what
// was wrong without a login. GitHub keeps 10 notes a step
const NOTES_MAX = 10;
export function errorNotes(name, txt) {
  const enc = s => s.replace(/%/g, '%25').replace(/\r/g, '%0D').replace(/\n/g, '%0A'), L = [...new Set(failFull(txt))], last = txt.trim().split('\n').slice(-3).join('\n');
  return (L.length ? L : [last || 'it stopped without a word']).slice(0, NOTES_MAX).map(l => `::error title=${enc(name).replace(/[:,]/g, ' ')}::${enc(l.trim().slice(0, 1200))}`);
}

async function run([name, ...args]) {
  if (!name) die('run what? node tests/site/prices.mjs run check_mine.mjs');
  const file = name.includes('/') ? path.normalize(name) : `tests/site/${name}`;
  if (!LOOKS.includes(process.env.LOOK || 'new')) die(`LOOK is "${process.env.LOOK}"; it can be new or old`);
  if (!fs.existsSync(path.join(ROOT, file))) die(`there's no ${file}`);
  if (args[0] && !args[0].startsWith('-') && path.resolve(ROOT, args[0]) !== ROOT) die(`leave the folder out (${args[0]}): the check runs in the one its prices are in`);
  const x = { file, args: args.map(a => (path.resolve(ROOT, a) === ROOT ? '.' : a)), env: Object.fromEntries(STEP_ENV.filter(k => process.env[k] != null).map(k => [k, process.env[k]])) };
  const p = which(), r = await go(p, x);
  if (r.code && p === 'live' && !r.real) fs.appendFileSync(FAILED, JSON.stringify({ ...x, secs: r.secs, fails: r.fails }) + '\n');
  if (r.code && process.env.GITHUB_ACTIONS) errorNotes(name, r.txt).forEach(l => console.log(l));
  process.exit(r.code);
}

// JOB_START (seconds) and JOB_MINUTES come from the workflow: nothing is started that couldn't finish two minutes before GitHub would cancel the job
async function again() {
  if (which() === 'saved') { console.log('This run was on the saved prices already: a failure here is not a price move.'); return; }
  const by = new Map((fs.existsSync(FAILED) ? fs.readFileSync(FAILED, 'utf8') : '').split('\n').filter(Boolean).map(s => JSON.parse(s)).map(x => [JSON.stringify([x.file, x.args, x.env]), x])), L = [...by.values()];
  fs.rmSync(FAILED, { force: true });
  if (!L.length) { console.log('No check that reads prices has failed.'); return; }
  const S = day(savedDay()), end = process.env.JOB_START && process.env.JOB_MINUTES ? (Number(process.env.JOB_START) + 60 * Number(process.env.JOB_MINUTES) - 120) * 1000 : Infinity, fits = x => Date.now() + 1250 * Math.max(60, x.secs) < end;   // 60: one that crashed after 4 seconds may take minutes when it doesn't (Dec 24, Gemini)
  const rows = [], n = a => `${a.length || 1} failed`;
  for (const x of L.sort((a, b) => a.secs - b.secs)) {   // short ones first, so a long one can't take everyone's time
    const nm = path.basename(x.file) + (x.env.SHARD ? ` (half ${x.env.SHARD})` : '') + (x.env.BROWSER ? ` (${x.env.BROWSER})` : ''); let s, say, more = x.fails;
    if (!fits(x)) { rows.push([nm, n(x.fails), 'not run', 'No time left in this job. Run it by hand: Actions → Site checks → Run workflow → saved.', x.fails]); continue; }
    console.log(`\n=== ${nm} on the saved prices`); const a = await go('saved', x);
    if (a.code) {
      s = n(a.fails); const only = x.fails.filter(f => !a.fails.includes(f));
      say = `**Not the prices.** It fails on the saved ones too: the page, the check, or other data of the day (projections, injuries, stats).${only.length && a.fails.length ? ` ${only.length} of the ${x.fails.length} fail on today's prices only; they're marked.` : ''}`;
      if (a.fails.length) more = x.fails.map(f => (only.includes(f) ? `${f} **(today's prices only)**` : f));
      if (x.fails.length && a.fails.length && only.length === x.fails.length) {   // (Dec 24, Gemini) nothing in common: the saved run's failure says nothing about today's
        say = '**Not the same failure.** What failed on today\'s prices passes on the saved ones, and something else fails there. Read both: the first may be a price, the second isn\'t (or it\'s one line with the day\'s numbers in its name).';
        more = [...x.fails.map(f => `today's prices: ${f}`), ...a.fails.map(f => `saved prices: ${f}`)];
      }
    } else {
      s = 'passes'; let b = null; if (fits(x)) { console.log(`\n=== ${nm} on today's prices, a second time`); b = await go('live', x); }
      say = !b ? '**Today\'s prices, or timing.** It passes on the saved ones, and there was no time to try today\'s again. Run it by hand to know: Actions → Site checks → Run workflow → live.' : b && !b.code ? '**Timing, not prices.** It passed on today\'s prices the second time.'
        : `**Today's prices bring it out (twice).** Either the check leans on a price, or the page has a fault that only these prices show, as with the starter on his bye on Dec 24. Read the line before calling it a price move.`;
    }
    rows.push([nm, n(x.fails), s, say, more]);
  }
  const md = [`## The failed checks again, on the saved prices (${S})`, '', `| Check | Today's prices | Saved prices | What that says |`, '| --- | --- | --- | --- |', ...rows.map(r => `| ${r.slice(0, 4).join(' | ')} |`), '',
    ...rows.flatMap(r => [`**${r[0]}**`, '', ...(r[4].length ? r[4].slice(0, 12) : ['(it stopped without naming a line; see its step)']).map(f => `- ${f}`), ''])].join('\n');
  console.log('\n' + md); if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, md + '\n');
  if (process.env.GITHUB_ACTIONS) rows.forEach(r => console.log(`::warning title=${r[0]}::${r[3].replace(/\*\*/g, '')}`));
}

function save([ref]) {
  const tmp = fs.mkdtempSync(path.join(FIX, '.saving-')), stop = m => { fs.rmSync(tmp, { recursive: true, force: true }); die(`${m}. Nothing was changed`); };
  const git = (...a) => execFileSync('git', a, { cwd: ROOT, maxBuffer: 64 << 20, stdio: ['ignore', 'pipe', 'pipe'] });
  try {
    if (ref) git('ls-tree', '-r', '--name-only', ref, '--', ...PRICE_FILES).toString().trim().split('\n').forEach(f => { fs.mkdirSync(path.dirname(path.join(tmp, f)), { recursive: true }); fs.writeFileSync(path.join(tmp, f), git('show', `${ref}:${f}`)); });
    else PRICE_FILES.forEach(x => fs.cpSync(path.join(ROOT, x), path.join(tmp, x), { recursive: true }));
  } catch (e) { stop(String(e.stderr || e.message || e).trim().split('\n')[0]); }
  // one day's prices, all of them: a file left from another day would set the page's own numbers against each other
  let K, d; try {
    K = J(path.join(tmp, 'ktc.json')); d = String(K.updatedAt).slice(0, 10); const M = J(path.join(tmp, 'data/fc/manifest.json')), KH = J(path.join(tmp, 'ktc-history.json')), FH = J(path.join(tmp, 'fc-history.json')), last = h => Object.keys(h.days).sort().pop();
    if (!/^\d{4}-\d\d-\d\d$/.test(d)) stop('ktc.json has no date');
    if (K.players.length < 300) stop(`ktc.json has only ${K.players.length} players`);   // the floor check_data.py has
    const bad = [['data/fc', M.updated.slice(0, 10)], ['ktc-history.json', last(KH)], ['fc-history.json', last(FH)], ...Object.entries(M.files).map(([k, v]) => [`data/fc/${k}`, v.stale ? 'an earlier day' : v.updated.slice(0, 10)])].filter(x => x[1] !== d);
    if (bad.length) stop(`ktc.json is from ${d}, but ${bad.slice(0, 3).map(x => `${x[0]} is from ${x[1]}`).join(', ')}`);
    const lost = Object.keys(M.files).filter(k => !fs.existsSync(path.join(tmp, 'data/fc', k))); if (lost.length) stop(`data/fc has no ${lost[0]}`);
  } catch (e) { stop(`the price files don't read as expected (${e.message})`); }
  const old = fs.readdirSync(FIX).filter(x => /^prices-/.test(x)), names = f => new Set(J(f).players.map(p => p.playerName)), was = old.length === 1 ? names(path.join(FIX, old[0], 'ktc.json')) : null, now = new Set(K.players.map(p => p.playerName));
  old.forEach(x => fs.rmSync(path.join(FIX, x), { recursive: true })); fs.renameSync(tmp, path.join(FIX, `prices-${d}`));
  console.log(`Saved ${day(d)}'s prices in tests/site/fixtures/prices-${d} (${list(path.join(FIX, `prices-${d}`)).length} files, ${K.players.length} players)${was ? `; it was ${day(old[0].slice(7))}, ${[...now].filter(x => !was.has(x)).length} players are new and ${[...was].filter(x => !now.has(x)).length} gone` : ''}.`);
  console.log('Next: commit that folder. The push run then checks the pages on it. A check that fails leans on this day\'s prices, or found a fault.');
}

function say() {
  const p = which(), d = savedDay(), K = J(path.join(ROOT, 'ktc.json')), S = new Set(J(path.join(FIX, `prices-${d}`, 'ktc.json')).players.map(x => x.playerName)), fresh = K.players.filter(x => !S.has(x.playerName)), age = Math.round((Date.parse(K.updatedAt) - Date.parse(`${d}T12:00Z`)) / 864e5);
  const md = [`## Prices: ${p === 'saved' ? `the saved ones (${day(d)})` : `today's (${day(String(K.updatedAt).slice(0, 10))})`}`, '', p === 'saved' ? 'A failure in this run is not a price move.' : 'If a check fails, the end of its job says whether it passes on the saved prices.',
    ...(age > 0 || (!age && fresh.length) ? [`The saved prices are ${age} day${age === 1 ? '' : 's'} behind today's; ${fresh.length} of KTC's ${K.players.length} players aren't in them${fresh.length ? ` (${fresh.slice(0, 3).map(x => x.playerName).join(', ')}${fresh.length > 3 ? ', …' : ''})` : ''}. To move them up: \`node tests/site/prices.mjs save\``] : []), ''].join('\n');
  console.log(md); if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, md + '\n');
}

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [cmd, ...a] = process.argv.slice(2);
  if (!cmd) say(); else if (cmd === 'run') await run(a); else if (cmd === 'again') await again(); else if (cmd === 'save') save(a); else if (cmd === 'board') saveBoard(); else die(`"${cmd}"? It takes run, again, save or board`);
}
