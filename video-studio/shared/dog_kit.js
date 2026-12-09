// dog_kit.js — a lovable dog in the SAME rounded-block style as the avatars (dog1 "Biscuit", 2026-12-09).
// creature_kit.beast('dog') looked like an orange poodle on stilts next to block people → this one: chunky rounded boxes,
// floppy ears, big brown eyes with highlights, eyebrows for feelings (sad/happy/worried), grey muzzle for an OLD dog, red collar + tag.
// Real metres (golden retriever ≈ 0.6 m at the shoulder). Faces +z. Use: const d = makeDog({ color, old: true, scale }); scene.add(d);
//   d.userData.pose(t, { sit, lie, walk, wag, tilt, look: [yaw, pitch], brows: 'sad'|'happy'|'worried'|'flat', tongue, earUp, breathe, tired })
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
let ROUND = false;   // blocky by default (user 2026-12-09 liked the block version better), pass round true for the soft look
const rb = (w, h, d, r) => { const m = Math.min(w, h, d); return new RoundedBoxGeometry(w, h, d, ROUND ? 4 : 2, ROUND ? (r ?? m * 0.35) : Math.min(r ?? 1, m * 0.1)); };
const shade = (c, k) => { const col = new THREE.Color(c); col.multiplyScalar(k); return col; };
function furTex(base, seed = 3) { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); let s = seed;
  const R = () => ((s = (s * 16807) % 2147483647) / 2147483647); const b = new THREE.Color(base);
  g.fillStyle = '#' + b.getHexString(); g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) { const k = 0.88 + R() * 0.26; g.strokeStyle = `rgba(${Math.min(255, b.r * 255 * k) | 0},${Math.min(255, b.g * 255 * k) | 0},${Math.min(255, b.b * 255 * k) | 0},0.55)`;
    g.lineWidth = 1 + R() * 1.6; const x = R() * 256, y = R() * 256, a = Math.PI / 2 + (R() - 0.5) * 0.7, l = 5 + R() * 9; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
export function makeDog(o = {}) {
  ROUND = !!o.round;
  const col = o.color ?? 0xd9b27e, old = o.old ?? true, seed = o.seed ?? 7;
  const fur = new THREE.MeshStandardMaterial({ color: 0xffffff, map: furTex(col, seed), roughness: 0.9 });
  const furD = new THREE.MeshStandardMaterial({ color: 0xffffff, map: furTex(shade(col, 0.78).getHex(), seed + 1), roughness: 0.9 });   // ears, darker
  const light = new THREE.MeshStandardMaterial({ color: 0xffffff, map: furTex(old ? 0xe6dccb : shade(col, 1.18).getHex(), seed + 2), roughness: 0.92 });   // muzzle / chest / feathering (grey-white = old)
  const pawM = new THREE.MeshStandardMaterial({ color: 0xffffff, map: furTex(shade(col, 1.08).getHex(), seed + 3), roughness: 0.92 });
  const black = new THREE.MeshStandardMaterial({ color: 0x1a1412, roughness: 0.35 });
  const eyeM = new THREE.MeshStandardMaterial({ color: 0x3a2214, roughness: 0.15 }), white = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const red = new THREE.MeshStandardMaterial({ color: o.collar ?? 0xc0302a, roughness: 0.5 }), gold = new THREE.MeshStandardMaterial({ color: 0xe8c050, metalness: 0.85, roughness: 0.3 });
  const pink = new THREE.MeshStandardMaterial({ color: 0xe0707a, roughness: 0.5 });
  const mesh = (geo, m, p, parent, rot) => { const x = new THREE.Mesh(geo, m); x.position.set(...p); if (rot) x.rotation.set(...rot); x.castShadow = true; x.receiveShadow = true; parent.add(x); return x; };
  const grp = (p, parent) => { const g = new THREE.Group(); g.position.set(...p); parent.add(g); return g; };
  const root = new THREE.Group(); root.name = o.name ?? 'dog';
  const HIP = 0.37; const body = grp([0, HIP, 0], root);                    // hips height; everything above hangs off the body
  const torso = grp([0, 0.1, 0], body);
  mesh(rb(0.42, 0.38, 0.8, 0.15), fur, [0, 0, -0.02], torso);
  mesh(rb(0.38, 0.34, 0.26, 0.13), light, [0, -0.02, 0.32], torso);                 // chest bib
  mesh(rb(0.36, 0.1, 0.55, 0.05), light, [0, -0.16, 0.02], torso);                   // belly feathering
  const neck = grp([0, 0.1, 0.34], torso); neck.rotation.x = -0.55;
  mesh(rb(0.3, 0.26, 0.28, 0.12), fur, [0, 0.1, 0], neck);
  const collar = mesh(new THREE.TorusGeometry(ROUND ? 0.16 : 0.24, ROUND ? 0.026 : 0.035, ROUND ? 8 : 4, ROUND ? 24 : 4), red, [0, 0.07, 0], neck, [Math.PI / 2, 0, ROUND ? 0 : Math.PI / 4]);
  const tag = mesh((ROUND ? new THREE.CylinderGeometry(0.03, 0.03, 0.008, 14) : new THREE.BoxGeometry(0.055, 0.008, 0.055)), gold, [0, 0.03, ROUND ? 0.18 : 0.205], neck, [Math.PI / 2 - 0.5, 0, 0]);
  const head = grp([0, 0.22, 0.04], neck); head.rotation.x = 0.55;                // undo neck tilt → head level
  const skull = grp([0, 0, 0], head);
  mesh(rb(0.36, 0.32, 0.33, 0.14), fur, [0, 0.07, 0.04], skull);
  const muzzle = mesh(rb(0.21, 0.16, 0.2, 0.08), light, [0, -0.01, 0.25], skull);
  mesh(rb(0.085, 0.06, 0.05, 0.025), black, [0, 0.055, 0.35], skull);              // nose
  mesh(rb(0.12, 0.012, 0.01, 0.004), black, [0, -0.055, 0.353], skull);            // mouth line
  const tongue = mesh(rb(0.07, 0.02, 0.09, 0.01), pink, [0, -0.085, 0.31], skull, [0.5, 0, 0]); tongue.visible = false;
  if (old) for (const x of [-0.09, 0.09]) mesh(rb(0.09, 0.07, 0.02, 0.02), light, [x, 0.12, 0.205], skull);   // grey around the eyes
  const eyes = [], brows = [];
  for (const x of [-0.08, 0.08]) { const e = mesh(ROUND ? new THREE.SphereGeometry(0.04, 16, 12) : new THREE.BoxGeometry(0.075, 0.08, 0.06), eyeM, [x, 0.11, 0.215], skull); e.scale.z = 0.6; eyes.push(e);
    mesh(ROUND ? new THREE.SphereGeometry(0.011, 8, 6) : new THREE.BoxGeometry(0.022, 0.022, 0.01), white, [x + 0.013, 0.127, 0.238], skull);
    const lid = mesh(rb(0.09, 0.045, 0.03, 0.012), fur, [x, 0.15, 0.222], skull); lid.scale.y = 0.01; e.userData.lid = lid;
    brows.push(mesh(rb(0.075, 0.018, 0.02, 0.006), furD, [x, 0.17, 0.222], skull)); }
  const ears = [];
  for (const s of [-1, 1]) { const p = grp([s * 0.18, 0.18, 0.02], skull); mesh(rb(0.07, 0.27, 0.18, 0.035), furD, [s * 0.02, -0.13, 0], p); p.rotation.z = s * 0.1; ears.push(p); }
  const legs = [];
  for (const [x, z] of [[-0.12, 0.27], [0.12, 0.27], [-0.12, -0.3], [0.12, -0.3]]) { const hip = grp([x, 0.02, z], body);
    const up = mesh(rb(0.13, 0.2, 0.14, 0.055), fur, [0, -0.09, 0], hip); const knee = grp([0, -0.18, 0], hip);
    mesh(rb(0.11, 0.17, 0.12, 0.045), fur, [0, -0.07, 0], knee); const paw = mesh(rb(0.13, 0.06, 0.16, 0.026), pawM, [0, -0.16, 0.03], knee);
    legs.push({ hip, knee, paw, front: z > 0 }); }
  const tail = grp([0, 0.13, -0.4], torso); let tp = tail; const segs = [];
  for (let i = 0; i < 4; i++) { const s = grp([0, 0, i ? -0.11 : 0], tp); mesh(rb(0.1 - i * 0.012, 0.1 - i * 0.012, 0.13, 0.04), fur, [0, 0, -0.055], s); mesh(rb(0.08 - i * 0.01, 0.07, 0.12, 0.03), light, [0, -0.06, -0.055], s); segs.push(s); tp = s; }
  root.userData = { body, torso, neck, head, ears, legs, tail: segs, tongue, eyes, brows, collar, tag, muzzle };
  root.userData.headP = () => muzzle.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0.08 * root.scale.y, 0));
  root.userData.pose = (t, p = {}) => {
    const U = root.userData, sit = p.sit ?? 0, lie = p.lie ?? 0, tired = p.tired ?? (old ? 0.3 : 0), w = p.walk ?? 0, sp = p.speed ?? 1;
    const breathe = Math.sin(t * (2.4 - tired)) * (p.breathe ?? 1);
    // body: sit tips the torso up and lowers the hips; lie drops everything to the ground
    body.position.y = HIP - sit * 0.12 - lie * 0.24; body.rotation.x = -sit * 0.55 + lie * 0.02;
    torso.scale.set(1 + breathe * 0.012, 1 + breathe * 0.015, 1);
    neck.rotation.x = -0.55 + sit * 0.45 - lie * 0.15 + (p.headDown ?? 0) * 0.5;
    const [yaw, pitch] = p.look ?? [0, 0]; head.rotation.set(0.55 - sit * 0.45 + lie * 0.15 - (p.headDown ?? 0) * 0.5 + pitch, yaw, (p.tilt ?? 0) + Math.sin(t * 0.7) * 0.02);
    // legs: walk cycle (front/back opposite), sit folds the back legs forward under the body, lie stretches front legs forward
    legs.forEach((L, i) => { const ph = (i === 0 || i === 3 ? 0 : Math.PI); const sw = Math.sin(t * 5.5 * sp + ph) * 0.45 * w;
      if (L.front) { L.hip.rotation.x = sw + sit * 0.55 - lie * 1.35; L.knee.rotation.x = Math.max(0, -sw) * 0.6 + lie * 0.25; }
      else { L.hip.rotation.x = sw - sit * 0.95 - lie * 1.2; L.knee.rotation.x = -Math.max(0, sw) * 0.7 + sit * 1.6 + lie * 1.3; } });
    // tail: wag speed/amount = happiness; old + tired = low, slow
    const wag = p.wag ?? 0.3; segs.forEach((s, i) => { s.rotation.y = Math.sin(t * (6 + wag * 8) - i * 0.6) * wag * 0.35; s.rotation.x = i === 0 ? (-0.75 + (p.tailUp ?? 0.35 - tired * 0.5) + sit * 0.9) : 0.18; });   // base points down-back, curls gently
    // ears + face
    ears.forEach((e, i) => { e.rotation.z = (i ? 1 : -1) * (0.12 + (p.earUp ?? 0) * 0.35) + Math.sin(t * 3 + i) * 0.03 * (w + 0.3); e.rotation.x = -(p.earUp ?? 0) * 0.3 + w * Math.sin(t * 5.5 * sp) * 0.15; });
    tongue.visible = !!p.tongue;
    const B = { flat: [0, 0], sad: [0.35, 0.012], worried: [0.45, 0.02], happy: [-0.15, 0.015] }[p.brows ?? 'flat'];
    brows.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * B[0]; b.position.y = 0.165 + B[1]; });
    const blink = ((t + seed * 0.37) % 4.1) < 0.12 ? 1 : 0, lid = Math.max(blink, p.sleepy ?? tired * 0.35);
    eyes.forEach(e => { e.userData.lid.scale.y = 0.01 + lid; e.userData.lid.position.y = 0.155 - lid * 0.02; });
  };
  root.userData.pose(0, {}); if (o.scale) root.scale.setScalar(o.scale);
  return root;
}
