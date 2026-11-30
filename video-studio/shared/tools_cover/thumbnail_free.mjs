import { createRequire } from 'node:module'; import fs from 'node:fs';
const root = '/home/user/meine-claude-skills/video-studio'; const { chromium } = createRequire(root + '/')('playwright');
const [bg, out] = process.argv.slice(2);
const font = fs.readFileSync(root + '/node_modules/@fontsource/lilita-one/files/lilita-one-latin-400-normal.woff2').toString('base64'); const img = fs.readFileSync(bg).toString('base64');
const html = `<html><head><style>@font-face{font-family:L;src:url(data:font/woff2;base64,${font})}
body{margin:0;width:1080px;height:1920px;background:url(data:image/jpeg;base64,${img}) center/cover;font-family:L;overflow:hidden}
.g{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,.6) 0%,rgba(0,0,0,0) 17%,rgba(0,0,0,0) 70%,rgba(0,0,0,.55) 100%)}
.t{position:absolute;left:40px;right:40px;text-align:center;color:#fff;-webkit-text-stroke:18px #000;paint-order:stroke fill;line-height:1.0}
.a{top:70px;font-size:96px}.b{top:1745px;font-size:118px;color:#ffd24a}.c{top:1720px;font-size:70px}
.tag{position:absolute;left:610px;top:760px;font-size:64px;color:#7dffa8;-webkit-text-stroke:12px #000;paint-order:stroke fill;transform:rotate(-8deg)}</style></head>
<body><div class=g></div><div class="t a">THEY LAUGHED AT<br>MY LIZARD…</div><div class="tag">← "lizard"</div><div class="t b">NOT ANYMORE.</div></body></html>`;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: out, type: 'jpeg', quality: 92 }); await b.close(); console.log('ok');
