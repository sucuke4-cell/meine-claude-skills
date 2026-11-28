// ===== Camera kit: named shot types with a clear emotional purpose (learned from a course preview) =====
// Each function returns { cam: Vector3, look: Vector3, fov } for a local progress u in 0..1 (and time t for shake).
// WIDE     – establish the world (high, far, slow drift)
// AERIAL   – reveal the scale (drone orbit/fly-over looking down)
// SLOWZOOM – build tension (very slow push-in on a face, almost static)
// TRACKING – smooth side follow (camera moves parallel to a walking/running subject)
// ACTION   – follow the escape (low, close, behind/front, handheld shake)
// STEADY   – let the emotion land (locked-off, no movement at all)
import * as THREE from 'three';
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
const ease = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };

// smooth pseudo-random handheld shake (sum of sines, deterministic per t)
export function shake(t, amt = 0.06) { return v3(Math.sin(t * 13.1) * 0.6 + Math.sin(t * 7.3 + 1) * 0.4, Math.sin(t * 11.7 + 2) * 0.5 + Math.sin(t * 5.1) * 0.5, Math.sin(t * 9.3 + 4) * 0.3).multiplyScalar(amt); }

export const SHOT = {
  wide(center, u, o = {}) { const d = o.dist ?? 30, h = o.height ?? 12, a = (o.angle ?? 0.3) + (o.drift ?? 0.08) * ease(u); return { cam: v3(center.x + Math.sin(a) * d, center.y + h, center.z + Math.cos(a) * d), look: center.clone().add(v3(0, o.lookUp ?? 2, 0)), fov: o.fov ?? 50 }; },
  aerial(center, u, o = {}) { const r = o.radius ?? 18, h = o.height ?? 22, a = (o.angle ?? 0) + (o.sweep ?? 0.9) * ease(u); return { cam: v3(center.x + Math.sin(a) * r, center.y + h - (o.descend ?? 4) * ease(u), center.z + Math.cos(a) * r), look: center.clone(), fov: o.fov ?? 55 }; },
  slowZoom(head, dir, u, o = {}) { const d0 = o.from ?? 4.2, d1 = o.to ?? 2.6; const d = d0 + (d1 - d0) * ease(u); return { cam: head.clone().addScaledVector(dir, d).add(v3(0, o.up ?? 0.15, 0)), look: head.clone().add(v3(0, o.ly ?? -0.3, 0)), fov: o.fov ?? 38 }; },
  tracking(subject, travelDir, u, o = {}) { const side = v3(-travelDir.z, 0, travelDir.x).normalize(); const p = subject.clone().addScaledVector(side, o.dist ?? 4.5).add(v3(0, o.height ?? 1.8, 0)).addScaledVector(travelDir, o.lead ?? 0.6); return { cam: p, look: subject.clone().add(v3(0, o.lookY ?? 1.4, 0)).addScaledVector(travelDir, o.lead ?? 0.6), fov: o.fov ?? 48 }; },
  action(subject, travelDir, t, o = {}) { const front = o.front ?? true; const p = subject.clone().addScaledVector(travelDir, (front ? 1 : -1) * (o.dist ?? 3.2)).add(v3(o.offX ?? 0.6, o.height ?? 1.2, 0)).add(shake(t, o.shake ?? 0.07)); return { cam: p, look: subject.clone().add(v3(0, o.lookY ?? 1.7, 0)).add(shake(t + 3, (o.shake ?? 0.07) * 0.5)), fov: o.fov ?? 56 }; },
  steady(cam, look, o = {}) { return { cam: cam.clone(), look: look.clone(), fov: o.fov ?? 45 }; },
};

// mood colour per beat (fog colour, hemi sky, hemi ground, key light colour)
export const MOOD_COLOR = {
  neonNight: { fog: 0x2a1450, sky: 0x8a6aff, ground: 0x1a0a2a, key: 0xc8a0ff },
  coldFog: { fog: 0x8a9ab0, sky: 0xd0e0f0, ground: 0x3a4250, key: 0xd8e4ff },
  danger: { fog: 0x4a0a2a, sky: 0xff6aa0, ground: 0x2a0a1a, key: 0xff7a9a },
  goldenEmotion: { fog: 0xffb880, sky: 0xffe0c0, ground: 0x6a4a30, key: 0xffc080 },
};

// dip-to-black / crossfade amount around a cut at time tc (use for time jumps and chapter changes)
export function dip(t, tc, half = 0.18) { const d = Math.abs(t - tc); return d > half ? 0 : 1 - d / half; }

