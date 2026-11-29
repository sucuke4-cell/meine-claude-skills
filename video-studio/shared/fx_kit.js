// fx_kit.js — effects for the magic / danger beats (skill: vfx). Every effect: Group with userData.update(t), deterministic, noBlock.
//   fire({size, t0, color})          layered flickering flame tongues + glowing core + rising embers + warm flickering light
//   explosion({t0, size, color})      white flash → expanding fireball → dark smoke cloud rising, debris chunks, shock ring, light pulse
//   magicBurst({t0, color, size})     sparkle star-burst + expanding glow ring + rising motes (spells, wishes, transformations)
//   aura({color, size})               pulsing glow shell + orbiting sparkles around a character/object (chosen one, cursed, powered)
//   lightning(from, to, {t0, dur})    jagged branching bolt with glow and flicker (+ use the scene flash for the sky)
//   smokeColumn({size, color})        soft rising, growing, fading puffs (chimney, campfire, burnt house, potion)
//   trail(getPos, {color, len})       glowing ribbon following a moving point (wand tip, shooting star, fairy)
import * as THREE from 'three';
import { canvasTex, rng } from './world_kit.js';

const hash = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
let _glow; const glowTex = () => _glow || (_glow = canvasTex(128, 128, (c, w, h) => { const g = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); }));
let _flame; const flameTex = () => _flame || (_flame = canvasTex(64, 128, (c, w, h) => { const g = c.createLinearGradient(0, h, 0, 0); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.9)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(w / 2, 0); c.bezierCurveTo(w * 0.95, h * 0.45, w, h * 0.8, w / 2, h); c.bezierCurveTo(0, h * 0.8, w * 0.05, h * 0.45, w / 2, 0); c.fill(); }));
let _puff; const puffTex = () => _puff || (_puff = canvasTex(128, 128, (c, w, h) => { const r = rng(4); for (let i = 0; i < 14; i++) { const x = w * (0.3 + r() * 0.4), y = h * (0.3 + r() * 0.4), rr = w * (0.15 + r() * 0.15); const g = c.createRadialGradient(x, y, 0, x, y, rr); g.addColorStop(0, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); } }));
const sprite = (tex, color, add = true, opacity = 1) => new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color, transparent: true, opacity, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending }));
const finish = g => { g.traverse(c => { c.userData.noBlock = true; if (c.isSprite || c.isPoints) c.frustumCulled = false; }); return g; };
function points(n, color, size, add = true) { const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending })); p.frustumCulled = false; return p; }

// ---------------- FIRE ----------------
export function fire(o = {}) { const S = o.size ?? 1, g = new THREE.Group(), cols = o.colors ?? [0xff3a08, 0xff7a10, 0xffc030, 0xfff0a0];
  const tongues = []; for (let i = 0; i < 9; i++) { const sp = sprite(flameTex(), cols[i % 4]); const a = i / 9 * Math.PI * 2, r = (i % 3) * 0.12 * S; sp.userData.base = [Math.cos(a) * r, Math.sin(a) * r, 0.5 + (2 - (i % 3)) * 0.25, i]; g.add(sp); tongues.push(sp); }
  const core = sprite(glowTex(), 0xffe080); core.scale.setScalar(1.6 * S); core.position.y = 0.35 * S; g.add(core);
  const N = 40, emb = points(N, 0xffa040, 0.06 * S); g.add(emb);
  const light = new THREE.PointLight(0xff8a30, 0, 10 * S, 1.6); light.position.y = 0.8 * S; g.add(light);
  g.userData.update = t => { const on = o.t0 == null || t >= o.t0, grow = o.t0 == null ? 1 : Math.min(1, (t - o.t0) / 0.6); g.visible = on; if (!on) return;
    tongues.forEach(sp => { const [x, z, h, i] = sp.userData.base; const f = 0.75 + 0.25 * Math.sin(t * (9 + i) + i * 2) + 0.12 * Math.sin(t * 23 + i * 5); sp.scale.set(0.55 * S * f * grow, h * 1.6 * S * f * grow, 1); sp.position.set(x + Math.sin(t * 3 + i) * 0.05 * S, h * 0.7 * S * f * grow, z); sp.material.opacity = 0.75; });
    const p = emb.geometry.attributes.position.array; for (let i = 0; i < N; i++) { const life = 1.6, u = ((t + hash(i) * life) % life) / life; p[i * 3] = (hash(i + 3) - 0.5) * 0.6 * S + Math.sin(t * 2 + i) * 0.15 * S * u; p[i * 3 + 1] = u * 2.4 * S; p[i * 3 + 2] = (hash(i + 7) - 0.5) * 0.6 * S; } emb.geometry.attributes.position.needsUpdate = true;
    light.intensity = (5 + Math.sin(t * 17) * 1.2 + Math.sin(t * 7.3) * 0.8) * S * grow; core.material.opacity = 0.6 + Math.sin(t * 13) * 0.1; };
  if (o.position) g.position.copy(o.position); return finish(g); }

