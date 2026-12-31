// The dates the 2.0 models are built on, read from the one file that has them (scripts/predraft/seasons.py), and the page's words that hang on them. For the tests of the two 2.0 pages.
import fs from 'node:fs'; import path from 'node:path';
export default root => {
  const s = fs.readFileSync(path.join(root, 'scripts/predraft/seasons.py'), 'utf8'), y = k => { const m = s.match(new RegExp(`^${k} = (\\d{4})\\b`, 'm')); if (!m) throw new Error(`no ${k} in seasons.py`); return +m[1]; }, h = s.match(/^HELD = \(([\d, ]*)\)/m); if (!h) throw new Error('no HELD in seasons.py');
  const NOW = y('NOW'), DONE = y('DONE'), SHUT = y('SHUT'), HELD = (h[1].match(/\d{4}/g) || []).map(Number), THREE = Math.min(DONE - 2, SHUT - 1), FOUR = Math.min(DONE - 3, SHUT - 1);      // as in the file: the newest class with Years 1-3, and with Years 2-4
  return { NOW, DONE, SHUT, HELD, THREE, FOUR, BUT: HELD.length ? ` but ${HELD.join(', ')}` : '', CLOSED: HELD.length ? ` The ${HELD.join(', ')} class is closed until after this season.` : '', SHUTS: HELD.length ? HELD.join(', ') : 'no class' };
};
