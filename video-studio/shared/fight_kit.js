// fight_kit.js — fight choreography for the R6-style block avatars (skill: fight-choreo, 2026-12-18).
// From the user's reference (Roblox "cutscene test" fights, R6 rigs) + animation craft (anticipation → fast strike → hit-stop → follow-through,
// impact frames, smears/speed lines, Dutch angles, cuts every 0.3–1.0 s). Everything is a pure function of t (frames render out of order).
//
//   FP                        pose library: guard, crouch, dash, dodgeSide, dodgeBack, clawR, clawL, followR, tuck, airKick, block, uppercut, punchR, land,
//                             recoil, fly, kneel, roar + weapon poses kGuard, kOver, kChop, kSweepA/B, kThrust, kRecoil, kFly, kRoar
//   applyFP(av, pose)         sets torso lean/twist (P.body), arms, legs, head; returns the drop (how far the hips sink, world units)
//   track(keys)(t)            keyframed character: [{t, p:'pose', pos:[x,y,z], ry, rx, rz, arc, ease}] → { pose, pos, ry, rx, rz }
//   place(av, s)              applies a track sample: position (minus the drop), rotation order YXZ so flips/leans stay correct
//   speedTunnel(t, amt, o)    radial speed-line tunnel overlay (charge / dash / "focus" shots) with a clear centre
//   redImpact(t, on, o)       the reference's impact frame: picture → white silhouettes on red with white diagonal streaks (2–8 frames)
//   whiteFlash(t, times, o)   1–2 frame white flash on a hit
//   EASE                      snap (fast strike), smooth, back (overshoot), slowIn (wind-up), linear
import * as THREE from 'three';
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), lerp = (a, b, u) => a + (b - a) * u;
export const EASE = { linear: u => u, smooth: u => u * u * (3 - 2 * u), snap: u => 1 - Math.pow(1 - u, 4), slowIn: u => u * u * u, back: u => { const s = 1.7; u -= 1; return u * u * ((s + 1) * u + s) + 1; } };
// pose fields: bx (lean fwd), by (twist), bz (side lean), lx/lz rx/rz (arms; -x = forward/up, outward = -lz / +rz), llx/llz rlx/rlz (legs; -x = forward), hx/hy (head), drop (0..1 hip sink)
const P0 = { bx: 0, by: 0, bz: 0, lx: 0.05, lz: -0.08, rx: 0.05, rz: 0.08, llx: 0, llz: 0, rlx: 0, rlz: 0, hx: 0, hy: 0, drop: 0 };
export const FP = {
  idle: {},
  guard:    { bx: 0.15, by: 0.3, lx: -1.25, lz: -0.2, rx: -0.6, rz: 0.35, llx: -0.35, llz: -0.15, rlx: 0.35, rlz: 0.15, drop: 0.1 },
  crouch:   { bx: 0.35, by: 0.2, lx: -1.4, lz: -0.35, rx: -0.9, rz: 0.45, llx: -0.65, llz: -0.28, rlx: 0.6, rlz: 0.28, hx: -0.25, drop: 0.28 },
  dash:     { bx: 0.6, lx: 0.9, lz: -0.35, rx: 1.0, rz: 0.35, llx: -0.95, rlx: 0.75, hx: -0.4, drop: 0.15 },
  dodgeSide:{ bx: -0.05, bz: 0.4, lx: -0.5, lz: -0.95, rx: -0.3, rz: 0.45, llz: -0.55, rlz: 0.2, drop: 0.2 },
  dodgeBack:{ bx: -0.55, lx: -0.9, lz: -0.6, rx: -0.9, rz: 0.6, llx: -0.6, rlx: 0.5, hx: 0.2, drop: 0.15 },
  clawR:    { bx: 0.35, by: -0.55, rx: -1.7, rz: 0.55, lx: 0.45, lz: -0.3, llx: -0.75, rlx: 0.5, drop: 0.18 },
  followR:  { bx: 0.45, by: 0.65, rx: -1.25, rz: -0.7, lx: 0.3, lz: -0.5, llx: -0.8, rlx: 0.55, drop: 0.22 },
  clawL:    { bx: 0.35, by: 0.55, lx: -1.7, lz: -0.55, rx: 0.45, rz: 0.3, llx: 0.5, rlx: -0.75, drop: 0.18 },
  tuck:     { bx: 0.55, lx: -2.3, lz: -0.3, rx: -2.3, rz: 0.3, llx: -1.45, rlx: -1.25, hx: 0.3 },
  airKick:  { bx: -0.55, lx: -1.5, lz: -0.7, rx: 0.6, rz: 0.85, llx: 0.45, rlx: -1.75, hx: 0.1 },
  block:    { bx: 0.12, lx: -1.95, lz: 0.65, rx: -1.95, rz: -0.65, llx: -0.45, llz: -0.2, rlx: 0.5, rlz: 0.2, hx: 0.15, drop: 0.16 },
  uppercut: { bx: -0.3, by: 0.45, rx: -2.95, rz: 0.1, lx: 0.55, lz: -0.45, llx: -0.55, rlx: 0.65, hx: -0.3, drop: 0.04 },
  punchR:   { bx: 0.3, by: -0.5, rx: -1.6, rz: 0.05, lx: 0.5, lz: -0.3, llx: -0.8, rlx: 0.6, drop: 0.15 },
  land:     { bx: 0.55, lx: -0.35, lz: -0.85, rx: -1.0, rz: 0.75, llx: -0.95, llz: -0.32, rlx: 0.85, rlz: 0.32, hx: -0.35, drop: 0.36 },
  recoil:   { bx: -0.45, by: 0.3, lx: -0.6, lz: -1.0, rx: -0.4, rz: 1.0, llx: -0.3, rlx: 0.45, hx: -0.45, drop: 0.05 },
  fly:      { bx: -0.65, lx: -2.4, lz: -0.6, rx: -2.4, rz: 0.6, llx: -0.6, rlx: -0.2, hx: -0.5 },
  walkHero: { bx: 0.05, lx: 0.15, lz: -0.35, rx: 0.15, rz: 0.35, hx: -0.05 },
  // weapon holder (sword in the right hand; both hands on the hilt = rx ≈ lx, lz ≈ -rz inward)
  kGuard:   { bx: 0.1, rx: -1.15, rz: -0.3, lx: -1.15, lz: 0.3, llx: -0.4, llz: -0.15, rlx: 0.45, rlz: 0.15, drop: 0.1 },
  kOver:    { bx: -0.2, rx: -3.0, rz: -0.25, lx: -3.0, lz: 0.25, llx: -0.45, rlx: 0.45, hx: -0.15, drop: 0.05 },
  kChop:    { bx: 0.5, rx: -1.05, rz: -0.25, lx: -1.05, lz: 0.25, llx: -0.8, rlx: 0.6, hx: 0.15, drop: 0.2 },
  kSweepA:  { by: 1.0, rx: -1.55, rz: 0.9, lx: -1.55, lz: 1.2, llx: -0.5, rlx: 0.5, drop: 0.12 },
  kSweepB:  { by: -1.0, rx: -1.55, rz: -1.2, lx: -1.55, lz: -0.9, llx: -0.5, rlx: 0.5, drop: 0.12 },
  kThrust:  { bx: 0.3, rx: -1.57, rz: -0.12, lx: -1.57, lz: 0.12, llx: -0.85, rlx: 0.65, drop: 0.18 },
  kRecoil:  { bx: -0.4, by: -0.3, rx: -0.6, rz: 0.9, lx: -0.3, lz: -0.9, llx: 0.4, rlx: -0.3, hx: -0.45 },
  kFly:     { bx: -0.6, rx: -2.3, rz: 0.6, lx: -2.0, lz: -0.6, llx: -0.7, rlx: -0.3, hx: -0.5 },
  kRoar:    { bx: -0.25, rx: -0.4, rz: 0.9, lx: -0.4, lz: -0.9, llx: -0.45, llz: -0.2, rlx: 0.45, rlz: 0.2, hx: -0.55, drop: 0.12 },
};
const get = p => ({ ...P0, ...(typeof p === 'string' ? FP[p] : p) });
export function blendFP(a, b, k) { a = get(a); b = get(b); const o = {}; for (const key in P0) o[key] = lerp(a[key], b[key], k); return o; }
export function applyFP(av, pose) { const p = get(pose), P = av.userData.P;
  P.body.rotation.set(p.bx, p.by, p.bz); P.armL.rotation.set(p.lx, 0, p.lz); P.armR.rotation.set(p.rx, 0, p.rz);
  P.legL.rotation.set(p.llx, 0, p.llz); P.legR.rotation.set(p.rlx, 0, p.rlz); P.head.rotation.set(p.hx, p.hy, 0);
  if (P.elbowL) { P.elbowL.rotation.set(0, 0, 0); P.elbowR.rotation.set(0, 0, 0); }
  return p.drop * 2.0 * av.scale.y * 0.55; }   // hips sink ~half a leg length at drop 1
