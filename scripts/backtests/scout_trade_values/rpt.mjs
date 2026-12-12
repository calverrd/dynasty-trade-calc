import { chromium } from '/opt/npm-tools/node_modules/playwright/index.mjs';
import http from 'http'; import fs from 'fs'; import path from 'path';
const root = process.env.SRC, O = process.env.OUTDIR, PORT = +process.env.PORT;
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : 'application/json' }); r.end(fs.readFileSync(f)); }).listen(PORT);
const br = await chromium.launch(); const R = {};
for (const [W, D] of [[390, 0], [1280, 0], [390, 1], [1280, 1]]) {
  const page = await br.newPage({ viewport: { width: W, height: 900 } }); const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.route(/fonts\.googleapis|fonts\.gstatic/, r => r.fulfill({ body: '' }));
  await page.goto(`http://localhost:${PORT}/report.html`); await page.waitForTimeout(2500);
  await page.evaluate(d => document.documentElement.classList.toggle('dark', !!d), D);
  const k = `${W}${D ? '_dark' : ''}`;
  // show all risers, open Coleman's game log
  await page.evaluate(() => { const b = [...document.querySelectorAll('button.more')].find(x => /Show all/.test(x.textContent)); if (b) b.click(); });
  await page.waitForTimeout(400);
  const card = await page.evaluateHandle(() => [...document.querySelectorAll('article.mv')].find(a => /Jonah Coleman/.test(a.textContent)) || null);
  const el = card.asElement();
  if (el) { await el.evaluate(a => { const d = a.querySelector('details.log'); if (d) d.open = true; }); await el.scrollIntoViewIfNeeded(); await page.waitForTimeout(200); await el.screenshot({ path: `${O}/coleman_${k}.png` }); R['coleman_' + k] = await el.evaluate(a => a.innerText); }
  const jj = await page.evaluateHandle(() => [...document.querySelectorAll('article.mv')].find(a => /Justin Jefferson/.test(a.textContent)) || null);
  if (jj.asElement()) await jj.asElement().screenshot({ path: `${O}/jefferson_${k}.png` });
  R['hint_' + k] = await page.evaluate(() => { const h = [...document.querySelectorAll('section h2')].find(x => /Role risers/.test(x.textContent)); return h ? h.parentElement.querySelector('.hint').innerText : 'none'; });
  await page.evaluate(() => { const d = document.querySelector('details.how'); if (d) d.open = true; });
  R['how_' + k] = await page.evaluate(() => { const d = document.querySelector('details.how'); return d ? [...d.querySelectorAll('p')].map(p => p.innerText).filter(t => /newest game/i.test(t)).join('\n') : 'none'; });
  R['article_' + k] = await page.evaluate(() => { const t = document.body.innerText; const i = t.indexOf('Justin Jefferson is getting'); return i >= 0 ? t.slice(i, i + 900) : 'not found'; });
  R['errors_' + k] = errs;
  if (W === 390 && !D) await page.screenshot({ path: `${O}/full_${k}.png`, fullPage: true });
  await page.close();
}
fs.writeFileSync(`${O}/r.json`, JSON.stringify(R, null, 1)); await br.close(); srv.close(); console.log('ok');
