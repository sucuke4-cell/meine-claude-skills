// ===== Light kit (pace-and-polish skill): cinematic light instead of flat light =====
// 1) lightRig: KEY (clear direction + shadows) + soft FILL + strong RIM behind the subject, re-aimed from the camera every frame
// 2) rimShade: fresnel edge glow on characters so they always separate from the background (works on block faces too)
// 3) MOODS: one light mood per place / beat (bright, whisper, night, golden, storm)
// 4) neonSign / priceTag: small glowing signs that fill a place and feed the bloom
// 5) foreground: soft out-of-focus cards — ONLY when the object really is there and the shot needs it (user rule), never by default
// All of it is deterministic (no Math.random) and glitch-guard safe (noBlock, no depthWrite on soft cards).
import * as THREE from 'three';
import { canvasTex } from './world_kit.js';

export const MOODS = {
  // anime-realism reference moods (2026-12-17): blood-red dusk sky with neutral faces; dark blue void
  duskred: { key: 0xfff4ec, keyI: 2.0, fill: 0x9aa4c0, fillI: 0.6, rim: 0xff5a40, rimI: 2.2, hemiSky: 0xa0a0a8, hemiGround: 0x2a2424, hemiI: 0.5, edge: 0xfff0ea, edgeI: 0.7 },
  void: { key: 0xc0ccff, keyI: 1.5, fill: 0x2a3a7a, fillI: 0.6, rim: 0x4a7aff, rimI: 3.4, hemiSky: 0x1a2448, hemiGround: 0x05060c, hemiI: 0.55, edge: 0x6a9aff, edgeI: 0.9 },
  bright: { key: 0xfff0d8, keyI: 2.6, fill: 0xd8e8ff, fillI: 0.7, rim: 0xffffff, rimI: 2.2, hemiSky: 0xd8ecff, hemiGround: 0x50604a, hemiI: 1.1, edge: 0xfff6e0, edgeI: 0.55 },
  golden: { key: 0xffc080, keyI: 2.8, fill: 0x8aa0ff, fillI: 0.5, rim: 0xffd29a, rimI: 3.0, hemiSky: 0xffe0c0, hemiGround: 0x6a4a30, hemiI: 0.9, edge: 0xffc27a, edgeI: 0.7 },
  whisper: { key: 0xffe2c0, keyI: 1.6, fill: 0x5a6a9a, fillI: 0.35, rim: 0x9ab4ff, rimI: 2.4, hemiSky: 0x8090b0, hemiGround: 0x2a2a3a, hemiI: 0.6, edge: 0xa8c0ff, edgeI: 0.6 },
  // night = blue MOONLIGHT, not darkness (creature-craft lesson: rider1 avg luma 46, yaga1 29 were unreadable)
  night: { key: 0xc8d6ff, keyI: 2.3, fill: 0x6a7ab8, fillI: 0.9, rim: 0x8ab8ff, rimI: 3.4, hemiSky: 0x5a6a9a, hemiGround: 0x2a2a3c, hemiI: 1.0, edge: 0x9ac0ff, edgeI: 0.9 },
  storm: { key: 0xdce6f0, keyI: 1.3, fill: 0x8a98b0, fillI: 0.6, rim: 0xc8dcff, rimI: 2.6, hemiSky: 0x9aa8bc, hemiGround: 0x30343c, hemiI: 0.9, edge: 0xd0e0ff, edgeI: 0.65 },
};