// ---------------- EXPLOSION ----------------
export function explosion(o = {}) { const S = o.size ?? 1, t0 = o.t0 ?? 0, g = new THREE.Group();
  const flash = sprite(glowTex(), 0xffffff); g.add(flash); const ball = sprite(glowTex(), o.color ?? 0xff8a20); g.add(ball); const ball2 = sprite(glowTex(), 0xffd060); g.add(ball2);
  const smokes = Array.from({ length: 10 }, (_, i) => { const s = sprite(puffTex(), 0x2a2420, false, 0); s.userData.dir = new THREE.Vector3(hash(i) - 0.5, 0.6 + hash(i + 2), hash(i + 4) - 0.5).normalize(); g.add(s); return s; });
  const fireballs = Array.from({ length: 14 }, (_, i) => { const f = sprite(puffTex(), [0xffd060, 0xff8a20, 0xff5010][i % 3], true, 0); f.userData.dir = new THREE.Vector3(hash(i + 9) - 0.5, 0.3 + hash(i + 11) * 0.7, hash(i + 13) - 0.5).normalize(); g.add(f); return f; });
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.85, 1, 48), new THREE.MeshBasicMaterial({ color: 0xfff0c0, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); ring.rotation.x = -Math.PI / 2; g.add(ring);
  const N = 30, deb = points(N, 0x3a2a20, 0.18 * S, false); g.add(deb); const dv = Array.from({ length: N }, (_, i) => [(hash(i) - 0.5) * 10, 4 + hash(i + 1) * 8, (hash(i + 2) - 0.5) * 10]);
  const light = new THREE.PointLight(0xffa040, 0, 40 * S, 1.4); g.add(light);
  g.userData.update = t => { const d = t - t0; g.visible = d >= 0 && d < 5; if (!g.visible) return;
    flash.scale.setScalar(8 * S * Math.min(1, d / 0.05)); flash.material.opacity = Math.max(0, 1 - d / 0.18);
    const fb = Math.min(1, d / 0.35); ball.scale.setScalar(5 * S * (0.3 + fb)); ball.material.opacity = Math.max(0, 1 - d / 0.9); ball.position.y = d * 1.2 * S; ball2.scale.setScalar(3 * S * (0.3 + fb)); ball2.material.opacity = Math.max(0, 0.9 - d / 0.6); ball2.position.y = ball.position.y;
    fireballs.forEach((f, i) => { const u = Math.min(1, d / 0.5); f.position.copy(f.userData.dir).multiplyScalar(S * (0.3 + u * 2.2)); f.position.y += d * 1.5 * S; f.scale.setScalar(S * (1.2 + u * 2.6)); f.material.opacity = Math.max(0, 1 - d / 1.1) * 0.95; f.material.rotation = i + d; });
    smokes.forEach((s, i) => { const u = Math.max(0, d - 0.15); s.position.copy(s.userData.dir).multiplyScalar(S * (1.2 + u * 1.6)); s.position.y += u * 1.2 * S; s.scale.setScalar(S * (1.5 + u * 1.8)); s.material.opacity = Math.min(0.85, u * 3) * Math.max(0, 1 - u / 4.2); s.material.rotation = i + u * 0.3; });
    const rs = 1 + d * 18 * S; ring.scale.set(rs, rs, 1); ring.material.opacity = Math.max(0, 0.8 - d / 0.5);
    const p = deb.geometry.attributes.position.array; for (let i = 0; i < N; i++) { const [vx, vy, vz] = dv[i]; p[i * 3] = vx * d * S * 0.5; p[i * 3 + 1] = Math.max(0, (vy * d - 9.8 * d * d) * S * 0.5); p[i * 3 + 2] = vz * d * S * 0.5; } deb.geometry.attributes.position.needsUpdate = true;
    light.intensity = 80 * S * Math.max(0, 1 - d / 0.7); };
  if (o.position) g.position.copy(o.position); return finish(g); }

