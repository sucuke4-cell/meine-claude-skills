// info_card.js — animated map / diagram / fact cards over the 3D scene (skill: series-engine).
// Makes a place feel REAL: a floor plan with levels, a map with a route, "1,100 SPACES" style facts.
// Drawn as an SVG overlay on the page (the renderer screenshots the page, so it is in the video).
//
//   import { infoCard } from '../../shared/info_card.js';
//   const map = infoCard({ t0: 12.0, dur: 3.5, theme: 'paper', title: 'WILLOW DAM', sub: '3 LEVELS · 1 STAIRWELL',
//     boxes: [ {x:30,y:20,w:40,h:14,label:'L1'}, {x:30,y:38,w:40,h:14,label:'L2'}, {x:30,y:56,w:40,h:14,label:'L3', hot:true} ],
//     lines: [ [70,27,82,27], [70,63,82,63] ], labels: [ {x:84,y:28,text:'STAIRS'}, {x:84,y:64,text:'YOU ARE HERE'} ],
//     route: [[70,27],[76,27],[76,63],[70,63]], big: '1,100 SPACES' });
//   ... in the frame loop: map.update(t);
// Coordinates are 0–100 in a square card. Everything is a pure function of t (render workers stay identical).
// theme: 'paper' (dark ink on off-white, like a printed plan), 'blueprint' (white on blue), 'dark' (white on black, glow)
// pos: 'center' (full card) or 'corner' (small card top-right while the scene keeps playing)

const THEMES = {
  paper: { bg: '#f4f1e8', ink: '#1d1d1d', hot: '#d8342c', sub: '#555', shadow: '0 18px 50px rgba(0,0,0,.45)' },
  blueprint: { bg: '#1f4f8f', ink: '#eaf2ff', hot: '#ffd24a', sub: '#bcd3f5', shadow: '0 18px 50px rgba(0,0,0,.5)' },
  dark: { bg: 'rgba(8,10,14,.88)', ink: '#f2f2f2', hot: '#ff5a4a', sub: '#aaa', shadow: '0 0 40px rgba(255,90,74,.25)' },
};
let uid = 0;
const ease = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));

