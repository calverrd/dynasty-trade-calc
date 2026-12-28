// One-off (Dec 27 2026, branch safari-look, not for main): is the right side of a framed page really cut off in this engine? Runs after check_tidy's own setup (see .github/workflows/safari-look.yml).
// A blue mark on the page's left edge and a red one on its right; the picture says where they are drawn, whatever the engine reports as a width.
console.log('LOOK engine', browser.version());
for (const tidy of ['1', '0']) for (const w of [1280, 1024]) for (const force of ['as is', 'class on', 'class off']) {
  if (force !== 'as is' && (tidy === '0' || w === 1024)) continue;
  const { ctx, page, ev, until } = await open({ width: w, height: 900, store: { dtc_tidy: tidy } }); await until(READY); await settle(page, 1000);
  if (force !== 'as is') await page.evaluate(on => document.documentElement.classList.toggle('frame-zoom', on), force === 'class on');
  for (const t of Object.keys(FRAMES)) {
    const f = await frameOf(page, ev, t); if (!f) { console.log('LOOK', w, t, 'never came'); continue; } await page.evaluate(() => scrollTo(0, 0)); await settle(page, 600);
    const el = await f.frameElement(), box = await el.boundingBox(), n = `${tidy === '1' ? 'new' : 'usual'}_${w}_${force.replace(' ', '')}_${t}`; await page.screenshot({ path: `look/${n}.png` });
    const st = await f.evaluateHandle(() => { const m = (c, side) => { const d = document.createElement('div'); d.style.cssText = `position:absolute;top:0;${side}:0;width:12px;height:600px;background:${c};z-index:99999`; document.documentElement.appendChild(d); return d; }; const p = document.documentElement.style.position; document.documentElement.style.position = 'relative'; return { a: m('rgb(0,0,255)', 'left'), b: m('rgb(255,0,0)', 'right'), p }; });
    const inner = await f.evaluate(s => { const D = document.documentElement, r = s.b.getBoundingClientRect(), q = document.elementFromPoint(r.left + 6, 300); return { inner: innerWidth, client: D.clientWidth, scroll: D.scrollWidth, html: D.getBoundingClientRect().width, body: document.body.offsetWidth, red: [r.left, r.right], hit: q === s.b }; }, st);
    const shot = (await page.screenshot()).toString('base64'), drawn = await page.evaluate(async s => { const i = new Image(); i.src = 'data:image/png;base64,' + s; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, i.width, i.height).data, X = { blue: [], red: [] };
      for (let x = 0; x < i.width; x++) { let b = 0, r = 0; for (let y = 0; y < i.height; y++) { const k = 4 * (y * i.width + x); if (d[k] < 20 && d[k + 1] < 20 && d[k + 2] > 235) b++; if (d[k] > 235 && d[k + 1] < 20 && d[k + 2] < 20) r++; } if (b > 150) X.blue.push(x); if (r > 150) X.red.push(x); }
      return { blue: X.blue.length ? [X.blue[0], X.blue.at(-1)] : 0, red: X.red.length ? [X.red[0], X.red.at(-1)] : 0 }; }, shot);
    await f.evaluate(s => { s.a.remove(); s.b.remove(); document.documentElement.style.position = s.p; }, st);
    console.log('LOOK', JSON.stringify({ n, cut: !drawn.red, frame: [box.x, box.x + box.width].map(Math.round), drawn, ...inner, cls: await page.evaluate(() => document.documentElement.classList.contains('frame-zoom')), hubInner: await page.evaluate(() => innerWidth) }));
  }
  const p = await page.evaluate(() => { const D = document.createElement('div'), t = document.createElement('iframe'); D.style.cssText = 'position:absolute;left:0;top:0;zoom:2'; t.style.cssText = 'width:100px;height:20px;border:0'; D.appendChild(t); document.documentElement.appendChild(D); const e = t.contentDocument.documentElement, o = [e.clientWidth, e.scrollWidth, t.contentWindow.innerWidth, e.getBoundingClientRect().width]; D.remove(); return o; });
  console.log('LOOK the small frame', tidy, w, force, JSON.stringify(p)); await ctx.close();
}
await browser.close(); process.exit(0);
