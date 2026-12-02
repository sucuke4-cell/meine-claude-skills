// sleep1 — first video of the sleep channel: rainy A-frame attic at night, fireplace, sleeping cat (skill sleep-loop-studio).
// 3 golden rules: window rule (warm inside, rain + foggy forest outside) · ONE story anchor (sleeping cat on the bed) · zero people.
// Seamless loop: every motion is periodic in LOOP.L (loop_kit.js); camera locked; no text.
import * as THREE from 'three';
import { setupStage } from '../../shared/story_kit.js';
import { LOOP, ph, pnoise, flicker, dropPath, breathe } from '../../shared/loop_kit.js';
import { fireplace } from '../../shared/room_kit.js';
import { bed } from '../../shared/interior_kit.js';
import { beast } from '../../shared/creature_kit.js';
import { treePine } from '../../shared/world_kit.js';

LOOP.L = 24; const L = LOOP.L;
const stage = await setupStage({ vo: {}, duration: L }, { W: 1920, H: 1080, far: 120, vibrance: 0.15, contrast: 0.2, shadowSize: 8 });
const { scene, camera, composer, rig } = stage; if (stage.bloom) stage.bloom.strength = 0.35;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function tex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t; }
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, ...o });
function box(w, h, d, m, x, y, z, p = scene) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; p.add(b); return b; }

// ---------- materials ----------
const planks = tex(1024, 1024, (g, w, h) => { const r = rng(4); for (let i = 0; i < 16; i++) { const c = 70 + r() * 30; g.fillStyle = `rgb(${c + 40},${c + 18},${c - 6})`; g.fillRect(0, i * 64, w, 64);
  for (let k = 0; k < 40; k++) { g.strokeStyle = `rgba(40,22,10,${0.08 + r() * 0.12})`; g.beginPath(); const y = i * 64 + r() * 64; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + r() * 6 - 3, w * 0.6, y + r() * 6 - 3, w, y); g.stroke(); }
  g.fillStyle = 'rgba(20,10,4,.6)'; g.fillRect(0, i * 64, w, 2); g.fillRect(((i * 397) % 900), i * 64, 2, 64); } }, [3, 3]);
const woodM = M(0xffffff, { map: planks, roughness: 0.8 }), beamM = M(0x5a3a22, { map: planks, roughness: 0.75 }), dark = M(0x2a1c12);
const knit = tex(256, 256, (g, w, h) => { g.fillStyle = '#d8ccb4'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(120,100,80,.5)'; g.lineWidth = 3; for (let x = 0; x < w; x += 16) for (let y = 0; y < h; y += 12) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + 8, y + 10); g.lineTo(x + 16, y); g.stroke(); } }, [6, 6]);

// ---------- A-frame attic (width 10, ridge 6, back gable = big window at z -3) ----------
const HW = 5, KNEE = 0.6, RIDGE = 6.2, BZ = -3, FZ = 8;
const floor = new THREE.Mesh(new THREE.PlaneGeometry(2 * HW, FZ - BZ), woodM); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, (BZ + FZ) / 2); floor.receiveShadow = true; scene.add(floor);
const slope = Math.atan2(RIDGE - KNEE, HW), slopeLen = Math.hypot(HW, RIDGE - KNEE);
function quad(a, b, c, d, m, ru = 1, rv = 1) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([...a, ...b, ...c, ...a, ...c, ...d], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, ru, 0, ru, rv, 0, 0, ru, rv, 0, rv], 2)); g.computeVertexNormals(); const q = new THREE.Mesh(g, m); q.receiveShadow = true; scene.add(q); return q; }
for (const s of [-1, 1]) { quad([s * HW, KNEE, BZ], [s * HW, KNEE, FZ], [0, RIDGE, FZ], [0, RIDGE, BZ], M(0xffffff, { map: planks, side: THREE.DoubleSide, roughness: 0.85 }), 1, 1);
  const knee = new THREE.Mesh(new THREE.PlaneGeometry(FZ - BZ, KNEE), woodM); knee.rotation.y = -s * Math.PI / 2; knee.position.set(s * HW, KNEE / 2, (BZ + FZ) / 2); scene.add(knee);
  for (let z = BZ + 0.5; z < FZ; z += 1.6) { const r = box(0.14, slopeLen, 0.18, beamM, s * HW / 2 * 0.98, KNEE + (RIDGE - KNEE) / 2 - 0.05, z); r.rotation.z = s * (Math.PI / 2 - slope); } }   // rafters
