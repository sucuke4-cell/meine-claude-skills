// hare_kit.js — European brown hare (Feldhase) for the story videos (creature-craft, 2026-12-02, hare1 "Patrick" meme).
// Real anatomy, not blocks: speckled agouti fur, very long ears with BLACK TIPS, big side eyes with a pale ring, long thin front legs,
// big haunches + long hind feet, white belly, black-and-white tail, whiskers. Units: metres (upright ≈ 0.62 m incl. ears).
// Usage: const h = hare({ seed }); scene.add(h); every frame: h.userData.pose({ up, groom, headYaw, headPitch, headRoll, chew, sniff, earL, earR, lean, legPh });
//   up 1 = standing tall on the hind legs (meme pose), 0 = on all fours · groom 0..1 = front paws up to the face (wash)
//   chew / sniff = time-driven mouth + nose wiggle (pass t) · earL/earR = extra ear angle (twitch) · legPh = walking/hop phase (radians, on all fours)
import * as THREE from 'three';
import { eye } from './creature_kit.js';

const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
// agouti fur: warm brown base, black tips + cream flecks in short strokes (hare coat is speckled, not flat)
export function hareFur(seed = 1, base = '#8c7356', dens = 16000, tipK = 0.3) { const r = rng(seed); const t = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < dens; i++) { const x = r() * w, y = r() * h, k = r(); g.strokeStyle = k < tipK ? 'rgba(28,20,14,0.6)' : k < 0.5 ? 'rgba(226,206,170,0.55)' : k < 0.78 ? 'rgba(110,86,60,0.5)' : 'rgba(160,130,92,0.5)';
    g.lineWidth = 0.6 + r() * 0.8; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 2, y + 3 + r() * 4); g.stroke(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); return t; }
const furM = (seed, base, o = {}) => new THREE.MeshStandardMaterial({ map: hareFur(seed, base, o.dens, o.tipK), roughness: 0.92, ...o.m });
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, ...o });
function sph(r, m, p, x, y, z, sx = 1, sy = 1, sz = 1) { const s = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 20), m); s.position.set(x, y, z); s.scale.set(sx, sy, sz); s.castShadow = s.receiveShadow = true; p.add(s); return s; }
function grp(p, x = 0, y = 0, z = 0) { const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); return g; }
function limb(r0, r1, len, m, p) { const c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, len, 14), m); c.position.y = -len / 2; c.castShadow = true; p.add(c); return c; }
// ear: flat leaf shape, fur outside, pink-grey skin inside, black tip (canvas top = ear tip)
function earMats(seed) {
  const out = canvasTex(128, 256, (g, w, h) => { const r = rng(seed); g.fillStyle = '#8f6c48'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1400; i++) { g.fillStyle = r() < 0.5 ? 'rgba(40,28,18,.5)' : 'rgba(200,170,120,.45)'; g.fillRect(r() * w, r() * h, 1.5, 4); }
    const gr = g.createLinearGradient(0, 0, 0, h * 0.3); gr.addColorStop(0, '#120c08'); gr.addColorStop(0.55, '#1a120c'); gr.addColorStop(1, 'rgba(26,18,12,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h * 0.3);
    g.fillStyle = 'rgba(230,220,200,.7)'; g.fillRect(0, h * 0.25, 6, h * 0.7); g.fillRect(w - 6, h * 0.25, 6, h * 0.7); });
  const inn = canvasTex(128, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2a1c16'); gr.addColorStop(0.2, '#7a5a52'); gr.addColorStop(0.6, '#a88a80'); gr.addColorStop(1, '#8a7068'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const r = rng(seed + 9); g.strokeStyle = 'rgba(150,60,60,.35)'; for (let i = 0; i < 9; i++) { g.lineWidth = 1 + r() * 2; g.beginPath(); let x = w / 2 + (r() - 0.5) * 30; g.moveTo(x, h); for (let y = h; y > h * 0.25; y -= 16) { x += (r() - 0.5) * 10; g.lineTo(x, y); } g.stroke(); }   // veins (backlit ear, ref 27 s)
    });
  return [M(0xffffff, { map: out, roughness: 0.9 }), M(0xffffff, { map: inn, roughness: 0.55 })]; }