// keys: [{ t, p, pos:[x,y,z], ry, rx, rz, arc, ease }] — values hold until the next key; 'ease' of a key shapes the move INTO it
export function track(keys) { keys = keys.map(k => ({ rx: 0, rz: 0, arc: 0, ease: 'smooth', ...k }));
  return t => { let i = 0; while (i < keys.length - 1 && t >= keys[i + 1].t) i++; const A = keys[i], B = keys[Math.min(i + 1, keys.length - 1)];
    const raw = B === A ? 0 : cl((t - A.t) / (B.t - A.t)), k = B === A ? 0 : EASE[B.ease](raw);
    let dy = B.ry - A.ry; if (!B.spin) { while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI; }
    return { pose: blendFP(A.p, B.p, k), pos: new THREE.Vector3(lerp(A.pos[0], B.pos[0], k), lerp(A.pos[1], B.pos[1], k) + Math.sin(raw * Math.PI) * B.arc, lerp(A.pos[2], B.pos[2], k)),
      ry: A.ry + dy * k, rx: lerp(A.rx, B.rx, k), rz: lerp(A.rz, B.rz, k), i, k: raw }; }; }
export function place(av, s) { const drop = applyFP(av, s.pose); av.rotation.order = 'YXZ'; av.rotation.set(s.rx, s.ry, s.rz); av.position.copy(s.pos); av.position.y -= drop; return av; }
// ---------------- overlays (DOM, z-index under the captions) ----------------
const els = {};
function cnv(id, z = 7) { let c = els[id]; if (!c) { c = document.createElement('canvas'); c.dataset.fx = 1; c.width = 1080; c.height = 1920; c.style.cssText = `position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none;z-index:${z};display:none`; document.body.appendChild(c); els[id] = c; } return c; }
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export function speedTunnel(t, amt, o = {}) { const c = cnv('tunnel'); c.style.display = amt > 0 ? 'block' : 'none'; if (amt <= 0) return; const g = c.getContext('2d'); g.clearRect(0, 0, 1080, 1920);
  const cx = o.x ?? 540, cy = o.y ?? 900, fr = Math.floor(t * 24), n = o.n ?? 90; g.save(); g.translate(cx, cy); g.globalAlpha = amt;
  for (let i = 0; i < n; i++) { const a = (i + hash(fr * 3 + i)) / n * Math.PI * 2, r0 = (o.hole ?? 330) + hash(fr + i * 7) * 260, w = 2 + hash(i * 13 + fr) * 7;
    g.strokeStyle = i % 3 ? (o.color ?? 'rgba(120,150,255,0.85)') : (o.color2 ?? 'rgba(230,240,255,0.95)'); g.lineWidth = w; g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); g.lineTo(Math.cos(a) * 1700, Math.sin(a) * 1700); g.stroke(); }
  g.restore(); }
