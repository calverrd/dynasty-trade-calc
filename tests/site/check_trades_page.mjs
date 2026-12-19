// trades.html on made-up trade files (swarm Pass 2, Dec 17): a player card's ?pid= link matches that Sleeper id only, so two
// players with one name stay apart (the live log has a WR and an LB both named Justin Jefferson); the box edited by hand goes
// back to a name search; the "Updated" stamp parses with or without seconds.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] node tests/site/check_trades_page.mjs [repo root] [--page <trades.html>]
// (--page: serve another copy of trades.html; the negative control: the page before Dec 17 fails the ?pid= checks)
import http from 'http'; import fs from 'fs'; import path from 'path';

const args = process.argv.slice(2), ROOT = path.resolve(args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--page') || '.');   // (Dec 17, Gemini) a root given first was skipped when --page wasn't passed
const PAGE = args.includes('--page') ? path.resolve(args[args.indexOf('--page') + 1]) : path.join(ROOT, 'trades.html');
const PORT = +(process.env.PORT || 8796);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');

const now = Math.floor(Date.now() / 1000), m = new Date().toISOString().slice(0, 7);
const NAMES = { 9001: ['Sam Same', 'WR', 'AAA'], 9002: ['Sam Same', 'LB', 'BBB'], 9003: ['Other One', 'RB', 'CCC'], 9004: ['Other Two', 'TE', 'DDD'] };
const row = (id, t, sides) => [id, t, 2, 0, 12, 1, 0, sides];
const MONTH = { fields: ['id', 't', 'qb', 'tep', 'teams', 'ppr', 'bb', 'sides'], rows: [
  row('h000000000000001', now - 3600, [[['9001'], [], 0], [['9003'], [], 0]]),     // the WR
  row('h000000000000002', now - 7200, [[['9002'], [], 0], [['9004'], [], 0]]),     // the LB
  row('h000000000000003', now - 9000, [[['9001'], [], 0], [['9002'], [], 0]]),     // both
] };
let STAMP = new Date().toISOString().slice(0, 16) + 'Z';   // the crawler's form, HH:MMZ
const idx = () => ({ updated: STAMP, season: '2026', week: 15, leagues: 3, trades: 3, months: { [m]: 3 } });
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const send = (b, t = 'application/json') => { r.writeHead(200, { 'content-type': t }); r.end(typeof b === 'string' || Buffer.isBuffer(b) ? b : JSON.stringify(b)); };
  if (u === '/trades.html') return send(fs.readFileSync(PAGE), 'text/html');
  if (u === '/data/trades/index.json') return send(idx());
  if (u === '/data/trades/names.json') return send(NAMES);
  if (u === `/data/trades/${m}.json`) return send(MONTH);
  r.writeHead(404); r.end();
}).listen(PORT);

const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; page.on('pageerror', e => errs.push(String(e)));
await page.route('**/*', rt => (new URL(rt.request().url()).host === `localhost:${PORT}` ? rt.continue() : rt.abort()));
let ok = 0, bad = 0;
const check = (name, cond, detail = '') => { if (cond) { ok++; console.log('  ok  ', name); } else { bad++; console.log('  FAIL', name, detail); } };
// which made-up trades are shown, read from the cards' team labels (both players print "Sam Same")
const shown = () => page.evaluate(() => [...document.querySelectorAll('#list .t')].map(c => c.innerText).map(t =>
  (/AAA/.test(t) && /BBB/.test(t) ? 'both' : /AAA/.test(t) ? 'wr' : /BBB/.test(t) ? 'lb' : '?')).sort().join(','));
const open = async q => { await page.goto(`http://localhost:${PORT}/trades.html${q}`); await page.waitForFunction(() => document.querySelectorAll('#list .t').length > 0, null, { timeout: 15000 }).catch(e => { throw new Error('no trades listed for ' + q + '; page errors: ' + (errs.join(' | ') || 'none')); }); };

console.log(`page: ${PAGE}`);
await open('?pid=9001&all=1');
check('?pid= the WR: his two trades, not the LB-only one', (await shown()) === 'both,wr', await shown());
await open('?pid=9002&all=1');
check('?pid= the LB: his two trades, not the WR-only one', (await shown()) === 'both,lb', await shown());
await page.fill('#q', 'sam same'); await page.waitForTimeout(400);
check('box edited by hand: a name search again (all three)', (await shown()) === 'both,lb,wr', await shown());
await open('?q=Sam%20Same');
check('?q= name link unchanged: all three', (await shown()) === 'both,lb,wr', await shown());
for (const [label, s] of [['HH:MMZ', new Date().toISOString().slice(0, 16) + 'Z'], ['HH:MM:SSZ', new Date().toISOString().slice(0, 19) + 'Z']]) {
  STAMP = s; await open('');
  const sub = await page.evaluate(() => document.getElementById('sub').innerText);
  check(`"Updated" stamp in ${label} form reads as a date, not stale`, !/invalid|NaN|failing/i.test(sub) && /Updated/.test(sub), sub);
}
check('no page errors', !errs.length, errs.join(' | '));
await browser.close(); srv.close();
console.log(`${ok} passed, ${bad} failed`);
process.exit(bad ? 1 : 0);
