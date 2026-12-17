// ===== Detailed blocky avatars ("block style"): rounded-edge boxes with painted clothing on every face,
// expressive face decals, and lots of 3D accessories (hats, crowns, chains, glasses, hair, backpacks...). =====
import * as THREE from 'three';
const _srng = (seed) => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
import { buildHair } from './detail_kit.js';
import { drawAnimeFace } from './anime_face.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const hex = c => `#${(c >>> 0).toString(16).padStart(6, '0')}`;
function tex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.62, metalness: 0, ...o });
const GOLD = () => M(0xe8b830, { metalness: 0.85, roughness: 0.28 });
function shade(c, k) { const r = Math.min(255, ((c >> 16) & 255) * k) | 0, g = Math.min(255, ((c >> 8) & 255) * k) | 0, b = Math.min(255, (c & 255) * k) | 0; return (r << 16) | (g << 8) | b; }
function rbox(w, h, d, r = 0.08) { return new RoundedBoxGeometry(w, h, d, 4, r); }
// fabric noise + seams so flat colours look like cloth
function fabric(g, w, h, base, seam = true) { const R = _srng((base & 0xffff) + w * 7 + h); g.fillStyle = hex(base); g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '0,0,0' : '255,255,255'},${R() * 0.05})`; g.fillRect(R() * w, R() * h, 2, 2); } if (seam) { g.strokeStyle = 'rgba(0,0,0,0.18)'; g.setLineDash([6, 5]); g.lineWidth = 2; g.strokeRect(6, 6, w - 12, h - 12); g.setLineDash([]); } }

// ---------------- clothing face painters (front/back/side of torso, arms, legs) ----------------
const SHIRTS = {
  // dark suit: lapels, white shirt, tie, buttons, pocket square
  suit: (o) => ({ front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.fillStyle = '#f4f2ee'; g.beginPath(); g.moveTo(w * 0.32, 0); g.lineTo(w * 0.5, h * 0.55); g.lineTo(w * 0.68, 0); g.fill();
      g.fillStyle = hex(o.tie ?? 0xe8b830); g.beginPath(); g.moveTo(w * 0.46, h * 0.06); g.lineTo(w * 0.54, h * 0.06); g.lineTo(w * 0.56, h * 0.42); g.lineTo(w * 0.5, h * 0.5); g.lineTo(w * 0.44, h * 0.42); g.fill(); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(w * 0.47, h * 0.1, w * 0.06, 3);
      g.strokeStyle = hex(shade(o.color, 0.6)); g.lineWidth = 5; g.beginPath(); g.moveTo(w * 0.3, 0); g.lineTo(w * 0.46, h * 0.6); g.moveTo(w * 0.7, 0); g.lineTo(w * 0.54, h * 0.6); g.stroke();
      g.fillStyle = hex(o.button ?? 0xd8b040); for (const y of [0.68, 0.82]) { g.beginPath(); g.arc(w * 0.5, h * y, 6, 0, 7); g.fill(); }
      g.fillStyle = hex(o.tie ?? 0xe8b830); g.beginPath(); g.moveTo(w * 0.72, h * 0.28); g.lineTo(w * 0.86, h * 0.28); g.lineTo(w * 0.8, h * 0.36); g.fill(); g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(w * 0.7, h * 0.36, w * 0.18, 3);
      g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(w * 0.14, h * 0.7, w * 0.2, 3); g.fillRect(w * 0.66, h * 0.7, w * 0.2, 3); }),
    back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.strokeStyle = 'rgba(0,0,0,0.2)'; g.lineWidth = 3; g.beginPath(); g.moveTo(w / 2, h * 0.5); g.lineTo(w / 2, h); g.stroke(); }) }),
  // white tunic with a jewelled golden collar (pharaoh)
  tunic: (o) => { const collar = (g, w, h) => { const cols = ['#e8b830', '#1a9a8a', '#e8b830', '#c0392b', '#e8b830', '#2a5aa8']; cols.forEach((c, i) => { g.strokeStyle = c; g.lineWidth = 9; g.beginPath(); g.arc(w / 2, -h * 0.05, w * 0.26 + i * 9, 0.05 * Math.PI, 0.95 * Math.PI); g.stroke(); }); g.fillStyle = '#1a9a8a'; for (let i = 0; i < 11; i++) { const a = 0.12 * Math.PI + i * 0.076 * Math.PI; g.beginPath(); g.arc(w / 2 + Math.cos(a) * w * 0.5, -h * 0.05 + Math.sin(a) * w * 0.5, 6, 0, 7); g.fill(); } };
    return { front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color, false); g.fillStyle = 'rgba(0,0,0,0.06)'; for (let x = 20; x < w; x += 26) g.fillRect(x, h * 0.4, 3, h * 0.6); collar(g, w, h); g.fillStyle = '#e8b830'; g.fillRect(0, h * 0.8, w, 12); g.fillStyle = '#1a9a8a'; for (let x = 8; x < w; x += 24) g.fillRect(x, h * 0.82, 10, 8); }),
      back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color, false); collar(g, w, h); }) }; },
  // olive field jacket with pockets, zipper, straps (survivor)
  jacket: (o) => ({ front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(w * 0.49, 0, 4, h); g.fillStyle = '#b8b0a0'; for (let y = 6; y < h; y += 10) g.fillRect(w * 0.485, y, 8, 3);
      for (const x of [0.1, 0.58]) { g.fillStyle = hex(shade(o.color, 0.82)); g.fillRect(w * x, h * 0.52, w * 0.32, h * 0.3); g.strokeStyle = 'rgba(0,0,0,0.3)'; g.lineWidth = 2; g.strokeRect(w * x, h * 0.52, w * 0.32, h * 0.3); g.fillRect(w * x, h * 0.52, w * 0.32, 10); }
      if (o.straps) { g.fillStyle = hex(o.straps); g.fillRect(w * 0.18, 0, w * 0.1, h); g.fillRect(w * 0.72, 0, w * 0.1, h); g.fillStyle = '#c8c8c8'; g.fillRect(w * 0.17, h * 0.3, w * 0.12, 10); g.fillRect(w * 0.71, h * 0.3, w * 0.12, 10); } }),
    back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); }) }),
  // navy uniform: double row of gold buttons, belt, badge (conductor)
  uniform: (o) => ({ front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.strokeStyle = hex(o.trim ?? 0xe8b830); g.lineWidth = 6; g.strokeRect(4, 4, w - 8, h - 8);
      g.fillStyle = '#e8b830'; for (let i = 0; i < 4; i++) for (const x of [0.36, 0.64]) { g.beginPath(); g.arc(w * x, h * (0.18 + i * 0.16), 8, 0, 7); g.fill(); g.fillStyle = '#a07818'; g.beginPath(); g.arc(w * x, h * (0.18 + i * 0.16), 3, 0, 7); g.fill(); g.fillStyle = '#e8b830'; }
      g.fillStyle = '#1a1a1a'; g.fillRect(0, h * 0.8, w, 20); g.fillStyle = '#e8b830'; g.fillRect(w * 0.44, h * 0.79, w * 0.12, 24); g.fillStyle = '#1a1a1a'; g.fillRect(w * 0.47, h * 0.82, w * 0.06, 12);
      g.fillStyle = '#e8b830'; g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 7 : 16; g.lineTo(w * 0.8 + Math.cos(a) * r, h * 0.22 + Math.sin(a) * r); } g.fill(); }),
    back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.fillStyle = '#1a1a1a'; g.fillRect(0, h * 0.8, w, 20); }) }),
  // khaki explorer shirt: pockets with flaps, buttons, rolled-sleeve look
  safari: (o) => ({ front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.fillStyle = hex(shade(o.color, 0.85)); g.beginPath(); g.moveTo(w * 0.36, 0); g.lineTo(w * 0.5, h * 0.2); g.lineTo(w * 0.64, 0); g.fill(); g.fillStyle = '#5a4020'; for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(w * 0.5, h * (0.26 + i * 0.13), 5, 0, 7); g.fill(); }
      for (const x of [0.14, 0.62]) { g.fillStyle = hex(shade(o.color, 0.88)); g.fillRect(w * x, h * 0.22, w * 0.24, h * 0.22); g.fillStyle = hex(shade(o.color, 0.75)); g.fillRect(w * x, h * 0.22, w * 0.24, h * 0.07); g.fillStyle = '#5a4020'; g.beginPath(); g.arc(w * (x + 0.12), h * 0.27, 4, 0, 7); g.fill(); }
      g.fillStyle = '#6a4a2a'; g.fillRect(0, h * 0.84, w, 18); g.fillStyle = '#c8a050'; g.fillRect(w * 0.45, h * 0.835, w * 0.1, 20); }),
    back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.fillStyle = '#6a4a2a'; g.fillRect(0, h * 0.84, w, 18); }) }),
  // long coat with fur collar shading, belt and big buttons (heiress)
  coat: (o) => ({ front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color, false); g.strokeStyle = hex(shade(o.color, 0.6)); g.lineWidth = 4; g.beginPath(); g.moveTo(w * 0.5, h * 0.12); g.lineTo(w * 0.5, h); g.stroke();
      g.fillStyle = hex(shade(o.color, 0.75)); g.fillRect(0, h * 0.6, w, 22); g.fillStyle = '#e8e8f0'; g.fillRect(w * 0.42, h * 0.595, w * 0.16, 26); g.fillStyle = hex(shade(o.color, 0.75)); g.fillRect(w * 0.46, h * 0.615, w * 0.08, 14);
      g.fillStyle = '#d8d8e8'; for (const y of [0.3, 0.45, 0.78]) for (const x of [0.4, 0.6]) { g.beginPath(); g.arc(w * x, h * y, 7, 0, 7); g.fill(); } }),
    back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color, false); g.fillStyle = hex(shade(o.color, 0.75)); g.fillRect(0, h * 0.6, w, 22); }) }),
  // orange hazmat suit with reflective stripes and a chest badge
  hazmat: (o) => ({ front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.fillStyle = '#d8dde4'; g.fillRect(0, h * 0.55, w, 18); g.fillRect(0, h * 0.75, w, 18); g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillRect(0, h * 0.555, w, 4); g.fillRect(0, h * 0.755, w, 4);
      g.fillStyle = '#222'; g.fillRect(w * 0.49, 0, 5, h * 0.55); g.fillStyle = '#ffd84a'; g.beginPath(); g.moveTo(w * 0.72, h * 0.16); g.lineTo(w * 0.86, h * 0.4); g.lineTo(w * 0.58, h * 0.4); g.fill(); g.fillStyle = '#222'; g.font = 'bold 30px Arial'; g.textAlign = 'center'; g.fillText('!', w * 0.72, h * 0.37); }),
    back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.fillStyle = '#d8dde4'; g.fillRect(0, h * 0.55, w, 18); g.fillRect(0, h * 0.75, w, 18); g.fillStyle = '#222'; g.font = 'bold 40px Arial'; g.textAlign = 'center'; g.fillText('RESCUE', w / 2, h * 0.35); }) }),
  // quilted puffer jacket with white trim (adventure kid)
  puffer: (o) => ({ front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color, false); for (let y = 30; y < h; y += 42) { g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(0, y, w, 5); g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(0, y - 16, w, 10); }
      g.fillStyle = '#f4f4f4'; g.fillRect(w * 0.47, 0, w * 0.06, h); g.fillStyle = '#aaa'; for (let y = 6; y < h; y += 12) g.fillRect(w * 0.49, y, w * 0.02, 5); g.fillStyle = '#f4f4f4'; g.fillRect(0, 0, w, 16); g.fillRect(0, h - 16, w, 16); }),
    back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color, false); for (let y = 30; y < h; y += 42) { g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(0, y, w, 5); } g.fillStyle = '#f4f4f4'; g.fillRect(0, 0, w, 16); g.fillRect(0, h - 16, w, 16); }) }),
  // plain fur body for animal characters (punch1, 2026-12-04): fur strokes, no zip/collar/hem. Use with animal:{kind:'monkey'}, hands: dark palm colour.
  fur: (o) => { const furry = (g, w, h) => { fabric(g, w, h, o.color, false); let sd = 7; const r = () => { sd = (sd * 9301 + 49297) % 233280; return sd / 233280; };
      for (let i = 0; i < 1400; i++) { const x = r() * w, y = r() * h; g.strokeStyle = r() < 0.5 ? 'rgba(255,255,255,0.07)' : 'rgba(0,0,0,0.12)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 3, y + 6 + r() * 6); g.stroke(); } };
    return { front: tex(256, 256, (g, w, h) => { furry(g, w, h); if (o.chest != null) { g.fillStyle = hex(o.chest); g.beginPath(); g.ellipse(w / 2, h * 0.58, w * 0.3, h * 0.36, 0, 0, 7); g.fill(); } }), back: tex(256, 256, furry) }; },
  // simple tee / hoodie with stripe
  // shirtless bodybuilder (chad2, 2026-12-04): skin-coloured torso with drawn pecs, six-pack, obliques and a sweat sheen; back = shoulder blades + spine.
  // Use with color: skin, sleeve: skin, muscles: 1.5, muscleColor: skin. o.cut 0..1 = how deep the muscle lines are.
  bare: (o) => { const sk = o.skin, dk = hex(shade(sk, 0.62)), md = hex(shade(sk, 0.8)), hl = hex(shade(sk, 1.22)), k = o.cut ?? 1;
    const base = (g, w, h) => { g.fillStyle = hex(sk); g.fillRect(0, 0, w, h); const R = _srng((sk & 0xffff) + 5); for (let i = 0; i < 1200; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.04})`; g.fillRect(R() * w, R() * h, 2, 2); } };
    return { front: tex(256, 256, (g, w, h) => { base(g, w, h); g.lineCap = 'round';
        for (const sd of [-1, 1]) { const cx = w / 2 + sd * w * 0.22; const gr = g.createRadialGradient(cx - sd * 8, h * 0.2, 6, cx, h * 0.24, w * 0.24); gr.addColorStop(0, hl); gr.addColorStop(0.7, hex(sk)); gr.addColorStop(1, md); g.fillStyle = gr; g.beginPath(); g.ellipse(cx, h * 0.24, w * 0.23, h * 0.16, 0, 0, 7); g.fill();
          g.strokeStyle = dk; g.lineWidth = 7 * k; g.beginPath(); g.ellipse(cx, h * 0.25, w * 0.23, h * 0.16, 0, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); }   // pec shadows underneath
        g.strokeStyle = dk; g.lineWidth = 5 * k; g.beginPath(); g.moveTo(w / 2, h * 0.1); g.lineTo(w / 2, h * 0.95); g.stroke();                                   // linea alba
        for (let r = 0; r < 3; r++) for (const sd of [-1, 1]) { const x = w / 2 + sd * w * 0.105, y = h * (0.5 + r * 0.14); const gr = g.createRadialGradient(x - sd * 4, y - 6, 2, x, y, w * 0.11); gr.addColorStop(0, hl); gr.addColorStop(1, md); g.fillStyle = gr;
          g.beginPath(); g.roundRect(x - w * 0.085, y - h * 0.055, w * 0.17, h * 0.11, 14); g.fill(); g.strokeStyle = dk; g.lineWidth = 4 * k; g.stroke(); }                // six-pack
        for (const sd of [-1, 1]) { g.strokeStyle = md; g.lineWidth = 6 * k; g.beginPath(); g.moveTo(w / 2 + sd * w * 0.3, h * 0.45); g.quadraticCurveTo(w / 2 + sd * w * 0.26, h * 0.78, w / 2 + sd * w * 0.14, h * 0.98); g.stroke(); } }),   // obliques / V-lines
      back: tex(256, 256, (g, w, h) => { base(g, w, h); g.strokeStyle = dk; g.lineWidth = 5 * k; g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.stroke();
        for (const sd of [-1, 1]) { g.strokeStyle = md; g.lineWidth = 7 * k; g.beginPath(); g.ellipse(w / 2 + sd * w * 0.22, h * 0.3, w * 0.16, h * 0.2, 0, 0, 7); g.stroke(); } }) }; },
  // vest over a shirt (anime cast, 2026-12-17): o.inner = shirt colour, o.color = vest; stitched edges, a pocket, a patch
  vest: (o) => { const inn = o.inner ?? 0xc8c4bc; const stitch = (g, x0, y0, x1, y1) => { g.strokeStyle = 'rgba(255,240,210,0.45)'; g.setLineDash([7, 6]); g.lineWidth = 2.5; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); g.setLineDash([]); };
    return { front: tex(256, 256, (g, w, h) => { fabric(g, w, h, inn, false); g.fillStyle = hex(shade(inn, 0.85)); g.beginPath(); g.arc(w / 2, 0, w * 0.16, 0, Math.PI); g.fill();
        for (const sd of [-1, 1]) { const x0 = sd < 0 ? 0 : w * 0.64, x1 = sd < 0 ? w * 0.36 : w; g.fillStyle = hex(o.color); g.beginPath(); g.moveTo(x0, 0); g.lineTo(x1, 0); g.lineTo(sd < 0 ? w * 0.4 : w * 0.6, h); g.lineTo(x0, h); g.fill();
          stitch(g, sd < 0 ? w * 0.345 : w * 0.655, 4, sd < 0 ? w * 0.385 : w * 0.615, h - 4); g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(sd < 0 ? w * 0.355 : w * 0.62, 0, w * 0.025, h); }
        g.fillStyle = hex(shade(o.color, 0.85)); g.fillRect(w * 0.06, h * 0.56, w * 0.24, h * 0.22); stitch(g, w * 0.07, h * 0.57, w * 0.29, h * 0.57); stitch(g, w * 0.07, h * 0.77, w * 0.29, h * 0.77); g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(w * 0.06, h * 0.56, w * 0.24, 4);
        g.fillStyle = hex(shade(o.color, 0.7)); g.fillRect(w * 0.74, h * 0.3, w * 0.13, w * 0.13); stitch(g, w * 0.74, h * 0.3, w * 0.87, h * 0.3); stitch(g, w * 0.74, h * 0.3 + w * 0.13, w * 0.87, h * 0.3 + w * 0.13);
        g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 2; g.beginPath(); g.moveTo(w * 0.83, h * 0.5); g.lineTo(w * 0.9, h * 0.56); g.moveTo(w * 0.9, h * 0.5); g.lineTo(w * 0.83, h * 0.56); g.stroke(); }),
      back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); stitch(g, w / 2, 0, w / 2, h); }) }; },
  tee: (o) => ({ front: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); g.fillStyle = hex(shade(o.color, 0.8)); g.beginPath(); g.arc(w / 2, 0, w * 0.18, 0, Math.PI); g.fill(); if (o.stripe != null) { g.fillStyle = hex(o.stripe); g.fillRect(0, h * 0.45, w, 26); } if (o.logo) { g.fillStyle = hex(o.logo); g.beginPath(); g.arc(w / 2, h * 0.3, 22, 0, 7); g.fill(); } }),
    back: tex(256, 256, (g, w, h) => { fabric(g, w, h, o.color); if (o.stripe != null) { g.fillStyle = hex(o.stripe); g.fillRect(0, h * 0.45, w, 26); } }) }),
};
function sleeveTex(o) { const sl = o.sleeveLen ?? 0.68; return tex(128, 256, (g, w, h) => { fabric(g, w, h, o.sleeve ?? o.color); if (o.cuff != null) { g.fillStyle = hex(o.cuff); g.fillRect(0, h * (sl - 0.06), w, 14); } g.fillStyle = hex(o.hands ?? o.skin); g.fillRect(0, h * sl, w, h * (1 - sl)); g.fillStyle = 'rgba(0,0,0,0.08)'; g.fillRect(0, h * sl, w, 4); if (o.gloves != null) { g.fillStyle = hex(o.gloves); g.fillRect(0, h * 0.68, w, h * 0.32); } }); }   // o.sleeveLen: 0.35 = short sleeves (anime cast, 2026-12-17)
function legTex(o) { return tex(128, 256, (g, w, h) => { fabric(g, w, h, o.pants); if (o.pantsStripe != null) { g.fillStyle = hex(o.pantsStripe); g.fillRect(w * 0.82, 0, w * 0.1, h * 0.8); } g.fillStyle = 'rgba(0,0,0,0.15)'; g.fillRect(w * 0.15, h * 0.35, w * 0.3, 3); g.fillStyle = hex(o.shoes ?? 0x2a2a2a); g.fillRect(0, h * 0.8, w, h * 0.2); g.fillStyle = 'rgba(255,255,255,0.25)'; g.fillRect(0, h * 0.8, w, 4); if (o.boots) { g.fillStyle = hex(o.shoes ?? 0x4a3020); g.fillRect(0, h * 0.62, w, h * 0.38); g.fillStyle = 'rgba(0,0,0,0.3)'; for (let y = h * 0.66; y < h * 0.8; y += 10) g.fillRect(w * 0.3, y, w * 0.4, 2); } }); }

