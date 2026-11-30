// model_check.mjs — automatic 4-angle check of a new model BEFORE it goes into a story (skill: auto-frame / model-check, 2026-11-30)
// Lesson (dragon1 + dragon story): the dragon had a giraffe neck, hats floated, eyes were hidden, legs bent backwards — each found only after
// several full stills. Now: one command → contact sheet (front, 3/4, side, back) + numbers + warnings.
//   node shared/model_check.mjs creature_kit.js westernDragon '{"color":11022380}' out.jpg ['[0.5,[0,0,0],0,0,"roar"]']
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..'); const { chromium } = createRequire(root + '/')('playwright');
const [kit, fn, opts = '{}', out = 'model_check.jpg', upd = ''] = process.argv.slice(2);
const ep = path.join(root, 'episodes/_modelcheck'); fs.writeFileSync(path.join(ep, 'model.json'), JSON.stringify({ kit, fn, opts: JSON.parse(opts), update: upd ? JSON.parse(upd) : null }));
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.addInitScript(() => { let s = 0x2F6E2B1; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; window.NOHUD = true; });
let err = ''; p.on('pageerror', e => { err += e.message + '\n'; });
await p.goto(`http://127.0.0.1:${srv.address().port}/episodes/_modelcheck/index.html`); await p.waitForFunction(() => window.READY === true || false, null, { timeout: 60000 }).catch(() => {});
if (err) { console.log('MODEL CHECK: page error\n' + err); process.exit(2); }
const tmp = fs.mkdtempSync('/tmp/mc'); const shots = [];
for (let i = 0; i < 4; i++) { await p.evaluate(t => window.renderAt(t), i); const f = path.join(tmp, `v${i}.jpg`); await p.screenshot({ path: f, type: 'jpeg', quality: 85 }); shots.push(f); }
const rep = await p.evaluate(() => window.__report); await b.close(); srv.close();
execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...shots.flatMap(f => ['-i', f]), '-filter_complex', '[0]scale=360:640[a];[1]scale=360:640[b];[2]scale=360:640[c];[3]scale=360:640[d];[a][b][c][d]hstack=inputs=4', out]);
const warn = []; if (Math.abs(rep.minY) > 0.06) warn.push(`feet not on the ground (lowest point y = ${rep.minY})`); if (rep.floatingCount) warn.push(`${rep.floatingCount} floating part(s): ${rep.floating.join(', ')}`); if (rep.nan) warn.push('NaN in geometry');
console.log(`MODEL CHECK ${fn}: ${rep.meshes} meshes, ${rep.height} high × ${rep.width} wide × ${rep.length} long → ${out}`); warn.forEach(w => console.log('  ✗ ' + w)); if (!warn.length) console.log('  RESULT: OK (now LOOK at the sheet: face visible? proportions? parts attached?)');
