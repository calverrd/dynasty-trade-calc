// KTC job name matching (scripts/update-ktc.mjs), no network: runs the job's own functions on a small made-up Sleeper
// players list and checks (1) its NAME_ALIASES copy matches index.html's (and so do the pairs in log_signals.py and
// build_context.py), (2) the six spellings that left KTC players
// without a Sleeper ID on Dec 13 2026 now match, (3) ordinary players still match, (4) two-way players get a names-file
// entry under their offensive position, (5) yesterday's IDs fill today's misses only while Sleeper still lists them at that
// position (Dec 14, TC-C3), (6) the names file's 5th column, a rookie's class (Dec 24). (7) when the draft file
// counts as the whole draft (Dec 30): Round 7 is in and nothing was added since the file before. Usage: node tests/site/check_ktc_names.mjs [repo root]
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const ROOT = path.resolve(process.argv[2] || '.');
const job = await import(pathToFileURL(path.join(ROOT, 'scripts/update-ktc.mjs')).href);
const fails = [], ok = [];
const check = (name, cond, detail) => (cond ? ok : fails).push(cond ? name : `${name}: ${detail}`);

// 1. the alias list is the page's
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const block = (html.match(/const NAME_ALIASES = \{([\s\S]*?)\};/) || [])[1] || '';
const pageAliases = Object.fromEntries([...block.matchAll(/'([^']+)':\s*'([^']+)'/g)].map(m => [m[1], m[2]]));
const a = JSON.stringify(Object.entries(pageAliases).sort()), b = JSON.stringify(Object.entries(job.NAME_ALIASES).sort());
check('alias list matches index.html', Object.keys(pageAliases).length > 10 && a === b, `page ${Object.keys(pageAliases).length} entries, job ${Object.keys(job.NAME_ALIASES).length}; they differ`);
// (Dec 13, Gemini's chart audit) the Python copies of the pairs (the ones whose two spellings differ) match the page's too
const pagePairs = JSON.stringify(Object.entries(pageAliases).filter(([x, y]) => x !== y).map(p => p.join('>')).sort());
for (const [file, name] of [['scripts/log_signals.py', 'ALIAS_PAIRS'], ['scripts/build_context.py', '_PAIRS'], ['scripts/y2/log_y2.py', 'ALIAS_PAIRS']]) {   // log_y2.py: Dec 14
  const src = fs.readFileSync(path.join(ROOT, file), 'utf8'), m = src.match(new RegExp(`^${name} = \\[([\\s\\S]*?)\\]`, 'm'));
  const pairs = JSON.stringify([...((m && m[1]) || '').matchAll(/\("([^"]+)",\s*"([^"]+)"\)/g)].map(x => `${x[1]}>${x[2]}`).sort());
  check(`${file} ${name} matches index.html's alias pairs`, m && pairs === pagePairs, `${file} has ${JSON.parse(pairs).length} pairs, the page ${JSON.parse(pagePairs).length}`);
}

// 2-4. a made-up Sleeper players file (Sleeper's field names; ids invented)
const sl = {
  s1: { full_name: 'Chig Okonkwo', position: 'TE', team: 'WAS', active: true },
  s2: { full_name: 'Kenny Gainwell', position: 'RB', team: 'TB', active: true },
  s3: { full_name: 'Zonovan Knight', position: 'RB', team: 'ARI', active: true },
  s4: { full_name: 'Matt Hibner', position: 'TE', team: 'BAL', active: true },
  s5: { full_name: 'Gabe Davis', position: 'WR', team: 'BUF', active: true },
  s6: { full_name: 'Travis Hunter', position: 'CB', fantasy_positions: ['CB', 'WR'], team: 'JAX', active: true },
  s7: { full_name: "Ja'Marr Chase", position: 'WR', team: 'CIN', active: true },
  s8: { full_name: 'Amon-Ra St. Brown', position: 'WR', team: 'DET', active: true },
  s9: { full_name: 'Michael Pittman Jr.', position: 'WR', team: 'IND', active: true },
  s10: { full_name: 'José Example', position: 'RB', team: 'NYJ', active: true },             // accents
  s11: { full_name: 'Josh Allen', position: 'QB', team: 'BUF', active: true },
  s12: { full_name: 'Josh Allen', position: 'LB', team: 'JAX', active: true },              // same name, not a fantasy position
  s13: { full_name: 'Sam Safety', position: 'S', fantasy_positions: ['S', 'DB'], team: 'NE', active: true },   // IDP only
  s14: { full_name: 'Coming Back', position: 'RB', team: null, active: true, years_exp: 0, metadata: { rookie_year: '2027' } },     // a prospect on Sleeper before the NFL draft
  s15: { full_name: 'Ray Rookie', position: 'WR', team: 'NYJ', active: true, years_exp: 0, metadata: { rookie_year: '2026' } },
  s16: { full_name: 'Val Veteran', position: 'WR', team: 'NYJ', active: true, years_exp: 6, metadata: { rookie_year: '2020' } },
  s17: { full_name: 'No Class', position: 'TE', team: 'NYJ', active: true, years_exp: 0, metadata: null },
  s18: { full_name: 'No Years', position: 'TE', team: 'NYJ', active: true, years_exp: null, metadata: { rookie_year: '2026' } },
};
const ktc = [
  ['Chigoziem Okonkwo', 'TE', 's1'], ['Kenneth Gainwell', 'RB', 's2'], ['Bam Knight', 'RB', 's3'], ['Matthew Hibner', 'TE', 's4'],
  ['Gabriel Davis', 'WR', 's5'], ['Travis Hunter', 'WR', 's6'], ["Ja'Marr Chase", 'WR', 's7'], ['Amon-Ra St. Brown', 'WR', 's8'],
  ['Michael Pittman', 'WR', 's9'], ['Jose Example', 'RB', 's10'], ['Josh Allen', 'QB', 's11'],
].map(([playerName, position, want]) => ({ raw: { playerName, position, team: 'X', superflexValues: { value: 1000 }, oneQBValues: { value: 900 } }, want }));
const idx = job.sleeperIndex(sl);
const out = job.normalize(ktc.map(x => x.raw), idx);
ktc.forEach((x, i) => check(`Sleeper ID for ${x.raw.playerName}`, out[i].sleeperId === x.want, `got ${out[i].sleeperId || 'none'}, want ${x.want}`));
const names = job.buildNames(sl).p;
check('Travis Hunter in the names file as WR', names.s6 && names.s6[1] === 'WR', JSON.stringify(names.s6 || null));
check('IDP-only player left out of the names file', !names.s13, JSON.stringify(names.s13 || null));
check('defensive namesake left out of the names file', !names.s12, JSON.stringify(names.s12 || null));
check('5th column: his class for a man with no season behind him, nothing for a veteran or when Sleeper doesn\'t say', JSON.stringify([names.s14, names.s15, names.s16, names.s17, names.s18]) === JSON.stringify([['Coming Back', 'RB', '', 0, 2027], ['Ray Rookie', 'WR', 'NYJ', 0, 2026], ['Val Veteran', 'WR', 'NYJ', 6], ['No Class', 'TE', 'NYJ', 0], ['No Years', 'TE', 'NYJ', 0, 2026]]), JSON.stringify([names.s14, names.s15, names.s16, names.s17, names.s18]));

