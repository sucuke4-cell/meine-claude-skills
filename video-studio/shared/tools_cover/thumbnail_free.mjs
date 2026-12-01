import { createRequire } from 'node:module'; import fs from 'node:fs';
const root = '/home/user/meine-claude-skills/video-studio'; const { chromium } = createRequire(root + '/')('playwright');
// mog1 2026-12-01: long bottom lines wrapped and were cut off → "bottomSize" (px) and "bottomTop" (px) options; keep the bottom line on ONE line.
// usage: node thumbnail_free.mjs bg.jpg out.jpg '{"top":"LINE 1<br>LINE 2","bottom":"PUNCH","tag":"← label","tagX":610,"tagY":760,"bottomColor":"#ffd24a"}'
const [bg, out, cfgS] = process.argv.slice(2); const cfg = Object.assign({ top: 'THEY LAUGHED AT<br>MY LIZARD…', bottom: 'NOT ANYMORE.', tag: '← "lizard"', tagX: 610, tagY: 760, bottomColor: '#ffd24a', tagColor: '#7dffa8' }, cfgS ? JSON.parse(cfgS) : {});
const font = fs.readFileSync(root + '/node_modules/@fontsource/lilita-one/files/lilita-one-latin-400-normal.woff2').toString('base64'); const img = fs.readFileSync(bg).toString('base64');
const html = `<html><head><style>@font-face{font-family:L;src:url(data:font/woff2;base64,${font})}
body{margin:0;width:1080px;height:1920px;background:url(data:image/jpeg;base64,${img}) center/cover;font-family:L;overflow:hidden}
.g{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,.6) 0%,rgba(0,0,0,0) 17%,rgba(0,0,0,0) 70%,rgba(0,0,0,.55) 100%)}
.t{position:absolute;left:40px;right:40px;text-align:center;color:#fff;-webkit-text-stroke:18px #000;paint-order:stroke fill;line-height:1.0}
.a{top:70px;font-size:96px}.b{top:${cfg.bottomTop ?? 1745}px;font-size:${cfg.bottomSize ?? 118}px;color:${cfg.bottomColor}}.c{top:1720px;font-size:70px}
.tag{position:absolute;left:${cfg.tagX}px;top:${cfg.tagY}px;font-size:64px;color:${cfg.tagColor};-webkit-text-stroke:12px #000;paint-order:stroke fill;transform:rotate(-8deg)}</style></head>
<body><div class=g></div><div class="t a">${cfg.top}</div>${cfg.tag ? `<div class="tag">${cfg.tag}</div>` : ''}<div class="t b">${cfg.bottom}</div></body></html>`;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: out, type: 'jpeg', quality: 92 }); await b.close(); console.log('ok');
