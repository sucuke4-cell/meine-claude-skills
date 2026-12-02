// frame_kit.js — automatic framing for 9:16 shots (skill: auto-frame, 2026-11-30)
// Lesson: in portrait the horizontal view is only ~56 % of the vertical one, so hand-placed cameras cut heads, feet and wings.
//   frameOn(objects, { dir: angle around Y (0 = from +z) | Vector3, elev: 0.25, fov: 50, pad: 1.15, aspect: 9/16, lookY: 0.5, safeTop: 0.12, safeBottom: 0.18 })
//   → { cam, look, fov, raw: true }  — every object fits inside the frame (with room for the caption at the bottom and the title at the top)
//   creatures with wings are framed by corePoints() automatically (o.core:false for a wings-spread shot)
//   frameShot(objects, o)(u) → same, with an optional slow push-in (o.push 0..0.3) for storyTools-style shot functions
import * as THREE from 'three';
const _b = new THREE.Box3(), _t = new THREE.Box3();
export function boxOf(objects) { _b.makeEmpty(); for (const o of [].concat(objects)) { if (!o) continue; if (o.isVector3) { _b.expandByPoint(o); continue; } o.updateMatrixWorld(true); _t.setFromObject(o, true); if (!_t.isEmpty()) _b.union(_t); } return _b.clone(); }
// corePoints(obj): a winged creature (has userData.head + body + wings, e.g. westernDragon) is framed by feet / body / head,
// NOT by wing tips + tail (~18 m box → the dragon came out tiny; lesson dragonegg1). Everything else is returned unchanged.
const _w = () => new THREE.Vector3();
export function corePoints(obj) { const u = obj && !obj.isVector3 && obj.userData; if (!u || !u.head || !u.body || !(u.wings || u.frameCore)) return [obj];
  obj.updateMatrixWorld(true); return [obj.getWorldPosition(_w()), u.head.getWorldPosition(_w()), u.body.getWorldPosition(_w()), ...(u.seat && u.seat.isObject3D ? [u.seat.getWorldPosition(_w())] : [])]; }
export function frameOn(objects, o = {}) { if (o.core !== false) objects = [].concat(objects).flatMap(corePoints);   // o.core:false → whole model incl. wings
  const box = boxOf(objects); if (box.isEmpty()) return null;
  { const sz = box.getSize(new THREE.Vector3()); if (sz.length() < 0.5) box.expandByScalar(0.45); }   // meme1 lesson: ONE point (a head) = zero-size box → the camera sat inside the head. Frame a head with face(av) = head-top + chin.
  const fov = o.fov ?? 50, aspect = o.aspect ?? 9 / 16, pad = o.pad ?? 1.15, elev = o.elev ?? 0.25, safeT = o.safeTop ?? 0.12, safeB = o.safeBottom ?? 0.18;
  const c = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3());
  const dir = o.dir && o.dir.isVector3 ? o.dir.clone().setY(0).normalize() : new THREE.Vector3(Math.sin(o.dir ?? 0), 0, Math.cos(o.dir ?? 0));
  const side = new THREE.Vector3(dir.z, 0, -dir.x); const halfW = (Math.abs(side.x) * size.x + Math.abs(side.z) * size.z) / 2, halfD = (Math.abs(dir.x) * size.x + Math.abs(dir.z) * size.z) / 2;
  const usableV = 1 - safeT - safeB, vf = THREE.MathUtils.degToRad(fov) / 2, hf = Math.atan(Math.tan(vf) * aspect);
  const dV = (size.y / 2 * pad) / (Math.tan(vf) * usableV), dH = (halfW * pad) / Math.tan(hf); const d = Math.max(dV, dH) + halfD;
  const look = c.clone(); look.y = box.min.y + size.y * (o.lookY ?? 0.5) - size.y * (safeB - safeT) * 0.5;   // shift so the subject sits inside the safe band
  const cam = look.clone().addScaledVector(dir, d * Math.cos(elev)); cam.y += d * Math.sin(elev);
  return { cam, look, fov, raw: true, dist: d }; }
export const frameShot = (objects, o = {}) => u => { const f = frameOn(objects, o); if (!f) return null; const k = (o.push ?? 0.1) * (u * u * (3 - 2 * u)); f.cam.lerp(f.look, k); return f; };
// crew1 lesson: close-ups inside a CIRCLE of people (frameOn puts the camera outside the circle) showed only the back of the person
// in between. clearView(C, target, avatars) hides every avatar standing between the camera and the target (within `r` m of the sight line).
export function clearView(C, target, avatars, r = 0.7) { if (!C || !C.cam || !target) return; const seg = target.clone().sub(C.cam), L = seg.length(); seg.normalize();
  for (const a of avatars) { if (!a || !a.visible) continue; const p = a.position.clone(); p.y = target.y; const v = p.sub(C.cam), s = v.dot(seg);
    if (s > 0.2 && s < L - 0.5 && v.addScaledVector(seg, -s).length() < r) a.visible = false; } }