// gable: frame + mullions + glass (triangle window)
const gx = y => HW * (1 - (y - KNEE) / (RIDGE - KNEE));   // half width of the gable at height y
box(2 * HW, KNEE, 0.3, woodM, 0, KNEE / 2, BZ);
for (const s of [-1, 1]) { const e = box(0.22, slopeLen, 0.3, beamM, s * HW / 2, KNEE + (RIDGE - KNEE) / 2, BZ); e.rotation.z = s * (Math.PI / 2 - slope); }
for (const x of [-2.6, -0.9, 0.9, 2.6]) { const top = KNEE + (RIDGE - KNEE) * (1 - Math.abs(x) / HW); box(0.12, top - KNEE, 0.16, beamM, x, (top + KNEE) / 2, BZ); }
for (const y of [2.3, 4.0]) { const w = 2 * gx(y); box(w, 0.12, 0.16, beamM, 0, y, BZ); }
box(0.26, 0.26, 7, beamM, 0, RIDGE - 0.12, (BZ + FZ) / 2 - 0.5);   // ridge beam
const glassShape = new THREE.Shape([new THREE.Vector2(-HW + 0.15, KNEE), new THREE.Vector2(HW - 0.15, KNEE), new THREE.Vector2(0, RIDGE - 0.15)]);
// glass = MeshBasicMaterial: a shiny physical glass mirrored the fire light as a glowing dot
const glass = new THREE.Mesh(new THREE.ShapeGeometry(glassShape), new THREE.MeshBasicMaterial({ color: 0x9ab0c0, transparent: true, opacity: 0.1, depthWrite: false }));
glass.position.z = BZ + 0.02; scene.add(glass);

