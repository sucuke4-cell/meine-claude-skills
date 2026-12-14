// usage: node cover_shot.mjs '[[t,[cx,cy,cz],[lx,ly,lz],fov,"out.jpg"],…]' <episode>   (window.COVER layout + custom camera, no HUD)
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = '/home/user/meine-claude-skills/video-studio'; const { chromium } = createRequire(root + '/')('playwright');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.addInitScript(() => { let s = 0x2F6E2B1; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; window.NOHUD = true; window.COVER = true; });
if (process.env.COVER_RAW) await p.addInitScript(() => { window.COVER_RAW = true; });
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/episodes/${process.argv[3] || 'dragonegg1'}/index.html`); await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
for (const [t, cam, look, fov, out] of JSON.parse(process.argv[2])) {
  await p.evaluate(([t, cam, look, fov]) => { window.CAMOVR = (tt, C, v3) => ({ cam: v3(cam[0], cam[1], cam[2]), look: v3(look[0], look[1], look[2]), fov, raw: true }); window.renderAt(t); }, [t, cam, look, fov]);
  await p.screenshot({ path: out, type: 'jpeg', quality: 92 }); console.log(out); }
await b.close(); srv.close();
