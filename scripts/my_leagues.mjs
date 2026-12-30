// The owner's own Sleeper leagues, for the jobs that open them (the weekly prediction log, a few backtests). No public file has their IDs, names or username (owner, Dec 30 2026): what's read here is
// the link that "Copy a link to my leagues" on the site gives (+ League), kept
//   on GitHub       as the Actions secret MY_LEAGUES (Settings, Secrets and variables, Actions)
//   on a computer   in the file ~/.dtc_my_leagues, or as MY_LEAGUES in front of the command
// The order in the link is the order everywhere: League A, B, C, D. Nothing here prints an ID except `ids`, which is for a script's own use.
//   node scripts/my_leagues.mjs ids          the IDs, with spaces between, for a workflow step to pass on; stops with 1 when there are none
//   node scripts/my_leagues.mjs code <ID>    the page's code of a league ID (HOUSE in index.html). It's no lock, so no new ones go into the page: see lgCode there
import fs from 'fs'; import os from 'os'; import path from 'path'; import { fileURLToPath } from 'url';

export const MISSING = 'MY_LEAGUES is empty: open the site, + League, "Copy a link to my leagues", and save that link as the GitHub Actions secret MY_LEAGUES (on a computer: in ~/.dtc_my_leagues)';
export function linkText() {
  if (process.env.MY_LEAGUES !== undefined) return process.env.MY_LEAGUES.trim();
  try { return fs.readFileSync(path.join(os.homedir(), '.dtc_my_leagues'), 'utf8').trim(); } catch (e) { return ''; }
}
// the ?my= part of the link (or that part by itself)
export const linkPart = t => ((String(t || '').match(/[?&]my=([\w-]+)/) || String(t || '').match(/^([\w-]+)$/) || [])[1] || '');
export function myLeagues(t = linkText()) {
  try { return JSON.parse(Buffer.from(linkPart(t).replace(/-/g, '+').replace(/_/g, '/'), 'base64').toString('utf8')).filter(x => /^\d{12,24}$/.test(String(x[0]))).map(x => ({ id: String(x[0]), me: String(x[1] || ''), maxpf: !!x[2] })); } catch (e) { return []; }
}
export function needLeagues() { const L = myLeagues(); if (!L.length) { console.error(MISSING); process.exit(1); } return L; }
// the page's own code of a league ID, lifted from index.html so the two can't differ
export function lgCode(id, html = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'index.html'), 'utf8')) {
  const i = html.indexOf('    const lgCode = id => {'), j = html.indexOf('.toString(36); };', i); if (i < 0 || j < 0) throw new Error('no lgCode in the page');
  return new Function(`${html.slice(i, j + 17)}; return lgCode;`)()(id);
}

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [k, id] = process.argv.slice(2);
  if (k === 'ids') console.log(needLeagues().map(l => l.id).join(' '));
  else if (k === 'code' && /^\d{12,24}$/.test(id || '')) console.log(lgCode(id));
  else { console.error('usage: node scripts/my_leagues.mjs ids | code <league ID>'); process.exit(2); }
}
