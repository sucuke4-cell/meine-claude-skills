// penguin_kit.js — cartoon penguins with real anatomy for the story videos (creature-craft rules: round masses, not blocks).
//   penguin({ seed, scale, tie, scarf, hat, glasses, body, belly, beak, feet }) → THREE.Group, height ≈ 1.15 m at scale 1
//   p.userData.pose(t, { waddle, slide, sit, turnHead, headTilt, flapL, flapR, open, lid, brow, blink, bob, lean })
//     waddle 0..1 = walking (body rocks, feet step); slide 0..1 = belly slide (body tips forward, flippers back);
//     sit 0..1 = sits on its bottom, feet forward; open 0..1 = beak (talk: feed visMouth().open); lid 0..1 = half-closed deadpan eyes;
//     brow -1 (sad) .. 0 .. +1 (angry); flapL/flapR -1..1 flipper raise; bob = little bounce (excited)
//   p.userData.head (world pos via head.getWorldPosition), p.userData.beakTip, p.userData.flipperL/R (for props), p.userData.scarf
// Built for penguin1 (2026-12-04). Feet stay on the ground (y=0) in every pose; check with model_check.mjs.
import * as THREE from 'three';

const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: o.r ?? 0.6, metalness: o.m ?? 0, ...(o.extra || {}) });
const sph = (r, m, sx = 1, sy = 1, sz = 1, seg = 24) => { const s = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.75)), m); s.scale.set(sx, sy, sz); s.castShadow = true; return s; };
function featherTex(base, seed = 1) {   // soft feather speckle so the black is not plastic (fine-details)
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); const col = new THREE.Color(base);
  g.fillStyle = '#' + col.getHexString(); g.fillRect(0, 0, 256, 256); let s = seed * 9301;
  const r = () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
  for (let i = 0; i < 2600; i++) { const x = r() * 256, y = r() * 256, l = 4 + r() * 8, k = r(); g.strokeStyle = k < 0.5 ? `rgba(255,255,255,${0.03 + r() * 0.05})` : `rgba(0,0,0,${0.05 + r() * 0.08})`; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 3, y + l); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