export function hare(o = {}) {
  const seed = o.seed ?? 1, S = o.scale ?? 1, g = new THREE.Group(); g.scale.setScalar(S); g.rotation.order = 'YXZ';
  const fur = furM(seed, '#9e8a70', { tipK: 0.38 }), furD = furM(seed + 1, '#86745e', { tipK: 0.45 }), cream = furM(seed + 2, '#e6ddcc', { dens: 6000, tipK: 0.03 }), white = M(0xf2ece2, { roughness: 0.95 }), dark = M(0x16100c, { roughness: 0.5 });
  const [earOut, earIn] = earMats(seed + 5);
  // ---- hind quarters (stay on the ground) ----
  const hip = grp(g, 0, 0.11, -0.03);
  for (const s of [-1, 1]) { sph(0.08, fur, hip, s * 0.045, 0.0, -0.005, 0.75, 1.15, 1.25);                                   // haunch
    sph(0.05, fur, hip, s * 0.06, -0.075, 0.03, 0.7, 0.7, 1.2);                                                                 // hock
    const ft = sph(0.03, furD, g, s * 0.06, 0.02, 0.07, 0.85, 0.62, 3.1); ft.userData.foot = s;                                  // long hind foot
    sph(0.014, cream, g, s * 0.06, 0.012, 0.155, 1.2, 0.8, 1.2); }
  const tail = grp(hip, 0, 0.0, -0.1); sph(0.034, white, tail, 0, 0, 0, 1, 1.1, 0.9); sph(0.03, dark, tail, 0, 0.012, -0.012, 0.85, 0.9, 0.7);
  // ---- body (pivots at the hip: upright ↔ on all fours) ----
  const body = grp(hip, 0, 0, 0);
  sph(0.1, fur, body, 0, 0.16, 0.0, 0.78, 1.8, 0.9);
  sph(0.07, furM(seed + 6, '#d2c4aa', { tipK: 0.08 }), body, 0, 0.1, 0.04, 0.75, 1.3, 0.7);                                                                    // pale belly / chest
  sph(0.07, fur, body, 0, 0.28, 0.02, 0.95, 1.0, 1.0);                                                                       // chest / shoulders
  // front legs: long + thin (in the meme pose they reach the seat like a tripod)
  const arms = [-1, 1].map(s => { const sh = grp(body, s * 0.045, 0.27, 0.06); sph(0.022, fur, sh, 0, -0.015, 0, 0.9, 1.3, 1);
    limb(0.019, 0.014, 0.13, fur, sh); const el = grp(sh, 0, -0.13, 0); limb(0.012, 0.009, 0.17, furD, el); const paw = grp(el, 0, -0.17, 0);
    sph(0.013, furD, paw, 0, -0.006, 0.008, 1, 0.7, 1.7); return { sh, el, paw }; });
  // ---- neck + head ----
  const neck = grp(body, 0, 0.33, 0.025); sph(0.045, fur, neck, 0, 0.0, 0, 1, 1.15, 1);
  const head = grp(neck, 0, 0.045, 0.0);
  sph(0.055, fur, head, 0, 0.0, 0.0, 0.82, 1.0, 1.4);                                                                         // skull (long)
  sph(0.042, fur, head, 0, -0.012, 0.058, 0.78, 0.85, 1.1);                                                                     // muzzle
  sph(0.019, furM(seed + 3, '#c2b29a', { tipK: 0.1 }), head, 0, -0.03, 0.074, 1.15, 0.7, 0.85);                                                                     // pale muzzle / chin
  const nose = grp(head, 0, 0.0, 0.1); sph(0.0065, M(0x8a6a5a, { roughness: 0.4 }), nose, 0, 0, 0, 1.5, 0.8, 0.7); sph(0.005, M(0x3a2a22), nose, 0, -0.007, 0.002, 1.8, 0.6, 0.6);
  const jaw = grp(head, 0, -0.04, 0.05); sph(0.016, furM(seed + 4, '#9e8a70', { tipK: 0.3 }), jaw, 0, 0.004, 0.012, 0.9, 0.5, 1.1);
  const eyes = [-1, 1].map(s => { const ep = grp(head, s * 0.034, 0.014, 0.02); ep.rotation.y = s * 1.3; sph(0.024, M(0xcdbb9c, { roughness: 0.9 }), ep, 0, 0, -0.007, 1.1, 0.95, 0.35);   // pale ring
    sph(0.019, M(0x5a3816, { roughness: 0.15 }), ep, 0, 0, 0, 1, 1, 0.5); sph(0.016, M(0x140a04, { roughness: 0.06 }), ep, 0, 0, 0.004, 1, 1, 0.5); sph(0.004, new THREE.MeshBasicMaterial({ color: 0xffffff }), ep, 0.006, 0.006, 0.012, 1, 1, 0.5); return ep; });
  for (const s of [-1, 1]) for (let k = 0; k < 5; k++) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.0005, 0.0002, 0.08, 3), M(k % 2 ? 0x2a2018 : 0xd8d0c0));
    const wp = grp(nose, s * 0.012, -0.012, -0.01); wp.rotation.set((k - 2) * 0.16, 0, s * (Math.PI / 2 - 0.25)); w.position.y = 0.04; wp.add(w); }
  const ears = [-1, 1].map(s => { const ep = grp(head, s * 0.024, 0.045, -0.025); const blade = grp(ep, 0, 0, 0);
    const out = sph(0.033, earOut, blade, 0, 0.125, 0, 1, 3.9, 0.34); const inn = sph(0.026, earIn, blade, 0, 0.12, 0.006, 1, 3.75, 0.2); inn.castShadow = false;
    sph(0.031, dark, blade, 0, 0.218, 0.0, 0.97, 0.95, 0.35); return { ep, blade, s }; });   // black tip (hare, not rabbit)
  // ---- pose ----
  g.userData.parts = { hip, body, neck, head, jaw, nose, arms, ears, tail };
  g.userData.pose = (p = {}, t = 0) => {
    const up = p.up ?? 1, gr = p.groom ?? 0;
    body.rotation.set((1 - up) * 1.05 + (p.lean ?? 0), 0, 0);
    neck.rotation.set(-(1 - up) * 0.85 - 0.05, 0, 0);
    head.rotation.set((p.headPitch ?? 0) + gr * 0.35 + Math.sin(t * 9) * 0.04 * gr, (p.headYaw ?? 0), p.headRoll ?? 0);
    // front legs: upright → hang down to the seat (slightly forward); fours → walk; groom → up to the face
    arms.forEach((a, i) => { const ph = (p.legPh ?? 0) + i * Math.PI, wk = (1 - up) * 0.5 * (p.legPh != null ? 1 : 0);
      const down = -0.18 * up - (1 - up) * 1.05 + Math.sin(ph) * wk; const wash = Math.sin(t * 10 + i * 1.3) * 0.15 * gr;
      a.sh.rotation.set(down * (1 - gr) + (-2.1 + wash) * gr, 0, (i ? -1 : 1) * 0.06); a.el.rotation.set(0.12 * (1 - gr) + (1.9 + wash) * gr - Math.max(0, Math.cos(ph)) * wk * 0.8, 0, 0); });
    hip.position.y = 0.11 + (p.hopY ?? 0);
    const chew = p.chew ? Math.max(0, Math.sin(t * 16)) : 0; jaw.rotation.x = chew * 0.25; jaw.position.y = -0.045 - chew * 0.004;
    const sn = p.sniff ? Math.sin(t * 24) : Math.sin(t * 7) * 0.4; nose.position.y = sn * 0.0025; nose.scale.setScalar(1 + sn * 0.05);
    ears.forEach((e, i) => { const tw = (i ? p.earR : p.earL) ?? 0; e.ep.rotation.set(-0.16 - (1 - up) * 0.35 + tw * 0.5, e.s * 0.1, -e.s * (0.1 + tw * 0.25)); e.blade.rotation.y = e.s * (0.35 + tw * 0.5); });
    tail.rotation.x = -0.2 + (1 - up) * 0.6; };
  g.userData.pose({});
  return g;
}