// ---------------- faces ----------------
const faceCache = new Map();
function faceTex(skin, exprIn, o) {
  const [expr, talk] = exprIn.split('~'); const blink = talk === 'b';
  const key = [skin, exprIn, o.beard, o.mustache, o.brows, o.lashes, o.freckles, o.blush, o.anime, o.iris, o.age, o.tears, o.glow, o.glowStyle, o.stubble].join('|'); if (faceCache.has(key)) return faceCache.get(key);
  if (o.anime) { const ta = tex(512, 512, (g, w, h) => drawAnimeFace(g, w, h, skin, expr, talk, blink, o)); faceCache.set(key, ta); return ta; }   // anime faces (anime_face.js, 2026-12-17)
  const t = tex(256, 256, (g, w, h) => {
    g.fillStyle = hex(skin); g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(0,0,0,0.05)'; g.fillRect(0, h * 0.86, w, h * 0.14);
    const ink = '#1a1414'; g.fillStyle = ink; g.strokeStyle = ink; g.lineCap = 'round';
    const eyeY = 110, L = 86, R = 170;
    const eye = (x, open = 1) => { if (blink) open = 0.1; if (open < 0.3) { g.lineWidth = 7; g.beginPath(); g.arc(x, eyeY + 4, 14, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); return; } g.beginPath(); g.ellipse(x, eyeY, 11, 15 * open, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + 4, eyeY - 6, 4, 0, 7); g.fill(); g.fillStyle = ink; if (o.lashes) { g.lineWidth = 3; g.beginPath(); g.moveTo(x - 12, eyeY - 10); g.lineTo(x - 18, eyeY - 16); g.stroke(); } };
    const brow = (inner, outer) => { g.lineWidth = 8; g.beginPath(); g.moveTo(L - 22, outer); g.lineTo(L + 14, inner); g.moveTo(R + 22, outer); g.lineTo(R - 14, inner); g.stroke(); };
    switch (expr) {
      case 'angry': eye(L, 0.75); eye(R, 0.75); brow(92, 80); g.lineWidth = 7; g.beginPath(); g.moveTo(104, 182); g.quadraticCurveTo(128, 172, 152, 182); g.stroke(); break;
      case 'smug': eye(L, 0.6); eye(R, 0.6); brow(88, 84); g.lineWidth = 7; g.beginPath(); g.moveTo(102, 178); g.quadraticCurveTo(140, 192, 160, 170); g.stroke(); break;
      case 'surprise': eye(L, 1.2); eye(R, 1.2); brow(78, 82); g.beginPath(); g.ellipse(128, 182, 12, 16, 0, 0, 7); g.fill(); break;
      case 'sad': eye(L); eye(R); brow(82, 92); g.lineWidth = 7; g.beginPath(); g.arc(128, 196, 22, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); break;
      case 'grin': eye(L, 0.2); eye(R, 0.2); brow(84, 84); g.beginPath(); g.moveTo(96, 166); g.quadraticCurveTo(128, 214, 160, 166); g.closePath(); g.fill(); g.fillStyle = '#fff'; g.fillRect(104, 168, 48, 8); break;
      case 'stern': eye(L, 0.8); eye(R, 0.8); brow(90, 86); g.lineWidth = 7; g.beginPath(); g.moveTo(108, 180); g.lineTo(148, 180); g.stroke(); break;
      case 'bored': eye(L, 0.45); eye(R, 0.45); brow(90, 90); g.lineWidth = 7; g.beginPath(); g.moveTo(114, 184); g.lineTo(142, 182); g.stroke(); break;
      case 'worried': eye(L); eye(R); brow(80, 94); g.lineWidth = 6; g.beginPath(); g.moveTo(108, 186); g.quadraticCurveTo(118, 178, 128, 186); g.quadraticCurveTo(138, 194, 148, 184); g.stroke(); break;
      case 'cry': eye(L, 0.3); eye(R, 0.3); brow(80, 94); g.lineWidth = 7; g.beginPath(); g.arc(128, 200, 20, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); g.fillStyle = '#5ab4ff'; for (const x of [L, R]) { g.beginPath(); g.moveTo(x - 6, eyeY + 12); g.lineTo(x + 6, eyeY + 12); g.lineTo(x + 4, eyeY + 70); g.lineTo(x - 4, eyeY + 70); g.fill(); } break;
      case 'scared': for (const x of [L, R]) { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, eyeY, 17, 21, 0, 0, 7); g.fill(); g.strokeStyle = ink; g.lineWidth = 4; g.stroke(); g.fillStyle = ink; g.beginPath(); g.arc(x, eyeY + 2, 5, 0, 7); g.fill(); } brow(76, 86); g.fillStyle = ink; g.beginPath(); g.ellipse(128, 188, 16, 11, 0, 0, 7); g.fill(); break;
      case 'suspicious': eye(L, 0.4); eye(R, 0.9); g.lineWidth = 8; g.beginPath(); g.moveTo(L - 22, 92); g.lineTo(L + 14, 94); g.moveTo(R + 22, 78); g.lineTo(R - 14, 84); g.stroke(); g.lineWidth = 7; g.beginPath(); g.moveTo(108, 186); g.lineTo(150, 178); g.stroke(); break;
      case 'determined': eye(L, 0.75); eye(R, 0.75); brow(94, 80); g.lineWidth = 7; g.beginPath(); g.moveTo(106, 180); g.quadraticCurveTo(128, 186, 150, 178); g.stroke(); break;
      case 'sleepy': eye(L, 0.1); eye(R, 0.1); brow(90, 90); g.beginPath(); g.ellipse(128, 186, 7, 9, 0, 0, 7); g.fill(); break;
      case 'sleep': g.lineWidth = 7; for (const x of [L, R]) { g.beginPath(); g.arc(x, eyeY - 6, 14, Math.PI * 0.15, Math.PI * 0.85); g.stroke(); } g.lineWidth = 6; g.beginPath(); g.arc(128, 180, 9, Math.PI * 0.1, Math.PI * 0.9); g.stroke(); break;   // eyes fully closed (meme1: sleeping cat)
      case 'evil': eye(L, 0.55); eye(R, 0.55); brow(96, 78); g.beginPath(); g.moveTo(94, 168); g.quadraticCurveTo(128, 206, 162, 168); g.quadraticCurveTo(128, 186, 94, 168); g.fill(); g.fillStyle = '#fff'; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(104 + i * 13, 172); g.lineTo(110 + i * 13, 182); g.lineTo(116 + i * 13, 173); g.fill(); } break;
      case 'confused': eye(L, 0.9); eye(R, 1.1); g.lineWidth = 8; g.beginPath(); g.moveTo(L - 22, 90); g.lineTo(L + 14, 86); g.moveTo(R + 22, 72); g.lineTo(R - 14, 84); g.stroke(); g.lineWidth = 6; g.beginPath(); g.moveTo(108, 184); for (let i = 0; i < 5; i++) g.lineTo(116 + i * 8, i % 2 ? 180 : 188); g.stroke(); break;
      case 'love': g.fillStyle = '#e8304a'; for (const x of [L, R]) { g.beginPath(); g.moveTo(x, eyeY + 14); g.bezierCurveTo(x - 26, eyeY - 4, x - 12, eyeY - 22, x, eyeY - 8); g.bezierCurveTo(x + 12, eyeY - 22, x + 26, eyeY - 4, x, eyeY + 14); g.fill(); } g.fillStyle = ink; g.lineWidth = 7; g.beginPath(); g.arc(128, 162, 24, Math.PI * 0.2, Math.PI * 0.8); g.stroke(); break;
      case 'sideeye': for (const x of [L, R]) { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, eyeY, 15, 12, 0, 0, 7); g.fill(); g.fillStyle = ink; g.beginPath(); g.arc(x + 8, eyeY + 1, 7, 0, 7); g.fill(); } brow(90, 86); g.lineWidth = 7; g.beginPath(); g.moveTo(112, 182); g.lineTo(146, 180); g.stroke(); break;
      case 'laugh': g.lineWidth = 7; for (const x of [L, R]) { g.beginPath(); g.arc(x, eyeY + 6, 13, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); } brow(80, 84); g.beginPath(); g.moveTo(92, 160); g.quadraticCurveTo(128, 232, 164, 160); g.closePath(); g.fill(); g.fillStyle = '#e0605a'; g.beginPath(); g.ellipse(128, 198, 18, 9, 0, 0, 7); g.fill(); break;
      case 'blank': break;   // noppera-bo: no face at all (no eyes, no mouth)
      case 'flat': eye(L, 0.85); eye(R, 0.85); brow(88, 88); g.lineWidth = 7; g.beginPath(); g.moveTo(112, 182); g.lineTo(144, 182); g.stroke(); break;
      case 'beam': eye(L, 1.05); eye(R, 1.05); brow(80, 84); g.beginPath(); g.moveTo(90, 160); g.quadraticCurveTo(128, 226, 166, 160); g.closePath(); g.fill(); g.fillStyle = '#fff'; g.fillRect(98, 162, 60, 10); g.fillStyle = '#e0605a'; g.beginPath(); g.ellipse(128, 194, 16, 8, 0, 0, 7); g.fill(); break;
      default: eye(L); eye(R); if (o.brows !== false) brow(86, 86); g.lineWidth = 7; g.beginPath(); g.arc(128, 160, 24, Math.PI * 0.2, Math.PI * 0.8); g.stroke();
    }
    const drawTalk = (erase = true) => {if (talk && !blink && expr !== 'blank') { if (erase) { g.fillStyle = hex(skin); g.fillRect(88, 150, 80, 70); } g.fillStyle = ink; g.beginPath(); if (talk === 'o') g.ellipse(128, 184, 14, 18, 0, 0, 7); else if (talk === 'e') g.ellipse(128, 178, 24, 9, 0, 0, 7); else { g.moveTo(102, 166); g.quadraticCurveTo(128, 210, 154, 166); g.closePath(); } g.fill(); g.fillStyle = '#c8504a'; g.beginPath(); g.ellipse(128, talk === 'e' ? 182 : 192, 10, 5, 0, 0, 7); g.fill(); g.fillStyle = ink; } };
    if (!(o.beard || o.mustache)) drawTalk();
    if (o.freckles) { g.fillStyle = 'rgba(140,70,40,0.5)'; for (const [x, y] of [[70, 140], [80, 146], [62, 148], [186, 140], [176, 146], [194, 148]]) { g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); } }
    if (o.blush) { g.fillStyle = 'rgba(255,110,110,0.3)'; g.beginPath(); g.ellipse(64, 150, 18, 10, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(192, 150, 18, 10, 0, 0, 7); g.fill(); }
    if (o.mustache) { g.fillStyle = hex(o.mustache); g.beginPath(); g.moveTo(128, 154); g.bezierCurveTo(100, 142, 80, 160, 92, 168); g.bezierCurveTo(104, 164, 118, 160, 128, 162); g.bezierCurveTo(138, 160, 152, 164, 164, 168); g.bezierCurveTo(176, 160, 156, 142, 128, 154); g.fill(); }
    if (o.beard) { const R = _srng(o.beard & 0xffff); g.fillStyle = hex(o.beard); g.beginPath(); g.moveTo(70, 150); g.quadraticCurveTo(76, 236, 128, 240); g.quadraticCurveTo(180, 236, 186, 150); g.quadraticCurveTo(170, 200, 128, 204); g.quadraticCurveTo(86, 200, 70, 150); g.fill(); g.fillStyle = 'rgba(255,255,255,0.12)'; for (let i = 0; i < 40; i++) g.fillRect(80 + R() * 96, 170 + R() * 60, 2, 6); }
    if (o.beard || o.mustache) { g.save(); g.translate(128, 176); g.scale(1.25, 1.25); g.translate(-128, -170); drawTalk(false); g.restore(); }   // talking mouth on top of the hair (lip-sync lesson aboard_full)
  });
  faceCache.set(key, t); return t;
}

