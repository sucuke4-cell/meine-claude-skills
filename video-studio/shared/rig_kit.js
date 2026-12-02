// rig_kit.js — jointed humanoid with 2-bone IK + beat-synced choreography (skill dance-rig, 2026-12-02, spin1 "spin bike dance" meme).
// Why: block avatars have no knees, so standing pedalling, squats, dancing, climbing looked stiff. Here: pelvis + spine (2 parts) + neck/head,
// thighs/shins and upper/lower arms are capsules placed EVERY FRAME between joint points; feet/hands are pinned to targets (pedals, handlebar,
// floor, a wall) with analytic two-bone IK, so the body can dance while hands and feet stay exactly where they belong.
// Units: metres, character ≈ 1.8 m. Forward = +z of the rig's own frame (rig.yaw rotates it).
//   const R = makeRig({ skin, shirt, shorts, shoes, socks, hair, band });  scene.add(R.group);
//   every frame: R.pose({ pelvis: V, pelvisRot: [pitch,yaw,roll], spine: [pitch,yaw,roll], head: [pitch,yaw,roll],
//                         footL: V, footR: V, handL: V, handR: V, kneePole: V, elbowPole: V, footDir: V })
// Beat helpers: beat(t, bpm, off) → {i, ph}, pump(t,bpm,off,sharp) 0..1 peak on the beat, phases(t, list) → smooth blend weights.
import * as THREE from 'three';
const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0);

// ---------- 2-bone IK: root A, target T, lengths l1 l2, pole P (world) → middle joint (knee / elbow) ----------
export function ik2(A, T, l1, l2, P) {
  const d = T.clone().sub(A); let L = d.length(); const dir = d.clone().normalize();
  L = Math.min(Math.max(L, Math.abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3);
  const a = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const pv = P.clone().sub(A); pv.sub(dir.clone().multiplyScalar(pv.dot(dir))); if (pv.lengthSq() < 1e-8) pv.set(0, 0, 1); pv.normalize();
  const end = A.clone().add(dir.clone().multiplyScalar(L));                        // target clamped into reach
  return { mid: A.clone().add(dir.multiplyScalar(a)).add(pv.multiplyScalar(h)), end };
}
// capsule between two points (radius r0 at a, r1 at b)
function seg(m, r0, r1 = r0) { const g = new THREE.CylinderGeometry(r1, r0, 1, 16, 1); const mesh = new THREE.Mesh(g, m); mesh.castShadow = mesh.receiveShadow = true;
  const ca = new THREE.Mesh(new THREE.SphereGeometry(r0, 14, 10), m), cb = new THREE.Mesh(new THREE.SphereGeometry(r1, 14, 10), m); [ca, cb].forEach(s => s.castShadow = true);
  const grp = new THREE.Group(); grp.add(mesh, ca, cb);
  grp.userData.set = (a, b) => { const d = b.clone().sub(a), L = d.length(); mesh.position.copy(a).add(b).multiplyScalar(0.5); mesh.scale.set(1, Math.max(L, 1e-3), 1);
    mesh.quaternion.setFromUnitVectors(UP, d.normalize()); ca.position.copy(a); cb.position.copy(b); };
  return grp; }
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, ...o });