// ---------- outside: misty night forest in the rain ----------
const backdrop = new THREE.Mesh(new THREE.PlaneGeometry(160, 60), new THREE.MeshBasicMaterial({ map: tex(512, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#243244'); gr.addColorStop(0.55, '#52667a'); gr.addColorStop(1, '#62788a'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }), fog: false }));
backdrop.position.set(0, 18, -70); scene.add(backdrop);
scene.fog = new THREE.Fog(0x5a6c7e, 10, 48);
const r0 = rng(11); for (let i = 0; i < 70; i++) { const z = -6 - r0() * 40, x = (r0() - 0.5) * (14 + (-z) * 1.4); const t = treePine(i + 3, 1.6 + r0() * 1.8); t.position.set(x, -0.5 - r0() * 1.5, z); scene.add(t); }
const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 120), M(0x1c2620)); ground.rotation.x = -Math.PI / 2; ground.position.set(0, -1.2, -50); scene.add(ground);
// rain outside: thin streaks, each falls n whole times per loop → seamless
const RN = 1400, rainGeo = new THREE.BufferGeometry(), rainPos = new Float32Array(RN * 6); rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
const rainM = new THREE.LineBasicMaterial({ color: 0xa8b8c8, transparent: true, opacity: 0.35, fog: true }); scene.add(new THREE.LineSegments(rainGeo, rainM));
const rr = rng(21), rainP = Array.from({ length: RN }, () => ({ x: (rr() - 0.5) * 18, z: -3.6 - rr() * 14, off: rr(), n: 24 + Math.floor(rr() * 10), top: 9 + rr() * 3 }));

// ---------- glass drops (static beads + sliding drops) ----------
const dropTex = tex(64, 64, (g) => { const gr = g.createRadialGradient(28, 26, 1, 32, 32, 30); gr.addColorStop(0, 'rgba(230,240,250,.55)'); gr.addColorStop(0.35, 'rgba(180,200,220,.3)'); gr.addColorStop(0.8, 'rgba(60,70,80,.35)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
const dropM = new THREE.SpriteMaterial({ map: dropTex, color: 0x9aa8b4, transparent: true, depthWrite: false, opacity: 0.75 });   // grey tint: white drops bloomed into glowing dots
const inGlass = (x, y) => y > KNEE + 0.1 && y < RIDGE - 0.3 && Math.abs(x) < gx(y) - 0.25;
const rb = rng(5); for (let i = 0; i < 900; i++) { const x = (rb() - 0.5) * 2 * HW, y = KNEE + rb() * (RIDGE - KNEE); if (!inGlass(x, y)) continue; const s = new THREE.Sprite(dropM); const k = 0.012 + rb() * 0.03; s.scale.set(k, k * 1.15, 1); s.position.set(x, y, BZ + 0.06); scene.add(s); }
const SLIDE = 60, sliders = Array.from({ length: SLIDE }, () => { const s = new THREE.Sprite(dropM.clone()); scene.add(s); const trail = new THREE.Sprite(dropM.clone()); trail.material.opacity = 0.25; scene.add(trail); return { s, trail }; });

// ---------- fireplace (left), bed + sleeping cat (centre-right) ----------
const fp = fireplace(); fp.scale.setScalar(0.85); fp.position.set(-3.0, 0, -0.6); fp.rotation.y = Math.PI / 2; scene.add(fp); if (fp.userData.fire) fp.userData.fire.visible = false; fp.traverse(o => { if (o.isSprite || o.isPoints || o.isLight) o.visible = false; });   // only our loop-safe fire
const flameTex = tex(64, 128, (g, w, h) => { const gr = g.createRadialGradient(32, 96, 2, 32, 80, 60); gr.addColorStop(0, 'rgba(255,250,210,1)'); gr.addColorStop(0.25, 'rgba(255,190,80,.9)'); gr.addColorStop(0.6, 'rgba(230,90,20,.45)'); gr.addColorStop(1, 'rgba(120,20,0,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(32, 80, 26, 50, 0, 0, 7); g.fill(); });
const flames = Array.from({ length: 12 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); s.userData.i = i; scene.add(s); return s; });
const fireBase = fp.localToWorld(V(0, 0.36, 0.05)); scene.updateMatrixWorld(true); fp.localToWorld(fireBase.set(0, 0.36, 0.05));
const fireL = new THREE.PointLight(0xff9a40, 9, 9, 1.6); fireL.position.copy(fireBase).add(V(0.5, 0.35, 0)); fireL.castShadow = true; fireL.shadow.mapSize.set(1024, 1024); scene.add(fireL);
const ember = new THREE.PointLight(0xff5a10, 2, 2.5, 2); ember.position.copy(fireBase); scene.add(ember);
const b = bed(0x6a4a3a); b.position.set(1.0, 0, -0.9); b.scale.setScalar(1.05); scene.add(b);
const throwM = M(0xffffff, { map: knit, roughness: 1 }); { const geo = new THREE.BoxGeometry(1.86, 0.26, 2.0, 32, 4, 32); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); p.setY(i, y + Math.sin(x * 6 + z * 2) * 0.03 + Math.sin(z * 4.5 + 1) * 0.035 + (y > 0 ? 0.04 : 0)); if (y < 0) { p.setX(i, x * 1.04); p.setZ(i, z * 1.02); } } geo.computeVertexNormals();
  const th = new THREE.Mesh(geo, M(0xe8dcc8, { roughness: 1 })); th.position.set(1.0, 0.8, -0.35); th.castShadow = th.receiveShadow = true; scene.add(th);
  const th2 = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.06, 0.8, 24, 1, 8), throwM); th2.position.set(1.0, 0.97, 0.35); th2.rotation.z = 0.02; th.castShadow = th.receiveShadow = true; scene.add(th); }
for (const x of [0.65, 1.35]) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.32, 20, 12), M(0xe8e0d4, { roughness: 1 })); p.scale.set(1.0, 0.4, 0.55); p.position.set(x, 0.95, -2.05); p.castShadow = true; scene.add(p); }
const cat = beast({ kind: 'cat', color: 0xd89a5a, seed: 4 }); cat.scale.setScalar(0.75); cat.position.set(1.15, 0.95, 0.15); cat.rotation.y = -0.9; scene.add(cat);
cat.userData.update(0, null, null, 0, 'loaf', 1); const catBody = cat.userData.body, catBodyY = catBody.position.y;
// rug + small side table (no second anchor object: nothing on it moves)
const rug = new THREE.Mesh(new THREE.CircleGeometry(1.5, 48), M(0xffffff, { map: tex(256, 256, (g, w, h) => { for (let r = 128; r > 0; r -= 14) { g.fillStyle = r % 28 ? '#6a4a36' : '#a88a64'; g.beginPath(); g.arc(128, 128, r, 0, 7); g.fill(); } }), roughness: 1 }));
rug.rotation.x = -Math.PI / 2; rug.scale.set(1.3, 0.9, 1); rug.position.set(-1.2, 0.01, 0.9); rug.receiveShadow = true; scene.add(rug);
box(0.5, 0.55, 0.45, beamM, 2.3, 0.27, -1.6);
// warm bedside lamp (static — warmth inside, not a second moving anchor)
{ const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.2, 0.26, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0xffe0b0, emissive: 0xffb060, emissiveIntensity: 1.4, side: THREE.DoubleSide })); shade.position.set(2.3, 0.95, -1.6); scene.add(shade);
  box(0.03, 0.3, 0.03, dark, 2.3, 0.7, -1.6); const lamp = new THREE.PointLight(0xffb870, 3.2, 6, 1.5); lamp.position.set(2.3, 0.95, -1.5); lamp.castShadow = true; scene.add(lamp); }