export function redImpact(t, on, o = {}) { const c = cnv('redimp', 6), gl = o.canvas || document.querySelector('canvas:not([data-fx])');
  if (gl) gl.style.filter = on ? 'grayscale(1) brightness(1.5) contrast(7)' : '';   /* bright fighters → white, dark world → black; screen-blended red turns the black red */ c.style.display = on ? 'block' : 'none'; if (!on) return;
  c.style.mixBlendMode = 'screen'; const g = c.getContext('2d'), fr = Math.floor(t * 24); g.clearRect(0, 0, 1080, 1920); g.fillStyle = o.color ?? '#c8101c'; g.fillRect(0, 0, 1080, 1920);
  g.save(); g.translate(540, 960); g.rotate(o.angle ?? -0.62);
  for (let i = 0; i < 46; i++) { const y = (hash(fr * 5 + i) - 0.5) * 2600, h = 3 + hash(i * 9 + fr) * 16, x0 = (hash(i + fr * 2) - 0.5) * 1600; g.fillStyle = i % 4 ? 'rgba(255,90,90,0.55)' : 'rgba(255,255,255,0.9)'; g.fillRect(x0 - 900, y, 1800 + hash(i) * 600, h); }
  g.restore(); }
export function whiteFlash(t, times, o = {}) { let a = 0; for (const h of times) { const d = t - h; if (d >= 0 && d < (o.dur ?? 0.07)) a = Math.max(a, (o.max ?? 0.85) * (1 - d / (o.dur ?? 0.07))); }
  let e = els.flash; if (!e) { e = document.createElement('div'); e.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:7;background:#fff'; document.body.appendChild(e); els.flash = e; } e.style.opacity = a; e.style.display = a > 0 ? 'block' : 'none'; }
export function resetOverlays() { for (const k in els) if (els[k]) els[k].style.display = 'none'; const gl = document.querySelector('canvas:not([data-fx])'); if (gl) gl.style.filter = ''; }

// ================= v3 (2026-12-18, refs: dagger anime cutscene + energy fight) =================
// shadowDagger(o)            own design: curved black blade with a glowing violet edge, crescent guard with the bolt sigil, wrapped grip (blade along -y)
// slashFX(scene)             cel-shaded slash arcs (white core → violet → transparent, swept on in ~0.08 s): fx.draw(t, [{t0, pos, rot, r, dur, col}])
// dashTrail(scene)           dark smoke streak behind a dash: tr.draw(t, [{t0, a: Vector3, b: Vector3, dur}])
// cosmicFrame(t, on, o)      the energy-ref climax frame: black space, coloured radial star lines, white core burst
export function shadowDagger(o = {}) {   /* v2 (user: more detail): ornate curved blade with a serrated spine, glowing lightning inlay, prong guard, ridged grip, gem + spiked pommel */
  const g = new THREE.Group(), col = new THREE.Color(o.color ?? 0x9a4aff), L = o.len ?? 1.9;
  const sh = new THREE.Shape(); sh.moveTo(-0.12, 0); sh.bezierCurveTo(-0.3, -L * 0.35, -0.22, -L * 0.75, 0.02, -L);   // cutting edge (curved)
  sh.bezierCurveTo(0.06, -L * 0.8, 0.1, -L * 0.62, 0.16, -L * 0.5);
  for (let i = 0; i < 6; i++) { const y = -L * (0.5 - i * 0.075); sh.lineTo(0.27 - (i % 2) * 0.02, y + 0.03); sh.lineTo(0.15, y + 0.075); }   // saw-tooth spine
  sh.lineTo(0.12, 0); sh.closePath();
  const inlay = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 64, 256);
    x.strokeStyle = '#fff'; x.lineCap = 'round'; for (const [w, a] of [[9, 0.25], [4, 0.6], [2, 1]]) { x.globalAlpha = a; x.lineWidth = w; x.beginPath(); x.moveTo(32, 8); let px = 32;
      for (let y = 8; y < 220; y += 18) { px = 32 + Math.sin(y * 0.21) * 12; x.lineTo(px, y); if (y % 54 === 8) { x.moveTo(px, y); x.lineTo(px + 14, y + 12); x.moveTo(px, y); } } x.stroke(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.04, bevelEnabled: true, bevelThickness: 0.022, bevelSize: 0.02, bevelSegments: 2 }); geo.translate(0, 0, -0.02);
  { const p = geo.attributes.position, uv = geo.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + 0.3) / 0.6, 1 + p.getY(i) / L); }
  const bladeM = new THREE.MeshStandardMaterial({ color: 0x1a1426, metalness: 0.92, roughness: 0.2, emissive: col, emissiveMap: inlay, emissiveIntensity: 1.6 });
  g.add(new THREE.Mesh(geo, bladeM));
  const edge = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.01, bevelEnabled: false }), new THREE.MeshBasicMaterial({ color: col.clone().lerp(new THREE.Color(0xffffff), 0.45), fog: false }));
  edge.scale.set(1.1, 1.015, 1); edge.position.set(-0.01, 0.0, -0.005); edge.renderOrder = -1; g.add(edge);
  const dark = new THREE.MeshStandardMaterial({ color: 0x120e1a, metalness: 0.8, roughness: 0.32 }), trim = new THREE.MeshStandardMaterial({ color: 0x2a2236, metalness: 0.9, roughness: 0.25, emissive: col, emissiveIntensity: 0.35 });
  // guard: a central plate with two curved prongs that hook forward (own design)
  const gp = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.09, 0.12), trim); gp.position.y = 0.02; g.add(gp);
  for (const s of [-1, 1]) { let par = new THREE.Group(); par.position.set(s * 0.2, 0.02, 0); g.add(par);
    for (let k = 0; k < 4; k++) { const seg = new THREE.Mesh(new THREE.CylinderGeometry(0.03 - k * 0.006, 0.04 - k * 0.006, 0.14, 6), dark); seg.position.y = 0.07; par.add(seg); const nx = new THREE.Group(); nx.position.y = 0.14; nx.rotation.z = s * -0.45; par.add(nx); par = nx; }
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.1, 5), trim); tip.position.y = 0.05; par.add(tip); }
  const gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.055), new THREE.MeshBasicMaterial({ color: col.clone().lerp(new THREE.Color(0xffffff), 0.3) })); gem.position.set(0, 0.02, 0.07); g.add(gem);
  const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.06, 0.48, 10), new THREE.MeshStandardMaterial({ color: 0x0a0810, roughness: 0.75 })); grip.position.y = 0.3; g.add(grip);
  for (let i = 0; i < 6; i++) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 4, 12), i % 2 ? trim : dark); b.rotation.x = Math.PI / 2; b.rotation.y = (i % 2 ? 0.3 : -0.3); b.position.y = 0.1 + i * 0.075; g.add(b); }
  const pomB = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), trim); pomB.position.y = 0.57; g.add(pomB);
  const pom = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.2, 6), dark); pom.position.y = 0.72; g.add(pom);
  g.userData.glow = edge.material; g.userData.blade = bladeM; return g; }