// shortsShine: true → sporty sheen on the shorts so the glute shape reads on camera (spin1)
export function makeRig(o = {}) {
  const g = new THREE.Group(); const skin = M(o.skin ?? 0x8a5a3c, { roughness: 0.5 }), shirt = M(o.shirt ?? 0xe8ff2a, { roughness: 0.55, emissive: o.shirt ?? 0xe8ff2a, emissiveIntensity: o.glowShirt ?? 0.08 }),
    shorts = M(o.shorts ?? 0x151518, o.shortsShine ? { roughness: 0.32, metalness: 0.15 } : { roughness: 0.7 }), shoe = M(o.shoes ?? 0xd8262a, { roughness: 0.45 }), sole = M(0xf4f4f4), sock = M(o.socks ?? 0xf2f2f2), hair = M(o.hair ?? 0x141010, { roughness: 0.9 }), band = M(o.band ?? 0xffffff);
  const L = { thigh: 0.45, shin: 0.45, upper: 0.3, fore: 0.28, hipW: 0.1, shW: 0.19, spine: 0.27, chest: 0.24, neck: 0.1 };
  const parts = { thighL: seg(shorts, 0.085, 0.065), thighR: seg(shorts, 0.085, 0.065), shinL: seg(skin, 0.055, 0.04), shinR: seg(skin, 0.055, 0.04),
    sockL: seg(sock, 0.042), sockR: seg(sock, 0.042), upperL: seg(skin, 0.05, 0.042), upperR: seg(skin, 0.05, 0.042), foreL: seg(skin, 0.04, 0.032), foreR: seg(skin, 0.04, 0.032),
    belly: seg(shirt, 0.15, 0.16), chest: seg(shirt, 0.16, 0.17), neck: seg(skin, 0.05) };
  Object.values(parts).forEach(p => g.add(p));
  const pelvisM = new THREE.Mesh(new THREE.SphereGeometry(0.15, 20, 14), shorts); pelvisM.scale.set(1.15, 0.85, 0.95); pelvisM.castShadow = true; g.add(pelvisM);
  // glutes (spin1, 2026-12-02: the user wanted the 1:1 'butt shake'): two round cheeks behind the pelvis that lag + jiggle (p.jiggle / p.jiggleSide)
  const glutes = [1, -1].map(sx => { const gm = new THREE.Mesh(new THREE.SphereGeometry(0.1 * (o.glutes ?? 1), 20, 14), shorts); gm.castShadow = true; g.add(gm); return { gm, sx }; });
  const head = new THREE.Group(); g.add(head); { const sk = new THREE.Mesh(new THREE.SphereGeometry(0.105, 24, 18), skin); sk.scale.set(0.95, 1.08, 1.02); sk.castShadow = true; head.add(sk);
    const hr = new THREE.Mesh(new THREE.SphereGeometry(0.108, 24, 18, 0, Math.PI * 2, 0, Math.PI * 0.5), hair); hr.scale.set(0.97, 1.0, 1.04); hr.position.y = 0.012; head.add(hr);
    const bd = new THREE.Mesh(new THREE.TorusGeometry(0.104, 0.016, 8, 32), band); bd.rotation.x = Math.PI / 2; bd.position.y = 0.035; head.add(bd);
    for (const s of [-1, 1]) { const ear = new THREE.Mesh(new THREE.SphereGeometry(0.025, 10, 8), skin); ear.scale.set(0.5, 1, 0.8); ear.position.set(s * 0.1, -0.005, 0); head.add(ear); }
    const nose = new THREE.Mesh(new THREE.SphereGeometry(0.02, 10, 8), skin); nose.position.set(0, -0.015, 0.1); head.add(nose); }
  const shoes = [0, 1].map(() => { const s = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.07, 0.27), shoe); b.position.set(0, 0.035, 0.05); const so = new THREE.Mesh(new THREE.BoxGeometry(0.105, 0.025, 0.28), sole); so.position.set(0, 0.0, 0.05);
    [b, so].forEach(m => { m.castShadow = true; s.add(m); }); g.add(s); return s; });
  const hands = [0, 1].map(() => { const h = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 10), skin); h.scale.set(0.9, 0.75, 1.2); h.castShadow = true; g.add(h); return h; });
  const R = { group: g, L, parts, head };
  // shirt = tank top: arms are skin; shoulders show the top's straps through the chest capsule radius
  R.pose = (p) => {
    const [pp, py, pr] = p.pelvisRot ?? [0, 0, 0], [sp, sy, sr] = p.spine ?? [0, 0, 0], [hp, hy, hrr] = p.head ?? [0, 0, 0];
    const pelvisQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(pp, py, pr, 'YXZ'));
    const pel = p.pelvis.clone(); pelvisM.position.copy(pel); pelvisM.quaternion.copy(pelvisQ);
    const jg = p.jiggle ?? 0, js = p.jiggleSide ?? 0;   // jiggle: −1..1 up/down lag of the cheeks, jiggleSide: −1..1 left/right
    glutes.forEach(({ gm, sx }) => { const k = 1 + sx * js * 0.35; gm.position.copy(pel).add(V(sx * 0.068, -0.03 + jg * 0.035 * k, -0.095 - Math.abs(jg) * 0.01).applyQuaternion(pelvisQ));
      gm.quaternion.copy(pelvisQ); gm.scale.set(1.0 + Math.abs(jg) * 0.06, 0.95 - jg * 0.12 * k, 0.9 + Math.abs(jg) * 0.08); });
    const hipL = pel.clone().add(V(L.hipW, -0.04, 0).applyQuaternion(pelvisQ)), hipR = pel.clone().add(V(-L.hipW, -0.04, 0).applyQuaternion(pelvisQ));
    // spine: pelvis → mid → chest top, each segment rotated by half the spine bend (smooth curve)
    const q1 = pelvisQ.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(sp * 0.5, sy * 0.5, sr * 0.5, 'YXZ'))), q2 = q1.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(sp * 0.5, sy * 0.5, sr * 0.5, 'YXZ')));
    const mid = pel.clone().add(V(0, L.spine, 0).applyQuaternion(q1)), top = mid.clone().add(V(0, L.chest, 0).applyQuaternion(q2));
    parts.belly.userData.set(pel.clone().add(V(0, 0.04, 0).applyQuaternion(q1)), mid); parts.chest.userData.set(mid, top.clone().add(V(0, -0.05, 0).applyQuaternion(q2)));
    const neckTop = top.clone().add(V(0, L.neck, 0).applyQuaternion(q2)); parts.neck.userData.set(top.clone().add(V(0, -0.04, 0).applyQuaternion(q2)), neckTop);
    const hq = q2.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(hp, hy, hrr, 'YXZ'))); head.position.copy(neckTop).add(V(0, 0.08, 0.01).applyQuaternion(hq)); head.quaternion.copy(hq);
    const shL = top.clone().add(V(L.shW, -0.06, 0).applyQuaternion(q2)), shR = top.clone().add(V(-L.shW, -0.06, 0).applyQuaternion(q2));
    // legs: hip → knee (IK, pole forward) → ankle on the pedal
    const rigFwd = V(0, 0, 1).applyQuaternion(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, py, 0)));
    [[hipL, p.footL, 'L', 0], [hipR, p.footR, 'R', 1]].forEach(([A, T, s, i]) => { const pole = (p.kneePole ?? A.clone().add(rigFwd.clone().multiplyScalar(1)).add(V(0, 0.3, 0))).clone().add(V(s === 'L' ? 0.15 : -0.15, 0, 0).applyQuaternion(pelvisQ));
      const ank = T.clone().add(V(0, 0.06, 0)); const { mid: knee, end } = ik2(A, ank, L.thigh, L.shin, pole);
      const kneeTh = A.clone().lerp(knee, 0.72); parts['thigh' + s].userData.set(A, kneeTh); parts['shin' + s].userData.set(knee, end.clone().add(V(0, 0.06, 0))); parts['sock' + s].userData.set(end.clone().add(V(0, 0.05, 0)), end);
      // knee joint ball: the shin capsule's top sphere covers the knee; shorts end above the knee
      const sh = shoes[i]; sh.position.copy(end).add(V(0, -0.06, 0)); const fd = (p.footDir ?? rigFwd).clone().setY(0).normalize(); sh.quaternion.setFromUnitVectors(V(0, 0, 1), fd); });
    [[shL, p.handL, 'L', 0, 1], [shR, p.handR, 'R', 1, -1]].forEach(([A, T, s, i, sx]) => { const pole = (p.elbowPole ?? A.clone().add(V(0, -0.5, -0.3))).clone().add(V(sx * 0.35, 0, 0).applyQuaternion(q2));
      const { mid: el, end } = ik2(A, T, L.upper, L.fore, pole); parts['upper' + s].userData.set(A, el); parts['fore' + s].userData.set(el, end); hands[i].position.copy(end); });
    return { hipL, hipR, top, neckTop };
  };
  return R;
}

