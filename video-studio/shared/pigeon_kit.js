// pigeon_kit.js — chubby front-facing city pigeon with HUMAN LIPS for "talking animal" memes (creature-craft, 2026-12-02, pigeon1 "Mommy" meme).
// pigeon({ seed }) → group (origin between the feet, faces +z, ~1.0 tall). Every frame: g.userData.pose({ open, wide, smile, lashes, blink, headTilt, bob }, t)
//   open 0..1 mouth opening (drive it from the voice loudness), wide −1..1 (o ↔ ee), smile 0..1, lashes 0..1 (long lashes fade in), blink 0..1.
// g.userData.mouth = Object3D at the lips (project it to screen for overlays: hearts, glitter, captions).
// lips(o) is reusable on any animal: returns { group, set(open, wide, smile) }.
import * as THREE from 'three';
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, ...o });
function sph(r, m, p, x, y, z, sx = 1, sy = 1, sz = 1, seg = 32) { const s = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.7)), m); s.position.set(x, y, z); s.scale.set(sx, sy, sz); s.castShadow = s.receiveShadow = true; p.add(s); return s; }
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

// feather texture: soft blue-grey with scale-like feather rows
function featherTex(base, seed) { const r = rng(seed); return canvasTex(512, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 18) for (let x = (y / 18) % 2 ? 9 : 0; x < w; x += 18) { g.strokeStyle = `rgba(20,28,40,${0.12 + r() * 0.1})`; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 10, 0.2, Math.PI - 0.2); g.stroke(); }
  for (let i = 0; i < 4000; i++) { g.fillStyle = r() < 0.5 ? 'rgba(255,255,255,.05)' : 'rgba(0,0,20,.06)'; g.fillRect(r() * w, r() * h, 1.5, 3); } }); }

export function lips(o = {}) { const g = new THREE.Group(), S = o.scale ?? 1;
  const lipM = new THREE.MeshPhysicalMaterial({ color: o.color ?? 0xb06a60, roughness: 0.42, clearcoat: 0.25, clearcoatRoughness: 0.4 }), inner = M(0x3a0c10, { roughness: 0.9 }), teeth = M(0xf4efe6, { roughness: 0.3 }), tongue = M(0xc04a58, { roughness: 0.5 });
  const lipShape = (w, h, top) => { const s = new THREE.Shape(); s.moveTo(-w, 0);
    if (top) { s.bezierCurveTo(-w * 0.6, h * 0.55, -w * 0.25, h * 1.15, 0, h * 0.7); s.bezierCurveTo(w * 0.25, h * 1.15, w * 0.6, h * 0.55, w, 0); s.bezierCurveTo(w * 0.4, -h * 0.25, -w * 0.4, -h * 0.25, -w, 0); }
    else { s.bezierCurveTo(-w * 0.4, h * 0.25, w * 0.4, h * 0.25, w, 0); s.bezierCurveTo(w * 0.6, -h * 1.0, -w * 0.6, -h * 1.0, -w, 0); }
    const geo = new THREE.ExtrudeGeometry(s, { depth: 0.02 * S, bevelEnabled: true, bevelThickness: 0.025 * S, bevelSize: 0.02 * S, bevelSegments: 6, curveSegments: 24 }); geo.translate(0, 0, -0.01 * S); return geo; };
  const W = 0.15 * S, H = 0.06 * S;
  const up = new THREE.Mesh(lipShape(W, H, true), lipM), lo = new THREE.Mesh(lipShape(W * 0.96, H * 1.05, false), lipM); up.castShadow = lo.castShadow = true;
  const mouth = new THREE.Mesh(new THREE.CircleGeometry(1, 32), inner); mouth.position.z = -0.005 * S;
  const tTop = new THREE.Mesh(new THREE.BoxGeometry(W * 1.1, 0.022 * S, 0.01 * S), teeth), tBot = new THREE.Mesh(new THREE.BoxGeometry(W * 0.9, 0.018 * S, 0.01 * S), teeth), tg = new THREE.Mesh(new THREE.SphereGeometry(W * 0.45, 16, 10), tongue);
  g.add(mouth, tTop, tBot, tg, up, lo);
  const set = (open = 0, wide = 0, smile = 0) => { const op = Math.max(0, Math.min(1, open)); const gap = op * 0.075 * S, ww = 1 + wide * 0.18 - op * 0.08 * (wide < 0 ? 2 : 1);
    up.position.y = gap * 0.45 + 0.004 * S; lo.position.y = -gap * 0.55 - 0.004 * S; up.scale.set(ww, 1 + smile * 0.05, 1); lo.scale.set(ww, 1 + op * 0.25, 1);
    up.rotation.z = 0; [up, lo].forEach(m => m.rotation.x = 0); up.position.x = lo.position.x = 0;
    mouth.scale.set(W * 0.82 * ww, Math.max(0.001, gap * 0.62 + 0.002 * S), 1); mouth.visible = op > 0.04;
    tTop.position.set(0, gap * 0.3, 0.004 * S); tTop.scale.set(ww * 0.8, 1, 1); tTop.visible = op > 0.2; tBot.position.set(0, -gap * 0.42, 0.004 * S); tBot.visible = op > 0.45; tg.position.set(0, -gap * 0.35, -0.03 * S); tg.scale.set(1, Math.max(0.05, op * 0.4), 0.5); tg.visible = op > 0.3;
    // smile: lift the corners via a slight curve (scale + raise)
    g.rotation.z = 0; g.position.y = (g.userData.y0 ?? 0) + smile * 0.004 * S; };
  set(0); return { group: g, set }; }

