// J78, step 1: the page's own partner fit (computeFit, taken out of index.html as it stands) for the teams of J74. No result read. -> TRADE_LAB/fit/NAME.json: for each of the league's four teams, every other team's fit, 0 to 100
//   node partner.mjs TRADE_LAB
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const LAB = process.argv[2], ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..'); if (!LAB) { console.error('usage: node partner.mjs TRADE_LAB'); process.exit(1); }
const page = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8'), i = page.indexOf('    function computeFit(allRows) {'), j = page.indexOf('\n    }\n', i); if (i < 0 || j < 0) throw new Error("computeFit isn't where it was");
const fitFor = new Function('ME', 'allRows', `${page.slice(i, j + 6)}\n return computeFit(allRows);`), J = f => JSON.parse(fs.readFileSync(f, 'utf8')); fs.mkdirSync(path.join(LAB, 'fit'), { recursive: true }); let n = 0;
for (const file of fs.readdirSync(path.join(LAB, 'finds')).filter(f => f.endsWith('.json')).sort()) {
  const L = J(path.join(LAB, 'leagues', file)), F = J(path.join(LAB, 'finds', file)), pos = Object.fromEntries(L.ktc.players.map(p => [Number(p.sleeperId) - 9000000, p.position]));
  const rows = F.rosters.map((t, o) => { const posTotals = { QB: 0, RB: 0, WR: 0, TE: 0, PICK: 0 }; t.forEach(m => { if (!(pos[m] in posTotals)) throw new Error(`${file}: man ${m} has no position`); posTotals[pos[m]] += F.val[m][0] || 0; }); return { o: `o${o}`, posTotals }; });      // getLeaguePartnerProfiles' totals: the page's value of every man on the roster, by position
  const out = F.teams.map(t => { const f = fitFor(`o${t.me}`, rows); if (Object.keys(f).length !== rows.length - 1) throw new Error(`${file}: a team without a fit`); return rows.map((r, o) => (o === t.me ? null : f[r.o].score)); });
  fs.writeFileSync(path.join(LAB, 'fit', file), JSON.stringify(out)); n += out.length; }
console.log(`${n} teams`);