// ---------------- the avatar ----------------
// o: { skin, shirt:'suit'|'tunic'|'jacket'|'uniform'|'tee', color, sleeve, cuff, tie, pants, pantsStripe, shoes, boots, gloves,
//      face:{...}, hair:{style,color}, hat:'tophat'|'cap'|'chef'|'conductor'|'nemes'|'beanie'|'bandana'|null, hatColor, glasses:'round'|'square'|null,
//      chain:bool, backpack:color|null, scarf:color|null, apron/headphones/bowtie:color|null, scale }
export function makeBlockAvatar(o) {
  const g = new THREE.Group(); const P = { o }; g.userData.P = P; g.scale.setScalar(o.scale ?? 0.6);
  const skinM = M(o.skin, { roughness: 0.55 });
  const shirt = SHIRTS[o.shirt || 'tee'](o);
  const plain = M(o.color);
  // torso (2 x 2 x 1) — material order: +x, -x, +y, -y, +z(front), -z(back)
  const torsoMats = [M(0xffffff, { map: sleeveTexSide(o) }), M(0xffffff, { map: sleeveTexSide(o) }), M(o.color), M(o.color), M(0xffffff, { map: shirt.front }), M(0xffffff, { map: shirt.back })];
  const hip = new THREE.Group(); hip.position.y = 2.0; g.add(hip); P.hip = hip;
  const body = new THREE.Group(); hip.add(body); P.body = body;
  const torso = new THREE.Mesh(rbox(2, 2, 1, 0.1), torsoMats); torso.position.y = 1.0; torso.castShadow = torso.receiveShadow = true; body.add(torso);
  // arms
  const armM = M(0xffffff, { map: sleeveTex(o) }); const armMats = [armM, armM, M(o.sleeve ?? o.color), M(o.gloves ?? o.hands ?? o.skin), armM, armM];
  for (const s of [-1, 1]) { const pivot = new THREE.Group(); pivot.position.set(1.5 * s, 1.85, 0); body.add(pivot); const side = s < 0 ? 'L' : 'R';
    if (!o.elbows) { const arm = new THREE.Mesh(rbox(0.96, 2, 0.96, 0.12), armMats); arm.position.y = -0.85; arm.castShadow = true; pivot.add(arm); }
    else { // o.elbows (meme2 "bicep heart", 2026-11-30): upper arm + forearm with an elbow joint → flexing, real waves, hands on hips.
      // pose keys elbowLx/elbowRx (bend forward, negative) and elbowLz/elbowRz (bend sideways); o.muscles 0..1.5 adds a biceps that bulges when bent
      const sleeveM = M(o.sleeve ?? o.color); const up = new THREE.Mesh(rbox(0.96, 1.08, 0.96, 0.12), [armM, armM, sleeveM, armM, armM, armM]); up.position.y = -0.4; up.castShadow = true; pivot.add(up);
      const el = new THREE.Group(); el.position.y = -0.93; pivot.add(el); const fo = new THREE.Mesh(rbox(0.94, 1.08, 0.94, 0.12), armMats); fo.position.y = -0.45; fo.castShadow = true; el.add(fo); P['elbow' + side] = el;
      if (o.muscles) { const mm = M(o.muscleColor ?? o.sleeve ?? o.color, { roughness: 0.5 }); const b = new THREE.Mesh(new THREE.SphereGeometry(0.42, 18, 12), mm); b.position.set(0, -0.45, 0.32); b.scale.set(0.9, 1.0, 0.6 + 0.25 * o.muscles); b.castShadow = true; pivot.add(b); P['bicep' + side] = b; } }
    P['arm' + side] = pivot; }
  // legs
  const legM = M(0xffffff, { map: legTex(o) }); const legMats = [legM, legM, M(o.pants), M(o.shoes ?? 0x2a2a2a), legM, legM];
  for (const s of [-1, 1]) { const pivot = new THREE.Group(); pivot.position.set(0.5 * s, 0, 0); hip.add(pivot); const leg = new THREE.Mesh(rbox(0.98, 2, 0.98, 0.1), legMats); leg.position.y = -1.0; leg.castShadow = true; pivot.add(leg); P[s < 0 ? 'legL' : 'legR'] = pivot; }
  // head (rounded block) with face on the front material
  const head = new THREE.Group(); head.position.y = 2.6; body.add(head); P.head = head;
  P.faceM = M(0xffffff, { map: faceTex(o.skin, 'smile', o.face || {}), roughness: 0.55 });
  const headMesh = new THREE.Mesh(rbox(1.22, 1.22, 1.18, 0.3), [skinM, skinM, skinM, skinM, P.faceM, skinM]); headMesh.castShadow = true; head.add(headMesh);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.36, 0.3, 16), skinM); neck.position.y = -0.62; head.add(neck);
  addHair(head, o); addHat(head, o); addGlasses(head, o);
  if (o.chain) addChain(body);
  if (o.backpack != null) addBackpack(body, o.backpack);
  if (o.scarf != null) addScarf(body, o.scarf);
  if (o.belt) addBelt(body, o.belt);
  if (o.pearls) { const pm = M(0xf8f4ec, { roughness: 0.15, metalness: 0.1 }); for (let i = 0; i <= 20; i++) { const u = i / 20; const bead = new THREE.Mesh(new THREE.SphereGeometry(0.065, 10, 8), pm); bead.position.set((u - 0.5) * 1.1, 1.98 - Math.sin(u * Math.PI) * 0.62, 0.53); body.add(bead); } }
  if (o.fur != null) { const fm = M(o.fur, { roughness: 1 }); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; const puff = new THREE.Mesh(new THREE.IcosahedronGeometry(0.24, 1), fm); puff.position.set(Math.cos(a) * 0.82, 2.0 + Math.sin(i * 1.7) * 0.05, Math.sin(a) * 0.46); body.add(puff); } }
  if (o.satchel != null) { const sm = M(o.satchel, { roughness: 0.8 }); const strap = new THREE.Mesh(new THREE.BoxGeometry(0.16, 2.9, 0.06), sm); strap.position.set(0, 1.05, 0.53); strap.rotation.z = 0.72; body.add(strap); const bag = new THREE.Mesh(rbox(0.8, 0.62, 0.3, 0.08), sm); bag.position.set(-1.05, 0.2, 0.35); body.add(bag); const flap = new THREE.Mesh(rbox(0.82, 0.3, 0.06, 0.04), M(shade(o.satchel, 0.8))); flap.position.set(-1.05, 0.38, 0.52); body.add(flap); }
  // pace-and-polish accessories (silhouette signatures): apron, headphones, bowtie
  if (o.apron != null) { const am = M(o.apron, { roughness: 0.9 }); const ap = new THREE.Mesh(rbox(1.7, 2.3, 0.06, 0.03), am); ap.position.set(0, 0.55, 0.53); body.add(ap); const pk = new THREE.Mesh(rbox(0.8, 0.4, 0.05, 0.02), M(shade(o.apron, 0.8))); pk.position.set(0, 0.2, 0.575); body.add(pk); const neckS = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.05, 6, 20, Math.PI), am); neckS.position.set(0, 1.7, 0.5); body.add(neckS); }
  if (o.headphones != null) { const hm = M(o.headphones, { roughness: 0.35, metalness: 0.2 }); const band = new THREE.Mesh(new THREE.TorusGeometry(0.72, 0.07, 8, 28, Math.PI), hm); band.position.y = 0.05; head.add(band); for (const s of [-1, 1]) { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.2, 20), hm); cup.rotation.z = Math.PI / 2; cup.position.set(0.72 * s, -0.05, 0); head.add(cup); } }
  if (o.bowtie != null) { const bm = M(o.bowtie, { roughness: 0.5 }); for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.36, 4), bm); w.rotation.z = s * Math.PI / 2; w.position.set(0.17 * s, 1.88, 0.55); body.add(w); } const k = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.1), bm); k.position.set(0, 1.88, 0.56); body.add(k); }
  if (o.prop) addProp(P.armR, o.prop);
  addEarsAndSoles(P, o);
  if (o.animal) addAnimal(P, o);
  if (o.elfEars) for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.55, 6), M(o.skin, { roughness: 0.55 })); e.position.set(0.72 * sx, 0.05, 0); e.rotation.z = -sx * 1.25; P.head.add(e); }
  if (o.cape != null) addCape(body, o.cape);
  if (o.longBeard != null) { const L = o.beardLen ?? 1.2; const bm = M(o.longBeard, { roughness: 0.95 }); const b = new THREE.Mesh(new THREE.ConeGeometry(0.5, L, 8), bm); b.rotation.x = Math.PI; b.scale.z = 0.5; b.position.set(0, -0.45 - L / 2 + 0.15, 0.55); P.head.add(b); for (const sx of [-1, 1]) { const w = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), bm); w.scale.set(1, 0.7, 0.6); w.position.set(sx * 0.42, -0.28, 0.58); P.head.add(w); } }
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  return g;
}
function sleeveTexSide(o) { return tex(128, 256, (g, w, h) => fabric(g, w, h, o.color)); }

