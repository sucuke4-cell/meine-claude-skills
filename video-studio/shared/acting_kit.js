// acting_kit.js — small acting beats that make block characters feel alive (skill: acting). All pure functions of t.
// Combine with story_kit's act():  act(av, 'scared', { ...HOLD, ...lookAt(av, target), ...flinch(t, tScare) }, 0.5)
import * as THREE from 'three';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
// turn the head toward a world point (limited like a real neck); body yaw = av.rotation.y
export function lookAt(av, target, o = {}) {
  const p = av.position, eye = new THREE.Vector3(p.x, p.y + 4.6 * av.scale.y, p.z), d = target.clone().sub(eye);
  let yaw = Math.atan2(d.x, d.z) - av.rotation.y; yaw = Math.atan2(Math.sin(yaw), Math.cos(yaw));
  const pitch = -Math.atan2(d.y, Math.hypot(d.x, d.z));
  const mY = o.maxY ?? 1.0, mX = o.maxX ?? 0.5; return { headY: clamp(yaw, -mY, mY), headX: clamp(pitch, -mX, mX) };
}
// startle: a quick jolt back + arms up, settles in ~0.6 s (use on a scare / a sudden noise)
export function flinch(t, t0, amt = 1) { const d = t - t0; if (d < 0 || d > 0.8) return {}; const k = Math.exp(-d * 6) * Math.sin(Math.min(1, d / 0.08) * Math.PI / 2) * amt;
  return { bodyX: -0.25 * k, headX: -0.2 * k, armLx: -0.9 * k, armRx: -0.9 * k, armLz: 0.3 * k, armRz: -0.3 * k }; }
// listening: tiny nods and head tilts while someone else talks (never stand frozen)
export function listen(t, seed = 0, amt = 1) { return { headX: (0.05 + 0.04 * Math.sin(t * 2.1 + seed)) * Math.max(0, Math.sin(t * 0.9 + seed * 3)) * amt, headZ: 0.05 * Math.sin(t * 0.7 + seed) * amt }; }
// double take: look, look away, snap back (comedy beat) — returns a headY offset to add
export function doubleTake(t, t0, side = 1) { const d = t - t0; if (d < 0 || d > 1.2) return 0; if (d < 0.25) return side * 0.5 * (d / 0.25); if (d < 0.55) return side * 0.5 * (1 - (d - 0.25) / 0.3); if (d < 0.7) return side * 0.9 * ((d - 0.55) / 0.15); return side * 0.9; }
// shiver (cold / fear): small fast shake on the shoulders
export function shiver(t, amt = 1) { return { bodyZ: Math.sin(t * 38) * 0.02 * amt, armLz: Math.sin(t * 41) * 0.05 * amt, armRz: -Math.sin(t * 39) * 0.05 * amt }; }
