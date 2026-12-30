// LOOK=old in front of a check: every page it opens has New layout saved as switched off (dtc_tidy = 'off'), as for somebody who went back to the old look. Without it a check gets
// the pages as a visitor does, New layout on (Dec 30 2026, the day it became the default). prices.mjs loads this ahead of the check; a choice the check saves itself wins.
//   LOOK=old node tests/site/prices.mjs run <check>
export const LOOKS = ['new', 'old'];
if (process.env.LOOK === 'old' && process.env.LOOK_FOR) {   // LOOK_FOR: set by prices.mjs for the check it starts, never by hand
  const pw = await import(process.env.PW_MODULE || 'playwright'), off = () => { try { if (localStorage.getItem('dtc_tidy') === null) localStorage.setItem('dtc_tidy', 'off'); } catch (e) { /* a page that keeps nothing */ } };
  for (const kind of ['chromium', 'webkit', 'firefox']) {
    const type = pw[kind], launch = type && type.launch.bind(type); if (!launch) continue;
    type.launch = async (...a) => {
      const b = await launch(...a), ctx = b.newContext.bind(b), one = b.newPage.bind(b), done = new WeakSet(), put = async c => { if (!done.has(c)) { done.add(c); await c.addInitScript(off); } return c; };
      b.newContext = async (...x) => put(await ctx(...x)); b.newPage = async (...x) => { const p = await one(...x); await put(p.context()); return p; };
      return b;
    };
  }
}