// ---------------- MAGIC BURST ----------------
export function magicBurst(o = {}) { const S = o.size ?? 1, t0 = o.t0 ?? 0, col = new THREE.Color(o.color ?? 0x9ad8ff), g = new THREE.Group();
  const star = sprite(glowTex(), col); g.add(star); const N = 80, sp = points(N, col, 0.09 * S); g.add(sp); const dirs = Array.from({ length: N }, (_, i) => { const a = hash(i) * Math.PI * 2, b = Math.acos(2 * hash(i + 1) - 1); return [Math.sin(b) * Math.cos(a), Math.cos(b), Math.sin(b) * Math.sin(a), 2 + hash(i + 2) * 3]; });
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 48), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending })); g.add(ring);
  const light = new THREE.PointLight(col, 0, 12 * S, 1.5); g.add(light);
  g.userData.update = (t, camera) => { const d = t - t0; g.visible = d >= 0 && d < 2.4; if (!g.visible) return; const e = 1 - Math.pow(1 - Math.min(1, d / 0.6), 3);
    star.scale.setScalar(S * (0.5 + 3 * Math.exp(-d * 4)) * (1 + 0.2 * Math.sin(t * 30))); star.material.opacity = Math.max(0, 1 - d / 1.2);
    const p = sp.geometry.attributes.position.array; for (let i = 0; i < N; i++) { const [x, y, z, sp2] = dirs[i]; const r = e * sp2 * 0.6 * S; p[i * 3] = x * r; p[i * 3 + 1] = y * r + d * 0.4 * S; p[i * 3 + 2] = z * r; } sp.geometry.attributes.position.needsUpdate = true; sp.material.opacity = Math.max(0, 1 - d / 2.2);
    const rs = S * (0.3 + e * 2.5); ring.scale.set(rs, rs, 1); ring.material.opacity = Math.max(0, 0.9 - d / 0.8); if (camera) ring.quaternion.copy(camera.quaternion); light.intensity = 25 * S * Math.max(0, 1 - d / 1.0); };
  if (o.position) g.position.copy(o.position); return finish(g); }

// ---------------- AURA ----------------
export function aura(o = {}) { const S = o.size ?? 1, col = new THREE.Color(o.color ?? 0xffd860), g = new THREE.Group();
  const shell = sprite(glowTex(), col); shell.scale.set(2.6 * S, 4.4 * S, 1); shell.position.y = 1.6 * S; g.add(shell); const N = 26, orb = points(N, col, 0.08 * S); g.add(orb);
  g.userData.update = t => { shell.material.opacity = 0.35 + Math.sin(t * 3) * 0.12; const p = orb.geometry.attributes.position.array;
    for (let i = 0; i < N; i++) { const a = t * (1 + hash(i)) + i * 0.7, r = (0.9 + hash(i + 3) * 0.4) * S; p[i * 3] = Math.cos(a) * r; p[i * 3 + 1] = ((t * 0.6 + hash(i + 5) * 3.4) % 3.4) * S; p[i * 3 + 2] = Math.sin(a) * r; } orb.geometry.attributes.position.needsUpdate = true; };
  if (o.position) g.position.copy(o.position); return finish(g); }

