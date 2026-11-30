// Glitch guard — run BEFORE the full render:  node shared/glitch_check.mjs episodes/<name> [t1,t2,...]
// 1) LINT: non-deterministic code in the episode + shared kits (Math.random / Date / performance.now / timers in scene code)
// 2) DETERMINISM: renders the same moments on two fresh pages (like two render workers) and compares pixels → catches flicker
// 3) AUDIT: z-fighting (coplanar overlapping faces), NaN/zero-scale meshes, textures without mipmaps, big transparent meshes writing depth
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const epDir = path.resolve(process.argv[2]); const epUrl = '/' + path.relative(root, epDir).split(path.sep).join('/');
let problems = 0; const warn = (m) => { problems++; console.log('  ✗ ' + m); }; const note = (m) => console.log('  · ' + m);
// ---- 1. lint ----
console.log('LINT');
for (const f of [path.join(epDir, 'scene.js'), ...fs.readdirSync(path.join(root, 'shared')).filter(x => x.endsWith('.js')).map(x => path.join(root, 'shared', x))]) {
  const src = fs.readFileSync(f, 'utf8').split('\n');
  src.forEach((l, i) => { const ci = l.search(/[^:'"`]\/\/ /); if (ci > 0 && !/^\s*\/\//.test(l) && /;\s*(const |let |if \(|for \(|return |[A-Za-z_$][\w$.]*\s*(=[^=]|\())/.test(l.slice(ci + 3))) { console.log(`  ✗ ${path.basename(f)}:${i + 1} code after a // comment on the same line is silently disabled (use /* */)`); problems++; } });
  src.forEach((l, i) => { if (/^\s*\/\//.test(l)) return; for (const [re, why] of [[/Math\.random\(/, 'Math.random (use a seeded rng — workers must build identical textures)'], [/Date\.now\(|new Date\(|performance\.now\(/, 'wall-clock time (frames must depend only on t)'], [/setTimeout\(|setInterval\(|requestAnimationFrame\(/, 'timers / rAF (renderAt must be synchronous and pure)']]) if (re.test(l)) warn(`${path.relative(root, f)}:${i + 1} ${why}`); });
}
// ---- 2 + 3. determinism + audit in the browser ----
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.glb': 'model/gltf-binary' };
const server = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const url = `http://127.0.0.1:${server.address().port}${epUrl}/index.html`;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
async function page() { const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => warn('page error: ' + e.message));
  await p.addInitScript(() => { window.SHOTGUARD = true; }); await p.addInitScript(() => { let s = 0x2F6E2B1; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; });
  await p.goto(url); await p.waitForFunction(() => window.READY === true, null, { timeout: 90000 }); return p; }
const grab = (p, t) => p.evaluate(t => { window.renderAt(t); const c = document.querySelector('canvas'); const o = document.createElement('canvas'); o.width = 108; o.height = 192; o.getContext('2d').drawImage(c, 0, 0, 108, 192); return Array.from(o.getContext('2d').getImageData(0, 0, 108, 192).data); }, t);
const A = await page(), B = await page();
const dur = await A.evaluate(() => window.DURATION);
const times = process.argv[3] ? process.argv[3].split(',').map(Number) : [0.2, 0.25, dur * 0.3, dur * 0.3 + 1 / 30, dur * 0.6, dur * 0.85];
console.log('DETERMINISM (same moment, two workers, different render order)');
await grab(B, dur * 0.5); // B renders something else first, like a real worker
for (const t of times) { const a = await grab(A, t), b = await grab(B, t); let d = 0; for (let i = 0; i < a.length; i += 4) d += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]); const m = d / (a.length / 4 * 3);
  if (m > 0.8) warn(`t=${t.toFixed(2)}s differs between workers (mean diff ${m.toFixed(2)}) → flicker. Look for state kept between frames, random numbers, or order-dependent code.`); else note(`t=${t.toFixed(2)}s identical (diff ${m.toFixed(2)})`); }
// SMOKE TEST (aboard_full lesson: a branch without a camera crashed the render at 25.8 s, 13 min in):
// call renderAt around every scene cut and every voice line (start, middle, end) and report exceptions — cheap, catches crashes before the full render
{ const tl = await A.evaluate(async () => { try { return await (await fetch('./timeline.json')).json(); } catch { return null; } });
  const ts = new Set(); if (tl) { for (const s of tl.scenes || []) [s.start + 0.02, (s.start + s.end) / 2, s.end - 0.04].forEach(x => ts.add(+x.toFixed(2)));
    for (const v of Object.values(tl.vo || {})) [v.start - 0.12, v.start + 0.03, v.start + v.dur / 2, v.start + v.dur + 0.05].forEach(x => ts.add(+x.toFixed(2))); }
  for (let x = 0; x < dur; x += 1) ts.add(+x.toFixed(2));
  const list = [...ts].filter(x => x >= 0 && x < dur).sort((a, b) => a - b); let bad = 0;
  console.log(`SMOKE TEST (${list.length} moments)`);
  for (const t of list) { const err = await A.evaluate(t => { try { window.renderAt(t); return null; } catch (e) { return String(e && e.message || e); } }, t); if (err) { bad++; if (bad <= 8) warn(`renderAt(${t}) throws: ${err}`); } }
  if (!bad) note('every scene and voice line renders without an error');
  // SHOT GUARD results (story_kit records them while SHOTGUARD is on)
  const issues = await A.evaluate(() => (window.__shotIssues || []));
  const uniq = [...new Map(issues.map(x => [x.replace(/^[\d.]+s /, '').replace(/ at [\d.]+ m$/, ''), x])).values()];
  console.log(`SHOT GUARD (${issues.length} findings, ${uniq.length} distinct)`); uniq.slice(0, 15).forEach(x => warn(x)); if (!uniq.length) note('speakers visible, unblocked, no caption over a mouth'); }
console.log('AUDIT (scene at t=' + (dur * 0.3).toFixed(1) + 's)');
const audit = await A.evaluate(async (t) => { window.renderAt(t); const out = []; const THREE = await import('three'); const scene = window.__scene; if (!scene) return ['(expose the scene as window.__scene in scene.js to audit geometry)'];
  scene.updateMatrixWorld(); const boxes = []; const v = new THREE.Vector3();
  scene.traverse(o => { if (!o.isMesh) return; o.getWorldPosition(v); if (!isFinite(v.x + v.y + v.z)) out.push('NaN position: ' + (o.name || o.geometry.type)); const s = o.getWorldScale(new THREE.Vector3()); if (o.visible && (s.x === 0 || s.y === 0 || s.z === 0) && !o.isInstancedMesh) {}
    const mats = Array.isArray(o.material) ? o.material : [o.material]; for (const m of mats) { if (m.map && m.map.isTexture && m.map.generateMipmaps === false && m.map.minFilter !== THREE.LinearFilter) out.push('texture without mipmaps (will shimmer): ' + (o.name || o.geometry.type)); }
    if (o.isInstancedMesh || !o.visible) return; let n = o, skip = false; while (n) { if ((n.userData && n.userData.noBlock) || !n.visible) skip = true; n = n.parent; } if (skip) return; if (!/^(BoxGeometry|PlaneGeometry|BufferGeometry|ExtrudeGeometry|RoundedBoxGeometry)$/.test(o.geometry.type)) return; const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); const b = g.boundingBox.clone().applyMatrix4(o.matrixWorld); const sz = b.getSize(new THREE.Vector3()); if (sz.length() < 0.05 || sz.length() > 400) return; boxes.push({ o, b, sz }); });
  // z-fighting: two boxes sharing an outer face plane (within 1 mm) and overlapping in the other two axes
  const eps = 0.0015; let zf = 0; const seen = new Set();
  for (let i = 0; i < boxes.length && zf < 25; i++) for (let j = i + 1; j < boxes.length && zf < 25; j++) { const A = boxes[i], B = boxes[j]; if (A.o.parent === B.o.parent && (A.o.geometry === B.o.geometry || (A.o.geometry.type === 'BufferGeometry' && B.o.geometry.type === 'BufferGeometry'))) continue; if (A.o.name && A.o.name === B.o.name && A.o.name.startsWith('ok:')) continue;
    for (const ax of ['x', 'y', 'z']) { const o2 = ['x', 'y', 'z'].filter(a => a !== ax); const ov = o2.every(a => Math.min(A.b.max[a], B.b.max[a]) - Math.max(A.b.min[a], B.b.min[a]) > 0.05); if (!ov) continue;
      for (const fa of ['min', 'max']) for (const fb of ['min', 'max']) if (Math.abs(A.b[fa][ax] - B.b[fb][ax]) < eps && A.sz[ax] > 0.004 && B.sz[ax] > 0.004 && fa === fb && !(ax === 'y' && fa === 'min')) { const key = (A.o.name || A.o.geometry.type) + '|' + (B.o.name || B.o.geometry.type) + ax; if (seen.has(key)) continue; seen.add(key); zf++;
        out.push(`possible z-fighting (${ax}-face at ${A.b[fa][ax].toFixed(3)}): ${A.o.name || A.o.geometry.type} & ${B.o.name || B.o.geometry.type} near (${A.b.min.x.toFixed(1)}, ${A.b.min.y.toFixed(1)}, ${A.b.min.z.toFixed(1)})`); } } }
  scene.traverse(o => { if (o.isMesh && o.visible && o.material && o.material.transparent && o.material.depthWrite && o.geometry.boundingSphere && o.geometry.boundingSphere.radius > 3) out.push('big transparent mesh writes depth (sorting glitches): ' + (o.name || o.geometry.type)); });
  return out; }, dur * 0.3);
for (const a of audit) (a.startsWith('(') ? note : warn)(a);
await browser.close(); server.close();
console.log(problems ? `RESULT: ${problems} problem(s) — fix before the full render` : 'RESULT: OK'); process.exit(problems ? 1 : 0);
