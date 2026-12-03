// snow_kit.js — LIVING SNOWMEN (snow1 "Snowmen Come Alive at Night", 2026-12-03; skills creature-craft + dance-rig).
// snowman({ seed, crooked 0..1, hat: 'bucket'|'tophat'|'beanie'|null, hatColor, scarf: color|null, size, monocle, shades, buttons })
//   → group (origin = ground under the bottom ball, faces +z, ≈ 1.75 tall at size 1). Stick arms with an ELBOW, placed every frame by the
//   dance-rig 2-bone IK (rig_kit.ik2), so hands can really reach a door, a bell rope, a wave target, a dumbbell…
// Every frame: s.userData.pose(t, { hop, lean, sway, headY, headTilt, smile, eyes, handL, handR, melt, fall, fallDir, armOffR, armOffL, alive })
//   hop 0..1 = waddle-hop walk cycle · lean = bend forward · smile −1 (sad) .. 1 (big grin) · handL/handR = LOCAL target Vector3 (null = rest)
//   melt 0..1 = slumps into a puddle (hat/carrot/scarf stay on top, fall at the end) · fall 0..1 = tips over to fallDir (±1)
//   armOffR 0..1 = the right arm has flown off (scene moves the loose arm prop) · alive 0 = a normal still snowman (frozen face)
// s.userData.headP() / mouthP() → world points for cameras + overlays. s.userData.parts = { hat, nose, scarf, armR, armL, puddle }
import * as THREE from 'three';
import { ik2 } from './rig_kit.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0);
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, ...o });
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
let SNOW_TEX = null;
function snowTex() { if (SNOW_TEX) return SNOW_TEX; const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#f4f7fc'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) { const k = hash(i * 3 + 1); g.fillStyle = k < 0.55 ? `rgba(160,180,215,${0.06 + k * 0.1})` : `rgba(255,255,255,${0.4 + k * 0.5})`; g.beginPath(); g.arc(hash(i) * 256, hash(i * 7 + 2) * 256, 0.6 + k * 2.2, 0, 7); g.fill(); }
  SNOW_TEX = new THREE.CanvasTexture(c); SNOW_TEX.colorSpace = THREE.SRGBColorSpace; SNOW_TEX.wrapS = SNOW_TEX.wrapT = THREE.RepeatWrapping; return SNOW_TEX; }
// a packed snowball: lumpy sphere (handmade: crooked > 0 → more lumps)
function ball(r, lump, seed, m) { const geo = new THREE.SphereGeometry(r, 30, 22); const P = geo.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i); const n = 1 + (Math.sin(x * 5 / r + seed) * Math.cos(z * 4 / r + seed * 2) + 0.5 * Math.sin((x + y) * 6 / r + seed * 3)) * 0.016 * (1 + lump * 1.2);    P.setXYZ(i, x * n, y * n * 0.96, z * n); }
  geo.computeVertexNormals(); const s = new THREE.Mesh(geo, m); s.castShadow = s.receiveShadow = true; return s; }
// twig between two points (+ a little side twig)
function twig(m, r = 0.025) { const g = new THREE.CylinderGeometry(r * 0.7, r, 1, 7); const mesh = new THREE.Mesh(g, m); mesh.castShadow = true; const grp = new THREE.Group(); grp.add(mesh);
  grp.userData.set = (a, b) => { const d = b.clone().sub(a), L = d.length(); mesh.position.copy(a).add(b).multiplyScalar(0.5); mesh.scale.set(1, Math.max(L, 1e-3), 1); mesh.quaternion.setFromUnitVectors(UP, d.normalize()); }; return grp; }