// ---------- light: cold window light + warm fire, dark room ----------
rig.keySide = 1; const moodNight = { key: 0x8aa0c8, keyI: 0.5, fill: 0x3a4a6a, fillI: 0.25, rim: 0x9ab0d8, rimI: 0.8, hemiSky: 0x3a4658, hemiGround: 0x1a120c, hemiI: 0.35, edge: 0x9ab0d8, edgeI: 0.3 };
const winL = new THREE.SpotLight(0x8aa4c8, 7, 14, 0.9, 0.8, 1.2); winL.position.set(0, 4.5, -5); winL.target.position.set(0.6, 0, 1); scene.add(winL, winL.target);

camera.fov = 50; camera.near = 0.05; camera.updateProjectionMatrix();
window.renderAt = (t) => { if (window.DBG) flames.forEach(f => f.visible = false);
  const u = ph(t);
  // rain outside
  for (let i = 0; i < RN; i++) { const p = rainP[i], f = (u * p.n + p.off) % 1, y = p.top - f * 13; rainPos.set([p.x, y, p.z, p.x + 0.02, y - 0.55, p.z], i * 6); } rainGeo.attributes.position.needsUpdate = true;
  // sliding drops on the glass
  sliders.forEach((d, k) => { const q = dropPath(t, k, 1 + (k % 2)); const x = (q.x - 0.5) * 2 * (HW - 0.6), y = KNEE + 0.2 + q.y * (RIDGE - KNEE - 0.8);
    const ok = inGlass(x, y); d.s.visible = d.trail.visible = ok; if (!ok) return; d.s.position.set(x, y, BZ + 0.07); const k2 = 0.03 + (k % 5) * 0.006; d.s.scale.set(k2, k2 * 1.4, 1); d.s.material.opacity = 0.85 * q.a;
    d.trail.position.set(x, y + 0.08, BZ + 0.065); d.trail.scale.set(k2 * 0.5, 0.18, 1); d.trail.material.opacity = 0.22 * q.a; });
  // fire: flame sprites + flickering lights (loop-safe)
  const fl = flicker(t, 3); fireL.intensity = 9 * fl; ember.intensity = 2 * flicker(t, 8);
  flames.forEach(s => { const i = s.userData.i, n = pnoise(t, 10 + i, 5 + i, 3); const hgt = 0.42 + 0.14 * n + (i % 3 === 1 ? 0.14 : 0);
    s.position.copy(fireBase).add(V(0.02, hgt * 0.5, ((i % 5) - 2) * 0.1 * 0.85)); s.scale.set(0.26 + 0.06 * pnoise(t, 30 + i, 7, 2), hgt, 1); s.material.opacity = 0.75 + 0.25 * pnoise(t, 50 + i, 9, 2); });
  // the cat breathes (6 slow breaths per loop)
  const br = breathe(t, 6); catBody.scale.set(1 + br * 0.03, 1 + br * 0.045, 1); catBody.position.y = catBodyY + br * 0.004;
  // camera locked (tiny loop-safe drift would break nothing, but sleep videos stay still)
  camera.position.set(0.45, 1.45, 4.7); camera.lookAt(0.0, 1.55, -2.5);
  rig.update(camera, V(0, 1, 0), moodNight);
  composer.render();
};
window.__scene = scene; window.__THREE = THREE; window.__cam = camera; window.DURATION = L; window.READY = true;