// lightRig(scene, {mood, shadowSize, punch}) — punch 0..1 = deeper shadows (contrast) on every mood → rig.update(camera, subject: Vector3, mood?, k?) every frame.
// The key comes from the side/above the camera (45° off), the fill from the other side, the rim from BEHIND the subject.
export function lightRig(scene, o = {}) {
  const hemi = new THREE.HemisphereLight(0xffffff, 0x404040, 1); scene.add(hemi);
  const key = new THREE.DirectionalLight(0xffffff, 2.5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
  const s = o.shadowSize ?? 30; Object.assign(key.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 1, far: 260 });
  key.shadow.bias = -0.0005; key.shadow.normalBias = 0.02;
  const fill = new THREE.DirectionalLight(0xffffff, 0.6), rim = new THREE.DirectionalLight(0xffffff, 2.2);
  scene.add(key, key.target, fill, fill.target, rim, rim.target);
  const rig = { hemi, key, fill, rim, mood: MOODS[o.mood || 'bright'], keySide: o.keySide ?? 1 };
  const _f = new THREE.Vector3(), _s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  rig.apply = (m) => { m = typeof m === 'string' ? MOODS[m] : m; rig.mood = m;
    key.color.setHex(m.key); key.intensity = m.keyI; fill.color.setHex(m.fill); fill.intensity = m.fillI; rim.color.setHex(m.rim); rim.intensity = m.rimI;
    hemi.color.setHex(m.hemiSky); hemi.groundColor.setHex(m.hemiGround); hemi.intensity = m.hemiI; };
  // blend two moods (for a mood change inside a shot): rig.blend('bright','storm',k)
  rig.blend = (a, b, k) => { a = MOODS[a] || a; b = MOODS[b] || b; const c = new THREE.Color(), m = {};
    for (const n of Object.keys(a)) m[n] = n.endsWith('I') ? a[n] + (b[n] - a[n]) * k : c.setHex(a[n]).lerp(new THREE.Color(b[n]), k).getHex();
    rig.apply(m); return m; };
  rig.update = (cam, subject, mood) => {
    if (mood) rig.apply(mood);
    _f.subVectors(subject, cam.position).setY(0).normalize();           // camera → subject (flat)
    _s.crossVectors(_f, up).normalize().multiplyScalar(rig.keySide);     // camera right
    key.position.copy(subject).addScaledVector(_f, -20).addScaledVector(_s, 20).add(new THREE.Vector3(0, 28, 0)); key.target.position.copy(subject);
    fill.position.copy(subject).addScaledVector(_f, -16).addScaledVector(_s, -18).add(new THREE.Vector3(0, 6, 0)); fill.target.position.copy(subject);
    rim.position.copy(subject).addScaledVector(_f, 22).addScaledVector(_s, -6).add(new THREE.Vector3(0, 14, 0)); rim.target.position.copy(subject);
  };
  // rig.punch(k = 0.5): deeper shadows IN THE SCENE (lesson dragonegg1: qa.py 'flat contrast 101 < 110'; eq/curves in the encode
  // made it worse). Tested on dragonegg1 stills: shadows were already dark, HIGHLIGHTS were missing — so it mostly lifts key + rim
  // and lowers fill/hemi a little. setupStage uses punch 0.45 by default. Call after apply()/blend(), every frame.
  // Typical: day scenes 0.5, golden 0.4, night 0.3 (night must stay readable — bright_check). Measure with contrast_check.py on the preview.
  rig.punch = (k = 0.5) => { fill.intensity *= 1 - 0.4 * k; hemi.intensity *= 1 - 0.2 * k; key.intensity *= 1 + 0.8 * k; rim.intensity *= 1 + 0.4 * k; };
  if (o.punch) { const ap = rig.apply; rig.apply = m => { ap(m); rig.punch(o.punch); }; }   // lightRig(scene, {punch: 0.5}) = always on
  rig.apply(rig.mood); return rig;
}

// rimShade(object): adds a fresnel edge light to every MeshStandard/Physical material inside (patched IN PLACE, so code that
// keeps references to materials, like the avatar face, keeps working). All patched materials share RIM, so one call per frame
// RIM.set(mood.edge, mood.edgeI) changes every character at once.
const RIM_U = { rimColor: { value: new THREE.Color(0xffffff) }, rimStrength: { value: 0.55 }, rimPower: { value: 2.6 } };
export const RIM = { uniforms: RIM_U, set(color, strength, power) { if (color != null) RIM_U.rimColor.value.setHex(color); if (strength != null) RIM_U.rimStrength.value = strength; if (power != null) RIM_U.rimPower.value = power; } };
export function rimShade(root) {
  root.traverse(m => { if (!m.isMesh) return; for (const mt of (Array.isArray(m.material) ? m.material : [m.material])) {
    if (!mt || !mt.isMeshStandardMaterial || mt.userData.rim) continue; mt.userData.rim = true;
    mt.onBeforeCompile = sh => { Object.assign(sh.uniforms, RIM_U);
      sh.fragmentShader = 'uniform vec3 rimColor; uniform float rimStrength; uniform float rimPower;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>',
        '#include <emissivemap_fragment>\n float rimF = pow(1.0 - clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0), rimPower);\n totalEmissiveRadiance += rimColor * rimF * rimStrength;'); };
    mt.customProgramCacheKey = () => 'rim'; mt.needsUpdate = true; } });
  return RIM;
}
// aimRim(light, cameraPos, subject): put an existing DirectionalLight BEHIND the subject (seen from the camera) — use when a
// scene already has its own sun/hemi moods and only needs the separating back light.
export function aimRim(light, cam, subject, o = {}) {
  const f = subject.clone().sub(cam).setY(0).normalize(); const s = new THREE.Vector3(-f.z, 0, f.x);
  light.position.copy(subject).addScaledVector(f, o.back ?? 22).addScaledVector(s, o.side ?? -6).add(new THREE.Vector3(0, o.up ?? 14, 0)); light.target.position.copy(subject); light.target.updateMatrixWorld();
}