// ---------- beat + choreography helpers ----------
export const beat = (t, bpm, off = 0) => { const x = (t - off) * bpm / 60; return { i: Math.floor(x), ph: x - Math.floor(x) }; };
// 0..1 pulse that peaks exactly on the beat and falls off (sharp > 1 = snappier); use for hip thrusts, bounces, head nods
export const pump = (t, bpm, off = 0, sharp = 2.5) => { const { ph } = beat(t, bpm, off); return Math.pow(0.5 + 0.5 * Math.cos(ph * Math.PI * 2), sharp); };
const ss = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
// phases(t, [[start, end, 'name'], …], blend) → { name: weight } with smooth blends (weights sum to 1 where phases touch)
export function phases(t, list, blend = 0.15) { const w = {}; let tot = 0;
  for (const [a, b, n] of list) { const k = ss(a - blend, a + blend, t) * (1 - ss(b - blend, b + blend, t)); w[n] = (w[n] || 0) + k; tot += k; }
  if (tot > 0) for (const n in w) w[n] /= tot; return w; }
// TWERK (spin1): hips pop back/up twice per beat, tip side to side every beat; returns offsets for pelvis + glute jiggle (amount k 0..1)
//   const tw = twerk(t, bpm, off, k);  pelvis.y += tw.dy; pelvis.z += tw.dz (bike-local back = −z); pitch += tw.pitch; roll += tw.roll; R.pose({ …, jiggle: tw.jiggle, jiggleSide: tw.side })
export function twerk(t, bpm, off = 0, k = 1) { const x = (t - off) * bpm / 60 * 2;                    // 2 pops per beat
  const pop = Math.pow(0.5 + 0.5 * Math.cos(x * Math.PI * 2), 2);                                          // 1 on the pop
  const lag = Math.sin(x * Math.PI * 2 - 1.1);                                                               // cheeks follow ~0.18 cycle later
  const side = Math.sin((t - off) * bpm / 60 * Math.PI);                                                     // left on one beat, right on the next
  return { dy: k * (pop * 0.05 - 0.02), dz: -k * pop * 0.06, pitch: k * pop * 0.28, roll: k * side * 0.16, yaw: k * side * 0.1, jiggle: k * lag, side: k * side }; }
