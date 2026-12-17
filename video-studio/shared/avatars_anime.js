// ===== Anime-realism block avatars (2026-12-17, user reference: viral anime-Roblox story) =====
// makeAnimeAvatar(o) = makeBlockAvatar with an anime face (anime_face.js) + worn clothes: dirt, folds, frayed hems, scuffs.
// o.wear 0..1 (default 0.6). Everything else is the normal makeBlockAvatar option set (shirt:'vest', inner, sleeveLen, hair, …).
import { makeBlockAvatar } from './avatars_block.js';
const rng = s => () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
function wearCanvas(c, seed, k) { const g = c.getContext('2d'), w = c.width, h = c.height, R = rng(seed);
  for (let i = 0; i < 6; i++) { const x = R() * w, y = h * (0.3 + R() * 0.7), r = 20 + R() * 50; const gr = g.createRadialGradient(x, y, 2, x, y, r); gr.addColorStop(0, `rgba(60,40,20,${0.16 * k})`); gr.addColorStop(1, 'rgba(60,40,20,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }   // dirt
  for (let i = 0; i < 5; i++) { const x = R() * w, y = R() * h, l = 30 + R() * 50, a = (R() - 0.5) * 1.2; g.lineCap = 'round';
    g.strokeStyle = `rgba(0,0,0,${0.13 * k})`; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + 6, y + Math.sin(a) * l * 0.5 + 8, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
    g.strokeStyle = `rgba(255,255,255,${0.08 * k})`; g.lineWidth = 3; g.beginPath(); g.moveTo(x + 4, y - 4); g.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + 10, y + Math.sin(a) * l * 0.5 + 4, x + Math.cos(a) * l + 4, y + Math.sin(a) * l - 4); g.stroke(); }   // folds
  for (let i = 0; i < 160 * k; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '30,20,10' : '255,250,240'},${0.1 * k})`; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2); }   // fibres / scuffs
  g.fillStyle = `rgba(0,0,0,${0.12 * k})`; for (let x = 0; x < w; x += 6) if (R() < 0.6) g.fillRect(x, h - 3 - R() * 4, 4, 6);   // frayed edge
}
export function makeAnimeAvatar(o) {
  const av = makeBlockAvatar({ ...o, face: { anime: true, ...(o.face || {}) } }); const P = av.userData.P, faceMap = P.faceM.map, done = new Set(); let sd = (o.seed ?? 1) * 97;
  const k = o.wear ?? 0.6; if (k <= 0) return av;
  av.traverse(m => { if (!m.isMesh) return; for (const mt of [].concat(m.material)) { const t = mt && mt.map; if (!t || t === faceMap || done.has(t) || !(t.image instanceof HTMLCanvasElement)) continue; done.add(t); wearCanvas(t.image, sd += 13, k); t.needsUpdate = true; mt.roughness = Math.max(mt.roughness, 0.78); } });
  return av;
}