// (Dec 14, Gemini's trade calculator confirmation TC-C3) yesterday's Sleeper ID fills today's miss only while today's
// Sleeper list still has it under the same offensive position; a match found today is never replaced
const today = { s1: sl.s1, s6: sl.s6, s13: sl.s13 };   // s1 TE, s6 two-way CB/WR, s13 IDP-only; s2 gone from the list
const miss = [['Chigoziem Okonkwo', 'TE'], ['Travis Hunter', 'WR'], ['Kenneth Gainwell', 'RB'], ['Sam Safety', 'WR'], ['Josh Allen', 'QB']]
  .map(([playerName, position]) => ({ playerName, position }));
miss[4].sleeperId = 's11';   // matched today
const prev = [['Chigoziem Okonkwo', 'TE', 's1'], ['Travis Hunter', 'WR', 's6'], ['Kenneth Gainwell', 'RB', 's2'], ['Sam Safety', 'WR', 's13'], ['Josh Allen', 'QB', 's99']]
  .map(([playerName, position, sleeperId]) => ({ playerName, position, sleeperId }));
const kept = typeof job.keepPrevIds === 'function' ? job.keepPrevIds(miss, prev, today) : null;
check('yesterday\'s ID kept when today\'s list still has it at his position (TE; the two-way WR)', kept && miss[0].sleeperId === 's1' && miss[1].sleeperId === 's6', JSON.stringify(miss.slice(0, 2)));
check('yesterday\'s ID dropped when it is gone from today\'s list, or there under another position (IDP only)', kept && !miss[2].sleeperId && !miss[3].sleeperId && kept.dropped === 2, JSON.stringify({ kept, a: miss[2].sleeperId, b: miss[3].sleeperId }));
check('a match found today is never replaced by yesterday\'s', miss[4].sleeperId === 's11' && kept && kept.filled === 2, JSON.stringify({ id: miss[4].sleeperId, kept }));

// 7. the draft file: is the draft all there?
{ const now = (last, rounds) => ({ season: 2027, last, rounds }), was = (last, x = {}) => ({ season: 2027, last, whole: false, picks: {}, ...x }), W = job.draftWhole;
  check('the draft file isn\'t whole before Round 7, nor the first time Round 7 is in, nor while picks are still being added', !W(now(180, 5), was(180)) && !W(now(230, 7), null) && !W(now(230, 7), { season: 2026, last: 230, whole: true, picks: {} }) && !W(now(230, 7), was(224)) && !W(now(255, 7), was(230, { whole: true })), 'one of them counted as whole');
  check('... and is once a run finds nothing added', W(now(255, 7), was(255)) && W(now(255, 7), was(255, { whole: true })), 'not whole');
  check('a file from before this was written: whole with a Round 7 pick, not without', W({ season: 2026, last: 257, rounds: 7 }, { season: 2026, picks: { 'a b|WR': { pick: 250, rd: 7 } } }) && !W({ season: 2026, last: 257, rounds: 7 }, { season: 2026, picks: { 'a b|WR': { pick: 100, rd: 3 } } }), 'wrong'); }

console.log(`## KTC name matching: ${fails.length ? `${fails.length} failed` : `all ${ok.length} passed`}`);
fails.forEach(f => console.log(`- FAIL ${f}`));
process.exit(fails.length ? 1 : 0);