export function snowman(o = {}) {
  const S = o.size ?? 1, seed = o.seed ?? 1, cr = o.crooked ?? 0, root = new THREE.Group(), g = new THREE.Group(); root.add(g);
  const snowM = new THREE.MeshStandardMaterial({ color: 0xffffff, map: snowTex(), roughness: 0.85, emissive: 0x1a2440, emissiveIntensity: 0.06 }), coal = M(0x1a1a1e, { roughness: 0.45 }), wood = M(0x5a3a22, { roughness: 0.9 });
  const body = new THREE.Group(); g.add(body);
  const b1 = ball(0.5 * S, cr, seed, snowM); b1.position.y = 0.45 * S; body.add(b1);
  const mid = new THREE.Group(); mid.position.set(0.12 * cr * S, 1.1 * S, 0); mid.rotation.z = -0.18 * cr; body.add(mid);
  const b2 = ball(0.37 * S, cr, seed + 5, snowM); mid.add(b2);
  const head = new THREE.Group(); head.position.set(0.15 * cr * S, 0.54 * S, 0); head.rotation.z = -0.28 * cr; mid.add(head);
  const b3 = ball(0.27 * S, cr, seed + 9, snowM); head.add(b3);
  // face: coal eyes, a pebble mouth (arc → smile/sad), carrot nose (crooked → points sideways)
  const eyes = [-1, 1].map(s => { const e = new THREE.Mesh(new THREE.SphereGeometry(0.04 * S, 10, 8), coal); e.position.set(s * 0.09 * S + (s > 0 ? 0.01 * cr : 0), 0.07 * S + (s > 0 ? -0.025 * cr * S : 0), 0.24 * S); e.scale.z = 0.6; head.add(e); return e; });
  const shine = eyes.map(e => { const h = new THREE.Mesh(new THREE.SphereGeometry(0.012 * S, 6, 5), new THREE.MeshBasicMaterial({ color: 0xffffff })); h.position.set(0.012 * S, 0.014 * S, 0.02 * S); e.add(h); return h; });
  const mouth = [0, 1, 2, 3, 4].map(i => { const p = new THREE.Mesh(new THREE.SphereGeometry(0.022 * S, 8, 6), coal); head.add(p); return p; });
  const nose = new THREE.Group(); nose.position.set(0, 0.0, 0.25 * S); head.add(nose); { const c = new THREE.Mesh(new THREE.ConeGeometry(0.045 * S, 0.3 * S, 10), M(0xf07a20, { roughness: 0.6 })); c.rotation.x = Math.PI / 2; c.position.z = 0.14 * S; c.castShadow = true; nose.add(c); }
  nose.rotation.y = 0.55 * cr; nose.rotation.x = -0.1 * cr;
  const buttons = [0.15, 0, -0.15].map(y => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.035 * S, 8, 6), coal); b.position.set(0, y * S, 0.36 * S); b.scale.z = 0.6; mid.add(b); return b; });
  // hat
  let hat = null; const hc = o.hatColor ?? 0x8a8a92;
  if (o.hat === 'bucket') { hat = new THREE.Group(); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.2 * S, 0.24 * S, 0.26 * S, 18, 1, true), M(hc, { metalness: 0.6, roughness: 0.4, side: THREE.DoubleSide })); b.position.y = 0.13 * S; hat.add(b); const top = new THREE.Mesh(new THREE.CircleGeometry(0.2 * S, 18), M(hc, { metalness: 0.6, roughness: 0.4 })); top.rotation.x = -Math.PI / 2; top.position.y = 0.26 * S; hat.add(top);
    const handle = new THREE.Mesh(new THREE.TorusGeometry(0.22 * S, 0.008 * S, 4, 20, Math.PI), M(0x6a6a70, { metalness: 0.8 })); handle.rotation.z = Math.PI; handle.position.y = 0.12 * S; hat.add(handle); }
  else if (o.hat === 'tophat') { hat = new THREE.Group(); const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.3 * S, 0.3 * S, 0.03 * S, 24), M(0x1a1a1e)); hat.add(brim); const cyl = new THREE.Mesh(new THREE.CylinderGeometry(0.18 * S, 0.19 * S, 0.34 * S, 24), M(0x1a1a1e)); cyl.position.y = 0.18 * S; hat.add(cyl); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.195 * S, 0.195 * S, 0.06 * S, 24), M(0xa82a2a)); band.position.y = 0.05 * S; hat.add(band); }
  else if (o.hat === 'beanie') { hat = new THREE.Group(); const d = new THREE.Mesh(new THREE.SphereGeometry(0.25 * S, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), M(hc)); hat.add(d); const pom = new THREE.Mesh(new THREE.SphereGeometry(0.07 * S, 10, 8), M(0xffffff)); pom.position.y = 0.26 * S; hat.add(pom); }
  if (hat) { hat.position.set(0, 0.2 * S, 0); hat.rotation.z = 0.25 * cr; hat.traverse(m => { if (m.isMesh) m.castShadow = true; }); head.add(hat); }
  if (o.monocle) { const m = new THREE.Mesh(new THREE.TorusGeometry(0.05 * S, 0.008 * S, 6, 18), M(0xd8b040, { metalness: 0.8, roughness: 0.3 })); m.position.copy(eyes[1].position).add(V(0, 0, 0.02 * S)); head.add(m); }
  if (o.shades) { for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.11 * S, 0.06 * S, 0.02 * S), M(0x111118, { roughness: 0.1, metalness: 0.5 })); l.position.set(s * 0.09 * S, 0.07 * S, 0.26 * S); head.add(l); } }
  // scarf
  let scarf = null; if (o.scarf != null) { scarf = new THREE.Group(); const sm = M(o.scarf, { roughness: 1 }); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.24 * S, 0.06 * S, 8, 24), sm); ring.rotation.x = Math.PI / 2; scarf.add(ring);
    const tail = new THREE.Mesh(new THREE.BoxGeometry(0.11 * S, (o.scarfLen ?? 0.45) * S, 0.04 * S), sm); tail.position.set(0.12 * S, -(o.scarfLen ?? 0.45) * S / 2, 0.22 * S); tail.rotation.z = 0.15; scarf.add(tail); scarf.userData.tail = tail;
    scarf.position.y = 0.3 * S; mid.add(scarf); }
  // stick arms (upper + forearm twig) — positioned with ik2 every frame
  const arms = [-1, 1].map(s => { const up = twig(wood, 0.028 * S), lo = twig(wood, 0.022 * S), fingers = [0, 1, 2].map(() => twig(wood, 0.012 * S)); g.add(up, lo, ...fingers); return { s, up, lo, fingers }; });
  const puddle = new THREE.Mesh(new THREE.CircleGeometry(0.7 * S, 32), new THREE.MeshStandardMaterial({ color: 0xb8d0ec, roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.75 })); puddle.rotation.x = -Math.PI / 2; puddle.position.y = 0.012; puddle.visible = false; puddle.name = 'ok:puddle'; root.add(puddle);
  const U = root.userData; U.parts = { hat, nose, scarf, armR: arms[1], armL: arms[0], puddle, head, mid, body }; U.size = S;
  U.headP = () => head.getWorldPosition(V(0, 0, 0)); U.mouthP = () => { root.updateMatrixWorld(true); return head.localToWorld(V(0, -0.06 * S, 0.25 * S)); };
  const tmp = new THREE.Vector3();
  U.pose = (t, p = {}) => {
    const alive = p.alive ?? 1, hop = (p.hop ?? 0) * alive, melt = Math.min(1, Math.max(0, p.melt ?? 0)), fall = p.fall ?? 0, fd = p.fallDir ?? 1;
    // waddle-hop: the whole body lifts on each step and rocks side to side
    const ph = t * 7; const lift = Math.abs(Math.sin(ph)) * 0.09 * S * hop; const rock = Math.sin(ph) * 0.12 * hop + (p.sway ?? 0) * Math.sin(t * 1.3) * 0.05 * alive;
    g.position.set(0, lift, 0); g.rotation.set((p.lean ?? 0) * 0.35 + hop * 0.06, 0, rock);
    // tip over (pivot at the edge of the bottom ball)
    if (fall > 0) { const a = fall * 1.35 * fd; g.rotation.z += -a; g.position.x += Math.sin(a) * 0.5 * S * 0.3 * fd; g.position.y += (Math.cos(a) - 1) * 0.45 * S * 0.2; }
    // melt: balls slump + spread, puddle grows, the head sinks
    body.scale.set(1 + melt * 0.35, Math.max(0.04, 1 - melt * 0.96), 1 + melt * 0.35); puddle.visible = melt > 0.02; puddle.scale.setScalar(0.4 + melt * 1.4);
    head.rotation.y = (p.headY ?? 0) * alive + Math.sin(t * 0.8 + seed) * 0.06 * alive; head.rotation.x = (p.headX ?? 0) * alive; head.rotation.z = -0.28 * cr + (p.headTilt ?? 0) * alive;
    // face
    const sm = (p.smile ?? 0.6) * alive + (1 - alive) * 0.5; mouth.forEach((m, i) => { const u = (i - 2) / 2; m.position.set(u * 0.1 * S + 0.012 * cr * S, -0.08 * S + (u * u - 0.5) * 0.04 * S * sm + (cr ? u * 0.015 * S * cr : 0), 0.235 * S); });
    const eyeY = p.eyes ?? 1; eyes.forEach(e => { e.scale.y = Math.max(0.15, eyeY); }); shine.forEach(h => h.visible = alive > 0.5);
    if (scarf && scarf.userData.tail) scarf.userData.tail.rotation.z = 0.15 + Math.sin(t * 2.2 + seed) * 0.12 * alive + hop * Math.sin(ph) * 0.3;
    // arms by IK (local frame of g). Rest = hanging out to the sides, a little alive swing
    g.updateMatrixWorld(true); mid.updateMatrixWorld(true);
    arms.forEach(a => { const off = a.s > 0 ? (p.armOffR ?? 0) : (p.armOffL ?? 0); const vis = off < 0.5; [a.up, a.lo, ...a.fingers].forEach(x => x.visible = vis && melt < 0.7); if (!vis) return;
      const sh = g.worldToLocal(mid.localToWorld(V(a.s * 0.32 * S, 0.12 * S, 0)));
      const rest = V(a.s * (0.85 + 0.05 * Math.sin(t * 1.7 + a.s)) * S, (1.05 + 0.06 * Math.sin(t * 1.3 + a.s * 2)) * S, 0.05 * S);
      const tgt = (a.s > 0 ? p.handR : p.handL) ?? rest; const tg = alive > 0.5 ? tgt : rest;
      const { mid: el, end } = ik2(sh, tg.clone ? tg.clone() : rest, 0.36 * S, 0.34 * S, V(a.s * 1.5 * S, -0.6 * S, -0.4 * S).add(sh));
      a.up.userData.set(sh, el); a.lo.userData.set(el, end);
      const dir = end.clone().sub(el).normalize(); a.fingers.forEach((f, i) => { const sp = V(-dir.z, 0.3 * (i - 1), dir.x).multiplyScalar(0.06 * S * (i - 1)); f.userData.set(end, end.clone().add(dir.clone().multiplyScalar(0.09 * S)).add(sp)); }); });
  };
  U.pose(0); return root;
}
// a loose stick arm (for the "arm flies off" gag) and a loose carrot (what is left after the melt)
export function looseArm(S = 1) { const g = new THREE.Group(), w = M(0x5a3a22, { roughness: 0.9 }); const a = new THREE.Mesh(new THREE.CylinderGeometry(0.02 * S, 0.026 * S, 0.7 * S, 7), w); a.rotation.z = Math.PI / 2; a.castShadow = true; g.add(a);
  for (const s of [-1, 0, 1]) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.01 * S, 0.012 * S, 0.1 * S, 5), w); f.position.set(0.38 * S, s * 0.03 * S, 0); f.rotation.z = Math.PI / 2 + s * 0.5; g.add(f); } return g; }
export function carrot(S = 1) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.045 * S, 0.3 * S, 10), M(0xf07a20, { roughness: 0.6 })); c.castShadow = true; const g = new THREE.Group(); c.rotation.z = Math.PI / 2; g.add(c); return g; }
