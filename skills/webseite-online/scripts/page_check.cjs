#!/usr/bin/env node
// Checks a finished web page on laptop and phone before it goes online: node page_check.cjs <page.html or https://...> <folder for pictures> [css selector to click ...]
// Reports script errors, missing files, sideways scrolling (and what causes it), too small buttons and pictures without alt text; one full picture per size. Exit 1 = repair first.
let pw; for (const r of [process.cwd() + '/', '/opt/node22/lib/node_modules/']) try { pw = require('module').createRequire(r)('playwright'); break; } catch {}
if (!pw) pw = require('playwright'); const path = require('path'), fs = require('fs'), [, , src, out = '.', ...clicks] = process.argv; const url = /^https?:/.test(src) ? src : 'file://' + path.resolve(src);
(async () => { fs.mkdirSync(out, { recursive: true }); const b = await pw.chromium.launch(); let bad = 0;
  for (const [n, w, h] of [['laptop', 1280, 900], ['phone', 390, 844]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, hasTouch: n === 'phone', isMobile: n === 'phone' }), err = new Set(); p.on('pageerror', e => err.add(e.message)); p.on('console', m => m.type() === 'error' && err.add(m.text())); p.on('requestfailed', r => err.add('not loaded: ' + r.url().slice(0, 120)));
    await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(800); for (const c of clicks) await p.click(c, { timeout: 3000 }).catch(() => err.add('cannot click ' + c));
    await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight / 2) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } scrollTo(0, 0); });
    const r = await p.evaluate(w => { const nm = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.split(' ')[0] : ''), A = [...document.querySelectorAll('body *')], vis = e => e.getClientRects().length;
      return { over: document.documentElement.scrollWidth - w, who: A.filter(e => vis(e) && e.getBoundingClientRect().right > w + 1).slice(0, 5).map(nm), small: A.filter(e => /^(BUTTON|SELECT|INPUT)$/.test(e.tagName) && vis(e) && e.getBoundingClientRect().height < 32).slice(0, 5).map(nm), alt: [...document.images].filter(i => !i.hasAttribute('alt')).length }; }, w);
    if (r.over > 1 || err.size) bad++; console.log(`${n}: ${err.size} errors${err.size ? ' ' + [...err].slice(0, 5).join(' | ') : ''}, ${r.over > 1 ? `SCROLLS SIDEWAYS by ${r.over} px: ${r.who}` : 'width ok'}${n === 'phone' && r.small.length ? `, small buttons: ${r.small}` : ''}${r.alt ? `, ${r.alt} pictures without alt` : ''}`);
    await p.screenshot({ path: `${out}/${n}.png`, fullPage: true }); await p.close(); }
  await b.close(); process.exit(bad ? 1 : 0); })();
