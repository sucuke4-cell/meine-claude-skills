// chad_kit.js — an ORIGINAL sculpted bodybuilder ("chad") for black-and-white hype edits (chad1, 2026-12-04).
// v2: the body and the head are MARCHING-CUBES metaballs (three/addons MarchingCubes): every muscle is a few soft balls and they melt into
// ONE smooth skin — no "bag of spheres" look (v1 lesson: separate spheres read as a lumpy action figure). Beard + hair are their own
// metaball shells (dark rough material), the eye sockets are carved with negative balls. Not the face of any real person.
//   const c = chad({ seed });  scene.add(c)          origin = between the feet, faces +z, ≈ 1.95 m tall
//   every frame (re-polygonises the skin): c.userData.pose(t, { smile 0..1, headX, headY, headZ, armL: [x, z], armR: [x, z], elbowL, elbowR,
//                                                               flex, spread 0..1, handHip, handChest, chestUp, legs })
//   c.userData.headP() / chestP() / absP() → world points for cameras.
import * as THREE from 'three';
import { MarchingCubes } from 'three/addons/objects/MarchingCubes.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
const ISO = 80, SUB = 70;   // SUB 12 (three default) blends ~2.8 r far → everything melted into one sausage; 70 keeps each muscle readable
// a metaball volume of half-size `half` (metres) centred on its object's origin; set(list) with [x, y, z, r] in metres (r < 0 carves)
function blob(res, half, mat, maxPoly) { const mc = new MarchingCubes(res, mat, false, false, maxPoly); mc.isolation = ISO; mc.scale.setScalar(half); mc.castShadow = mc.receiveShadow = true; mc.frustumCulled = false;
  mc.userData.set = list => { mc.reset(); for (const [x, y, z, r] of list) { const rn = Math.abs(r) / (2 * half); mc.addBall(0.5 + x / (2 * half), 0.5 + y / (2 * half), 0.5 + z / (2 * half), Math.sign(r) * rn * rn * (ISO + SUB), SUB); } mc.update(); };
  return mc; }
// rotate a vector by Euler (x then z) — enough for the arm chains
const rot = (v, rx, rz) => v.clone().applyEuler(new THREE.Euler(rx, 0, rz, 'XYZ'));