// ===== From the measured "In this town" playbooks (Heyo-freach / claude-animated-shorts, MIT) =====
// SAFE CAMERA: keep the camera out of walls, trees, props and people. Ray from the subject's head to the camera;
// if something solid is in between, try other angles around the subject (35°, 70°, 110°, opposite side), else pull in.
// Mark meshes that must NOT block with obj.userData.noBlock = true (sky, ground, particles, the subject itself).
const _ray = new THREE.Raycaster();
const _shown = o => { while (o) { if (!o.visible) return false; o = o.parent; } return true; };
const _firstHit = (bl) => _ray.intersectObjects(bl, false).find(h => _shown(h.object));
export function safeCam(scene, head, cam, o = {}) {
  const tries = [0, 35, -35, 70, -70, 110, -110, 180].map(d => d * Math.PI / 180);
  scene.updateMatrixWorld(); // positions must be current (on the first frame nothing has been rendered yet)
  const blockers = o.blockers || collectBlockers(scene);
  const off = cam.clone().sub(head); const dist = off.length();
  for (const a of tries) {
    const p = off.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), a); const c = head.clone().add(p);
    _ray.set(head, p.clone().normalize()); _ray.far = dist; const hit = _firstHit(blockers);
    if (!hit) return { cam: c, angle: a, pulled: false };
  }
  _ray.set(head, off.clone().normalize()); _ray.far = dist; const hit = _firstHit(blockers);
  const d = hit ? Math.max(o.minDist ?? 1.2, hit.distance - 0.35) : dist; return { cam: head.clone().addScaledVector(off.normalize(), d), angle: 0, pulled: true };
}
let _blockCache = null;
export function collectBlockers(scene, refresh = false) {
  if (_blockCache && !refresh) return _blockCache; const list = [];
  scene.traverse(o => { if (!o.isMesh) return; let n = o; while (n) { if (n.userData && n.userData.noBlock) return; n = n.parent; }
    if (o.geometry && o.geometry.type === 'PlaneGeometry') return; if (o.material && o.material.transparent && o.material.opacity < 0.6) return; list.push(o); });
  return (_blockCache = list);
}
// IMPACT KICK: camera shake that flips sign every frame and decays over ~7 frames (30 fps) — punches, slams, falls
export function kick(t, t0, amt = 0.08) { const d = t - t0; if (d < 0 || d > 0.25) return new THREE.Vector3(); const f = Math.floor(d * 30); const k = amt * (1 - f / 7.5); return new THREE.Vector3((f % 2 ? -1 : 1) * k, (f % 2 ? 1 : -1) * k * 0.6, 0); }
// CREEP: a hold never sits still — push in 0.15–0.35 % per frame (multiply the camera→subject distance)
export const creep = (t, t0, perFrame = 0.0025) => Math.max(0.6, 1 - Math.max(0, t - t0) * 30 * perFrame);
// STATIONS: one framing per sentence, glide between them (Catmull-Rom position, look-AT point blended, never the direction)
// stations: [{ t, cam: Vector3, look: Vector3, fov }]; glide = seconds of travel before each station's time
export function stations(t, list, glide = 0.8) {
  let i = list.findIndex(s => s.t > t); if (i === -1) i = list.length; const cur = list[Math.max(0, i - 1)], nxt = list[i];
  if (!nxt || t < nxt.t - glide) return { cam: cur.cam.clone(), look: cur.look.clone(), fov: cur.fov ?? 55 };
  const u = ease((t - (nxt.t - glide)) / glide); const p0 = list[Math.max(0, i - 2)].cam, p3 = (list[i + 1] || nxt).cam;
  const cr = (a, b, c, d, u) => { const u2 = u * u, u3 = u2 * u; return new THREE.Vector3().addScaledVector(b, 2).addScaledVector(c.clone().sub(a), u).addScaledVector(a.clone().multiplyScalar(2).sub(b.clone().multiplyScalar(5)).add(c.clone().multiplyScalar(4)).sub(d), u2).addScaledVector(a.clone().negate().add(b.clone().multiplyScalar(3)).sub(c.clone().multiplyScalar(3)).add(d), u3).multiplyScalar(0.5); };
  return { cam: cr(p0, cur.cam, nxt.cam, p3, u), look: cur.look.clone().lerp(nxt.look, u), fov: (cur.fov ?? 55) + ((nxt.fov ?? 55) - (cur.fov ?? 55)) * u };
}
// PLAYER CAMERA (the measured default of viral town shorts): wide lens, above head height, looking down, place + people in frame
export function playerCam(subject, yaw, o = {}) { const d = o.dist ?? 12, h = o.height ?? 9; const c = subject.clone().add(new THREE.Vector3(Math.sin(yaw) * d, h, Math.cos(yaw) * d)); return { cam: c, look: subject.clone().add(new THREE.Vector3(0, o.lookY ?? 1.5, 0)), fov: o.fov ?? 60 }; }