const slashTexC = (() => { let tex; return () => { if (tex) return tex; const c = document.createElement('canvas'); c.width = 256; c.height = 32; const x = c.getContext('2d');
  const gr = x.createLinearGradient(0, 0, 0, 32); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.25, 'rgba(190,140,255,0.6)'); gr.addColorStop(0.55, 'rgba(255,255,255,1)'); gr.addColorStop(0.7, 'rgba(210,170,255,0.8)'); gr.addColorStop(1, 'rgba(120,60,255,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 256, 32); const fade = x.createLinearGradient(0, 0, 256, 0); fade.addColorStop(0, 'rgba(0,0,0,1)'); fade.addColorStop(0.2, 'rgba(0,0,0,0)'); fade.addColorStop(0.8, 'rgba(0,0,0,0)'); fade.addColorStop(1, 'rgba(0,0,0,1)');
  x.globalCompositeOperation = 'destination-out'; x.fillStyle = fade; x.fillRect(0, 0, 256, 32); tex = new THREE.CanvasTexture(c); return tex; }; })();
export function slashFX(scene, n = 16) { const pool = Array.from({ length: n }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(0.82, 1.0, 40, 1, 0, Math.PI), new THREE.MeshBasicMaterial({ map: slashTexC(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
    // remap UVs: u along the arc, v across → the texture runs along the crescent
    const uv = m.geometry.attributes.uv, pos = m.geometry.attributes.position; for (let i = 0; i < uv.count; i++) { const x = pos.getX(i), y = pos.getY(i), a = Math.atan2(y, x) / Math.PI, r = Math.hypot(x, y); uv.setXY(i, a, (r - 0.82) / 0.18); }
    m.visible = false; scene.add(m); return m; });
  return { draw(t, list) { pool.forEach(m => m.visible = false); let k = 0;
    for (const s of list) { const d = t - s.t0, dur = s.dur ?? 0.28; if (d < 0 || d > dur || k >= n) continue; const m = pool[k++], u = d / dur, sweep = Math.min(1, u / 0.3);
      m.visible = true; m.position.copy(s.pos); m.rotation.set(...(s.rot ?? [0, 0, 0])); m.scale.setScalar((s.r ?? 1) * (0.9 + 0.25 * u)); m.material.opacity = (1 - u) * (s.a ?? 1);
      m.geometry.setDrawRange(0, Math.max(6, Math.floor(m.geometry.index.count * sweep / 6) * 6)); m.material.color.set(s.col ?? 0xffffff); } } }; }
export function dashTrail(scene, n = 6) { const tex = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 32; const x = c.getContext('2d'); const g = x.createLinearGradient(0, 0, 128, 0); g.addColorStop(0, 'rgba(20,8,40,0)'); g.addColorStop(0.7, 'rgba(60,20,120,0.7)'); g.addColorStop(1, 'rgba(200,160,255,0.95)'); x.fillStyle = g; x.fillRect(0, 0, 128, 32);
    const v = x.createLinearGradient(0, 0, 0, 32); v.addColorStop(0, 'rgba(0,0,0,1)'); v.addColorStop(0.5, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,1)'); x.globalCompositeOperation = 'destination-out'; x.fillStyle = v; x.fillRect(0, 0, 128, 32); return new THREE.CanvasTexture(c); })();
  const pool = Array.from({ length: n }, () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false })); m.visible = false; scene.add(m); return m; });
  return { draw(t, list, cam) { pool.forEach(m => m.visible = false); let k = 0; for (const s of list) { const d = t - s.t0, dur = s.dur ?? 0.35; if (d < 0 || d > dur || k >= n) continue; const m = pool[k++], u = d / dur;
      const a = s.a.clone(), b = s.b.clone(), mid = a.clone().lerp(b, 0.5); m.visible = true; m.position.copy(mid); const L = a.distanceTo(b);
      m.scale.set(L, s.w ?? 0.9, 1); m.lookAt(cam); const dir = b.clone().sub(a).normalize(); const right = new THREE.Vector3(1, 0, 0).applyQuaternion(m.quaternion); m.rotateZ(Math.atan2(dir.clone().cross(right).dot(new THREE.Vector3().subVectors(cam, mid).normalize()), dir.dot(right)) * -1);
      m.material.opacity = 1 - u; } } }; }