function addHair(head, o) { if (!o.hair) return; if (o.hair.blocky) return addHairBlocky(head, o); buildHair(head, o.hair, o.seed ?? 1); }
function addHairBlocky(head, o) {
  const hcfg = o.hair; if (!hcfg) return; const m = M(hcfg.color, { roughness: 0.8 });
  const add = (geo, x, y, z, rx = 0, ry = 0, rz = 0) => { const k = new THREE.Mesh(geo, m); k.position.set(x, y, z); k.rotation.set(rx, ry, rz); k.castShadow = true; head.add(k); return k; };
  if (hcfg.style === 'curly') { for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2, rr = 0.48 + (i % 3) * 0.06; add(new THREE.IcosahedronGeometry(0.2 + (i % 4) * 0.03, 1), Math.cos(a) * rr * 0.95, 0.56 + Math.sin(i * 2.3) * 0.08, Math.sin(a) * rr * 0.9 - 0.08); } for (let i = 0; i < 9; i++) add(new THREE.IcosahedronGeometry(0.2, 1), -0.4 + i * 0.1, 0.48 + (i % 2) * 0.06, 0.46); }
  else if (hcfg.style === 'slick') { add(rbox(1.3, 0.34, 1.26, 0.14), 0, 0.6, -0.02); add(rbox(1.3, 0.8, 0.3, 0.12), 0, 0.2, -0.5); add(rbox(0.2, 0.6, 1.0, 0.08), -0.62, 0.25, -0.05); add(rbox(0.2, 0.6, 1.0, 0.08), 0.62, 0.25, -0.05); }
  else if (hcfg.style === 'swoop') { add(rbox(1.3, 0.36, 1.26, 0.16), 0, 0.6, -0.02); add(rbox(0.9, 0.3, 0.4, 0.12), 0.2, 0.55, 0.5, 0, 0, -0.25); add(rbox(1.3, 0.7, 0.3, 0.12), 0, 0.25, -0.5); }
  else if (hcfg.style === 'bun') { add(rbox(1.3, 0.34, 1.26, 0.16), 0, 0.6, -0.02); add(new THREE.SphereGeometry(0.32, 16, 12), 0, 0.82, -0.42); add(rbox(1.3, 0.6, 0.3, 0.12), 0, 0.3, -0.5); }
  else if (hcfg.style === 'bob') { add(rbox(1.34, 0.36, 1.3, 0.16), 0, 0.6, -0.02); add(rbox(1.36, 0.95, 0.34, 0.14), 0, 0.12, -0.52); for (const s of [-1, 1]) add(rbox(0.26, 0.95, 0.95, 0.12), 0.66 * s, 0.12, -0.08); add(rbox(1.1, 0.26, 0.2, 0.1), 0, 0.5, 0.56); }
  else if (hcfg.style === 'ponytail') { add(rbox(1.32, 0.34, 1.28, 0.16), 0, 0.6, -0.02); add(rbox(1.3, 0.6, 0.3, 0.12), 0, 0.3, -0.5); const tie = add(new THREE.SphereGeometry(0.14, 10, 8), 0, 0.5, -0.7); const tail = add(rbox(0.36, 1.1, 0.36, 0.16), 0, -0.05, -0.82, 0.25); }
  else if (hcfg.style === 'pixie') { add(rbox(1.3, 0.3, 1.26, 0.14), 0, 0.6, -0.02); for (let i = 0; i < 6; i++) add(new THREE.ConeGeometry(0.16, 0.36, 4), -0.45 + i * 0.18, 0.82, 0.25 - (i % 2) * 0.2, 0.4, 0, -0.3 + i * 0.12); add(rbox(1.3, 0.5, 0.3, 0.12), 0, 0.35, -0.5); }
  else if (hcfg.style === 'long') { add(rbox(1.32, 0.36, 1.28, 0.16), 0, 0.6, -0.02); add(rbox(1.34, 1.6, 0.36, 0.14), 0, -0.1, -0.5); for (const s of [-1, 1]) add(rbox(0.26, 1.4, 0.7, 0.1), 0.64 * s, -0.05, -0.05); }
}
// ears (skin) + inner shade; shoe soles with a light rim and toe cap (fine details)
function addEarsAndSoles(P, o) {
  const skin = M(o.skin, { roughness: 0.55 }), inner = M(shade(o.skin, 0.78), { roughness: 0.6 });
  if (!o.animal && !o.elfEars && !(o.hair && ['long', 'bob'].includes(o.hair.style))) for (const s of [-1, 1]) { const e = new THREE.Mesh(rbox(0.12, 0.32, 0.24, 0.05), skin); e.position.set(0.66 * s, -0.04, 0.02); e.castShadow = true; P.head.add(e); const ie = new THREE.Mesh(rbox(0.04, 0.18, 0.12, 0.02), inner); ie.position.set(0.72 * s, -0.04, 0.03); P.head.add(ie); }
  const soleC = o.sole ?? (o.boots ? 0x2a1a10 : 0xf2f0ea), shoeC = o.shoes ?? 0x2a2a2a;
  for (const L of [P.legL, P.legR]) { const sole = new THREE.Mesh(rbox(1.04, 0.14, 1.12, 0.05), M(soleC, { roughness: 0.7 })); sole.position.set(0, -1.95, 0.04); L.add(sole);
    const toe = new THREE.Mesh(rbox(0.9, 0.22, 0.2, 0.06), M(shade(shoeC, 1.25), { roughness: 0.5 })); toe.position.set(0, -1.8, 0.52); L.add(toe);
    for (let k = 0; k < 3; k++) { const lace = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.035, 0.02), M(0xf4f4f4)); lace.position.set(0, -1.52 - k * 0.09, 0.505); L.add(lace); } }
}
// ---------- fable animals: o.animal = { kind: 'wolf'|'fox'|'cat'|'bear'|'rabbit'|'dog'|'mouse'|'monkey', inner, light, tail, fur (monkey: skin = face colour) }  (skin = fur colour)
// keeps the block body + the face decal (eyes/brows/mouth still act), adds ears, a muzzle with nose, cheek fluff and a tail
function addAnimal(P, o) {
  const a = o.animal, kind = a.kind || 'wolf', fur = M(o.skin, { roughness: 0.9 }), inner = M(a.inner ?? 0xf0c8c8, { roughness: 0.8 }), nose = M(0x1a1414, { roughness: 0.25 });
  const light = M(a.light ?? shade(o.skin, 1.45), { roughness: 0.9 }); const H = P.head;
  const ear = (x, y, z, rz, make) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.z = rz; make(g); H.add(g); return g; };
  if (['wolf', 'fox', 'cat', 'dog'].includes(kind)) {
    const h = kind === 'cat' ? 0.42 : kind === 'dog' ? 0.38 : 0.55, w = kind === 'cat' ? 0.24 : 0.27;
    P.ears = [-1, 1].map(s => ear(0.4 * s, 0.6, -0.05, -0.18 * s, g => { const e = new THREE.Mesh(new THREE.ConeGeometry(w, h, 4), fur); e.position.y = h / 2; e.rotation.y = Math.PI / 4; e.scale.z = 0.55; g.add(e);
      const ie = new THREE.Mesh(new THREE.ConeGeometry(w * 0.6, h * 0.7, 4), inner); ie.position.set(0, h * 0.36, 0.07); ie.rotation.y = Math.PI / 4; ie.scale.z = 0.3; g.add(ie); }));
  } else if (kind === 'bear' || kind === 'mouse') {
    const r = kind === 'mouse' ? 0.3 : 0.2; P.ears = [-1, 1].map(s => ear(0.45 * s, 0.6, -0.1, 0, g => { const e = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), fur); e.scale.z = 0.5; g.add(e); const ie = new THREE.Mesh(new THREE.SphereGeometry(r * 0.6, 12, 8), inner); ie.scale.z = 0.3; ie.position.z = r * 0.3; g.add(ie); }));
  } else if (kind === 'monkey') {
    // punch1 (2026-12-04): skin = the light FACE colour, a.fur = fur colour. A fur cap (top, back, sides + a widow's peak) frames the light
    // heart-shaped face, round ears stick out at the sides (pink inside), the tail is long and curls at the end.
    const FUR = M(a.fur ?? 0x6a4a2e, { roughness: 0.92 });
    const cap = (w, h, d, x, y, z) => { const m = new THREE.Mesh(rbox(w, h, d, 0.06), FUR); m.position.set(x, y, z); H.add(m); return m; };
    cap(1.3, 0.3, 1.28, 0, 0.5, -0.02); cap(1.3, 1.24, 0.24, 0, 0, -0.55); for (const sx of [-1, 1]) cap(0.18, 1.06, 1.1, 0.6 * sx, 0.04, -0.06);
    const peak = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.3, 3), FUR); peak.rotation.z = Math.PI; peak.position.set(0, 0.36, 0.6); peak.scale.z = 0.25; H.add(peak);
    P.ears = [-1, 1].map(s => ear(0.74 * s, 0.02, -0.02, 0, g => { const e = new THREE.Mesh(new THREE.SphereGeometry(0.24, 16, 12), FUR); e.scale.set(0.5, 1, 0.9); g.add(e); const ie = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 10), inner); ie.scale.set(0.35, 1, 0.8); ie.position.x = 0.06 * s; g.add(ie); }));
  } else if (kind === 'rabbit') {
    P.ears = [-1, 1].map(s => ear(0.22 * s, 0.6, -0.1, -0.1 * s, g => { const e = new THREE.Mesh(new THREE.CapsuleGeometry(0.13, 0.75, 4, 10), fur); e.position.y = 0.48; e.scale.z = 0.55; g.add(e); const ie = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 0.6, 4, 8), inner); ie.position.set(0, 0.48, 0.06); ie.scale.z = 0.4; g.add(ie); }));
  }
  // muzzle between the eyes and the mouth of the face decal (the decal mouth stays visible below it)
  const long = kind === 'wolf' || kind === 'fox' || kind === 'dog' ? 1 : 0.5, md = 0.24 * long + 0.1;
  const mz = new THREE.Mesh(rbox(0.5, 0.26, md, 0.1), light); mz.position.set(0, -0.06, 0.57 + md / 2); H.add(mz);
  const nz = new THREE.Mesh(new THREE.SphereGeometry(0.075, 14, 10), nose); nz.scale.set(1.3, 0.85, 0.9); nz.position.set(0, 0.04, 0.57 + md + 0.02); H.add(nz);
  for (const sx of [-1, 1]) { const ch = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.3, 4), light); ch.position.set(0.66 * sx, -0.32, 0.22); ch.rotation.z = sx * Math.PI / 2.2; ch.scale.z = 0.5; H.add(ch); }
  if (a.tail !== false) { const tg = new THREE.Group(); tg.position.set(0, 0.1, -0.5); P.hip.add(tg); const tl = kind === 'rabbit' || kind === 'bear' ? 0.2 : 1.0;
    const tf = kind === 'monkey' ? M(a.fur ?? 0x6a4a2e, { roughness: 0.92 }) : fur;
    if (kind === 'monkey') { let par = tg; for (let i = 0; i < 7; i++) { const sg = new THREE.Group(); sg.position.set(0, i ? 0.34 : 0, 0); sg.rotation.x = i ? (i < 4 ? 0.12 : -0.55) : -1.9; par.add(sg); const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.11, 0.26, 4, 8), tf); m.position.y = 0.17; sg.add(m); par = sg; } P.tail = tg; return; }
    const t1 = new THREE.Mesh(new THREE.CapsuleGeometry(kind === 'rabbit' ? 0.22 : 0.2, tl, 4, 10), fur); t1.position.set(0, -tl * 0.3, -tl * 0.45); t1.rotation.x = -0.9; tg.add(t1);
    if (kind === 'fox' || kind === 'wolf') { const tip = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), light); tip.position.set(0, -tl * 0.62, -tl * 0.92); tg.add(tip); } P.tail = tg; }
}
// red-riding-hood style cape (pairs with hat:'hood')
function addCape(body, c) { const m = M(c, { roughness: 0.85, side: THREE.DoubleSide }); const cape = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.5, 2.6, 24, 1, true, Math.PI * 0.62, Math.PI * 1.76), m); cape.position.set(0, 0.75, -0.08); cape.scale.z = 0.62; body.add(cape);
  const clasp = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), GOLD()); clasp.position.set(0, 1.95, 0.56); body.add(clasp); }
