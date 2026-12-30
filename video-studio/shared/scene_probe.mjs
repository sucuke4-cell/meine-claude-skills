// Look into a scene while it runs (run in video-studio; scene_error, dbg and light_probe of old sessions in one):
//   node shared/scene_probe.mjs <episode> <1,2.5,30>                     full error with file and line at these seconds
//   ... --js "window.__scene.children.length"                           any expression at each second (where is it, is it visible)
//   ... --lights                                                         which light or group makes the picture bright or dark there: hides one after the other and measures
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = process.cwd(); let pw; try { pw = createRequire(root + '/')('playwright'); } catch { pw = createRequire('/opt/node22/lib/node_modules/')('playwright'); }
const srv = http.createServer((q, r) => fs.readFile(path.join(root, decodeURIComponent(q.url.split('?')[0])), (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': /\.m?js$/.test(q.url) ? 'text/javascript' : /\.html$/.test(q.url) ? 'text/html' : /json$/.test(q.url) ? 'application/json' : 'application/octet-stream' }); r.end(d); })).listen(0);
const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 540, height: 960 } }); let bad = 0; const arg = k => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
p.on('pageerror', e => { bad++; console.log('PAGE', e.stack); });
await p.goto(`http://127.0.0.1:${srv.address().port}/episodes/${process.argv[2]}/index.html`);
if (await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 }).then(() => 1, () => 0)) for (const t of (process.argv[3] || '0').split(',').map(Number)) { {
  const r = await p.evaluate(async t => { try { await window.renderAt(t); } catch (e) { return e.stack; } }, t); if (r) { bad++; console.log(t, r); continue; }
  const js = arg('--js'); console.log(t, js ? await p.evaluate(c => { const v = eval(c); return typeof v === 'object' ? JSON.stringify(v).slice(0, 2000) : v; }, js) : 'ok');
  if (process.argv.includes('--lights')) for (const l of await p.evaluate(async t => {
    const sc = window.__scene; if (!sc) return ['no window.__scene in this episode: add window.__scene = scene']; const c2 = document.createElement('canvas'); c2.width = 54; c2.height = 96; const g = c2.getContext('2d', { willReadFrequently: true });
    const look = async () => { await window.renderAt(t); g.drawImage(document.querySelector('canvas'), 0, 0, 54, 96); return g.getImageData(0, 0, 54, 96).data.slice(); }, base = await look(), out = [], C = []; sc.traverse(o => { if (o !== sc && o.visible && (o.isLight || o.parent === sc)) C.push(o); });
    for (const o of C.slice(0, 150)) { const i = o.intensity; if (o.isLight) Object.defineProperty(o, 'intensity', { get: () => 0, set() {}, configurable: true }); else Object.defineProperty(o, 'visible', { get: () => false, set() {}, configurable: true });
      const m = await look(); if (o.isLight) Object.defineProperty(o, 'intensity', { value: i, writable: true, configurable: true }); else Object.defineProperty(o, 'visible', { value: true, writable: true, configurable: true });
      let d = 0; for (let k = 0; k < m.length; k += 4) d += base[k] - m[k] + base[k + 1] - m[k + 1] + base[k + 2] - m[k + 2]; d /= m.length * .75; if (Math.abs(d) > .5) out.push([d, `${o.type} ${o.name || '#' + o.id} children ${o.children.length}`]); }
    return out.sort((a, b) => Math.abs(b[0]) - Math.abs(a[0])).slice(0, 12).map(x => `   ${x[0] > 0 ? 'adds' : 'takes'} ${Math.abs(x[0]).toFixed(1)} of 255: ${x[1]}`); }, t)) console.log(l); }
}
else { bad++; console.log('the scene never became READY'); }
await b.close(); srv.close(); process.exit(bad ? 1 : 0);