export function pigeon(o = {}) {
  const g = new THREE.Group(), seed = o.seed ?? 3, S = o.scale ?? 1; g.scale.setScalar(S);
  const feather = M(0xffffff, { map: featherTex('#5e6c7c', seed), roughness: 0.85 }), featherD = M(0xffffff, { map: featherTex('#46525f', seed + 1), roughness: 0.9 });
  const neckIri = new THREE.MeshPhysicalMaterial({ color: 0x3a6a5a, roughness: 0.45, iridescence: 1, iridescenceIOR: 1.6, iridescenceThicknessRange: [200, 900], sheen: 1, sheenColor: new THREE.Color(0x8a4aa8) });
  const beakM = M(0x3a3e46, { roughness: 0.4 }), cere = M(0xe8e4dc, { roughness: 0.8 }), boot = M(0xc8925a, { roughness: 0.95 }), bootTop = M(0xe8d4b8, { roughness: 1 }), dark = M(0x181818);
  const body = new THREE.Group(); g.add(body);
  sph(0.34, feather, body, 0, 0.52, 0, 1.0, 1.15, 0.92);                                  // chubby body
  sph(0.27, neckIri, body, 0, 0.74, 0.03, 0.95, 0.72, 0.86);                               // shiny green/purple neck + chest (kept BELOW the lips)
  sph(0.27, feather, body, 0, 0.36, 0.06, 1.0, 0.8, 0.9);                                 // lower belly
  for (const s of [-1, 1]) { const w = sph(0.2, featherD, body, s * 0.3, 0.55, -0.04, 0.45, 1.25, 0.85); w.rotation.z = s * 0.12;
    for (const yy of [0.5, 0.42]) { const bar = sph(0.06, dark, body, s * 0.36, yy, 0.02, 0.35, 0.25, 1.2); bar.rotation.z = s * 0.1; } }     // two black wing bars
  // boots (the meme pigeon wears tan boots)
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.08, 0.2, 20), boot); b.position.set(s * 0.13, 0.1, 0.04); b.castShadow = true; g.add(b);
    const toe = sph(0.085, boot, g, s * 0.13, 0.035, 0.1, 1, 0.55, 1.5); const cuff = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.022, 8, 24), bootTop); cuff.rotation.x = Math.PI / 2; cuff.position.set(s * 0.13, 0.2, 0.04); g.add(cuff); }
  // head
  const head = new THREE.Group(); head.position.set(0, 1.0, 0.06); body.add(head);
  sph(0.235, feather, head, 0, 0, 0, 1.0, 1.02, 0.98);   // big round head (talking-animal look)
  const beak = new THREE.Group(); beak.position.set(0, 0.02, 0.215); head.add(beak);
  sph(0.032, cere, beak, 0, 0.03, -0.005, 1.2, 0.7, 0.9); const bk = new THREE.Mesh(new THREE.ConeGeometry(0.034, 0.1, 16), M(0x5a5e66, { roughness: 0.35 })); bk.rotation.x = Math.PI / 2 + 0.55; bk.position.set(0, -0.01, 0.04); bk.castShadow = true; beak.add(bk);
  const eyes = [-1, 1].map(s => { const e = new THREE.Group(); e.position.set(s * 0.105, 0.065, 0.18); e.rotation.y = s * 0.42; head.add(e);
    sph(0.043, M(0xc8682a, { roughness: 0.15 }), e, 0, 0, 0, 1, 1, 0.55); sph(0.026, M(0x0a0604, { roughness: 0.05 }), e, 0, 0, 0.018, 1, 1, 0.5);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.009, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff })); hl.position.set(0.012, 0.014, 0.03); e.add(hl);
    const lid = sph(0.047, feather, e, 0, 0.03, -0.006, 1.02, 0.16, 0.6); lid.userData.lid = true;
    const lashes = new THREE.Group(); e.add(lashes); for (let k = 0; k < 6; k++) { const l = new THREE.Mesh(new THREE.ConeGeometry(0.0022, 0.022, 5), dark); const a = -0.6 + k * 0.25; l.position.set((0.012 + k * 0.006) * s, 0.034 - k * 0.002, 0.018); l.rotation.z = -s * (0.75 + k * 0.18); l.rotation.x = 0.35; lashes.add(l); }   // short lashes curling outward
    return { e, lid, lashes }; });
  // lips: natural mauve-pink (0xa86460 / 0x9a6a5e read as red/orange after the warm light + grade)
  const L = lips({ scale: 0.72, color: 0x9c5c68 }); L.group.position.set(0, -0.08, 0.222); L.group.rotation.x = -0.25; L.group.userData.y0 = -0.08; head.add(L.group);   // on the face surface, under the beak
  const mouth = new THREE.Object3D(); mouth.position.set(0, -0.08, 0.24); head.add(mouth);
  g.userData.mouth = mouth; g.userData.head = head;
  g.userData.pose = (p = {}, t = 0) => {
    L.set(p.open ?? 0, p.wide ?? 0, p.smile ?? 0);
    eyes.forEach(({ lid, lashes }) => { const b = p.blink ?? 0; lid.scale.y = 0.18 + b * 0.85; lid.position.y = 0.034 - b * 0.03; lashes.visible = (p.lashes ?? 0) > 0.02; lashes.scale.setScalar(Math.max(0.01, p.lashes ?? 0)); });
    head.rotation.set((p.headNod ?? 0), (p.headTurn ?? 0), (p.headTilt ?? 0)); body.position.y = p.bob ?? 0; };
  g.userData.pose({}); return g; }