function addHat(head, o) {
  const k = o.hat; if (!k) return; const c = o.hatColor ?? 0x222222;
  // baker's toque (dragon1): band + puffy top; head.userData.hatMat lets a scene char it (sneeze gag)
  if (k === 'chef') {
    const m = M(c === 0x222222 ? 0xf8f6f0 : c, { roughness: 0.85 }); head.userData.hatMat = m; const band = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.68, 0.42, 32), m); band.position.y = 0.8; head.add(band);
    const puff = new THREE.Group(); puff.position.y = 1.32; head.add(puff); const c0 = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 14), m); c0.position.y = 0.1; puff.add(c0);
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, b = new THREE.Mesh(new THREE.SphereGeometry(0.38, 16, 12), m); b.position.set(Math.cos(a) * 0.42, -0.02, Math.sin(a) * 0.42); puff.add(b); }
    head.userData.hat = puff; return; }
  if (k === 'pointy') { const m = M(c, { roughness: 0.8 }); const cone = new THREE.Mesh(new THREE.ConeGeometry(0.72, 1.5, 24), m); cone.position.set(0, 1.3, -0.08); cone.rotation.x = -0.18; head.add(cone); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.74, 0.74, 0.16, 24), M(shade(c, 0.7))); band.position.y = 0.6; head.add(band); const pom = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 10), M(0xffffff, { roughness: 0.9 })); pom.position.set(0, 2.0, -0.28); head.add(pom); return; }
  if (k === 'hood') { const m = M(c, { roughness: 0.85, side: THREE.DoubleSide }); const h = new THREE.Mesh(new THREE.SphereGeometry(0.86, 28, 18, Math.PI * 0.72, Math.PI * 1.56, 0, Math.PI * 0.78), m); h.position.set(0, 0.08, -0.06); h.scale.set(1, 1.05, 1.08); head.add(h);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.8, 0.07, 8, 32, Math.PI * 1.3), M(shade(c, 0.8))); rim.position.set(0, 0.05, 0.42); rim.rotation.z = -Math.PI * 0.15; head.add(rim); return; }
  if (k === 'tophat') { const gm = GOLD(); const brim = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.05, 0.08, 40), gm); brim.position.y = 0.66; head.add(brim); const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.7, 1.15, 40), gm); crown.position.y = 1.26; head.add(crown); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.71, 0.71, 0.2, 40), M(0x2a1a0a)); band.position.y = 0.82; head.add(band); const top = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 0.04, 40), gm); top.position.y = 1.84; head.add(top); }
  else if (k === 'conductor') { const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.72, 0.66, 0.5, 32), M(c)); cap.position.y = 0.78; head.add(cap); const top = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.72, 0.12, 32), M(c)); top.position.y = 1.06; head.add(top); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.735, 0.735, 0.14, 32), GOLD()); band.position.y = 0.62; head.add(band); const visor = new THREE.Mesh(new THREE.CylinderGeometry(0.72, 0.72, 0.05, 32, 1, false, -Math.PI / 2, Math.PI), M(0x111111, { roughness: 0.25 })); visor.scale.set(1, 1, 0.75); visor.position.set(0, 0.56, 0.2); head.add(visor);
    const star = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 0.07 : 0.17; star[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, -Math.sin(a) * r); } const s = new THREE.Mesh(new THREE.ExtrudeGeometry(star, { depth: 0.04, bevelEnabled: false }), GOLD()); s.position.set(0, 0.82, 0.72); head.add(s); }
  else if (k === 'nemes') { // striped pharaoh headdress + crown with gems
    const stripes = tex(256, 256, (g, w, h) => { for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#e8b830' : '#2a5aa8'; g.fillRect(0, i * 16, w, 16); } });
    const nm = M(0xffffff, { map: stripes, roughness: 0.4, metalness: 0.3 });
    const cap = new THREE.Mesh(rbox(1.36, 0.5, 1.3, 0.2), nm); cap.position.y = 0.58; head.add(cap);
    for (const s of [-1, 1]) { const flap = new THREE.Mesh(rbox(0.4, 1.6, 0.66, 0.12), nm); flap.position.set(0.72 * s, -0.15, 0.06); flap.rotation.z = 0.12 * s; head.add(flap); }
    const back = new THREE.Mesh(rbox(1.2, 1.2, 0.3, 0.12), nm); back.position.set(0, 0.1, -0.66); head.add(back);
    const gm = GOLD(); const band = new THREE.Mesh(rbox(1.42, 0.22, 1.36, 0.08), gm); band.position.y = 0.42; head.add(band);
    const crown = new THREE.Group(); for (let i = 0; i < 7; i++) { const a = -Math.PI / 2 + (i - 3) * 0.32; const sp = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.36, 4), gm); sp.position.set(Math.cos(a) * 0.68, 0.98, -Math.sin(a) * 0.66 + 0.02); crown.add(sp); const gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.075), M([0x1abc9c, 0xc0392b, 0x2a5aa8][i % 3], { roughness: 0.1, metalness: 0.3, emissive: [0x0a4a3a, 0x4a0a0a, 0x0a1a4a][i % 3], emissiveIntensity: 0.4 })); gem.position.set(Math.cos(a) * 0.72, 0.62, -Math.sin(a) * 0.7 + 0.02); crown.add(gem); }
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.68, 0.06, 8, 40), gm); ring.rotation.x = Math.PI / 2; ring.position.y = 0.8; crown.add(ring);
    const cobra = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.5, 6), gm); cobra.position.set(0, 1.05, 0.66); crown.add(cobra); const hoodC = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8), gm); hoodC.scale.set(1, 1.3, 0.4); hoodC.position.set(0, 1.0, 0.62); crown.add(hoodC);
    head.add(crown); }
  else if (k === 'explorer') { const m = M(c, { roughness: 0.9 }); const brim = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.2, 0.08, 40), m); brim.position.y = 0.62; head.add(brim); const crown = new THREE.Mesh(new THREE.SphereGeometry(0.72, 32, 16, 0, 7, 0, 1.25), m); crown.scale.y = 0.9; crown.position.y = 0.6; head.add(crown); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.14, 32), M(0x5a3a1e)); band.position.y = 0.74; head.add(band);
    const gm = M(0x5a3a1e); const strap = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.05, 6, 32), M(0x2a2a2a)); strap.rotation.x = Math.PI / 2; strap.position.y = 0.92; head.add(strap); for (const s of [-1, 1]) { const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.14, 20), M(0x8a6a3a, { metalness: 0.6, roughness: 0.3 })); lens.rotation.x = Math.PI / 2; lens.position.set(0.22 * s, 0.94, 0.62); head.add(lens); const gl = new THREE.Mesh(new THREE.CircleGeometry(0.13, 20), M(0x7ac8e8, { roughness: 0.05, metalness: 0.4, emissive: 0x1a4a6a, emissiveIntensity: 0.3 })); gl.position.set(0.22 * s, 0.94, 0.7); head.add(gl); } }
  else if (k === 'earmuffs') { const band = new THREE.Mesh(new THREE.TorusGeometry(0.68, 0.06, 8, 32, Math.PI), M(0xe8e8f0)); band.position.y = 0.05; head.add(band); for (const s of [-1, 1]) { const muff = new THREE.Mesh(new THREE.SphereGeometry(0.28, 16, 12), M(c, { roughness: 1 })); muff.scale.set(0.6, 1, 1); muff.position.set(0.68 * s, -0.02, 0); head.add(muff); } }
  else if (k === 'gasmask') { const band = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.06, 6, 32), M(0x222222)); band.rotation.x = Math.PI / 2; band.position.y = 0.42; head.add(band); const mask = new THREE.Mesh(rbox(0.8, 0.5, 0.3, 0.14), M(0x3a3e44, { roughness: 0.5 })); mask.position.set(0, 0.62, 0.55); mask.rotation.x = -0.5; head.add(mask); for (const s of [-1, 1]) { const lens = new THREE.Mesh(new THREE.CircleGeometry(0.14, 20), M(0x9ad0e8, { roughness: 0.05, metalness: 0.5 })); lens.position.set(0.2 * s, 0.72, 0.74); lens.rotation.x = -0.5; head.add(lens); } const filter = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.16, 0.2, 16), M(0x5a5e64)); filter.rotation.x = Math.PI / 2 - 0.5; filter.position.set(0, 0.5, 0.75); head.add(filter); }
  else if (k === 'bandana') { const m = M(c, { roughness: 0.9 }); const b = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.1, 8, 32), m); b.rotation.x = Math.PI / 2; b.scale.set(1, 0.92, 1); b.position.y = -0.7; head.add(b); const knot = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.5, 4), m); knot.position.set(0, -0.86, 0.6); knot.rotation.x = Math.PI; head.add(knot); }
  else if (k === 'beanie') { const b = new THREE.Mesh(new THREE.SphereGeometry(0.74, 24, 16, 0, 7, 0, 1.4), M(c, { roughness: 0.95 })); b.position.y = 0.32; head.add(b); const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.24, 32), M(shade(c, 0.85), { roughness: 0.95 })); cuff.position.y = 0.48; head.add(cuff); }
  else if (k === 'cap') { const top = new THREE.Mesh(new THREE.SphereGeometry(0.7, 24, 16, 0, 7, 0, 1.3), M(c)); top.position.y = 0.4; head.add(top); const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 0.06, 24, 1, false, -Math.PI / 2, Math.PI), M(shade(c, 0.7))); brim.scale.set(1, 1, 1.1); brim.position.set(0, 0.5, 0.4); head.add(brim); }
}
function addGlasses(head, o) {
  if (!o.glasses) return;
  if (o.glasses === 'sunglasses') { const fm = M(0xd8d8e0, { metalness: 0.9, roughness: 0.2 }); const lm = M(0x2a1a3a, { roughness: 0.05, metalness: 0.6 }); for (const s of [-1, 1]) { const l = new THREE.Mesh(rbox(0.42, 0.28, 0.06, 0.1), lm); l.position.set(0.25 * s, 0.1, 0.62); head.add(l); const arm = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 0.6), fm); arm.position.set(0.62 * s, 0.14, 0.3); head.add(arm); } const br = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.04, 0.04), fm); br.position.set(0, 0.16, 0.63); head.add(br); return; }
  const fm = o.glasses === 'gold' ? GOLD() : M(0x111111, { roughness: 0.3 });
  const lens = new THREE.MeshStandardMaterial({ color: 0x88aacc, transparent: true, opacity: 0.25, roughness: 0.05, metalness: 0.2 });
  for (const s of [-1, 1]) { const frame = new THREE.Mesh(o.glasses === 'round' ? new THREE.TorusGeometry(0.17, 0.03, 8, 24) : new THREE.TorusGeometry(0.19, 0.03, 4, 4), fm); if (o.glasses !== 'round') frame.rotation.z = Math.PI / 4; frame.position.set(0.24 * s, 0.1, 0.61); head.add(frame); const l = new THREE.Mesh(new THREE.CircleGeometry(0.16, 20), lens); l.position.set(0.24 * s, 0.1, 0.6); head.add(l); const arm = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 0.6), fm); arm.position.set(0.6 * s, 0.12, 0.3); head.add(arm); }
  const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.035, 0.035), fm); bridge.position.set(0, 0.12, 0.62); head.add(bridge);
}
function addChain(body) { const gm = GOLD(); const N = 22; for (let i = 0; i <= N; i++) { const u = i / N; const x = (u - 0.5) * 1.3, y = 1.95 - Math.sin(u * Math.PI) * 0.95, z = 0.54 + Math.sin(u * Math.PI) * 0.03; const bead = new THREE.Mesh(new THREE.SphereGeometry(0.075, 10, 8), gm); bead.position.set(x, y, z); body.add(bead); } const med = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.06, 24), gm); med.rotation.x = Math.PI / 2; med.position.set(0, 0.92, 0.56); body.add(med); const d = new THREE.Mesh(new THREE.OctahedronGeometry(0.09), M(0xd8f4ff, { metalness: 0.2, roughness: 0.05, emissive: 0x3a6a8a, emissiveIntensity: 0.3 })); d.position.set(0, 0.92, 0.62); body.add(d); }
function addBackpack(body, c) { const m = M(c, { roughness: 0.85 }); const b = new THREE.Mesh(rbox(1.6, 1.7, 0.6, 0.16), m); b.position.set(0, 1.05, -0.8); body.add(b); const p = new THREE.Mesh(rbox(1.1, 0.6, 0.25, 0.08), M(shade(c, 0.8))); p.position.set(0, 0.62, -1.2); body.add(p); const roll = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 1.7, 16), M(0x5a4a3a)); roll.rotation.z = Math.PI / 2; roll.position.set(0, 2.0, -0.8); body.add(roll); }
function addScarf(body, c) { const m = M(c, { roughness: 1 }); const r = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.18, 10, 24), m); r.rotation.x = Math.PI / 2; r.scale.set(1.25, 0.85, 1); r.position.y = 2.05; body.add(r); const tail = new THREE.Mesh(rbox(0.36, 0.9, 0.1, 0.05), m); tail.position.set(0.45, 1.6, 0.55); tail.rotation.z = 0.15; body.add(tail); }
function addProp(arm, kind) {
  const p = new THREE.Group(); p.position.set(0, -1.95, 0.25); arm.add(p);
  if (kind === 'lantern') { const frame = M(0x3a2a1a, { metalness: 0.5 }); const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.42, 12), new THREE.MeshStandardMaterial({ color: 0xffd88a, emissive: 0xffb040, emissiveIntensity: 1.1, transparent: true, opacity: 0.9 })); glass.position.y = -0.35; p.add(glass); const top = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.2, 12), frame); top.position.y = -0.06; p.add(top); const base = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.08, 12), frame); base.position.y = -0.6; p.add(base); const handle = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.025, 6, 16, Math.PI), frame); handle.position.y = 0.04; p.add(handle); const l = new THREE.PointLight(0xffb050, 2, 6, 1.6); l.position.y = -0.35; p.add(l); }
  else if (kind === 'flashlight') { const body = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 0.6, 12), M(0x2a2a2a, { metalness: 0.6, roughness: 0.3 })); body.rotation.x = Math.PI / 2; body.position.z = 0.25; p.add(body); const lens = new THREE.Mesh(new THREE.CircleGeometry(0.11, 16), new THREE.MeshBasicMaterial({ color: 0xfffbe0, toneMapped: false })); lens.position.z = 0.56; p.add(lens); const beam = new THREE.Mesh(new THREE.ConeGeometry(0.9, 4, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff4c0, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide })); beam.rotation.x = -Math.PI / 2; beam.position.z = 2.55; p.add(beam); const l = new THREE.SpotLight(0xfff4d0, 20, 14, 0.4, 0.5); l.position.z = 0.5; l.target.position.set(0, 0, 5); p.add(l, l.target); }
  else if (kind === 'ticket') { const t = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.3, 0.02), M(0xe8b830, { metalness: 0.7, roughness: 0.3, emissive: 0x4a3000, emissiveIntensity: 0.3 })); t.position.set(0, -0.1, 0.1); t.rotation.set(-0.3, 0, 0.2); p.add(t); }
}
function addBelt(body, c) { const b = new THREE.Mesh(rbox(2.06, 0.22, 1.06, 0.06), M(c)); b.position.y = 0.12; body.add(b); const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.2, 0.06), GOLD()); buckle.position.set(0, 0.12, 0.54); body.add(buckle); }