export const mixPose = (w, poses) => { const out = {}; for (const n in w) { const p = poses[n]; if (!p) continue; for (const k in p) out[k] = (out[k] || 0) + p[k] * w[n]; } return out; };

// ---------- spin bike (white frame, big flywheel in front, handlebar, saddle, rotating cranks + pedals) ----------
export function spinBike(o = {}) { const g = new THREE.Group(), white = M(o.frame ?? 0xf2f2f4, { roughness: 0.35, metalness: 0.1 }), dark = M(0x1c1c20, { roughness: 0.5 }), red = M(o.accent ?? 0xd8262a, { roughness: 0.4 });
  const box = (w, h, d, m, x, y, z, rx = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.rotation.x = rx; b.castShadow = b.receiveShadow = true; g.add(b); return b; };
  box(0.12, 0.06, 1.1, white, 0, 0.05, 0.05); box(0.5, 0.05, 0.08, white, 0, 0.03, -0.45); box(0.5, 0.05, 0.08, white, 0, 0.03, 0.55);   // base + feet
  box(0.1, 0.75, 0.1, white, 0, 0.42, -0.2, -0.32);                                                                                    // seat post (leaning back)
  box(0.1, 0.8, 0.1, white, 0, 0.5, 0.42, 0.25);                                                                                       // front post
  const fly = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.06, 40), white); fly.rotation.z = Math.PI / 2; fly.position.set(0, 0.32, 0.5); fly.castShadow = true; g.add(fly);
  const flyCap = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.065, 40), red); flyCap.rotation.z = Math.PI / 2; flyCap.position.copy(fly.position); g.add(flyCap);
  const guard = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.035, 8, 40, Math.PI * 1.2), white); guard.rotation.y = Math.PI / 2; guard.position.copy(fly.position); g.add(guard);
  const saddle = box(0.16, 0.06, 0.28, dark, 0, 0.82, -0.32); box(0.06, 0.12, 0.06, white, 0, 0.76, -0.32);
  const barY = o.barY ?? 1.08, barZ = o.barZ ?? 0.5; box(0.06, 0.3, 0.06, white, 0, barY - 0.18, barZ - 0.05, 0.2); const bar = box(0.5, 0.045, 0.045, dark, 0, barY, barZ); box(0.045, 0.045, 0.22, dark, 0.22, barY + 0.02, barZ + 0.1, -0.3); box(0.045, 0.045, 0.22, dark, -0.22, barY + 0.02, barZ + 0.1, -0.3);
  const screen = box(0.14, 0.09, 0.03, dark, 0, barY + 0.14, barZ + 0.05, -0.5); screen.material = M(0x1a2a3a, { emissive: 0x2a6aff, emissiveIntensity: 0.6 });
  const BB = V(0, 0.32, 0.12), CR = o.crank ?? 0.17; const crank = new THREE.Group(); crank.position.copy(BB); g.add(crank);
  const arms = [1, -1].map(s => { const a = new THREE.Mesh(new THREE.BoxGeometry(0.03, CR, 0.025), dark); a.position.set(s * 0.09, 0, 0); crank.add(a); return a; });
  const pedals = [1, -1].map(s => { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.025, 0.07), dark); g.add(p); return p; });
  // update(angle) → world positions of the two pedals (local to the bike group; add bike transform yourself via localToWorld)
  g.userData.crank = (ang) => { const pts = [0, Math.PI].map((o2, i) => { const a = ang + o2; const s = i ? -1 : 1; const pz = BB.z + Math.sin(a) * CR, py = BB.y - Math.cos(a) * CR;
      arms[i].position.set(s * 0.09, -Math.cos(a) * CR / 2, Math.sin(a) * CR / 2); arms[i].rotation.x = -a; pedals[i].position.set(s * 0.15, py, pz); return V(s * 0.15, py + 0.015, pz); });
    return pts; };
  g.userData.bar = V(0, barY, barZ); g.userData.saddle = V(0, 0.86, -0.32); g.userData.crank(0); return g; }