// ---------------- LIGHTNING ----------------
export function lightning(from, to, o = {}) { const t0 = o.t0 ?? 0, dur = o.dur ?? 0.35, g = new THREE.Group(), r = rng(o.seed ?? 9);
  const seg = (a, b, depth, list) => { if (depth === 0) { list.push([a, b]); return; } const m = a.clone().lerp(b, 0.5); const L = a.distanceTo(b); m.add(new THREE.Vector3((r() - 0.5) * L * 0.35, (r() - 0.5) * L * 0.15, (r() - 0.5) * L * 0.35)); seg(a, m, depth - 1, list); seg(m, b, depth - 1, list);
    if (depth >= 3 && r() < 0.4) { const br = m.clone().add(new THREE.Vector3((r() - 0.5) * L * 0.6, -L * 0.35, (r() - 0.5) * L * 0.6)); seg(m, br, depth - 2, list); } };
  const list = []; seg(from.clone(), to.clone(), 6, list);
  const core = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(list.flat()), new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0 })); g.add(core);
  const glows = list.filter((_, i) => i % 4 === 0).map(([a, b]) => { const s = sprite(glowTex(), 0x9ac8ff); s.position.copy(a).lerp(b, 0.5); s.scale.setScalar(a.distanceTo(b) * 3); g.add(s); return s; });
  const light = new THREE.PointLight(0xc8dcff, 0, 120, 1.2); light.position.copy(from).lerp(to, 0.3); g.add(light);
  g.userData.update = t => { const d = t - t0; const on = d >= 0 && d < dur; const fl = on ? (Math.sin(d * 90) > -0.3 ? 1 : 0.25) * (1 - d / dur) : 0; core.material.opacity = fl; glows.forEach(s => s.material.opacity = fl * 0.7); light.intensity = fl * 120; g.visible = on; };
  return finish(g); }

// ---------------- SMOKE COLUMN ----------------
export function smokeColumn(o = {}) { const S = o.size ?? 1, g = new THREE.Group(), n = o.count ?? 14, col = o.color ?? 0x6a6a70;
  const puffs = Array.from({ length: n }, () => { const s = sprite(puffTex(), col, false, 0.6); g.add(s); return s; });
  g.userData.update = t => puffs.forEach((s, i) => { const life = 4, u = ((t + i / n * life) % life) / life; s.position.set(Math.sin(t * 0.7 + i) * 0.3 * S * u + u * (o.wind ?? 0.6) * S, u * 5 * S, Math.cos(t * 0.5 + i) * 0.2 * S); s.scale.setScalar(S * (0.6 + u * 2.4)); s.material.opacity = 0.65 * Math.sin(u * Math.PI); s.material.rotation = i + u; });
  if (o.position) g.position.copy(o.position); return finish(g); }

// ---------------- TRAIL ----------------
export function trail(getPos, o = {}) { const len = o.len ?? 24, step = o.step ?? 0.025, col = new THREE.Color(o.color ?? 0xffe890), g = new THREE.Group();
  const dots = Array.from({ length: len }, (_, i) => { const s = sprite(glowTex(), col); g.add(s); return s; });
  g.userData.update = t => dots.forEach((s, i) => { const p = getPos(t - i * step); if (!p) { s.visible = false; return; } s.visible = true; s.position.copy(p); const k = 1 - i / len; s.scale.setScalar((o.size ?? 0.35) * k + 0.05); s.material.opacity = k * 0.9; });
  return finish(g); }
