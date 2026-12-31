// Where a file of this site lies: its own copy, or this repo's when both sites need it (scripts/onesite/move_in.py, SHARED). The pages ask for ../data/<file>; a check that
// serves this folder as the whole site gets that as /data/<file>, so its server and everything else outside a browser look here. tests/site/check_redraft.mjs serves the whole repo,
// as the web address does, and fails when a shared file has a copy of its own in here.
import fs from 'node:fs'; import path from 'node:path';
export const SHARED = /^data\/(?:proj|lines|venues|weather-effect|sleeper-names|depth-chart|stats\/\d{4})\.json$/;
export const whereIs = (root, p) => { const rel = String(p).replace(/^\.?\//, '').replace(/^\.\.\//, ''), own = path.join(root, rel); return SHARED.test(rel) && !fs.existsSync(own) ? path.join(root, '..', rel) : own; };
export const inside = (root, f) => f.startsWith(root + path.sep) || f.startsWith(path.join(root, '..', 'data') + path.sep);
