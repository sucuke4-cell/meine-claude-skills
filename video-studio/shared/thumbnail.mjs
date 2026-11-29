// Thumbnail maker: node shared/thumbnail.mjs <clean still.jpg> <out.jpg> "TOP LINE<br>TOP LINE 2" "BIG WORDS" "small line" [bigColor]
// Clean still without captions: NOHUD=1 WORKERS=1 node shared/render.mjs episodes/<ep> 30 <t>
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const require = createRequire(root + '/'); const { chromium } = require('playwright');
const [bg, out, top = '', big = '', small = '', bigColor = '#ffd24a'] = process.argv.slice(2);
const font = fs.readFileSync(path.join(root, 'node_modules/@fontsource/lilita-one/files/lilita-one-latin-400-normal.woff2')).toString('base64');
const img = fs.readFileSync(bg).toString('base64');
const html = `<html><head><style>@font-face{font-family:L;src:url(data:font/woff2;base64,${font})}
body{margin:0;width:1080px;height:1920px;background:url(data:image/jpeg;base64,${img}) center/cover;font-family:L;overflow:hidden}
.g{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,.55) 0%,rgba(0,0,0,0) 28%,rgba(0,0,0,0) 52%,rgba(0,0,0,.72) 72%)}
.t{position:absolute;left:50px;right:50px;text-align:center;color:#fff;-webkit-text-stroke:18px #000;paint-order:stroke fill;line-height:1.02}
.a{top:110px;font-size:112px}.b{top:1190px;font-size:160px;color:${bigColor}}.c{top:1420px;font-size:96px}</style></head>
<body><div class=g></div><div class="t a">${top}</div><div class="t b">${big}</div><div class="t c">${small}</div></body></html>`;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.setContent(html); await p.evaluate(() => document.fonts.ready);
await p.screenshot({ path: out, type: 'jpeg', quality: 92 }); await b.close(); console.log('thumbnail', out);
