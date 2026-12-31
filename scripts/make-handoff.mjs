#!/usr/bin/env node
// Build gemini-handoff.md: one file with the site's code plus small samples of every data file,
// so an outside reviewer sees the real code and field names without megabytes of raw data.
// Usage: node scripts/make-handoff.mjs [repoRoot] [outBase.md] [--pages]
// Writes <outBase>-backend.md and <outBase>-ui-N.md (index.html split at section boundaries, about 280 KB max each).
// The output is gitignored. Nothing here talks to the network.
import fs from 'fs';
import path from 'path';
import { execSync } from 'child_process';

const ARGS = process.argv.slice(2).filter(a => !a.startsWith('--'));
const ROOT = path.resolve(ARGS[0] || '.');
const OUT = path.resolve(ARGS[1] || path.join(ROOT, 'gemini-handoff.md'));
const rel = p => path.relative(ROOT, p).split(path.sep).join('/');
const exists = p => fs.existsSync(p);
const read = p => fs.readFileSync(p, 'utf8');
const kb = n => `${(n / 1024).toFixed(1)} KB`;

// Code to include in full. prospects.html is frozen and skipped; research/ and backtests are one-off.
// The other pages embed large data tables (the rookie trackers are 0.4-0.6 MB each); add them with --pages.
const PAGES = process.argv.includes('--pages');
const CODE_FILES = ['index.html', ...(PAGES ? ['bucket-explorer.html', 'draft-board.html', 'keeper.html', 'rookie-wr-tracker.html', 'rookie-rb-tracker.html', 'rookie-te-tracker.html'] : [])];
const CODE_DIRS = ['scripts', 'scripts/refresh', 'scripts/predraft', '.github/workflows'];
const CODE_EXT = /\.(mjs|js|py|ya?ml)$/;
const SKIP_DIRS = /(^|\/)(__pycache__|research|node_modules)(\/|$)/;

// Data: everything JSON / CSV in the repo root and data/ (recursively), sampled.
const DATA_ROOTS = ['.', 'data'];
const DATA_EXT = /\.(json|csv)$/;

const FROZEN = [
  'Model B (rookie hit-odds model)',
  'rules v2 (PRICEY / CHEAP)',
  'prospects.html',
  'NOTES.md',
  '1QB pick aging',
];

