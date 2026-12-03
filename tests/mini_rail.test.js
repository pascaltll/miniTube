// Extracts railW/railMain from mini.js and checks them against fake DOM objects (node tests/mini_rail.test.js).
const fs = require('fs'), assert = require('assert');
const src = fs.readFileSync(__dirname + '/../ytmini/js/mini.js', 'utf8');
const grab = (name) => { const i = src.indexOf('const ' + name + '='); const j = src.indexOf('\nconst ', i + 1); return src.slice(i, j); };
const mk = (L, W, vw, connected = true) => ({ isConnected: connected, ownerDocument: { defaultView: { innerWidth: vw }, querySelector: () => null, activeElement: null, body: {} }, getBoundingClientRect: () => ({ left: L, right: L + W, width: W }) });
const run = (el) => new Function('window', grab('railEl') + grab('railW') + grab('railMain') + 'return {railW,railEl,railMain}')({ __qamRailModalEl: el });
let r = run(mk(900, 380, 1280)); assert.strictEqual(r.railW(), 380);
r = run(mk(900, 380, 1280, false)); assert.strictEqual(r.railW(), 0);
r = run(null); assert.strictEqual(r.railW(), 0);
r = run(mk(900, 100, 1280)); assert.strictEqual(r.railW(), 0); // too narrow = not the panel
// railMain: focus on the panel's left edge -> true; deep inside -> false
const withFocus = (L, fl) => { const e = mk(L, 380, 1280); e.ownerDocument.querySelector = () => ({ getBoundingClientRect: () => ({ left: fl, right: fl + 50, width: 50 }) }); return run(e); };
assert.strictEqual(withFocus(900, 910).railMain(), true);
assert.strictEqual(withFocus(900, 1100).railMain(), false);
console.log('mini rail ok');
