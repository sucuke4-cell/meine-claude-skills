// ===== Alive kit: give any object (piano, toaster, clock, mailbox...) cartoon eyes that wake up, blink, look around and feel =====
// addEyes(parent, o) → ctrl.set(t, { open, look:[x,y], mood, squeeze, glow })
//   open    0..1  wake-up amount (0 = no eyes visible / closed, 1 = wide awake)
//   look    [-1..1, -1..1] pupil direction
//   mood    'neutral' | 'grumpy' | 'sad' | 'happy' | 'surprise' | 'worried' (brows + lid shape)
//   squeeze 0..1  squeeze shut (covering ears / hearing wrong notes)
//   glow    0..1  warm glowing pupils (magic moments, needs bloom)
// Blinks automatically (deterministic per t + seed). Eyes are flattened spheres → they read as 3D, not stickers.
import * as THREE from 'three';
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.35, ...o });
const smooth = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
const hash = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
export function blinkAmt(t, seed = 0) { // 0..1, a blink every ~2.5-4.5 s lasting 0.16 s
  const period = 2.5 + hash(seed * 3.7) * 2; const ph = (t + hash(seed) * period) % period; const d = Math.abs(ph - 0.08) / 0.08; return d < 1 ? 1 - d : 0;
}
export function addEyes(parent, o = {}) {
  const r = o.size ?? 0.1, spread = o.spread ?? r * 2.6; const root = new THREE.Group(); root.position.copy(o.pos || new THREE.Vector3());
  if (o.rotY) root.rotation.y = o.rotY; parent.add(root);
  const whiteM = M(0xffffff, { roughness: 0.2 }), irisM = M(o.iris ?? 0x3a2a1a, { roughness: 0.15, emissive: 0xffb050, emissiveIntensity: 0 }),
    lidM = M(o.lid ?? 0x4a2a1a, { roughness: 0.5 }), browM = M(o.brow ?? 0x1a1010, { roughness: 0.6 }), shineM = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const eyes = [-1, 1].map(s => {
    const g = new THREE.Group(); g.position.x = s * spread / 2; g.scale.set(1, o.tall ?? 1.15, o.flat ?? 0.55); root.add(g);
    const white = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 18), whiteM); g.add(white);
    const pupilG = new THREE.Group(); g.add(pupilG);
    const iris = new THREE.Mesh(new THREE.SphereGeometry(r * 0.52, 20, 14), irisM); iris.position.z = r * 0.84; iris.scale.z = 0.5; /* front of the iris pokes out of the white (eye group is flattened in z) */ pupilG.add(iris);
    const shine = new THREE.Mesh(new THREE.SphereGeometry(r * 0.14, 10, 8), shineM); shine.position.set(r * 0.18, r * 0.2, r * 1.08); pupilG.add(shine);
    // lid = a spherical cap slightly bigger than the eye; rotating it over the front closes the eye
    const lid = new THREE.Mesh(new THREE.SphereGeometry(r * 1.07, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.55), lidM); g.add(lid);
    const lowLid = new THREE.Mesh(new THREE.SphereGeometry(r * 1.05, 28, 10, 0, Math.PI * 2, 0, Math.PI * 0.3), lidM); lowLid.rotation.x = Math.PI; g.add(lowLid);
    const brow = new THREE.Mesh(new THREE.CapsuleGeometry(r * 0.13, r * 1.1, 4, 8), browM); brow.rotation.z = Math.PI / 2; brow.position.set(s * spread / 2, r * 1.55, r * 0.35); root.add(brow);
    return { g, white, pupilG, lid, lowLid, brow, s };
  });
  root.traverse(m => { if (m.isMesh) { m.castShadow = false; m.userData.noBlock = true; } });
  const MOOD = { // [upper lid closedness bias, brow tilt (inner up +), brow height, lower lid raise]
    neutral: [0, 0, 0, 0], grumpy: [0.35, -0.45, -0.25, 0.15], sad: [0.3, 0.45, 0.05, 0], happy: [0.1, 0.1, 0.15, 0.35], surprise: [-0.1, 0.05, 0.45, 0], worried: [0.1, 0.35, 0.2, 0] };
  const ctrl = { root, eyes, set(t, p = {}) {
    const open = p.open ?? 1, md = MOOD[p.mood || 'neutral'], sq = p.squeeze ?? 0; root.visible = open > 0.001;
    const blink = blinkAmt(t, o.seed ?? 0); const closed = Math.min(1, Math.max(1 - open, md[0] * open, sq, blink * open));
    const lx = (p.look?.[0] ?? 0) * 0.45, ly = (p.look?.[1] ?? 0) * 0.35;
    for (const e of eyes) {
      e.lid.rotation.x = -1.45 + closed * 3.0;                                    // -1.45 = open (cap behind), 1.55 = closed (cap in front)
      e.lowLid.rotation.x = Math.PI - (md[3] * 0.6 + sq * 0.5) * open;
      e.pupilG.rotation.set(-ly, lx, 0);
      e.g.scale.y = (o.tall ?? 1.15) * (1 - sq * 0.35) * (p.mood === 'surprise' ? 1.12 : 1);
      e.brow.visible = (o.brows ?? true) && open > 0.3; e.brow.rotation.z = Math.PI / 2 + e.s * (md[1] - sq * 0.4);
      e.brow.position.y = r * (1.55 + md[2] - sq * 0.35) * (o.tall ?? 1.15) / 1.15;
    }
    irisM.emissiveIntensity = (p.glow ?? 0) * 0.35; whiteM.emissive.setHex(0xffd8a0); whiteM.emissiveIntensity = (p.glow ?? 0) * 0.12;
  } };
  ctrl.set(0, { open: 0 }); return ctrl;
}
// wake-up curve for "it opens its eyes": slow peek, small close, then wide open with overshoot
export function wakeCurve(t, t0, dur = 1.4) { const u = (t - t0) / dur; if (u <= 0) return 0; if (u >= 1) return 1;
  return u < 0.35 ? smooth(u / 0.35) * 0.35 : u < 0.5 ? 0.35 - smooth((u - 0.35) / 0.15) * 0.2 : 0.15 + smooth((u - 0.5) / 0.5) * 0.85 * (1 + 0.12 * Math.sin((u - 0.5) * 6.28)); }