function git(cmd) { try { return execSync(`git -C "${ROOT}" ${cmd}`, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim(); } catch (e) { return ''; } }

function listCode() {
  const files = CODE_FILES.map(f => path.join(ROOT, f)).filter(exists);
  for (const d of CODE_DIRS) {
    const dir = path.join(ROOT, d);
    if (!exists(dir)) continue;
    for (const f of fs.readdirSync(dir)) {
      const p = path.join(dir, f);
      if (fs.statSync(p).isFile() && CODE_EXT.test(f) && !SKIP_DIRS.test(rel(p)) && f !== 'make-handoff.mjs') files.push(p);
    }
  }
  return [...new Set(files)];
}

function listData() {
  const out = [];
  const walk = (dir, deep) => {
    if (!exists(dir)) return;
    for (const f of fs.readdirSync(dir)) {
      const p = path.join(dir, f);
      const st = fs.statSync(p);
      if (st.isDirectory()) { if (deep && !SKIP_DIRS.test(rel(p))) walk(p, true); }
      else if (DATA_EXT.test(f) && !/gemini-handoff/.test(f) && !/package(-lock)?\.json$/.test(f)) out.push(p);
    }
  };
  walk(ROOT, false);
  walk(path.join(ROOT, 'data'), true);
  // folders of same-shape files (data/fc variants, one stats file per season, the daily signal log): keep the
  // manifest / index plus the newest 1-2 files, and note how many were skipped
  const byDir = {};
  out.forEach(p => { (byDir[path.dirname(p)] = byDir[path.dirname(p)] || []).push(p); });
  const keep = [], skipped = {};
  for (const [dir, L] of Object.entries(byDir)) {
    if (dir === ROOT || dir === path.join(ROOT, 'data') || L.length <= 3) { keep.push(...L); continue; }
    const meta = L.filter(p => /(manifest|index)\.json$/.test(p));
    const rest = L.filter(p => !meta.includes(p)).sort();
    const pref = rest.filter(p => /fc-sf-ppr1-none\.json$/.test(p));
    const newest = pref.length ? pref : rest.slice(-2);
    keep.push(...meta, ...newest);
    skipped[rel(dir)] = { total: L.length, shown: meta.length + newest.length };
  }
  listData.skipped = skipped;
  return keep.sort();
}

// Keep the shape, cut the bulk: arrays -> first 2 items (+ count), objects with many keys -> first 3 keys (+ count),
// long strings trimmed. Applied recursively, so nested tables stay readable.
function shrink(v, depth = 0) {
  if (Array.isArray(v)) {
    // short arrays of plain values are column lists or table rows: keep them whole so field names show
    if (v.length <= 40 && v.every(x => x === null || typeof x !== 'object')) return v.map(x => (typeof x === 'string' && x.length > 160 ? x.slice(0, 160) + '…' : x));
    const head = v.slice(0, 2).map(x => shrink(x, depth + 1));
    if (v.length > 2) head.push(`… ${v.length - 2} more (${v.length} total)`);
    return head;
  }
  if (v && typeof v === 'object') {
    const keys = Object.keys(v);
    const many = keys.length > 12 && depth > 0;
    const pick = many ? keys.slice(0, 3) : keys;
    const o = {};
    for (const k of pick) o[k] = shrink(v[k], depth + 1);
    if (many) o['…'] = `${keys.length - 3} more keys (${keys.length} total)`;
    return o;
  }
  if (typeof v === 'string' && v.length > 160) return v.slice(0, 160) + '…';
  return v;
}

function dataBlock(p) {
  const size = fs.statSync(p).size;
  const name = rel(p);
  if (p.endsWith('.csv')) {
    const lines = read(p).split(/\r?\n/).filter(Boolean);
    return `### ${name} (${kb(size)}, ${lines.length - 1} rows)\n\n\`\`\`csv\n${lines.slice(0, 3).map(l => l.length > 600 ? l.slice(0, 600) + '…' : l).join('\n')}\n\`\`\`\n`;
  }
  let j;
  try { j = JSON.parse(read(p)); } catch (e) { return `### ${name} (${kb(size)})\n\n(not valid JSON: ${e.message})\n`; }
  const top = Array.isArray(j) ? `array of ${j.length}` : `keys: ${Object.keys(j).join(', ')}`;
  return `### ${name} (${kb(size)}; ${top})\n\n\`\`\`json\n${JSON.stringify(shrink(j), null, 1)}\n\`\`\`\n`;
}

const fence = p => (p.endsWith('.py') ? 'python' : /\.ya?ml$/.test(p) ? 'yaml' : p.endsWith('.html') ? 'html' : 'javascript');

const commit = process.env.HANDOFF_COMMIT || git('rev-parse --short HEAD') || git('rev-parse --short origin/main') || 'unknown';
const dirty = git('status --porcelain') ? ' (working tree has uncommitted changes)' : '';
const code = listCode();
const data = listData();

const MAX = 280 * 1024;   // per file, so one upload never clips
const header = part => `# Dynasty trade calc: handoff for review (${part})

- Repo: calverrd/dynasty-trade-calc, live at https://calverrd.github.io/dynasty-trade-calc
- Commit: ${commit}${dirty}
- Built: ${new Date().toISOString()}
- Main app: index.html, one page with tabs: Trade chart · Trade calculator · League · Stats (Players / Schedule Edge / Usage Chart) · Scout & Waivers (Injury fill-ins, Playoff schedule, Buys & sells, Risers / Fallers, Depth Charts, Best Available) · Profile Buckets (bucket-explorer.html) · Rookies (rookie-*-tracker.html) · Prospects · Draft Board · How it works
- Frozen until the Jan 11 audit (review, don't propose edits): ${FROZEN.join('; ')}
- Files in this handoff: ${'${FILES}'}
`;
const outs = [];   // [name, text]
const base = OUT.replace(/\.md$/, '');

// backend: data samples + scripts + workflows
const backCode = code.filter(p => !p.endsWith('.html'));
const sk = listData.skipped || {};
let back = header('backend: data samples, scripts, workflows') + `
- Not here: index.html and the other pages (the ui files), prospects.html (frozen), research / one-off backtest scripts, paid data (never committed).
- Data samples keep the shape and cut the bulk: arrays of records cut to 2 with a count, big objects to 3 keys; column lists stay whole.
${Object.entries(sk).map(([d, v]) => `- ${d}/: ${v.total} files of the same shape, ${v.shown} shown`).join('\n')}

## Data samples (${data.length} files)

${data.map(dataBlock).join('\n')}
## Scripts and workflows (${backCode.length} files)

`;
for (const p of backCode) back += `### ${rel(p)}\n\n\`\`\`${fence(p)}\n${read(p)}\n\`\`\`\n\n`;
outs.push([`${base}-backend.md`, back]);

// ui: each page split at section comments ("// ---- ") or script / section tags, under MAX per file
for (const p of code.filter(p => p.endsWith('.html'))) {
  const lines = read(p).split('\n');
  const cuts = [];   // [startLine, endLine)
  let start = 0, size = 0, lastBreak = -1;
  for (let i = 0; i < lines.length; i++) {
    if (/^\s*(\/\/ ----|<script|<\/script>|<!-- )/.test(lines[i]) && i > start) lastBreak = i;
    size += lines[i].length + 1;
    if (size > MAX - 8 * 1024 && lastBreak > start) { cuts.push([start, lastBreak]); start = lastBreak; size = lines.slice(start, i + 1).join('\n').length; lastBreak = -1; }
  }
  cuts.push([start, lines.length]);
  const stem = path.basename(p, '.html');
  cuts.forEach(([a, b], k) => {
    const nm = `${base}-${stem === 'index' ? 'ui' : stem}-${k + 1}.md`;
    const txt = header(`${rel(p)} part ${k + 1} of ${cuts.length}, lines ${a + 1}–${b}`) + `
- ${rel(p)} is ${kb(fs.statSync(p).size)} in all, split at section boundaries. Part ${k + 1} of ${cuts.length}${k + 1 < cuts.length ? '; the next part continues at line ' + (b + 1) : ''}.

\`\`\`html
${lines.slice(a, b).join('\n')}
\`\`\`
`;
    outs.push([nm, txt]);
  });
}
const names = outs.map(([n]) => path.basename(n)).join(', ');
for (const [n, t] of outs) {
  const final = t.replace('${FILES}', names);
  fs.writeFileSync(n, final);
  console.log(`${path.basename(n)}: ${kb(Buffer.byteLength(final))}`);
}