export function cosmicFrame(t, on, o = {}) { const c = cnv('cosmic', 6); c.style.display = on ? 'block' : 'none'; if (!on) return; const g = c.getContext('2d'), fr = Math.floor(t * 24);
  g.fillStyle = '#000'; g.fillRect(0, 0, 1080, 1920); g.save(); g.translate(o.x ?? 540, o.y ?? 900); const cols = ['#ffffff', '#b07aff', '#6ae0ff', '#ff5a8a', '#ffd25a', '#7aff9a'];
  for (let i = 0; i < 70; i++) { const a = hash(fr * 7 + i) * Math.PI * 2, r0 = 60 + hash(i * 3 + fr) * 240, r1 = r0 + 300 + hash(i + fr * 5) * 900; g.strokeStyle = cols[i % cols.length]; g.globalAlpha = 0.5 + hash(i * 11) * 0.5; g.lineWidth = 1 + hash(i * 5 + fr) * 5; g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); g.lineTo(Math.cos(a) * r1, Math.sin(a) * r1); g.stroke(); }
  g.globalAlpha = 1; const rg = g.createRadialGradient(0, 0, 0, 0, 0, 260); rg.addColorStop(0, 'rgba(255,255,255,1)'); rg.addColorStop(0.3, 'rgba(220,190,255,0.85)'); rg.addColorStop(1, 'rgba(120,60,255,0)'); g.fillStyle = rg; g.beginPath(); g.arc(0, 0, 260, 0, 7); g.fill();
  for (let i = 0; i < 120; i++) { g.fillStyle = cols[i % cols.length]; g.globalAlpha = hash(i * 13 + fr); g.fillRect((hash(i * 7) - 0.5) * 1100, (hash(i * 17) - 0.5) * 1900, 3, 3); } g.restore(); g.globalAlpha = 1; }

