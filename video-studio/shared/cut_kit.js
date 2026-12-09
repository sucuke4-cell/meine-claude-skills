// cut_kit.js — transitions + camera tricks that keep attention (skill: cuts-and-camera).
// Transitions are drawn as HTML overlays/filters on top of the canvas (the renderer screenshots the page, so they are in the video).
// Call cut.update(t) once per frame AFTER T.finish (or before — it only touches DOM) with the list of transitions of the video:
//   const cut = cuts(renderer.domElement, [ ['whip', 8.2, {dir: 1}], ['flash', 13.5], ['dip', 20.1], ['iris', 31.0], ['zoomBlur', 25.0], ['glitch', 40.2], ['swipe', 44, {color:'#ffd24a'}] ])
// Each entry: [kind, centre time (the cut happens here), opts]. Put the scene switch exactly at that time; the effect hides it.
//   whip      fast sideways motion blur + slide (location change, "meanwhile")
//   flash     white flash (magic, memory, reveal, impact)
//   dip       dip to black (time passes, sad beat, chapter) · {max: 0.7} keeps it from going fully black (dark night scenes → qa near-black)
//   iris      circle closes and opens (cartoon / storybook ending, focus on one thing)
//   zoomBlur  radial punch-in blur (sudden realisation, scare)
//   glitch    RGB split + jitter (tech, dream, curse breaking)
//   swipe     coloured diagonal panel wipes across (playful scene change)
// Camera helpers (return {cam, look, fov} like story_kit shots):
//   crashZoom(base, t, t0, k)      fov punches in fast at t0 (reaction, shock)
//   dollyZoom(subject, t, t0, dur) vertigo: camera moves back while fov narrows (horror/realisation)
//   pov(av, lookAt)                through the character's eyes (sees what they see)
//   overShoulder(a, b, side)       behind A's shoulder looking at B's face (dialogue)
//   dutch(C, angle)                tilted horizon (danger, wrong world) → use camera.up / roll via C.roll
//   orbit(center, r, h, t, speed)  slow circle around a moment (hero reveal, wonder)
import * as THREE from 'three';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function layer(id, css) { let d = document.getElementById(id); if (!d) { d = document.createElement('div'); d.id = id; d.style.cssText = 'position:absolute;inset:0;pointer-events:none;opacity:0;z-index:5;' + css; document.body.appendChild(d); } return d; }
export function cuts(canvas, list) {
  const L = { flash: layer('cutFlash', 'background:#fff;'), dip: layer('cutDip', 'background:#000;'), iris: layer('cutIris', ''), swipe: layer('cutSwipe', ''), glitch: layer('cutGlitch', 'mix-blend-mode:screen;') };
  return { update(t) {
    let blur = 0, tx = 0, scale = 1, hue = 0; for (const k in L) L[k].style.opacity = 0;
    for (const [kind, tc, o = {}] of list) { const d = t - tc, half = o.half ?? (kind === 'dip' ? 0.35 : kind === 'iris' ? 0.45 : 0.18); if (Math.abs(d) > half) continue; const u = 1 - Math.abs(d) / half; // 0 → 1 at the cut → 0
      if (kind === 'whip') { blur = Math.max(blur, u * 28); tx += (o.dir ?? 1) * (d < 0 ? -1 : 1) * -u * 220; }
      else if (kind === 'flash') { L.flash.style.opacity = Math.pow(u, 1.5); }
      else if (kind === 'dip') { L.dip.style.opacity = Math.min(o.max ?? 1, u * 1.15); }   // o.max < 1: a dip that never goes fully black (qa near-black frames, lights1)
      else if (kind === 'iris') { const r = (1 - u) * 1300; L.iris.style.opacity = 1; L.iris.style.background = `radial-gradient(circle at ${o.x ?? 50}% ${o.y ?? 45}%, transparent ${r}px, #000 ${r + 2}px)`; }
      else if (kind === 'zoomBlur') { blur = Math.max(blur, u * 12); scale = Math.max(scale, 1 + u * 0.18); }
      else if (kind === 'glitch') { hue = u * 35; tx += Math.sin(t * 173) * u * 30; L.glitch.style.opacity = u * 0.6; L.glitch.style.background = `linear-gradient(90deg, rgba(255,0,80,.35) ${(t * 997) % 100}%, transparent 0, transparent ${((t * 997) % 100) + 6}%, rgba(0,255,220,.35) 0)`; }
      else if (kind === 'swipe') { const p = (d + half) / (2 * half) * 260 - 80; L.swipe.style.opacity = 1; L.swipe.style.background = `linear-gradient(120deg, transparent ${p - 40}%, ${o.color ?? '#ffd24a'} ${p - 39}%, ${o.color ?? '#ffd24a'} ${p}%, transparent ${p + 1}%)`; } }
    canvas.style.filter = (blur ? `blur(${blur.toFixed(1)}px)` : '') + (hue ? ` hue-rotate(${hue.toFixed(0)}deg) saturate(1.6)` : '') || 'none';
    canvas.style.transform = tx || scale !== 1 ? `translateX(${tx.toFixed(0)}px) scale(${scale.toFixed(3)})` : 'none'; } };
}
export const crashZoom = (base, t, t0, k = 0.45) => { const d = t - t0; if (d < 0) return base; const u = d < 0.12 ? d / 0.12 : 1; return { ...base, fov: base.fov * (1 - k * (u * u * (3 - 2 * u))) }; };
export function dollyZoom(subject, t, t0, dur = 1.5, o = {}) { const u = Math.min(1, Math.max(0, (t - t0) / dur)), e = u * u * (3 - 2 * u); const d0 = o.d0 ?? 4, d1 = o.d1 ?? 10, f0 = o.fov0 ?? 60;
  const d = d0 + (d1 - d0) * e; const w = 2 * d0 * Math.tan(f0 * Math.PI / 360); const fov = 2 * Math.atan(w / (2 * d)) * 180 / Math.PI; const dir = (o.dir ?? V(0, 0.08, 1)).clone().normalize();
  return { cam: subject.clone().add(dir.multiplyScalar(d)), look: subject.clone(), fov, raw: true }; }
export function pov(av, lookAt, o = {}) { const P = av.userData.P; P.head.updateMatrixWorld(true); const eye = V(0, 0.2, 0.7).applyMatrix4(P.head.matrixWorld); return { cam: eye, look: lookAt.clone(), fov: o.fov ?? 62, raw: true, hide: av }; }
export function overShoulder(a, b, o = {}) { const side = o.side ?? 1, hA = a.position.clone().add(V(0, 4.6 * a.scale.y, 0)), hB = b.position.clone().add(V(0, 4.4 * b.scale.y, 0)); const dir = hB.clone().sub(hA).setY(0).normalize(), right = V(dir.z, 0, -dir.x);
  return { cam: hA.clone().addScaledVector(dir, -1.6 * a.scale.x * 2).addScaledVector(right, side * 1.1 * a.scale.x * 2).add(V(0, 0.35, 0)), look: hB.clone().addScaledVector(dir, -0.2), fov: o.fov ?? 42, raw: true }; }
export const dutch = (C, angle = 0.2) => ({ ...C, roll: angle });
export const orbit = (center, r, h, t, speed = 0.25, fov = 50) => ({ cam: center.clone().add(V(Math.sin(t * speed) * r, h, Math.cos(t * speed) * r)), look: center.clone(), fov, raw: true });
// apply roll (dutch angle) after T.finish set the camera: call rollCamera(camera, C.roll)
export function rollCamera(camera, roll = 0) { if (roll) { camera.rotateZ(roll); camera.updateMatrixWorld(); } }
