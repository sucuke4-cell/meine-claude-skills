// hand_kit.js — props that really sit in the characters' hands (skill: hand-props).
// Call ONE of these per prop per frame (they are idempotent → deterministic, safe for parallel render workers):
//   grip(av, prop, { hand: 'R'|'L', kind, size })   prop follows the hand (arm swing, gestures, walking)
//   carry(av, prop, { kind: 'front'|'overhead'|'back'|'hip', size })   held with both arms / on the back (pose arms with move_kit carry/carryOverhead)
//   place(scene, prop, pos, rotY)     prop lies in the world (on a table, on the ground)
//   toss(scene, prop, from, to, t, t0, dur, { height, spin })   thrown/flying prop on an arc; returns true when it has landed
//   handOver(t, tSwap, prop, avA, avB, o)   from A's hand to B's hand at tSwap
// Grip kinds (where/how the prop sits; the prop's own origin = its handle/bottom, long axis = +y as built in prop_kit):
//   'fist'   stick, wand, sword, torch, flower, spoon — sticks out FORWARD of the fist (arm down → points forward, arm forward → points up)
//   'thrust' the prop continues the arm (point a wand/sword AT something)
//   'up'     torch/candle/trophy held upright
//   'hang'   lantern, bag, bucket, basket hanging BELOW the hand
//   'palm'   apple, cup, ball, phone, letter resting ON the hand
//   'pinch'  card, note, key — small, between the fingers, faces the camera
// Block avatar arm: pivot at the shoulder, 2 units long, the fist is at local y ≈ -1.85. The avatars are ~5.6 units tall (scale 0.5 → 2.8 m),
// i.e. ~1.6× a real person → hand props are scaled to MATCH THE CHARACTER (HAND = 3.2 avatar units per real metre); `size` multiplies that.
// Props placed in the world next to these characters should also be ~1.6× their real size (prop_kit object.scale.setScalar(1.6)).
const HAND = 3.2;
import * as THREE from 'three';

const KIND = {
  fist: { p: [0, -1.86, 0.18], r: [Math.PI / 2, 0, 0] },
  thrust: { p: [0, -1.95, 0.0], r: [Math.PI, 0, 0] },        // blade/wand continues the ARM (pointing, stabbing, casting)
  up: { p: [0, -1.9, 0.25], r: [0, 0, 0], upright: true },
  hang: { p: [0, -1.95, 0.05], r: [0, 0, 0], hang: true },
  palm: { p: [0, -2.25, 0.0], r: [0, 0, 0], upright: true },
  pinch: { p: [0, -1.95, 0.42], r: [-0.3, 0, 0] },
};
function setParent(prop, parent) { if (prop.parent !== parent) parent.add(prop); }
export function grip(av, prop, o = {}) {
  const P = av.userData.P, arm = o.hand === 'L' ? P.armL : P.armR, k = KIND[o.kind ?? 'fist'], s = HAND;
  const el = P['elbow' + (o.hand === 'L' ? 'L' : 'R')], host = el || arm, dy = el ? 0.93 : 0;   // avatars with elbows: the hand sits on the forearm
  setParent(prop, host); prop.visible = true; prop.position.set(k.p[0], k.p[1] + dy, k.p[2]); prop.rotation.set(k.r[0], k.r[1], k.r[2]); prop.scale.setScalar((o.size ?? 1) * s);
  if (k.hang || k.upright) { // keep hanging / upright things vertical in the world whatever the arm does (gravity)
    host.updateMatrixWorld(true); const q = new THREE.Quaternion(); host.getWorldQuaternion(q); prop.quaternion.copy(q.invert()).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), av.rotation.y));
    if (k.hang) prop.position.y -= prop.userData.hangLen ?? 0; }
  if (o.offset) prop.position.add(o.offset); if (o.rot) { prop.rotation.x += o.rot[0] || 0; prop.rotation.y += o.rot[1] || 0; prop.rotation.z += o.rot[2] || 0; }
  return prop;
}
const CARRY = { front: [0, 0.35, 1.45, 0], overhead: [0, 3.0, 0.1, 0], back: [0, 0.9, -0.8, 0], hip: [1.25, -0.2, 0.4, 0.3] };
export function carry(av, prop, o = {}) { const P = av.userData.P, c = CARRY[o.kind ?? 'front'], s = HAND;
  setParent(prop, P.body); prop.visible = true; prop.position.set(c[0], c[1], c[2]); prop.rotation.set(0, c[3], 0); prop.scale.setScalar((o.size ?? 1) * s); return prop; }
export function place(scene, prop, pos, rotY = 0, size = 1) { setParent(prop, scene); prop.visible = true; prop.position.copy(pos); prop.rotation.set(0, rotY, 0); prop.scale.setScalar(size); return prop; }
// thrown prop: parabola from → to (world), spins while flying; before t0 nothing is done (the caller grips it)
export function toss(scene, prop, from, to, t, t0, dur = 0.8, o = {}) { const u = (t - t0) / dur; if (u < 0) return false; const k = Math.min(1, u);
  setParent(prop, scene); prop.visible = true; prop.position.copy(from).lerp(to, k); prop.position.y += 4 * (o.height ?? 1.2) * k * (1 - k);
  prop.rotation.set((o.spin ?? 8) * k, 0, (o.spin ?? 8) * 0.4 * k); prop.scale.setScalar(o.size ?? 1); return u >= 1; }
// world position of a hand (for toss start points, sparkles, splashes)
export function handPos(av, hand = 'R') { const P = av.userData.P, el = P['elbow' + hand], arm = el || (hand === 'L' ? P.armL : P.armR); arm.updateMatrixWorld(true); return new THREE.Vector3(0, el ? -0.93 : -1.86, 0.2).applyMatrix4(arm.matrixWorld); }
export function handOver(t, tSwap, prop, avA, avB, o = {}) { return t < tSwap ? grip(avA, prop, { ...o, hand: o.handA ?? 'R' }) : grip(avB, prop, { ...o, hand: o.handB ?? 'R' }); }
