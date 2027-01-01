// model-facts.js for the browser checks and Node scripts: the same facts the pages read. set('two') answers as the pages will once "use" says so.
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
export const TEXT = fs.readFileSync(path.join(ROOT, 'model-facts.js'), 'utf8');
export function facts(text = TEXT) { const w = {}; vm.runInNewContext(text, { window: w }); return w.modelFacts; }
export const use = (which, text = TEXT) => text.replace(/("use": \{)([^}]*)(\})/, (_, a, b, c) => a + Object.entries(which).reduce((s, [k, v]) => s.replace(new RegExp(`("${k}": )"\\w+"`), `$1"${v}"`), b) + c);
const own = facts();
export default own;
// the file a page loads for a kind of number, from the folder's top: at('pick') -> data/pick-odds.json, at('prospect', 'WR') -> data/predraft-wr.json; the 2.0 files once the switch is on
export const at = (kind, pos = '') => own.file(kind, pos).replace(/^\.\//, '');
