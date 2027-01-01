// What the model numbers mean, in ONE place: the hit marks, the tier lines and names, the years they count, their names. Dec 30 2026, owner: "How come we don't put our model numbers in one place and they get pushed out to any
// place that needs them?" The odds come from each model's own file in data/; this file says how to read them. Every page asks it (window.modelFacts), the Python builders read it with scripts/model_facts.py and the browser
// checks with tests/site/facts.mjs. tests/site/check_facts.py fails when a page types in a mark, a tier line or "Year 2–3" of its own, or when a data file and this file disagree.
//
// Two sets: "one" = the original models (a hit is ONE season at the mark) and "two" = Prospects 2.0 and Rookies 2.0 (his best TWO seasons averaged; quarterbacks one). "use" says which set each kind of number goes by. The January
// switch changes "use" and the files the pages load. It doesn't touch a rule built on an odds number (the BUY line, the report's 10, 25 and 40 points): those are tested again (scripts/backtests/swap_check/SWITCH_LIST.md).
//   prospect  his odds before he plays      rookie  a rookie's odds        young  a second- or third-year man's odds (they stay on "one": lab J88)
//   pick      the rookie-pick table         season  counting finished seasons at a mark ("3× 15+")
// Between the two marks below it is JSON with quoted names and // notes, because Python reads it too.
window.modelFacts = (() => {
  const F = /* facts */ {
    "use": { "prospect": "one", "rookie": "one", "young": "one", "pick": "one", "season": "one" },
    "files": {   // the files behind each set, for the hub, Profile Buckets and the weekly report. "two": both models' odds joined to the same facts, in the same shape (scripts/predraft/site_two.py). prospect and rookie turn together
      "one": { "prospect": "data/predraft-{pos}.json", "rookie": "data/rookie-y2.json", "pick": "data/pick-odds.json" },
      "two": { "prospect": "data/two/{pos}.json", "rookie": "data/two/rookies.json", "pick": "data/two/pick-odds.json" }
    },
    "one": {
      "prospect": {   // hit marks NUMBERS.md N47 (the owner's Hit Rates sheet), tier lines N53. years: null = any season so far; marks: the matrix's columns, b2m: the same for his best two seasons. elite (tight ends): the mark the pages call Elite, from which his share of the receiving yards counts
        "best": 1, "years": null, "early": "early declare", "aHit": "a hit season",
        "WR": { "hit": 14, "second": 12, "marks": [10, 12, 14, 16, 18, 20], "b2m": [10, 12, 14, 16, 18, 20], "tiers": { "Blue Chip": 70, "Cornerstone": 40, "Contributor": 20, "Upside": 10, "Longshot": 0 } },
        "RB": { "hit": 15, "second": 12, "marks": [10, 12, 15, 18, 20, 22], "b2m": [10, 12, 14, 16, 18, 20], "tiers": { "Blue Chip": 70, "Cornerstone": 40, "Contributor": 20, "Upside": 10, "Longshot": 0 } },
        "TE": { "hit": 12, "second": 17, "elite": 17, "marks": [8, 10, 12, 14, 17, 20], "b2m": [8, 10, 12, 14, 16, 18], "tiers": { "Blue Chip": 50, "Cornerstone": 25, "Upside": 10, "Longshot": 0 } },
        "QB": { "hit": 20, "second": 16, "top": 24, "marks": [12, 16, 20, 22, 24, 26], "b2m": [12, 16, 20, 22, 24, 26], "years": [1, 3], "tiers": { "Blue Chip": 50, "Cornerstone": 25, "Upside": 10, "Longshot": 0 } }
      },
      "rookie": {   // N28 (marks), N27 (letters)
        "name": "Year 2–3 odds", "best": 1, "years": [2, 3], "games": 8, "tiers": { "A": 50, "B": 25, "C": 10, "D": 0 },   // games: the fewest that make a season
        "core": "a Year 1–3 player who already had a hit season counts as 1", "coreTip": "A Year 1–3 player who already had a hit season counts as 1 (Dec 14)", "live": "Year 2–3 odds in Years 1–3", "blank": "from Year 4, or once he has a hit season",      // what League's Young Core adds up, in words
        "WR": { "hit": 14, "starter": 12 }, "RB": { "hit": 15, "starter": 12 }, "TE": { "hit": 12, "starter": 10 }, "QB": { "hit": 20, "starter": 16, "games": 8 }
      },
      "pick": {   // N70
        "best": 1, "years": null,
        "WR": { "hit": 14, "starter": 12 }, "RB": { "hit": 15, "starter": 12 }, "TE": { "hit": 12, "starter": 10 }, "QB": { "hit": 20, "starter": 16 }
      },
      "season": {   // N47: hit; starter as N28; elite = Profile Buckets' level above it
        "best": 1, "years": null,
        "WR": { "hit": 14, "starter": 12, "elite": 16 }, "RB": { "hit": 15, "starter": 12, "elite": 18 }, "TE": { "hit": 12, "starter": 10, "elite": 17 }, "QB": { "hit": 20, "starter": 16, "elite": 24 }
      }
    },
    "two": {
      "prospect": {   // the owner's marks of Dec 28 2026 (backs 14); tier lines: scripts/backtests/prospects_v3
        "best": 2, "years": [1, 3], "early": "short college career", "aHit": "a hit: his best two of Years 1–3 averaged, QBs their best one",   // early: the receivers' input in words. 2.0 counts seasons at the top level (J107), not who declared early
        "WR": { "hit": 14, "second": 12, "top": 16, "marks": [10, 12, 14, 16, 18, 20], "b2m": [10, 12, 14, 16, 18, 20], "tiers": { "Blue Chip": 35, "Cornerstone": 20, "Contributor": 10, "Upside": 5, "Longshot": 0 } },
        "RB": { "hit": 14, "second": 12, "top": 16, "marks": [10, 12, 14, 16, 18, 20], "b2m": [10, 12, 14, 16, 18, 20], "tiers": { "Blue Chip": 50, "Cornerstone": 25, "Contributor": 10, "Upside": 5, "Longshot": 0 } },
        "TE": { "hit": 12, "second": 10, "elite": 14, "top": 14, "marks": [8, 10, 12, 14, 16, 18], "b2m": [8, 10, 12, 14, 16, 18], "tiers": { "Blue Chip": 25, "Cornerstone": 12.5, "Upside": 5, "Longshot": 0 } },
        "QB": { "hit": 20, "second": 16, "top": 24, "best": 1, "marks": [16, 18, 20, 22, 24, 26], "b2m": [16, 18, 20, 22, 24, 26], "tiers": { "Blue Chip": 50, "Cornerstone": 25, "Upside": 10, "Longshot": 0 } }
      },
      "rookie": {
        "name": "Years 2–4 odds", "best": 2, "years": [2, 4], "games": 7, "tiers": { "A": 50, "B": 25, "C": 10, "D": 0 },
        "core": "rookies and picks by their best two seasons averaged, QBs by one; second- and third-year players by one season at the mark in {young.or}, and one who has had it counts as 1", "coreTip": "Rookies and picks count by their best two seasons averaged (QBs by one), second- and third-year players by one season at the mark in {young.or}: one who has had it counts as 1", "live": "{rookie.name} as a rookie, {young.name} in his second and third seasons", "blank": "from Year 4",
        "WR": { "hit": 14, "starter": 12, "top": 16 }, "RB": { "hit": 14, "starter": 12, "top": 16 }, "TE": { "hit": 12, "starter": 10, "top": 14 }, "QB": { "hit": 20, "starter": 16, "top": 24, "best": 1, "games": 8 }
      },
      "pick": {   // N297
        "best": 2, "years": [1, 3],
        "WR": { "hit": 14, "starter": 12 }, "RB": { "hit": 14, "starter": 12 }, "TE": { "hit": 12, "starter": 10 }, "QB": { "hit": 20, "starter": 16, "best": 1 }
      },
      "season": {   // a finished season is still one season; only the backs' mark moves
        "best": 1, "years": null,
        "WR": { "hit": 14, "starter": 12, "elite": 16 }, "RB": { "hit": 14, "starter": 12, "elite": 18 }, "TE": { "hit": 12, "starter": 10, "elite": 17 }, "QB": { "hit": 20, "starter": 16, "elite": 24 }
      }
    }
  } /* end */;
  F.one.young = F.one.rookie; F.two.young = F.two.rookie;

  const POS = ['WR', 'RB', 'TE', 'QB'], TIERS = ['Blue Chip', 'Cornerstone', 'Contributor', 'Upside', 'Longshot'];      // best first, every position's put together
  const kind = k => { const [set, n] = k.includes(':') ? k.split(':') : [F.use[k], k]; return F[set][n]; }, own = (k, pos, key) => { const K = kind(k), v = K[pos] && K[pos][key]; return v === undefined ? K[key] : v; };      // a position's own word, else the kind's
  const lines = (k, pos) => Object.entries(own(k, pos, 'tiers')).map(([name, min], i, a) => ({ name, min, max: i ? a[i - 1][1] : 100 }));
  // one tier's odds in words: "70%+", "40–70%", "under 10%"; bare leaves the % off all but the first
  const range = (t, bare) => t.max === 100 ? `${t.min}%+` : `${t.min ? `${t.min}–${t.max}` : `under ${t.max}`}${bare ? '' : '%'}`;
  const tierText = (k, pos, sep = ', ', bare = false) => lines(k, pos).map(t => `${t.name} ${range(t, bare)}`).join(sep);
  // the same tier across positions: "70%+ (TEs and QBs 50%+)", "20–40% (WRs and RBs only)", "under 10%"; positions that differ more than one way are named one by one
  const many = a => a.map(p => `${p}s`).join(a.length > 2 ? ', ' : ' and ').replace(/, ([^,]+)$/, ' and $1');
  function across(k, name) {
    const g = []; POS.forEach(pos => { const t = lines(k, pos).find(x => x.name === name); if (!t) return; const r = range(t), at = g.find(x => x.r === r); at ? at.pos.push(pos) : g.push({ r, pos: [pos] }); });
    const n = g.reduce((s, x) => s + x.pos.length, 0);
    return g.length === 1 ? g[0].r + (n < POS.length ? ` (${many(g[0].pos)} only)` : '') : g.length === 2 && n === POS.length ? `${g[0].r} (${many(g[1].pos)} ${g[1].r})` : g.map(x => `${many(x.pos)} ${x.r}`).join(', ');
  }
  // every position's tier lines: the positions that share them together, first the most positions' own, then the others in brackets; or a line a group, "WR / RB: ... TE / QB: ..."
  const groups = k => { const g = []; POS.forEach(pos => { const s = tierText(k, pos), at = g.find(x => x.s === s); at ? at.pos.push(pos) : g.push({ s, pos: [pos] }); }); return g; };
  const byTiers = (sep = ', ') => { const g = groups('prospect'), t = x => tierText('prospect', x.pos[0], sep, true); return sep !== ', ' ? g.map(x => `${x.pos.join(' / ')}: ${t(x)}`).join('. ') : g.length === 2 ? `${t(g[0])} (${many(g[1].pos)}: ${t(g[1])})` : g.map(x => `${many(x.pos)}: ${t(x)}`).join('; '); };
  // the lines position by position, in sentences: "Blue Chip 70%+, .... TEs and QBs use four: Blue Chip 50%+, ..."; more than two kinds of line are named one by one
  const byPos = k => { const g = groups(k), num = ['', 'one', 'two', 'three', 'four', 'five']; return g.length === 2 ? `${g[0].s}. ${many(g[1].pos)} use ${num[lines(k, g[1].pos[0]).length]}: ${g[1].s}` : g.map(x => `${many(x.pos)}: ${x.s}`).join('. '); };
  // the years a kind of odds counts, the ways the site says them
  const span = (k, pos) => { const y = own(k, pos, 'years'); if (!y) return { yr: '', yrs: '', or: '', orLong: '', and: '', tag: '' }; const [a, b] = y, two = b === a + 1;
    return { yr: two ? `Year ${a}–${b}` : `Years ${a}–${b}`, yrs: `Years ${a}–${b}`, or: two ? `Year ${a} or ${b}` : `Years ${a}–${b}`, orLong: two ? `Year ${a} or Year ${b}` : `Years ${a}–${b}`, and: two ? `Years ${a} and ${b}` : `Years ${a}–${b}`, tag: `Y${a}–${b}` }; };
  // what his odds are odds of. aim: "a 14+ PPG season" or "a 14+ PPG average over his best two seasons"; todo: "to hit 14+" or "to average 14+ in his best two"; the years are said beside it (span)
  const pair = (k, pos) => own(k, pos, 'best') > 1, file = (k, pos = '') => `./${F.files[F.use[k]][k].replace('{pos}', pos.toLowerCase())}`, set = k => F.use[k];
  const aim = (k, pos, mark, unit = '') => pair(k, pos) ? `a ${mark}+ PPG${unit} average over his best two seasons` : `a ${mark}+ PPG${unit} season`, todo = (k, pos, mark) => pair(k, pos) ? `to average ${mark}+ in his best two` : `to hit ${mark}+`;
  // the positions with one mark said together: "WR / RB 12+ · TE 10+ · QB 16+"
  const ever = pos => !own('prospect', pos, 'years');      // his odds before he plays count any season of his career, not a run of years
  const marks = (k, key, order = POS, sep = ' · ') => { const g = []; order.forEach(pos => { const v = own(k, pos, key), l = g[g.length - 1]; l && l.v === v ? l.p.push(pos) : g.push({ v, p: [pos] }); }); return g.map(x => `${x.p.join(' / ')} ${x.v}+`).join(sep); };

  // A fact by its path, for a page's sentences: v('prospect.hit.WR') -> 14, v('rookie.name') -> Year 2–3 odds, v('young.or') -> Year 2 or 3, v('prospect.across.Blue Chip'), v('season.together.starter.WR RB') -> WR / RB 12+
  // "two:prospect" asks for that set whatever "use" says: the Prospects 2.0 view and the Draft Board show 2.0's odds already
  // ask() stops on a path that isn't there, for the checks. v(), the pages' own, puts "…" in the sentence and says so in the console: a phone holding yesterday's copy of this file must not lose the whole page over one new fact
  function ask(path) {
    const [k, key, a, b] = path.split('.'); let x;
    if (key === 'tiers') x = tierText(k, a, b === 'dots' ? ' · ' : ', ', b !== 'full');
    else if (key === 'across') x = across(k, a);
    else if (key === 'bypos') x = byPos(k);
    else if (key === 'together') x = marks(k, a, b ? b.split(' ') : POS, ', ');
    else if (key in span(k, a)) x = span(k, a)[key];
    else x = own(k, a, key);
    if (x === undefined || x === null || typeof x === 'object') throw new Error(`model-facts.js has no ${path}`);
    return typeof x === 'string' ? x.replace(/\{([a-z:]+\.[^{}]+)\}/g, (_, p) => ask(p)) : x;      // a sentence here may hold another fact: the years of second- and third-year men
  }
  const v = path => { try { return ask(path); } catch (e) { console.error(e.message); return '…'; } };
  // "{rookie.name}" in a page's own markup: text and tooltips of every element marked data-mf (and what is inside it), filled once when the page starts
  const say = s => s.replace(/\{([a-z:]+\.[^{}]+)\}/g, (_, p) => v(p));
  function fill(root) {
    root.querySelectorAll('[data-mf]').forEach(el => { [el, ...el.querySelectorAll('*')].forEach(e => { ['title', 'aria-label'].forEach(n => { const t = e.getAttribute(n); if (t && t.includes('{')) e.setAttribute(n, say(t)); });
      e.childNodes.forEach(n => { if (n.nodeType === 3 && n.nodeValue.includes('{')) n.nodeValue = say(n.nodeValue); }); }); el.removeAttribute('data-mf'); });
  }

  // a tier's colour, the site's looks for it: chip (the cards and Profile Buckets), soft (Prospects, the Draft Board), key (How it works), dot
  const TONE = {
    'Blue Chip': { chip: 'bg-sky-100 text-sky-700 dark:bg-sky-500/15 dark:text-sky-300', soft: 'bg-sky-500/15 text-sky-700 dark:text-sky-300', key: 'bg-sky-500/15 text-sky-700 dark:text-sky-300', dot: 'bg-sky-500' },
    Cornerstone: { chip: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300', soft: 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-300', key: 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-300', dot: 'bg-emerald-500' },
    Contributor: { chip: 'bg-violet-100 text-violet-700 dark:bg-violet-500/15 dark:text-violet-300', soft: 'bg-violet-500/15 text-violet-700 dark:text-violet-300', key: 'bg-violet-500/15 text-violet-700 dark:text-violet-300', dot: 'bg-violet-500' },
    Upside: { chip: 'bg-amber-100 text-amber-800 dark:bg-amber-500/15 dark:text-amber-300', soft: 'bg-amber-500/20 text-amber-700 dark:text-amber-300', key: 'bg-amber-400/20 text-amber-800 dark:text-amber-300', dot: 'bg-amber-400' },
    Longshot: { chip: 'bg-rose-100 text-rose-700 dark:bg-rose-500/15 dark:text-rose-300', soft: 'bg-rose-500/15 text-rose-700 dark:text-rose-300', key: 'bg-rose-500/15 text-rose-700 dark:text-rose-300', dot: 'bg-rose-500' } };
  const tones = look => Object.fromEntries(TIERS.map(t => [t, TONE[t][look]]));

  return { F, POS, TIERS, own, lines, range, tierText, groups, byTiers, byPos, across, span, ever, pair, aim, todo, file, set, marks, ask, v, say, fill, tones, at: (k, key) => Object.fromEntries(POS.map(p => [p, own(k, p, key)])) };
})();
