// Which look a check opens the pages in (Dec 30 2026, the day New layout became the default). prices.mjs loads this ahead of every check:
//   LOOK=new   the pages as a visitor gets them. Nothing is touched here
//   LOOK=old   the switch saved as off (dtc_tidy = '0'), as for somebody who went back, in every page the check opens. A check that saves the switch itself wins
// OLD below names the checks that still need the old look, each with its reason. They measure or press that look's own parts; the numbers and the words are the same in both
// (check_tidy compares them, page by page). When the old look is taken out, this list is what has to be moved over.
//   LOOK=new node tests/site/prices.mjs run <check>     any check in the other look
export const OLD = {};
export const lookOf = file => process.env.LOOK || (OLD[file.split('/').pop()] ? 'old' : 'new');

if (process.env.LOOK_NOW === 'old') {   // set by prices.mjs for the check it starts, never by hand
  const pw = await import(process.env.PW_MODULE || 'playwright'), off = () => { try { if (localStorage.getItem('dtc_tidy') === null) localStorage.setItem('dtc_tidy', '0'); } catch (e) { /* a page that keeps nothing */ } };
  for (const kind of ['chromium', 'webkit', 'firefox']) {
    const type = pw[kind], launch = type && type.launch.bind(type); if (!launch) continue;
    type.launch = async (...a) => {
      const b = await launch(...a), ctx = b.newContext.bind(b), one = b.newPage.bind(b), done = new WeakSet(), put = async c => { if (!done.has(c)) { done.add(c); await c.addInitScript(off); } return c; };
      b.newContext = async (...x) => put(await ctx(...x)); b.newPage = async (...x) => { const p = await one(...x); await put(p.context()); return p; };
      return b;
    };
  }
}