// ---------------- animation helpers ----------------
// elbows (only avatars built with o.elbows): forearm bend + biceps bulge (bigger the more the elbow is bent)
export function bendElbows(P, p = {}) { if (!P.elbowL) return; for (const sd of ['L', 'R']) { const ex = p['elbow' + sd + 'x'] || 0, ez = p['elbow' + sd + 'z'] || 0; P['elbow' + sd].rotation.set(ex, 0, ez);
    const b = P['bicep' + sd]; if (b) { const k = Math.min(1, (Math.abs(ex) + Math.abs(ez)) / 1.8), m = P.o.muscles; b.scale.set(0.9 + 0.35 * k * m, 1.0 + 0.2 * k * m, 0.6 + 0.25 * m + 0.55 * k * m); } } }
// flex poses (elbows needed): bicepHeart = both arms up, forearms bent in over the head (the arms + head draw a heart);
// doubleBiceps = classic bodybuilder flex; noodle = the same try with shaking, half-bent arms (k = how hard he tries)
export const FLEX = {
  bicepHeart: (k = 1) => ({ armLz: -2.7 * k, armRz: 2.7 * k, armLx: -0.1 * k, armRx: -0.1 * k, elbowLz: -1.3 * k, elbowRz: 1.3 * k, headX: -0.08 * k }),
  doubleBiceps: (k = 1) => ({ armLz: -1.45 * k, armRz: 1.45 * k, elbowLz: -1.75 * k, elbowRz: 1.75 * k, bodyX: -0.05 * k, legL: 0.12 * k, legR: -0.12 * k }),
  noodle: (t, k = 1) => { const sh = Math.sin(t * 47) * 0.09 * k; return { armLz: (-1.2 + sh) * k, armRz: (1.2 - sh) * k, elbowLz: (-0.7 + sh) * k, elbowRz: (0.7 + sh) * k, headZ: sh * 0.5 }; },
};
export function setBlockFace(av, expr) { const P = av.userData.P; if (P._e === expr) return; P._e = expr; P.faceM.map = faceTex(P.o.skin, expr, P.o.face || {}); P.faceM.needsUpdate = true; }
export function poseBlock(av, p = {}) { const P = av.userData.P; P.armL.rotation.set(p.armLx || 0, 0, p.armLz || 0); P.armR.rotation.set(p.armRx || 0, 0, p.armRz || 0); bendElbows(P, p); P.legL.rotation.x = p.legL || 0; P.legR.rotation.x = p.legR || 0; P.head.rotation.set(p.headX || 0, p.headY || 0, p.headZ || 0); P.body.rotation.set(p.bodyX || 0, p.bodyY || 0, p.bodyZ || 0); }

// lip flap while speaking (call every frame)
export function talkBlock(av, t, speaking, base) { if (!speaking) { setBlockFace(av, base); return; } const k = Math.floor(t * 9) % 4; setBlockFace(av, k === 3 ? base : base + '~' + ['a', 'o', 'e'][k]); }
export const walkBlock = (ph, amt = 0.6, ex = {}) => { const s = Math.sin(ph) * amt; return { legL: s, legR: -s, armLx: -s * 0.8, armRx: s * 0.8, ...ex }; };
// turn to stone from the feet up: k 0..1
const STONE = new THREE.MeshStandardMaterial({ color: 0xb0aea4, roughness: 0.95, flatShading: true });
export function petrify(av, k) {
  av.updateMatrixWorld(true); const base = av.position.y, top = base + 5.4 * av.scale.y; const lim = base + (top - base) * k; const v = new THREE.Vector3();
  av.traverse(m => { if (!m.isMesh) return; if (!m.userData.orig) m.userData.orig = m.material; m.getWorldPosition(v); m.material = (k > 0 && v.y <= lim) ? STONE : m.userData.orig; });
}
