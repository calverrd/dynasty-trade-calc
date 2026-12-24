#!/usr/bin/env node
/**
 * Playwright checks for report.html (live smoke + Pass #2 regression fixtures).
 * Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] node tests/site/check_report.mjs [repoRoot]
 *
 * (Dec 17, saved from Gemini's draft on swarm/dec-updates; in site-checks.yml once the Weekly Report part 2 fixes landed.)
 * Changed from the draft: Playwright from PW_MODULE / CHROME_PATH, outside hosts stubbed (offline fonts counted as page
 * errors), and the editions path data/reports/ (the draft had data/report/, so nothing was injected). The page before the
 * fixes fails at the first fixture assertion ("mostly priced").
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const { chromium } = await import(process.env.PW_MODULE || 'playwright');

const ROOT = path.resolve(process.argv[2] || '.');
const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
};

function startServer(root) {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
      const rel = urlPath === '/' ? 'index.html' : urlPath.replace(/^\/+/, '');
      const full = path.resolve(root, rel);
      if (!full.startsWith(root) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
        res.writeHead(404);
        res.end('Not found');
        return;
      }
      const ext = path.extname(full).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(full).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => {
      const { port } = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${port}` });
    });
  });
}

// Synthetic Pass #2 overlay injected into the live edition JSON so every edge case is exercised.
function injectPass2Fixtures(ed) {
  const cheap = ed?.graded?.value?.cheap ?? 4100;
  const clone = structuredClone(ed);
  clone.up = [
    {
      n: 'Fixture Priced Riser', pos: 'WR', tm: 'LA', was: 42, now: 64, d: 22,
      exp: 13.8, g_now: 3, fp_now: 15.2, xfp_now: 12.1, inj: '', lim: false,
      ktc_sf: cheap + 1500, why: ['Targets up'], log: [[14, 'ARI', 88, 0, 9, 16.4, 13.0, 66]],
    },
    {
      n: 'Fixture Cheap Riser', pos: 'RB', tm: 'GB', was: 30, now: 52, d: 22,
      exp: 11.4, g_now: 3, fp_now: 11.0, xfp_now: 10.8, inj: '', lim: false,
      ktc_sf: Math.max(500, cheap - 1200), why: ['Carries up'], log: [[14, 'CHI', 65, 16, 3, 12.1, 11.5, 54]],
    },
    {
      n: 'Fixture Doubtful Riser', pos: 'TE', tm: 'MIN', was: 25, now: 48, d: 23,
      exp: 9.6, g_now: 3, fp_now: 9.2, xfp_now: 8.8, inj: 'Doubtful', lim: false,
      ktc_sf: 2200, why: ['Snaps up'], log: [[14, 'DET', 78, 0, 7, 10.0, 9.1, 50]],
    },
    // (Dec 23) two the column wrote no note for: one still small, one not
    {
      n: 'Fixture Small Riser', pos: 'WR', tm: 'NO', was: 20, now: 44, d: 24,
      exp: 5.1, g_now: 3, fp_now: 6.0, xfp_now: 5.5, inj: '', lim: false,
      ktc_sf: 700, why: ['Targets up'], log: [[14, 'TB', 60, 0, 5, 6.1, 5.4, 44]],
    },
    {
      n: 'Fixture Unnoted Riser', pos: 'WR', tm: 'NYJ', was: 40, now: 60, d: 20,
      exp: 8, g_now: 3, fp_now: 9.0, xfp_now: 8.5, inj: '', lim: false,
      ktc_sf: 1500, why: ['Targets up'], log: [[14, 'BUF', 70, 0, 6, 9.1, 8.4, 60]],
    },
    ...(clone.up || []),
  ];
  clone.hot = [
    ['Fixture Priced Riser', 'WR', 'LA', 10, 16.5, 11.2],
    ...(clone.hot || []),
  ];
  clone.live = [
    {
      n: 'Fixture Rookie Hit Y2', pos: 'WR', mark: 14, was: 72, now: 84,
      stage: 'y2', g: 12, ppg: 15.6, rky_hit: 1,
    },
    ...(clone.live || []),
  ];
  return clone;
}

function injectPass2Article(art) {
  const clone = structuredClone(art || { takes: [], notes: {} });
  clone.notes = {
    ...(clone.notes || {}),
    'Fixture Priced Riser': { tag: 'BUY', t: 'Takeaway 1. Role score 42 to 64.' },
    'Fixture Cheap Riser': { tag: 'BUY', t: 'Takeaway 2. Role score 30 to 52.' },
    'Fixture Doubtful Riser': { tag: 'WATCH', t: 'Role score 25 to 48.' },
  };
  return clone;
}

function injectFutureStreamers(sm) {
  const clone = structuredClone(sm);
  const futureIso = new Date(Date.now() + 72 * 3600 * 1000).toISOString().slice(0, 16) + 'Z';
  clone.ko = { ...(clone.ko || {}), GB: futureIso, LA: futureIso };
  const cols = clone.dcols || ['tm', 'opp', 'home', 'day', 'own', 'proj'];
  if (!clone.dst || !clone.dst.length) {
    const row = cols.map((c) => ({ tm: 'GB', opp: 'CHI', home: true, day: 'Sun', own: 35, proj: 8.4 }[c] ?? null));
    clone.dst = [row];
  } else {
    const tmIdx = cols.indexOf('tm');
    if (tmIdx >= 0) {
      for (const r of clone.dst) clone.ko[r[tmIdx]] = futureIso;
    }
  }
  return clone;
}

// (Dec 17) outside hosts other than Sleeper (fonts, CDNs) answer empty, as the other site checks do, so an offline run
// doesn't count a blocked font as a page error. Registered first: Playwright tries the newest route first.
const stubExternal = (page) => page.route(/^https?:\/\/(?!127\.0\.0\.1|localhost)/, (route) => route.fulfill({ status: 200, body: '' }));

async function runSmoke(browser, baseUrl, viewport) {
  const context = await browser.newContext({ viewport });
  const page = await context.newPage();
  const errs = [];
  page.on('pageerror', (e) => errs.push(`pageerror: ${e.message}`));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(`console.error: ${m.text()}`); });
  await stubExternal(page);

  await page.route('https://api.sleeper.app/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
  );

  await page.goto(`${baseUrl}/report.html`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(250);

  // Click through every sub-tab present in the rendered nav
  const tabs = await page.locator('[data-tab]').all();
  for (const tab of tabs) {
    await tab.click();
    await page.waitForTimeout(120);
  }

  assert.equal(errs.length, 0, `Errors at ${viewport.width}x${viewport.height}: ${errs.join(' | ')}`);
  await context.close();
}

async function runPass2Fixtures(browser, baseUrl) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();
  const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  await stubExternal(page);

  // (Dec 17, Gemini's review) a made-up synced league, so the Streamers tab really asks Sleeper (before, no league was
  // saved, no request fired and the cache check below could not fail)
  await page.addInitScript(() => { try { localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: '900000000000000001', name: 'Test League', me: 'Team1' }])); } catch (e) { /* */ } });
  // Stub Sleeper API with 500 first to verify empty league results are NOT cached in sessionStorage
  let sleeperShouldFail = true, sleeperCalls = 0;
  await page.route('https://api.sleeper.app/**', (route) => {
    sleeperCalls++;
    if (sleeperShouldFail) {
      return route.fulfill({ status: 500, contentType: 'application/json', body: '{}' });
    }
    const url = route.request().url();
    if (url.endsWith('/rosters')) {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([{ owner_id: 'u1', players: [] }]) });
    }
    // Synced league WITHOUT a DEF starting slot (verifies !defOk + no empty .sm-tags)
    return route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ league_id: 'lg1', name: 'NoDefLeague', roster_positions: ['QB', 'RB', 'WR', 'TE', 'FLEX'] }),
    });
  });

  // Intercept report edition, article, and streamers JSONs to inject deterministic Pass #2 rows
  await page.route('**/data/reports/*.json*', async (route) => {
    const url = route.request().url();
    const resp = await route.fetch();
    if (!resp.ok() || url.includes('index.json')) return route.fulfill({ response: resp });
    const data = await resp.json();
    const patched = Array.isArray(data.up) ? injectPass2Fixtures(data)
      : (data.takes || data.notes) ? injectPass2Article(data)
      : data;
    return route.fulfill({ response: resp, body: JSON.stringify(patched) });
  });

  await page.route('**/data/streamers.json*', async (route) => {
    const resp = await route.fetch();
    if (!resp.ok()) return route.fulfill({ response: resp });
    const patched = injectFutureStreamers(await resp.json());
    return route.fulfill({ response: resp, body: JSON.stringify(patched) });
  });

  await page.goto(`${baseUrl}/report.html`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(300);

  // 1. Movers tab: position filter, mostly priced pill, also Running hot chip, Doubtful hides Expect
  const moversTab = page.locator('[data-tab="movers"]');
  if (await moversTab.count()) await moversTab.first().click();

  const pricedCard = page.locator('article', { hasText: 'Fixture Priced Riser' }).first();
  await pricedCard.waitFor({ state: 'visible' });
  const pricedText = await pricedCard.innerText();
  assert.match(pricedText, /mostly priced/i, 'Expected "mostly priced" pill on 4,100+ BUY riser');
  assert.match(pricedText, /also Running hot/i, 'Expected "also Running hot" chip on hot mover');

  const cheapCard = page.locator('article', { hasText: 'Fixture Cheap Riser' }).first();
  assert.doesNotMatch(await cheapCard.innerText(), /mostly priced/i, 'Cheap BUY riser should not show "mostly priced"');

  const doubtfulCard = page.locator('article', { hasText: 'Fixture Doubtful Riser' }).first();
  assert.doesNotMatch(await doubtfulCard.innerText(), /Expect/i, 'Doubtful mover should hide Expect next (HURT)');

  // (Dec 23) a riser with no note: WATCH when he's expected under 8 points a game, as Scout; no tag at 8 or more. Both looks
  const tagsNow = () => page.evaluate(() => Object.fromEntries(['Fixture Small Riser', 'Fixture Unnoted Riser', 'Fixture Cheap Riser'].map((n) => {
    const a = [...document.querySelectorAll('article')].find((x) => x.textContent.includes(n)); return [n, a ? [...a.querySelectorAll('.n-tag, .pill')].map((t) => t.textContent.trim()).filter((t) => /^[A-Z][A-Z -]+$/.test(t)) : null]; })));
  const all = page.locator('[data-open="mvup"]').first();
  if (await all.count()) await all.click();
  assert.deepEqual(await tagsNow(), { 'Fixture Small Riser': ['WATCH'], 'Fixture Unnoted Riser': [], 'Fixture Cheap Riser': ['BUY'] }, 'New look: a small riser with no note reads WATCH');

  // Position toggle filters Movers cleanly
  await page.locator('[data-pos="TE"]').first().click();
  assert.equal(await page.locator('article', { hasText: 'Fixture Priced Riser' }).count(), 0, 'WR should be filtered out on TE');
  assert.ok(await page.locator('article', { hasText: 'Fixture Doubtful Riser' }).count() >= 1, 'TE should stay visible on TE');
  await page.locator('[data-pos="ALL"]').first().click();

  // 2. Odds tab: rky_hit renders "another 14+ PPG ... (hit as rookie)" with Year 2–3 retained
  const oddsTab = page.locator('[data-tab="odds"]');
  if (await oddsTab.count()) await oddsTab.first().click();
  const bodyOdds = await page.locator('body').innerText();
  assert.match(bodyOdds, /Fixture Rookie Hit Y2/, 'Synthetic live rookie-hit entry should render');
  assert.match(bodyOdds, /another 14\+ PPG.*hit as rookie/i, 'Expected "another X+ PPG ... (hit as rookie)" label');

  // 3. Streamers tab: D/ST pill renders D/ST list without offensive empty banner or empty .sm-tags
  const smTab = page.locator('[data-tab="streamers"], [data-tab="stream"]').first();
  if (await smTab.count()) await smTab.click();
  const dstPill = page.locator('[data-smpos="DST"]').first();
  await dstPill.waitFor({ state: 'visible' });
  await dstPill.click();
  const smText = await page.locator('body').innerText();
  assert.match(smText, /D\/ST/, 'D/ST section should render when DST pill is active');
  assert.doesNotMatch(smText, /No players in the pinch range this week\./, 'Offensive empty banner must not appear on DST pill');

  const emptyTags = await page.evaluate(() =>
    [...document.querySelectorAll('.sm-tags')].filter((el) => el.innerHTML.trim() === '').length
  );
  assert.equal(emptyTags, 0, 'Should never render empty <div class="sm-tags">');

  // 4. Verify failed Sleeper fetch did NOT cache an empty league list in sessionStorage
  const badCache = await page.evaluate(() => {
    for (let i = 0; i < sessionStorage.length; i++) {
      const k = sessionStorage.key(i);
      const raw = sessionStorage.getItem(k);
      if (raw && raw.includes('"lg":[]')) return k;
    }
    return null;
  });
  assert.equal(badCache, null, `Empty Sleeper response must not be cached in sessionStorage (${badCache})`);

  assert.ok(sleeperCalls > 0, 'The Streamers tab should have asked Sleeper for the saved league (else the cache check proves nothing)');

  // Positive control: Sleeper healthy, a fresh load caches the full league list
  sleeperShouldFail = false;
  await page.evaluate(() => sessionStorage.clear());
  await page.reload({ waitUntil: 'networkidle' });
  const smTab2 = page.locator('[data-tab="streamers"], [data-tab="stream"]').first();
  if (await smTab2.count()) await smTab2.click();
  await page.waitForTimeout(600);
  const goodCache = await page.evaluate(() => { try { const c = JSON.parse(sessionStorage.getItem('dtc_stream_lg_v1') || 'null'); return c && Array.isArray(c.lg) ? c.lg.length : -1; } catch (e) { return -2; } });
  assert.equal(goodCache, 1, `A full league load should be cached (got ${goodCache})`);

  assert.equal(errs.length, 0, `Fixture pass pageerrors: ${errs.join(' | ')}`);
  await context.close();
}