export function penguin(o = {}) {
  const S = o.scale ?? 1, seed = o.seed ?? 1, g = new THREE.Group(); g.name = o.name ?? 'penguin';
  const dark = new THREE.MeshStandardMaterial({ color: o.body ?? 0x1e2430, roughness: 0.55, map: featherTex(o.body ?? 0x1e2430, seed) });
  const white = new THREE.MeshStandardMaterial({ color: o.belly ?? 0xf4f2ec, roughness: 0.7, map: featherTex(o.belly ?? 0xf4f2ec, seed + 7) });
  const orange = M(o.beak ?? 0xf0a020, { r: 0.4 }), feetM = M(o.feet ?? 0xe88a1a, { r: 0.5 });
  const root = new THREE.Group(); g.add(root);                 // root pivots at the feet (slide / sit tip around here)
  const bodyP = new THREE.Group(); bodyP.position.y = 0.12; root.add(bodyP);
  const body = sph(0.36, dark, 1, 1.32, 0.92); body.position.y = 0.46; bodyP.add(body);
  const belly = sph(0.31, white, 1.0, 1.28, 0.72); belly.position.set(0, 0.44, 0.15); bodyP.add(belly);
  // head (pivot at the neck)
  const neck = new THREE.Group(); neck.position.set(0, 0.86, 0.02); bodyP.add(neck);
  const head = sph(0.25, dark, 1, 0.95, 0.95); head.position.y = 0.14; neck.add(head);
  const face = sph(0.19, white, 1.05, 0.85, 0.6); face.position.set(0, 0.11, 0.15); neck.add(face);
  const eyes = [], lids = [], brows = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(s * 0.085, 0.17, 0.235); neck.add(e);
    const sc = sph(0.062, M(0xffffff, { r: 0.2 }), 1, 1.15, 0.6, 16); e.add(sc);
    const pu = sph(0.036, M(0x0a0a0e, { r: 0.1 }), 1, 1.15, 0.5, 12); pu.position.set(s * -0.006, -0.004, 0.028); e.add(pu);
    const hl = sph(0.011, new THREE.MeshBasicMaterial({ color: 0xffffff }), 1, 1, 1, 8); hl.position.set(s * -0.018 + 0.01, 0.02, 0.05); e.add(hl);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(0.068, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), dark); lid.scale.set(1, 1.2, 0.68); e.add(lid); lids.push(lid);
    const br = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.022, 0.02), M(0x0a0a10)); br.position.set(s * 0.085, 0.26, 0.25); neck.add(br); brows.push(br); eyes.push(e);
  }
  // beak: upper + hinged lower jaw
  const beakP = new THREE.Group(); beakP.position.set(0, 0.1, 0.25); beakP.scale.setScalar(1.45); neck.add(beakP);
  const up = new THREE.Mesh(new THREE.ConeGeometry(0.055, 0.17, 10), orange); up.rotation.x = Math.PI / 2; up.scale.set(1, 1, 0.55); up.position.set(0, 0.012, 0.07); beakP.add(up);
  const jaw = new THREE.Group(); beakP.add(jaw); const lo = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.13, 10), M(0xd88a18, { r: 0.4 })); lo.rotation.x = Math.PI / 2; lo.scale.set(1, 1, 0.45); lo.position.set(0, -0.012, 0.055); jaw.add(lo);
  const mouthIn = sph(0.035, M(0x5a1a1a), 1, 0.5, 1, 10); mouthIn.position.set(0, 0, 0.03); beakP.add(mouthIn);
  const beakTip = new THREE.Object3D(); beakTip.position.set(0, 0, 0.16); beakP.add(beakTip);
  // flippers (pivot at the shoulder)
  const flip = [];
  for (const s of [-1, 1]) { const p = new THREE.Group(); p.position.set(s * 0.33, 0.72, 0); bodyP.add(p); const f = sph(0.09, dark, 0.38, 1.9, 0.9, 14); f.position.set(s * 0.03, -0.17, 0); f.rotation.z = s * 0.12; p.add(f);
    const tip = new THREE.Object3D(); tip.position.set(s * 0.05, -0.33, 0.02); p.add(tip); p.userData.tip = tip; flip.push(p); }
  // feet (pivot at the ankle, toes forward)
  const feet = [];
  for (const s of [-1, 1]) { const p = new THREE.Group(); p.position.set(s * 0.13, 0.05, 0.05); root.add(p); const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.04, 0.12, 8), feetM); leg.position.y = 0.04; p.add(leg);
    for (let k = -1; k <= 1; k++) { const toe = sph(0.045, feetM, 0.55, 0.32, 1.6, 10); toe.position.set(k * 0.04, -0.03, 0.08); toe.rotation.y = k * 0.3; p.add(toe); } feet.push(p); }
  // accessories
  if (o.tie) { const tm = M(o.tie, { r: 0.45 }); const knot = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.06, 0.04), tm); knot.position.set(0, 0.8, 0.34); bodyP.add(knot);
    const blade = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.32, 4), tm); blade.rotation.set(Math.PI, Math.PI / 4, 0); blade.scale.set(1, 1, 0.35); blade.position.set(0, 0.63, 0.4); blade.rotation.x = Math.PI + 0.08; bodyP.add(blade);
  }
  let scarf = null; if (o.scarf) { scarf = new THREE.Group(); const sm = M(o.scarf, { r: 0.9 }); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.06, 8, 24), sm); ring.rotation.x = Math.PI / 2 - 0.1; ring.position.y = 0.84; scarf.add(ring);
    const end = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.32, 0.04), sm); end.position.set(0.12, 0.66, 0.32); end.rotation.z = 0.15; scarf.add(end); bodyP.add(scarf); }
  if (o.hat === 'cap') { const hm = M(o.hatColor ?? 0xd83a3a); const cap = new THREE.Mesh(new THREE.SphereGeometry(0.255, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), hm); cap.position.y = 0.17; neck.add(cap); const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.02, 16, 1, false, -Math.PI / 2, Math.PI), hm); brim.position.set(0, 0.18, 0.2); neck.add(brim); }
  if (o.hat === 'headband') { const hb = new THREE.Mesh(new THREE.TorusGeometry(0.245, 0.03, 8, 24), M(o.hatColor ?? 0xff3a3a)); hb.rotation.x = Math.PI / 2 + 0.15; hb.position.y = 0.25; neck.add(hb); }
  if (o.glasses) { const gm = M(0x1a1a1a, { r: 0.3 }); for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.012, 6, 18), gm); r.position.set(s * 0.085, 0.17, 0.28); neck.add(r); } const br = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.012, 0.012), gm); br.position.set(0, 0.18, 0.29); neck.add(br); }
  g.scale.setScalar(S);
  g.userData = { head, neck, beakTip, flipperL: flip[0], flipperR: flip[1], scarf, root, bodyP, feet, kind: 'penguin' };
  g.userData.headWorld = () => { const p = new THREE.Vector3(); head.getWorldPosition(p); return p; };
  g.userData.pose = (t, q = {}) => {
    const w = q.waddle ?? 0, sl = q.slide ?? 0, si = q.sit ?? 0, ph = t * (q.speed ?? 7) + seed;
    root.rotation.set(-sl * 1.35 - (q.lean ?? 0), 0, Math.sin(ph) * 0.14 * w); root.position.set(0, sl * 0.32 + Math.abs(Math.sin(ph)) * 0.03 * w + Math.abs(Math.sin(t * 9)) * 0.05 * (q.bob ?? 0), sl * 0.1 - si * 0.12);
    bodyP.position.y = 0.12 - si * 0.1; bodyP.rotation.x = -si * 0.25;
    feet.forEach((f, i) => { const s = i ? 1 : -1; f.position.y = 0.05 + Math.max(0, Math.sin(ph + i * Math.PI)) * 0.06 * w; f.rotation.x = -sl * 0.2 + si * -1.2; f.position.z = 0.05 + si * 0.2; f.rotation.y = s * 0.15; });
    flip.forEach((p, i) => { const s = i ? 1 : -1, raise = i ? (q.flapR ?? 0) : (q.flapL ?? 0); p.rotation.z = s * (0.18 + w * 0.35 + Math.sin(ph + i) * 0.15 * w + raise * 1.6) + s * sl * 0.1; p.rotation.x = sl * 1.2 - (q.reach ?? 0) * 1.2; });
    neck.rotation.set(-(q.nod ?? 0) + sl * 0.9 - si * -0.1 + (q.lookUp ?? 0) * -0.5, q.turnHead ?? 0, q.headTilt ?? 0);
    jaw.rotation.x = (q.open ?? 0) * 0.55;
    const blink = q.blink ?? ((t * 0.37 + seed * 0.13) % 1 < 0.04 ? 1 : 0), lid = Math.max(q.lid ?? 0, blink);
    lids.forEach(l => { l.rotation.x = -Math.PI / 2 + 0.6 - lid * 1.5; });
    brows.forEach((b, i) => { const s = i ? 1 : -1, br = q.brow ?? 0; b.rotation.z = s * br * 0.4; b.position.y = 0.26 - Math.abs(br) * 0.015 - lid * 0.02; });
  };
  g.userData.pose(0, {});
  return g;
}