// neonSign(text, {color, w, h, font}) → glowing sign (tube text + dark backing board). Feeds the bloom pass.
export function neonSign(text, o = {}) {
  const color = o.color || '#5effd8', W = 1024, H = 320;
  const tex = canvasTex(W, H, (g) => { g.fillStyle = '#10121c'; g.fillRect(0, 0, W, H); g.strokeStyle = color; g.lineWidth = 10; g.shadowColor = color; g.shadowBlur = 30;
    g.strokeRect(24, 24, W - 48, H - 48); g.font = `${o.weight || 900} ${o.size || 150}px ${o.font || 'Lilita One, Arial Black, sans-serif'}`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ffffff'; g.shadowBlur = 40; g.fillText(text, W / 2, H / 2 + 6); g.shadowBlur = 0; g.lineWidth = 4; g.strokeText(text, W / 2, H / 2 + 6); });
  const w = o.w ?? 3, h = w * H / W; const grp = new THREE.Group();
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: o.glow ?? 1.4, roughness: 0.4 }));
  face.position.z = 0.051; const back = new THREE.Mesh(new THREE.BoxGeometry(w + 0.1, h + 0.1, 0.1), new THREE.MeshStandardMaterial({ color: 0x0c0d14, roughness: 0.6 }));
  face.name = 'ok:neonFace'; grp.add(back, face); grp.userData.face = face;
  grp.flicker = (t, amt = 0.08) => { face.material.emissiveIntensity = (o.glow ?? 1.4) * (1 - amt * (0.5 + 0.5 * Math.sin(t * 37.0) * Math.sin(t * 11.3))); };
  return grp;
}
// priceTag('99c') → tiny yellow card for shelves and stalls
export function priceTag(text, o = {}) {
  const tex = canvasTex(256, 140, (g, w, h) => { g.fillStyle = o.bg || '#ffd84a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3a2a00'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);
    g.fillStyle = '#2a1a00'; g.font = '900 80px Lilita One, Arial Black, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, w / 2, h / 2 + 4); });
  return new THREE.Mesh(new THREE.PlaneGeometry(o.w ?? 0.36, (o.w ?? 0.36) * 140 / 256), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6 }));
}

// ---------------- FOREGROUND LAYER ----------------
// soft, blurred silhouette cards (look out of focus without a DOF pass). kind: 'leaves' | 'bush' | 'fence' | 'grass' | 'lamp'
const _fgCache = new Map();
function fgTex(kind, color) {
  const k = kind + color; if (_fgCache.has(k)) return _fgCache.get(k);
  const t = canvasTex(512, 512, (g, w, h) => { g.filter = 'blur(10px)'; g.fillStyle = color; let s = 7;
    const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    if (kind === 'leaves') for (let i = 0; i < 26; i++) { const x = 60 + r() * 400, y = 40 + r() * 380, a = r() * 6; g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.ellipse(0, 0, 44, 20, 0, 0, 7); g.fill(); g.restore(); }
    else if (kind === 'bush') for (let i = 0; i < 18; i++) { g.beginPath(); g.arc(70 + r() * 370, 260 + r() * 230, 50 + r() * 50, 0, 7); g.fill(); }
    else if (kind === 'grass') for (let i = 0; i < 60; i++) { const x = r() * w; g.beginPath(); g.moveTo(x - 7, h); g.quadraticCurveTo(x + (r() - 0.5) * 60, h - 200, x + (r() - 0.5) * 80, h - 160 - r() * 280); g.lineTo(x + 7, h); g.fill(); }
    else if (kind === 'fence') { for (let i = 0; i < 4; i++) g.fillRect(40 + i * 130, 120, 60, 392); g.fillRect(0, 200, w, 40); g.fillRect(0, 380, w, 40); }
    else if (kind === 'lamp') { g.fillRect(230, 60, 50, 452); g.beginPath(); g.ellipse(255, 70, 90, 40, 0, 0, 7); g.fill(); }
  });
  _fgCache.set(k, t); return t;
}
export function foreground(kind = 'leaves', o = {}) {
  const size = o.size ?? 0.9; const m = new THREE.MeshBasicMaterial({ map: fgTex(kind, o.color || '#3f7a36'), transparent: true, depthWrite: false, opacity: o.opacity ?? 0.92, fog: false });
  const card = new THREE.Mesh(new THREE.PlaneGeometry(size, size), m); card.userData.noBlock = true; card.renderOrder = 10; card.name = 'ok:foreground'; return card;
}
// put a foreground card between camera and subject: at `dist` m in front of the camera, pushed to one screen side.
// Call with the SHOT'S START camera (fixed per shot) so the real camera move creates parallax. side: -1 left, 1 right; down: -1..1
export function placeForeground(card, cam, look, o = {}) {
  const f = look.clone().sub(cam).normalize(), right = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize(), up = new THREE.Vector3().crossVectors(right, f);
  // frame edges at distance d (9:16): half width ≈ d·tan(fov/2)·0.5625, half height ≈ d·tan(fov/2). Keep the card in a CORNER, never over the face.
  const d = o.dist ?? 1.5, hh = d * Math.tan((o.fov ?? 50) * Math.PI / 360), hw = hh * 0.5625;
  card.position.copy(cam).addScaledVector(f, d).addScaledVector(right, (o.side ?? 1) * hw * (o.edge ?? 0.9)).addScaledVector(up, (o.down ?? -0.9) * hh);
  card.scale.setScalar((o.frac ?? 0.35) * 2 * hh / card.geometry.parameters.height); // card = `frac` of the frame height
  card.lookAt(cam); card.rotateZ(o.roll ?? 0); card.visible = true; return card;
}