export function infoCard(o) {
  const th = THEMES[o.theme ?? 'paper'], id = 'info' + uid++, corner = o.pos === 'corner';
  const wrap = document.createElement('div');
  wrap.id = id;
  wrap.style.cssText = `position:absolute;pointer-events:none;z-index:6;opacity:0;font-family:'Arial Black',Arial,sans-serif;` +
    (corner ? `top:${o.top ?? 9}%;right:5%;width:${o.width ?? 38}%;` : 'left:8%;right:8%;top:50%;') + `background:${th.bg};border-radius:18px;box-shadow:${th.shadow};padding:3% 3% 4%;`;
  const S = (n, a) => `<${n} ${Object.entries(a).map(([k, v]) => `${k}="${v}"`).join(' ')}/>`;
  let svg = '';
  (o.boxes ?? []).forEach((b, i) => {
    svg += S('rect', { class: 'dr', 'data-i': i, x: b.x, y: b.y, width: b.w, height: b.h, rx: 1.2, pathLength: 1, fill: b.hot ? th.hot + '33' : 'none', stroke: b.hot ? th.hot : th.ink, 'stroke-width': b.hot ? 1.1 : 0.8 });
    if (b.label) svg += `<text class="lb" data-i="${i}" x="${b.x + b.w / 2}" y="${b.y + b.h / 2 + 2}" font-size="${b.size ?? 5}" text-anchor="middle" fill="${b.hot ? th.hot : th.ink}">${b.label}</text>`;
    if (b.slots) for (let k = 1; k < b.slots; k++) { const x = b.x + (b.w * k) / b.slots; svg += S('line', { class: 'dr', 'data-i': i, x1: x, y1: b.y + b.h * 0.62, x2: x, y2: b.y + b.h, pathLength: 1, stroke: th.ink, 'stroke-width': 0.35 }); }
  });
  (o.lines ?? []).forEach(([x1, y1, x2, y2], i) => { svg += S('line', { class: 'dr', 'data-i': (o.boxes?.length ?? 0) + i, x1, y1, x2, y2, pathLength: 1, stroke: th.ink, 'stroke-width': 0.6 }); });
  if (o.route) svg += S('polyline', { class: 'route', points: o.route.map((p) => p.join(',')).join(' '), pathLength: 1, fill: 'none', stroke: th.hot, 'stroke-width': 1.3, 'stroke-dasharray': '0.035 0.03', 'stroke-linecap': 'round' });
  (o.labels ?? []).forEach((l, i) => { svg += `<text class="lb" data-i="${(o.boxes?.length ?? 0) + i}" x="${l.x}" y="${l.y}" font-size="${l.size ?? 3.6}" fill="${l.hot ? th.hot : th.sub}">${l.text}</text>`; });
  const steps = (o.boxes?.length ?? 0) + Math.max(o.lines?.length ?? 0, o.labels?.length ?? 0);
  wrap.innerHTML =
    (o.title ? `<div style="color:${th.ink};font-size:${corner ? 26 : 46}px;letter-spacing:1px;text-align:center;line-height:1.05">${o.title}</div>` : '') +
    (o.sub ? `<div style="color:${th.sub};font-size:${corner ? 16 : 24}px;text-align:center;margin-top:6px;font-family:Arial,sans-serif;font-weight:700">${o.sub}</div>` : '') +
    `<svg viewBox="0 0 100 ${o.h ?? 80}" style="width:100%;display:block;margin-top:2%">${svg}</svg>` +
    (o.big ? `<div class="big" style="color:${th.hot};font-size:${corner ? 30 : 58}px;text-align:center;margin-top:1%">${o.big}</div>` : '');
  document.body.appendChild(wrap);
  const dr = [...wrap.querySelectorAll('.dr')], lb = [...wrap.querySelectorAll('.lb')], route = wrap.querySelector('.route'), big = wrap.querySelector('.big');
  dr.forEach((e) => { e.style.strokeDasharray = '1 1'; });
  const t0 = o.t0, dur = o.dur ?? 3.5, draw = Math.min(1.6, dur * 0.45);
  return {
    el: wrap,
    update(t) {
      const d = t - t0;
      if (d < 0 || d > dur) { wrap.style.opacity = 0; return; }
      const fin = ease(Math.min(1, d / 0.25)), fout = ease(Math.min(1, (dur - d) / 0.25)), a = Math.min(fin, fout);
      wrap.style.opacity = a.toFixed(3);
      const s = (corner ? 1 : 0.92) + 0.08 * fin;
      wrap.style.transform = (corner ? '' : 'translateY(-50%) ') + `scale(${s.toFixed(3)})`;
      const per = draw / Math.max(1, steps);
      dr.forEach((e) => { const u = ease((d - 0.15 - +e.dataset.i * per) / (per * 1.6)); e.style.strokeDashoffset = (1 - u).toFixed(3); });
      lb.forEach((e) => { e.style.opacity = ease((d - 0.3 - +e.dataset.i * per) / 0.25).toFixed(3); });
      if (route) route.style.strokeDashoffset = (-((d * 0.12) % 0.065)).toFixed(4), route.style.opacity = ease((d - draw * 0.8) / 0.3).toFixed(3);
      if (big) { const u = ease((d - draw) / 0.3); big.style.opacity = u.toFixed(3); big.style.transform = `scale(${(0.7 + 0.3 * u + 0.06 * Math.sin(Math.min(1, u) * Math.PI)).toFixed(3)})`; }
    },
  };
}

// counterCard: the series counter that opens every episode ("DAY 7 · LEVEL B3"), typewriter style
export function counterCard(o) {
  const el = document.createElement('div');
  el.style.cssText = `position:absolute;left:0;right:0;top:${o.top ?? 18}%;text-align:center;pointer-events:none;z-index:6;opacity:0;` +
    `font-family:'Courier New',monospace;font-weight:700;font-size:${o.size ?? 64}px;color:${o.color ?? '#fff'};letter-spacing:4px;text-shadow:0 3px 14px rgba(0,0,0,.85)`;
  document.body.appendChild(el);
  const text = o.text, t0 = o.t0, dur = o.dur ?? 2.2, cps = o.cps ?? 22;
  return { el, update(t) {
    const d = t - t0;
    if (d < 0 || d > dur) { el.style.opacity = 0; return; }
    el.style.opacity = Math.min(1, (dur - d) / 0.25).toFixed(3);
    const n = Math.min(text.length, Math.floor(d * cps));
    el.textContent = text.slice(0, n) + (n < text.length || Math.floor(d * 2.5) % 2 ? '_' : ' ');
  } };
}