// ================= v4 (2026-12-18, user: "make the bodies move fluidly, 1:1 like the dagger reference") =================
// track2(keys)(t)        Catmull-Rom through ALL keys (continuous velocity = fluid), per-key ease still shapes the timing; keys may set air:true
// placeG(av, s, o)       applies the pose, then plants the lowest foot on the ground (no floating, no sinking) unless s.air;
//                        o.lagArms (sample with arms from t - lag) = overlapping action: arms trail the body
// timewarp(segs)         speed ramp: [[uStart, uEnd, speed]] → maps real time to choreography time (slow motion inside, normal outside)
// paintWipe(t, t0, dur)  the reference's painted smear transition: big brush strokes sweep across the frame
const cr = (p0, p1, p2, p3, k) => { const k2 = k * k, k3 = k2 * k; return 0.5 * ((2 * p1) + (-p0 + p2) * k + (2 * p0 - 5 * p1 + 4 * p2 - p3) * k2 + (-p0 + 3 * p1 - 3 * p2 + p3) * k3); };
export function track2(keys) { keys = keys.map(k => ({ rx: 0, rz: 0, ease: 'smooth', ...k, P: get(k.p) }));
  for (let i = 1; i < keys.length; i++) { let d = keys[i].ry - keys[i - 1].ry; if (!keys[i].spin) { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; } keys[i].ry = keys[i - 1].ry + d; }
  return t => { let i = 0; while (i < keys.length - 1 && t >= keys[i + 1].t) i++; const A = keys[i], B = keys[Math.min(i + 1, keys.length - 1)], A0 = keys[Math.max(0, i - 1)], B1 = keys[Math.min(keys.length - 1, i + 2)];
    const raw = B === A ? 0 : cl((t - A.t) / (B.t - A.t)), k = B === A ? 0 : EASE[B.ease](raw), sharp = B.ease === 'snap' || B.hard;
    const f = (a0, a, b, b1) => sharp ? lerp(a, b, k) : cr(a0, a, b, b1, k);
    const pose = {}; for (const key in P0) pose[key] = f(A0.P[key], A.P[key], B.P[key], B1.P[key]);
    const pos = new THREE.Vector3(f(A0.pos[0], A.pos[0], B.pos[0], B1.pos[0]), f(A0.pos[1], A.pos[1], B.pos[1], B1.pos[1]) + Math.sin(raw * Math.PI) * (B.arc ?? 0), f(A0.pos[2], A.pos[2], B.pos[2], B1.pos[2]));
    return { pose, pos, ry: f(A0.ry, A.ry, B.ry, B1.ry), rx: lerp(A.rx, B.rx, k), rz: lerp(A.rz, B.rz, k), air: !!(A.air || B.air) && !(A.air && !B.air && raw > 0.85), i, k: raw }; }; }