// (Dec 18, Gemini WR-A1 / WR-A2) two empty-state / fallback cases, each failing on the page before its fix:
//  WR-A2: a league that starts a D/ST where every listed D/ST still to play is on another roster: the D/ST pill says they're
//         taken and offers "Show everyone" (before: "Every D/ST on this week's list has kicked off.")
//  WR-A1: an older edition whose trade values aren't on KTC's scale: Running hot keeps its fallback explanation (before:
//         the explanation was dropped because g.value was truthy while valTxt returned nothing)
async function runAuditFixes(browser, baseUrl) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();
  const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  await stubExternal(page);
  await page.addInitScript(() => { try { localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: '900000000000000002', name: 'Def League', me: 'Team1' }])); } catch (e) { /* */ } });
  let dstIds = [];
  await page.route('https://api.sleeper.app/**', (route) => {
    const url = route.request().url();
    if (url.endsWith('/users')) return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([{ user_id: 'u1', display_name: 'Team1' }, { user_id: 'u2', display_name: 'Other' }]) });
    if (url.endsWith('/rosters')) return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([{ owner_id: 'u1', players: [] }, { owner_id: 'u2', players: dstIds }]) });
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ league_id: 'lg2', name: 'Def League', roster_positions: ['QB', 'RB', 'WR', 'TE', 'FLEX', 'DEF'] }) });
  });
  await page.route('**/data/streamers.json*', async (route) => {
    const resp = await route.fetch();
    const sm = injectFutureStreamers(await resp.json());
    const cols = sm.dcols || ['tm']; const ti = cols.indexOf('tm');
    dstIds = (sm.dst || []).map((r) => (r[ti] === 'LA' ? 'LAR' : r[ti]));
    return route.fulfill({ response: resp, body: JSON.stringify(sm) });
  });
  await page.route('**/data/reports/*.json*', async (route) => {
    const url = route.request().url(); const resp = await route.fetch();
    if (!resp.ok() || url.includes('index.json') || url.includes('article')) return route.fulfill({ response: resp });
    const d = await resp.json();
    if (d.graded) d.graded.value = { unit: 'dp', hot_beat: 50, cold_beat: 40, seasons: '2016–2023' };   // an older edition's scale
    return route.fulfill({ response: resp, body: JSON.stringify(d) });
  });
  await page.goto(`${baseUrl}/report.html`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(300);
  // WR-A1: the hot / cold fallback text (Classic and New look share the rule; whichever renders)
  const smTab = page.locator('[data-tab="streamers"], [data-tab="stream"]').first();
  const body0 = await page.locator('body').innerText();
  const hc = page.locator('[data-tab="hotcold"], [data-tab="workload"], [data-tab="reg"]').first();
  if (await hc.count()) { await hc.click(); await page.waitForTimeout(200); }
  const body1 = await page.locator('body').innerText();
  assert.match(body0 + body1, /predates the Dec 8 re-test/, 'WR-A1: an edition off KTC\'s scale keeps the hot / cold fallback explanation');
  // WR-A2
  if (await smTab.count()) await smTab.click();
  await page.locator('[data-smpos="DST"]').first().click();
  await page.waitForTimeout(400);
  const t = await page.locator('body').innerText();
  assert.ok(dstIds.length > 0, 'WR-A2 fixture: some D/STs listed');
  assert.match(t, /Every D\/ST still to play this week is on someone else's roster/, 'WR-A2: all listed D/STs taken, not "kicked off"');
  assert.doesNotMatch(t, /Every D\/ST on this week's list has kicked off/, 'WR-A2: no kickoff message while games are still to play');
  await page.locator('[data-small="all"]').first().click();
  await page.waitForTimeout(300);
  assert.doesNotMatch(await page.locator('body').innerText(), /on someone else's roster/, 'WR-A2: "Show everyone" lists them');
  assert.equal(errs.length, 0, `audit-fix pageerrors: ${errs.join(' | ')}`);
  await context.close();
}

async function main() {
  const { server, baseUrl } = await startServer(ROOT);
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  try {
    await runSmoke(browser, baseUrl, { width: 1280, height: 800 });
    await runSmoke(browser, baseUrl, { width: 390, height: 844 });
    await runPass2Fixtures(browser, baseUrl);
    await runAuditFixes(browser, baseUrl);
    console.log('check_report.mjs: PASS (1280px smoke, 390px smoke, Pass #2 fixtures, Dec 18 audit fixes)');
  } finally {
    await browser.close();
    server.close();
  }
}

main().catch((err) => {
  console.error('check_report.mjs: FAIL ->', err.message || err);
  process.exit(1);
});