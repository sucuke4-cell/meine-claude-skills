// Debug helper: which mesh is under a screen point? usage: node shared/pick.mjs <ep> <t> x,y ... (0..1 screen coords). Needs window.__THREE in scene.js.
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import http from 'http'; import fs from 'fs'; import path from 'path';
const root = '/home/user/meine-claude-skills/video-studio'; const ep = process.argv[2], t = Number(process.argv[3]); const pts = process.argv.slice(4).map(s => s.split(',').map(Number));
const types = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.glb': 'model/gltf-binary', '.wav': 'audio/wav' };
const server = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(`http://127.0.0.1:${server.address().port}/episodes/${ep}/index.html`); await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
const out = await p.evaluate(async ([t, pts]) => { await window.renderAt(t); const THREE = window.__THREE; const sc = window.__scene; let cam = null; sc.traverse(o => { if (o.isCamera && !cam) cam = o; });
  const rc = new THREE.Raycaster(); const res = [];
  for (const [x, y] of pts) { rc.setFromCamera(new THREE.Vector2(x * 2 - 1, 1 - y * 2), cam); const h = rc.intersectObjects(sc.children, true).filter(h => { if (h.object.isPoints || h.object.isSprite) return false; let n = h.object; while (n) { if (!n.visible) return false; n = n.parent; } return true; })[0];
    if (!h) { res.push('none'); continue; } const chain = []; let n = h.object; while (n && n !== sc) { chain.push((n.name || n.type) + (n.geometry ? ':' + n.geometry.type : '')); n = n.parent; } res.push(h.distance.toFixed(2) + ' ' + chain.join(' < ')); }
  return res; }, [t, pts]);
console.log(out); await b.close(); server.close();