export function chad(o = {}) {
  const root = new THREE.Group(), seed = o.seed ?? 1;
  const skinTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#d0a084'; g.fillRect(0, 0, w, h); for (let i = 0; i < 12000; i++) { const k = hash(i * 3 + seed); g.fillStyle = `rgba(${k < 0.5 ? '120,70,50' : '255,235,215'},${0.04 + hash(i) * 0.05})`; g.fillRect(hash(i + 1) * w, hash(i * 7 + 2) * h, 1 + k * 2, 1 + k * 2); } });
  const skin = new THREE.MeshPhysicalMaterial({ color: 0xd8aa8c, roughness: 0.42, clearcoat: 0.45, clearcoatRoughness: 0.35 });
  const hairT = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#16100c'; g.fillRect(0, 0, w, h); for (let i = 0; i < 6000; i++) { const x = hash(i) * w, y = hash(i * 5 + 1) * h; g.strokeStyle = hash(i + 9) < 0.5 ? 'rgba(70,52,42,.8)' : 'rgba(4,3,2,.8)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (hash(i + 3) - 0.5) * 3, y + 2 + hash(i + 4) * 4); g.stroke(); } });
  const beardM = new THREE.MeshStandardMaterial({ color: 0x3a2c24, roughness: 0.97, bumpMap: hairT, bumpScale: 2.5 }), hairM = new THREE.MeshStandardMaterial({ color: 0x241a14, roughness: 0.5, bumpMap: hairT, bumpScale: 1.5 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x050404, roughness: 0.4 }), teethM = new THREE.MeshStandardMaterial({ color: 0xf2ece2, roughness: 0.22 }), trunksM = new THREE.MeshStandardMaterial({ color: 0x121216, roughness: 0.75 });
  // ---- body volume (torso, arms, legs) ----
  const BC = V(0, 1.0, 0), body = blob(116, 1.08, skin, 140000); body.position.copy(BC); root.add(body);
  const trunks = new THREE.Mesh(new THREE.CylinderGeometry(0.245, 0.25, 0.26, 32), trunksM); trunks.scale.set(1, 1, 0.78); trunks.position.set(0, 0.9, -0.005); trunks.castShadow = true; root.add(trunks);
  // ---- head (own finer volume) + beard + hair + eyes + teeth ----
  const neckP = V(0, 1.63, 0); const head = new THREE.Group(); head.position.set(0, 1.77, 0.01); head.scale.setScalar(1.08); root.add(head);
  const face = blob(72, 0.17, skin, 40000); head.add(face); const beard = blob(60, 0.17, beardM, 30000); head.add(beard); const hair = blob(52, 0.17, hairM, 25000); head.add(hair);
  const eyeM = new THREE.MeshPhysicalMaterial({ color: 0x8a8480, roughness: 0.15, clearcoat: 1 }), irisM = new THREE.MeshPhysicalMaterial({ color: 0x1a120c, roughness: 0.1, clearcoat: 1 });
  const eyes = [-1, 1].map(s => { const e = new THREE.Mesh(new THREE.SphereGeometry(0.013, 18, 14), eyeM); e.scale.set(1.15, 0.62, 0.8); e.position.set(s * 0.034, 0.034, 0.084); head.add(e);
    const ir = new THREE.Mesh(new THREE.SphereGeometry(0.0065, 12, 10), irisM); ir.position.set(0, 0, 0.0095); e.add(ir); const lid = new THREE.Mesh(new THREE.SphereGeometry(0.015, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.45), skin); lid.position.set(s * 0.034, 0.037, 0.083); lid.scale.set(1.15, 0.7, 0.85); lid.rotation.x = 0.35; head.add(lid); return e; });   
  const teeth = new THREE.Mesh(new THREE.BoxGeometry(0.036, 0.011, 0.01), teethM); teeth.position.set(0, -0.05, 0.101); head.add(teeth);
  // v3: angular — square jaw corners, flat high cheekbones, heavy brow + glabella, narrow nose (v2 read as a round clay baby face)
  const FACE = [[0, 0.03, -0.015, 0.097], [0, 0.058, 0.012, 0.072], [-0.045, -0.055, 0.022, 0.054], [0.045, -0.055, 0.022, 0.054], [0, -0.07, 0.04, 0.048], [0, -0.095, 0.058, 0.03],
    [-0.064, -0.085, 0.002, 0.034], [0.064, -0.085, 0.002, 0.034], [-0.06, 0.008, 0.054, 0.023], [0.06, 0.008, 0.054, 0.023],
    [-0.034, 0.058, 0.082, 0.025], [0.034, 0.058, 0.082, 0.025], [0, 0.056, 0.088, 0.018], [0, 0.03, 0.092, 0.011], [0, 0.008, 0.099, 0.012], [0, -0.012, 0.104, 0.014],
    [-0.011, -0.02, 0.1, 0.009], [0.011, -0.02, 0.1, 0.009], [-0.097, 0.012, -0.005, 0.022], [0.097, 0.012, -0.005, 0.022], [0, -0.13, -0.01, 0.06],
    [-0.034, 0.034, 0.098, -0.016], [0.034, 0.034, 0.098, -0.016]];   // last two: carved eye sockets
  // beard = a thin shell just outside the jaw (v2: radii ≥ jaw+0.006 made a balaclava down to the chest); hair = top + back only (sides made a hood)
  const BEARD = [[-0.047, -0.058, 0.03, 0.05], [0.047, -0.058, 0.03, 0.05], [0, -0.072, 0.045, 0.05], [0, -0.096, 0.062, 0.034], [-0.025, -0.085, 0.06, 0.032], [0.025, -0.085, 0.06, 0.032],
    [-0.072, -0.018, 0.028, 0.03], [0.072, -0.018, 0.028, 0.03], [-0.062, -0.04, 0.05, 0.03], [0.062, -0.04, 0.05, 0.03], [-0.017, -0.033, 0.097, 0.012], [0.017, -0.033, 0.097, 0.012], [0, -0.05, 0.104, -0.018]];   // last: the mouth stays free
  const HAIR = [[0, 0.085, -0.012, 0.09], [0, 0.05, -0.062, 0.085], [0, 0.112, 0.03, 0.055], [0, 0.0, -0.085, 0.05], [-0.06, 0.07, -0.03, 0.05], [0.06, 0.07, -0.03, 0.05]];
  face.userData.set(FACE); hair.userData.set(HAIR);
  const U = root.userData;
  U.headP = () => head.localToWorld(V(0, 0.0, 0.03)); U.chestP = () => root.localToWorld(V(0, 1.43, 0.1)); U.absP = () => root.localToWorld(V(0, 1.2, 0.1));
  U.pose = (t, p = {}) => {
    const sm = p.smile ?? 0; teeth.visible = sm > 0.25; teeth.scale.set(1 + sm * 0.15, 1, 1);
    beard.userData.set(BEARD.map((b, i) => i === BEARD.length - 1 ? [b[0], b[1] - sm * 0.004, b[2], b[3] * (1 + sm * 0.55)] : b));
    head.rotation.set(p.headX ?? 0, p.headY ?? 0, p.headZ ?? 0);
    const breathe = 1 + Math.sin(t * 1.6) * 0.012, cu = p.chestUp ?? 0;
    const B = []; const add = (v, r) => B.push([v.x - BC.x, v.y - BC.y, v.z - BC.z, r]);
    // a limb segment = many overlapping balls (spacing ≈ 0.45 r) → one smooth tapered muscle, not a string of beads (v2 lesson)
    const line = (a, b, r0, r1) => { const n = Math.max(2, Math.ceil(a.distanceTo(b) / (0.45 * Math.min(r0, r1)))); for (let i = 0; i <= n; i++) { const k = i / n; add(a.clone().lerp(b, k), r0 + (r1 - r0) * k); } };
    // torso: waist, ribs, V-taper lats, pecs, abs, obliques, serratus, traps, neck
    for (const s of [-1, 1]) { add(V(s * 0.06, 1.04, 0), 0.13); add(V(s * 0.085, 0.94, -0.03), 0.12); add(V(s * 0.09, 1.3, 0), 0.16 * breathe); add(V(s * 0.17, 1.33, -0.04), 0.105); add(V(s * 0.15, 1.2, -0.03), 0.09);
      add(V(s * 0.085, 1.44 + cu * 0.01, 0.075), 0.1 * breathe); add(V(s * 0.15, 1.46, 0.06), 0.083); add(V(s * 0.13, 1.12, 0.04), 0.07); add(V(s * 0.16, 1.27, 0.065), 0.04);
      for (let k = 0; k < 3; k++) add(V(s * 0.044, 1.29 - k * 0.075, 0.1 - k * 0.004), 0.044);
      add(V(s * 0.1, 1.6, -0.02), 0.08); }
    add(V(0, 1.38, -0.02), 0.15); add(neckP, 0.072); add(V(0, 1.7, 0.005), 0.066);
    // arms: delt, biceps, triceps, elbow, forearm, wrist, hand — forward kinematics from the pose
    for (const s of [-1, 1]) { const k = s > 0 ? 'R' : 'L'; let ax = (p['arm' + k] || [0, 0])[0], az = (p['arm' + k] || [0, s * 0.2])[1], ex = p['elbow' + k] ?? -0.15, ez = 0;
      if (p.flex) { ax = 0; az = s * 1.45; ex = 0; ez = s * 1.95; }
      if (p.spread) { ax = 0; az = s * (1.25 + p.spread * 0.2); ex = 0; ez = s * 0.3; }
      if (p.handHip && s > 0) { ax = 0.15; az = 0.8; ex = -1.8; ez = -0.6; }
      if (p.handChest && s > 0) { ax = -0.95; az = -0.3; ex = -2.0; ez = -0.5; }
      const S = V(s * 0.25, 1.5, 0); add(S, 0.1); add(V(s * 0.27, 1.45, 0.01), 0.088);
      const u = rot(V(0, -1, 0), ax, az), f = rot(rot(V(0, -1, 0), ex, ez), ax, az), fw = rot(V(0, 0, 1), ax, az);
      const E = S.clone().addScaledVector(u, 0.3);
      line(S.clone().addScaledVector(u, 0.05), E, 0.074, 0.052);                                                                            // upper arm core
      line(S.clone().addScaledVector(u, 0.08).addScaledVector(fw, 0.03), S.clone().addScaledVector(u, 0.22).addScaledVector(fw, 0.025), 0.072, 0.058);   // biceps
      line(S.clone().addScaledVector(u, 0.08).addScaledVector(fw, -0.03), S.clone().addScaledVector(u, 0.24).addScaledVector(fw, -0.03), 0.068, 0.052); // triceps
      line(E, E.clone().addScaledVector(f, 0.12), 0.056, 0.06); line(E.clone().addScaledVector(f, 0.12), E.clone().addScaledVector(f, 0.27), 0.06, 0.036);   // forearm
      line(E.clone().addScaledVector(f, 0.28), E.clone().addScaledVector(f, 0.36), 0.04, 0.038); }   // hand
    // legs: quads, knee, calf, ankle
    if (p.legs !== false) for (const s of [-1, 1]) { const H = V(s * 0.11, 0.92, 0), K = H.clone().add(V(s * 0.01, -0.46, 0.01)), A = K.clone().add(V(0, -0.42, -0.01));
      line(H, K, 0.12, 0.065); line(H.clone().add(V(s * 0.02, -0.12, 0.035)), K.clone().add(V(0, 0.1, 0.03)), 0.08, 0.055);   // thigh + quads
      line(K, A, 0.055, 0.036); line(K.clone().add(V(0, -0.06, -0.03)), K.clone().add(V(0, -0.22, -0.025)), 0.058, 0.045);   // shin + calf
      line(A, A.clone().add(V(0, -0.04, 0.12)), 0.038, 0.03); }   // foot
    body.userData.set(B);
    head.position.set(0, 1.77, 0.01);
  };
  U.pose(0); return root;
}