const _v = new THREE.Vector3();
export function placeG(av, s, o = {}) { const P = av.userData.P; applyFP(av, s.pose);
  if (o.lag) { const L = o.lag; P.armL.rotation.set(L.pose.lx, 0, L.pose.lz); P.armR.rotation.set(L.pose.rx, 0, L.pose.rz); P.head.rotation.set(s.pose.hx * 0.6 + L.pose.hx * 0.4, s.pose.hy, 0); }
  av.rotation.order = 'YXZ'; av.rotation.set(s.rx, s.ry, s.rz); av.position.copy(s.pos);
  if (!s.air) { av.updateMatrixWorld(true); let low = Infinity; for (const leg of [P.legL, P.legR]) { leg.localToWorld(_v.set(0, -2.05, 0.3)); low = Math.min(low, _v.y); leg.localToWorld(_v.set(0, -2.05, -0.3)); low = Math.min(low, _v.y); }
    av.position.y += s.pos.y - low; }   /* the lowest sole touches the floor (pos.y = ground height) */
  return av; }
export function timewarp(segs) { return u => { let out = 0, last = 0; for (const [a, b, sp] of segs) { if (u <= a) break; out += (a - last); const e = Math.min(u, b); out += (e - a) * sp; last = b; if (u < b) return out; } return out + Math.max(0, u - last); }; }
export function paintWipe(t, t0, dur = 0.3, o = {}) { const c = cnv('paint', 7); const u = (t - t0) / dur; c.style.display = u >= 0 && u <= 1 ? 'block' : 'none'; if (u < 0 || u > 1) return; const g = c.getContext('2d'); g.clearRect(0, 0, 1080, 1920);
  const cols = o.colors ?? ['#2a0a5a', '#6a2ad0', '#b07aff', '#e8d8ff', '#14062e']; g.save(); g.translate(540, 960); g.rotate(o.angle ?? -0.5);
  for (let i = 0; i < 26; i++) { const y = (hash(i * 7) - 0.5) * 2600, h = 60 + hash(i * 3) * 220, lead = (u * 1.6 - hash(i * 11) * 0.6) * 3200 - 1600, len = 900 + hash(i) * 1400;
    g.fillStyle = cols[i % cols.length]; g.globalAlpha = 0.85; g.beginPath(); g.ellipse(lead - len / 2, y, len / 2, h / 2, 0, 0, 7); g.fill();
    g.globalAlpha = 0.9; g.fillStyle = cols[(i + 2) % cols.length]; for (let j = 0; j < 4; j++) { g.beginPath(); g.ellipse(lead - len * (0.2 + 0.2 * j), y + (hash(i + j) - 0.5) * h, 60 + hash(i * j) * 90, 14 + hash(j) * 20, 0, 0, 7); g.fill(); } }
  g.restore(); g.globalAlpha = 1; }
