// penguin1 "In This Town, Every Penguin Has a Job… Except Ozzie" — trend batch 2026-12-04 (Nihilist Penguin, own story). humor: a bit.
// Locations: Iceholm (x 0): ice town by the sea, igloo offices, the belly-slide commute lane, an ice-floe meeting; the mountains to the north
//   (z -120) · the fish office inside a big igloo (x 2600) · the white plain / storm walk (x 5200) · the silent valley with the northern lights (x 7800).
// Skill pass (MANDATORY): background → horizonRing mountains + big near peaks + ocean (big-worlds, living-water); sky → day sky, nightSky,
//   NEW aurora() in sky_kit (mood-skies); life → snowfall / blizzard with wind, drifting ice floes, sliding commuters (living-worlds);
//   creatures → NEW penguin_kit (round body, white belly, lids for the deadpan, hinged beak for talking, flippers, feet) (creature-craft);
//   interiors → igloo office with desks, stamps, fish crates (interiors); comedy (a bit) → the commuter pile-up, the scarf landing on his head;
//   lens → DOF + footprints in the snow (cinematic-lens); cuts → whip/zoomBlur/dip (cuts-and-camera); end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, nightSky, aurora } from '../../shared/sky_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { motes, updateAll } from '../../shared/life_kit.js';
import { ocean } from '../../shared/water_kit.js';
import { penguin } from '../../shared/penguin_kit.js';
import { visMouth } from '../../shared/pet_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { addLens, footprints } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { useCanvas } from '../../shared/impact_fx.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const VIS = await (await fetch('./visemes.json')).json().catch(() => null);
const stage = await setupStage(TL, { far: 5000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const daySky = makeSky(0x7ab0e8, 0xeaf2fa, 3500), nightBg = makeSky(0x050a1c, 0x1a2448, 3500), dawnSky = makeSky(0x6a7ac8, 0xffc8b0, 3500); scene.add(daySky, nightBg, dawnSky); stage.sky = daySky;
const clouds = cloudField(10, 1100, 160, 12); scene.add(clouds); const ns = nightSky({ seed: 61, moonAz: 0.6, moonEl: 0.5, moonSize: 1.1 }); scene.add(ns);
scene.fog = new THREE.Fog(0xdce8f4, 90, 900);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const snowTex = txt(512, 512, (c, W, H) => { c.fillStyle = '#eef4fb'; c.fillRect(0, 0, W, H); for (let i = 0; i < 9000; i++) { const a = hash(i), b = hash(i * 3 + 1), k = hash(i * 7 + 2); c.fillStyle = k < 0.5 ? `rgba(140,170,210,${0.05 + k * 0.08})` : `rgba(255,255,255,${0.3 + k * 0.4})`; c.fillRect(a * W, b * H, 1 + k * 3, 1 + k * 2); } });
snowTex.wrapS = snowTex.wrapT = THREE.RepeatWrapping; snowTex.repeat.set(30, 30);
const snowM = new THREE.MeshStandardMaterial({ color: 0xc4d0e0, roughness: 0.95, map: snowTex });
const ground = (x, z, w, d) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), snowM); m.rotation.x = -Math.PI / 2; m.position.set(x, 0.01, z); m.receiveShadow = true; m.name = 'ok:snow'; scene.add(m); return m; };
const peaks = (cx, cz, n, seed, spread = 260, h0 = 60) => { const g = new THREE.Group(); const rock = mat(0x6a7488, { roughness: 1 }), cap = mat(0xf4f8fc, { roughness: 0.9 });
  for (let i = 0; i < n; i++) { const h = h0 + hash(i + seed) * h0 * 1.4, r = h * (0.55 + hash(i * 3 + seed) * 0.3); const x = cx + (i / (n - 1) - 0.5) * spread + (hash(i * 7 + seed) - 0.5) * 30, z = cz - hash(i * 5 + seed) * 40;
    const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7), rock); m.position.set(x, h / 2 - 2, z); m.rotation.y = hash(i) * 3; g.add(m); const c = new THREE.Mesh(new THREE.ConeGeometry(r * 0.52, h * 0.52, 7), cap); c.position.set(x, h - h * 0.26 - 1.6, z); c.rotation.y = m.rotation.y; g.add(c); } scene.add(g); return g; };
function fallField(count, w, h, color, size, speed) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.9, depthWrite: false }));
  p.userData.update = (t, wind = 0) => { for (let i = 0; i < count; i++) { const a = hash(i + 1), b = hash(i * 3 + 2), c = hash(i * 7 + 5); const y = ((b * h - t * speed * (0.7 + c * 0.6)) % h + h) % h;
    pos[i * 3] = (((a * w + wind * t * (0.8 + c)) % w) + w) % w - w / 2 + Math.sin(t * 1.3 + i) * 0.2; pos[i * 3 + 1] = y; pos[i * 3 + 2] = (c - 0.5) * w; } geo.attributes.position.needsUpdate = true; };
  p.frustumCulled = false; p.userData.noBlock = true; p.userData.noGuard = true; scene.add(p); return p; }
// ================= ICEHOLM (x 0) =================
ground(0, -40, 260, 200);
const sea = ocean({ size: 700, seed: 3 }); sea.position.set(0, -0.35, 220); scene.add(sea);
peaks(0, -150, 9, 4, 420, 55); scene.add(horizonRing({ center: v3(0, 0, -40), radius: 420, kind: 'mountains', color: 0x8a98b0, fogColor: 0xdce8f4, seed: 6 }));
const iceM = new THREE.MeshStandardMaterial({ color: 0xcfe6f6, roughness: 0.25, metalness: 0.05 });
const iglooTex = txt(512, 256, (g, W, H) => { g.fillStyle = '#e8f2fa'; g.fillRect(0, 0, W, H); g.strokeStyle = 'rgba(120,150,190,0.55)'; g.lineWidth = 3; for (let r = 0; r < 8; r++) { const y = r * H / 8; g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); for (let c = 0; c < 12; c++) { const x = c * W / 12 + (r % 2) * W / 24; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + H / 8); g.stroke(); } } });
const iglooM = new THREE.MeshStandardMaterial({ map: iglooTex, roughness: 0.6 });
function igloo(x, z, r, sign, ry = 0) { const g = new THREE.Group(); const d = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), iglooM); d.castShadow = true; d.receiveShadow = true; g.add(d);
  const tun = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.32, r * 0.32, r * 0.7, 16, 1, true, -Math.PI / 2, Math.PI), iglooM); tun.material = iglooM.clone(); tun.material.side = THREE.DoubleSide; tun.rotation.x = Math.PI / 2; tun.position.set(0, 0, r * 0.95); g.add(tun);
  const door = new THREE.Mesh(new THREE.CircleGeometry(r * 0.27, 16, 0, Math.PI), new THREE.MeshBasicMaterial({ color: 0x1a2a3a })); door.position.set(0, 0.01, r * 1.29); g.add(door);
  if (sign) { const s = new THREE.Mesh(new THREE.PlaneGeometry(r * 1.2, r * 0.32), new THREE.MeshBasicMaterial({ map: txt(512, 136, (c, W, H) => { c.fillStyle = '#2a4a7a'; c.fillRect(0, 0, W, H); c.strokeStyle = '#f4d04a'; c.lineWidth = 8; c.strokeRect(6, 6, W - 12, H - 12); c.fillStyle = '#fff'; c.font = 'bold 64px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(sign, W / 2, H / 2 + 3); }) })); s.position.set(0, r * 0.62, r * 1.32); g.add(s); }
  g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g); return g; }
igloo(-14, -20, 6, 'FISH OFFICE'); igloo(8, -24, 5, 'ICE POLISH CO.'); igloo(22, -16, 4, null, -0.4); igloo(-28, -12, 4, null, 0.5); igloo(-4, -36, 5, 'MEETINGS'); igloo(30, -34, 5, null); igloo(-36, -32, 5, null, 0.3);
const lane = new THREE.Mesh(new THREE.PlaneGeometry(4, 200), iceM); lane.rotation.x = -Math.PI / 2; lane.position.set(2, 0.03, -10); lane.rotation.z = 0; scene.add(lane); lane.name = 'ok:lane';
const laneLines = [-1.9, 1.9].map(x => { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 200), mat(0x8ab0d8)); l.rotation.x = -Math.PI / 2; l.position.set(2 + x, 0.04, -10); scene.add(l); return l; });
const floes = []; for (let i = 0; i < 9; i++) { const f = new THREE.Mesh(new THREE.CylinderGeometry(2 + hash(i) * 3, 2.4 + hash(i) * 3, 0.6, 9), iceM); f.position.set(-40 + i * 11, -0.1, 30 + hash(i * 3) * 50); scene.add(f); floes.push(f); }
const meetFloe = new THREE.Mesh(new THREE.CylinderGeometry(3.4, 3.8, 0.7, 10), iceM); meetFloe.position.set(10, 0, 26); scene.add(meetFloe);
const chart = new THREE.Group(); { const b = rbox(1.4, 1.0, 0.06, 0.02, mat(0xf4f4f4)); b.position.y = 1.4; chart.add(b); const leg = rbox(0.06, 1.0, 0.06, 0.01, mat(0x5a3a22)); leg.position.y = 0.5; chart.add(leg);
  const tx = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.9), new THREE.MeshBasicMaterial({ map: txt(260, 180, (g, W, H) => { g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.fillStyle = '#1a2a4a'; g.font = 'bold 22px Arial'; g.fillText('FISH Q4', 12, 26); g.strokeStyle = '#d83a3a'; g.lineWidth = 6; g.beginPath(); g.moveTo(20, 150); g.lineTo(80, 120); g.lineTo(140, 130); g.lineTo(230, 40); g.stroke(); g.fillStyle = '#3a6ad8'; for (let i = 0; i < 4; i++) g.fillRect(30 + i * 55, 165 - 20 - i * 18, 30, 20 + i * 18); }) })); tx.position.set(0, 1.4, 0.04); chart.add(tx); }
chart.position.set(10, 0.35, 24.4); scene.add(chart);
const polishBlock = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.2, 1.0), new THREE.MeshPhysicalMaterial({ color: 0xbfe4ff, roughness: 0.02, metalness: 0, clearcoat: 1, transparent: true, opacity: 0.85 })); polishBlock.position.set(8, 0.6, -16); scene.add(polishBlock);
const fishTex = txt(128, 64, (g, W, H) => { g.fillStyle = '#8aa8c8'; g.beginPath(); g.ellipse(52, 32, 46, 20, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(92, 32); g.lineTo(124, 10); g.lineTo(124, 54); g.fill(); g.fillStyle = '#1a1a2a'; g.beginPath(); g.arc(24, 28, 5, 0, 7); g.fill(); g.strokeStyle = '#c8dcf0'; g.lineWidth = 3; g.beginPath(); g.moveTo(40, 22); g.lineTo(72, 22); g.stroke(); });
const fishM = new THREE.MeshStandardMaterial({ map: fishTex, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.4 });
const fishPile = new THREE.Group(); for (let i = 0; i < 26; i++) { const f = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.25), fishM); f.position.set((hash(i) - 0.5) * 1.2, 0.1 + hash(i * 3) * 0.6 * (1 - Math.abs(hash(i) - 0.5)), (hash(i * 5) - 0.5) * 0.8); f.rotation.set(-Math.PI / 2 + (hash(i * 7) - 0.5), hash(i * 9) * 6, 0); fishPile.add(f); } fishPile.position.set(-10, 0, -11); scene.add(fishPile);
const town1 = fallField(1500, 60, 20, 0xffffff, 0.08, 0.6); const glint = motes(120, { x0: -20, x1: 20, y0: 0.2, y1: 3, z0: -30, z1: 10 }, 0xffffff, 0.04, 4); scene.add(glint);
const townLife = [town1, glint];
// ================= FISH OFFICE inside the big igloo (x 2600) =================
const OX = 2600; const dome = new THREE.Mesh(new THREE.SphereGeometry(14, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ map: iglooTex, side: THREE.BackSide, roughness: 0.7, color: 0xd8e8f8 })); dome.position.set(OX, 0, 0); scene.add(dome);
const oFloor = new THREE.Mesh(new THREE.CircleGeometry(14, 32), mat(0xb8cce0, { roughness: 0.35 })); oFloor.rotation.x = -Math.PI / 2; oFloor.position.set(OX, 0.02, 0); scene.add(oFloor);
const desks = []; for (let r = 0; r < 3; r++) for (let c = -2; c <= 2; c++) { const d = new THREE.Group(); const top = rbox(1.3, 0.08, 0.8, 0.02, iceM); top.position.y = 0.72; d.add(top); for (const s of [-1, 1]) { const l = rbox(0.1, 0.72, 0.7, 0.02, iceM); l.position.set(s * 0.58, 0.36, 0); d.add(l); }
  const st = new THREE.Group(); const hnd = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.18, 8), mat(0x8a5a32)); hnd.position.y = 0.14; st.add(hnd); const base = rbox(0.14, 0.06, 0.1, 0.01, mat(0x2a2a3a)); st.add(base); st.position.set(0.2, 0.78, 0.1); d.add(st); d.userData.stamp = st;
  const pile = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.2), fishM); pile.rotation.x = -Math.PI / 2; pile.position.set(-0.25, 0.77, 0.05); d.add(pile);
  d.position.set(OX + c * 2.6, 0, -4 + r * 3); scene.add(d); desks.push(d); }
const officeLights = [-4, 4].map(x => { const l = new THREE.PointLight(0xfff0d8, 10, 22, 1.4); l.position.set(OX + x, 8, 0); scene.add(l); return l; });
const officeLife = [motes(60, { x0: OX - 8, x1: OX + 8, y0: 0.5, y1: 6, z0: -6, z1: 6 }, 0xffffff, 0.035, 2)]; officeLife.forEach(o => scene.add(o));
// ================= THE WALK (x 5200): white plain, storm, night =================
const WX = 5200; ground(WX, 0, 400, 400); peaks(WX, -140, 7, 9, 360, 70);
const blizzard = fallField(3500, 50, 18, 0xffffff, 0.12, 3.5); blizzard.position.set(WX, 0, 0);
const prints = footprints(scene, Array.from({ length: 18 }, (_, i) => v3(WX + (i % 2 ? 0.12 : -0.12), 0, 6 - i * 0.55)), { color: 0x9ab0cc });
// ================= THE VALLEY (x 7800): silent, northern lights =================
const VX = 7800; ground(VX, 0, 500, 500); peaks(VX, -430, 11, 15, 900, 32);
const lake = new THREE.Mesh(new THREE.CircleGeometry(40, 40), new THREE.MeshStandardMaterial({ color: 0x1a3050, roughness: 0.05, metalness: 0.6 })); lake.rotation.x = -Math.PI / 2; lake.position.set(VX, 0.03, -60); scene.add(lake);
const ridge = new THREE.Mesh(new THREE.ConeGeometry(30, 14, 8), snowM); ridge.position.set(VX, -3, 22); ridge.scale.set(2.2, 1, 0.6); scene.add(ridge);
const lights = aurora({ center: v3(VX, 0, 0), radius: 230, height: 140, colors: [0x3affa0, 0x8a5aff], strength: 0.9 }); scene.add(lights);
const valleyLife = [motes(80, { x0: VX - 10, x1: VX + 10, y0: 0.5, y1: 5, z0: -10, z1: 6 }, 0xcfffe8, 0.04, 6), lights];
// ================= CAST =================
const P = (o) => { const p = penguin(o); p.add(contactShadow(0.9)); scene.add(p); return p; };
const ozzie = P({ seed: 1, scale: 1.0, tie: 0x3a6ad8, name: 'Ozzie' });
const boss = P({ seed: 2, scale: 1.3, tie: 0xd83a3a, glasses: true, name: 'Boss Pembrook' });
const mum = P({ seed: 3, scale: 0.95, scarf: 0xff6ab0, name: 'Mum' });
const coach = P({ seed: 4, scale: 1.1, hat: 'headband', hatColor: 0xff3a3a, name: 'Coach Blizz' });
const workers = Array.from({ length: 12 }, (_, i) => P({ seed: 10 + i, scale: 0.9 + hash(i) * 0.2, tie: [0xd83a3a, 0x3a8a5a, 0xe8b03a, 0x8a5ab0, 0x3a6ad8][i % 5], name: 'Worker ' + i }));
const flyScarf = new THREE.Group(); { const sm = mat(0xff6ab0, { roughness: 0.9 }); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.06, 8, 24), sm); ring.rotation.x = Math.PI / 2; flyScarf.add(ring); const e = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.4, 0.04), sm); e.position.set(0.15, -0.2, 0.2); flyScarf.add(e); } scene.add(flyScarf);
const ozScarf = new THREE.Group(); { const sm = mat(0xff6ab0, { roughness: 0.9 }); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.06, 8, 24), sm); ring.rotation.x = Math.PI / 2 - 0.1; ozScarf.add(ring); const e = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.32, 0.04), sm); e.position.set(0.12, -0.18, 0.26); e.rotation.z = 0.15; ozScarf.add(e); }
ozScarf.position.y = 0.84; ozzie.userData.bodyP.add(ozScarf);
const ALL = [ozzie, boss, mum, coach, ...workers];
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.3, teaser: 'Comment 🐧 if you would walk away too', cta: 'FOLLOW', share: 'Send this to a coworker 👀' });
const T = storyTools(stage, TL, {});
const HL = roleHL({ gold: /ozzie/i, key: /job|walk|mountains|nothing|silence/i, red: /stopped|meeting|dreams/i, green: /northern lights/i });
const CUTS = [['zoomBlur', vs('jobs') - 0.06], ['dip', vs('nine') - 0.15, { half: 0.2 }], ['whip', vs('stopped') - 0.08], ['whip', vs('meeting') - 0.08], ['whip', vs('scarf') - 0.08], ['whip', vs('dreams') - 0.08],
  ['dip', vs('storm') - 0.2, { half: 0.25 }], ['dip', vs('behind') - 0.2, { half: 0.25 }], ['dip', vs('nothing') - 0.5, { half: 0.4 }], ['dip', vs('next') - 0.25, { half: 0.3 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 430, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const place = (p, x, z, ry = 0, y = 0) => { p.visible = true; p.position.set(x, y, z); p.rotation.set(0, ry, 0); };
const hideAll = () => { ALL.forEach(a => { a.visible = false; }); flyScarf.visible = false; ozScarf.visible = false; };
const headOf = p => { p.updateMatrixWorld(true); return p.userData.headWorld(); };
const cu = (p, o = {}) => { const h = headOf(p), yaw = p.rotation.y + (o.dir ?? 0), d = (o.d ?? 2.6) * p.scale.x; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.05) * p.scale.x, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.3) * p.scale.x, 0)), fov: o.fov ?? 38, raw: true }; };
const talk = (k, t) => visMouth(VIS, VO, [k], t).open;
// Ozzie's route: the slide lane (scene 4), the turn (5), then north through town with everyone chasing (6-8)
window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', night = 0, inside = false, where = 'town', lo = { t, grain: 0.03, ca: 0.2 }, wind = 0, sky = 'day';
  const u = clamp((t - sc.start) / (sc.end - sc.start));
  switch (sc.id) {
    case 1: { workers.slice(0, 8).forEach((w, i) => { const z = -40 + ((t * 7 + i * 6.5) % 52); place(w, 2 + (i % 2 ? 0.8 : -0.8), z, 0, 0); w.userData.pose(t, { slide: 1 }); });
      C = { cam: v3(lerp(7, 5, u), lerp(3.0, 1.8, u), 14), look: v3(1.5, 0.6, 0), fov: 44, raw: true }; break; }
    case 2: { const k = (t - vs('jobs')) / VO.jobs.dur;
      if (k < 0.3) { place(workers[0], -10, -12.0, 0, 0); workers[0].userData.pose(t, { flapR: Math.abs(Math.sin(t * 6)) * 0.6, nod: Math.sin(t * 6) * 0.1, open: 0 }); place(workers[1], -11.3, -12.3, 0.4, 0); workers[1].userData.pose(t, { flapL: 0.4, lid: 0.3 });
        C = { cam: v3(-9.4, 1.6, -7.6), look: v3(-10.4, 0.6, -11.6), fov: 42, raw: true }; STICK('c1', '🐟 x 4,812', vs('jobs') + 0.2, { size: 70, y: 380 }); }
      else if (k < 0.58) { place(workers[2], 6.9, -15.6, Math.PI / 2 + 0.5, 0); workers[2].userData.pose(t, { flapL: 0.9 + Math.sin(t * 12) * 0.3, lean: -0.1 }); C = { cam: v3(8.2, 1.5, -12.2), look: v3(7.3, 0.8, -15.8), fov: 44, raw: true }; STICK('c2', '✨', vs('jobs') + VO.jobs.dur * 0.35, { size: 110, x: 380, y: 520 }); }
      else { [3, 4, 5].forEach((i, j) => { const a = -0.6 + j * 0.6; place(workers[i], 10 + Math.sin(a) * 1.6, 26 + Math.cos(a) * 1.6 - 0.4, a + Math.PI, 0.35); workers[i].userData.pose(t, { lid: 0.4, nod: j === 1 ? Math.sin(t * 2) * 0.1 : 0 }); });
        place(boss, 10, 24.0, 0, 0.35); boss.userData.pose(t, { flapR: 0.7, open: 0.3 * Math.abs(Math.sin(t * 9)) }); C = { cam: v3(14, 3.2, 33), look: v3(10, 1.1, 25), fov: 40, raw: true }; }
      break; }
    case 3: { where = 'office'; inside = true; desks.forEach((d, i) => { d.userData.stamp.position.y = 0.78 + Math.max(0, Math.sin(t * 7 + i)) * 0.15; });
      workers.slice(0, 10).forEach((w, i) => { if (i === 7) return; const d = desks[i + 2]; place(w, d.position.x, d.position.z - 0.75, 0, 0); w.userData.pose(t, { flapR: 0.25 + Math.max(0, Math.sin(t * 7 + i + 2)) * 0.25, lid: 0.3 }); });
      const d = desks[9]; place(ozzie, d.position.x, d.position.z - 0.75, 0, 0); ozzie.userData.pose(t, { flapR: 0.25 + Math.max(0, Math.sin(t * 3)) * 0.25, lid: 0.55 }); d.userData.stamp.position.y = 0.78 + Math.max(0, Math.sin(t * 3)) * 0.15;
      C = u < 0.45 ? { cam: v3(OX + 4, 3.2, 8.5), look: v3(OX, 0.9, 0), fov: 46, raw: true } : cu(ozzie, { dir: -0.55, d: 2.6, h: 0.2 }); if (u > 0.5) STICK('yrs', 'YEAR 9', vs('nine') + VO.nine.dur * 0.5, { size: 70, color: '#ffffff' }); break; }
    case 4: { // the commute: Ozzie slides, stops dead, the slider behind piles into him
      const stopT = vs('stopped') + 1.3, sl = t < stopT ? 1 : clamp(1 - (t - stopT) / 0.4); const oz = t < stopT ? -20 + (t - sc.start) * 6 : -20 + (stopT - sc.start) * 6;
      place(ozzie, 2, oz, 0, 0); ozzie.userData.pose(t, { slide: sl, lid: 0.5 });
      workers.slice(0, 4).forEach((w, i) => { const zz = oz - 3 - i * 2.6 + (t > stopT ? Math.min(t - stopT, 0.5) * 5 : 0); const crash = t > stopT + 0.35 + i * 0.12; place(w, 2 + (crash ? (i % 2 ? 0.5 : -0.5) * i * 0.4 : 0), crash ? oz - 0.9 - i * 0.75 : Math.min(zz, oz - 0.9 - i * 0.75), (crash ? (i - 1.5) * 0.5 : 0), crash ? Math.min(0.5, i * 0.18) : 0);
        w.userData.pose(t, { slide: 1, brow: crash ? -0.6 : 0, flapL: crash ? 0.8 : 0, flapR: crash ? 0.8 : 0 }); if (crash) w.rotation.z = (i % 2 ? 1 : -1) * 0.5; });
      C = { cam: v3(5.0, 1.5, oz + 5.0), look: v3(2, 0.6, oz - 1.2), fov: 44, raw: true }; if (t > stopT + 0.4) STICK('bonk', 'BONK', stopT + 0.4, { color: '#ff5a3a', size: 100, x: 650, y: 560 }); break; }
    case 5: { const oz = -20 + (vs('stopped') + 1.3 - TL.scenes[3].start) * 6; place(ozzie, 2, oz, E.inOut(clamp((t - vs('turned') - 0.3) / 1.4)) * Math.PI, 0);
      ozzie.userData.pose(t, { lid: 0.5, turnHead: -clamp((t - sc.start) / 0.9) * 0.9 * (1 - clamp((t - vs('turned') - 0.3) / 1.4)) });
      workers.slice(0, 4).forEach((w, i) => { place(w, 2 + (i % 2 ? 0.5 : -0.5) * i * 0.4, oz - 0.9 - i * 0.75, (i - 1.5) * 0.5, Math.min(0.5, i * 0.18)); w.rotation.z = (i % 2 ? 1 : -1) * 0.5; w.userData.pose(t, { slide: 1, brow: -0.4 }); });
      C = u < 0.5 ? cu(ozzie, { dir: 0.3, d: 2.4 }) : { cam: v3(2.6, 1.3, oz + 3.0), look: v3(1.6, 3, oz - 40), fov: 50, raw: true }; break; }
    case 6: case 7: case 8: { // Ozzie walks north (−z) through town; boss / mum / coach try to stop him
      const z0 = -6, oz = z0 - (t - TL.scenes[5].start) * 0.9; ozScarf.visible = t > vs('scarf') + 1.1; place(ozzie, -2, oz, Math.PI, 0); ozzie.userData.pose(t, { waddle: 1, lid: 0.55, speed: 6 }); ozScarf.visible = t > vs('scarf') + 1.1;
      if (sc.id === 6) { place(boss, -0.4, oz + 2.4, Math.PI + 0.5, 0); boss.userData.pose(t, { open: talk('meeting', t), brow: 1, flapR: 0.7 + Math.sin(t * 8) * 0.3, bob: 0.4 });
        C = t < vs('meeting') + 1.0 ? cu(boss, { dir: -0.3, d: 2.4 }) : { cam: v3(0.6, 1.5, oz - 4.6), look: v3(-1.4, 0.8, oz + 1.4), fov: 46, raw: true }; }
      if (sc.id === 7) { place(mum, -4.4, oz + 3.2, Math.PI - 0.6, 0); mum.userData.pose(t, { open: talk('scarf', t), brow: -0.5, flapR: t > vs('scarf') + 0.6 ? 1 : 0.3, bob: 0.2 });
        const fu = clamp((t - vs('scarf') - 0.6) / 0.5); if (fu > 0 && fu < 1) { flyScarf.visible = true; const h = headOf(ozzie); flyScarf.position.set(lerp(-4.2, h.x, fu), lerp(1.4, h.y + 0.1, fu) + Math.sin(fu * Math.PI) * 1.2, lerp(oz + 3, h.z, fu)); flyScarf.rotation.set(fu * 6, fu * 4, 0); }
        C = t < vs('scarf') + 0.6 ? cu(mum, { dir: 0.3, d: 2.4 }) : { cam: v3(-0.4, 1.6, oz - 4.4), look: v3(-2.8, 1.0, oz + 1.6), fov: 48, raw: true }; if (t > vs('scarf') + 1.15) STICK('fwmp', 'fwump', vs('scarf') + 1.15, { color: '#ff6ab0', size: 70, y: 380 }); }
      if (sc.id === 8) { place(coach, -0.8, oz - 0.6, Math.PI - 1.2, Math.abs(Math.sin(t * 9)) * 0.15); coach.userData.pose(t, { open: talk('dreams', t), brow: 0.6, flapL: 1, flapR: 1 + Math.sin(t * 10) * 0.2, bob: 1 });
        C = cu(coach, { dir: 0.2, d: 2.4, ly: -0.2 }); if (u > 0.6) C = { cam: v3(-2.2, 1.3, oz - 4.5), look: v3(-2, 0.8, oz), fov: 40, raw: true }; }
      break; }
    case 9: { where = 'walk'; const k = (t - vs('storm')) / VO.storm.dur; ozScarf.visible = true; place(ozzie, WX, 6 - (t - sc.start) * 0.5, Math.PI, 0); ozzie.userData.pose(t, { waddle: 1, lid: 0.55, lean: 0.15, speed: 5 });
      if (k < 0.36) { wind = 14; blizzard.visible = true; mood = 'storm'; C = { cam: v3(WX + 1.4, 1.1, ozzie.position.z - 2.8), look: v3(WX, 0.7, ozzie.position.z), fov: 44, raw: true }; }
      else if (k < 0.66) { night = 1; mood = 'night'; sky = 'night'; C = { cam: v3(WX - 4, 0.8, ozzie.position.z - 6), look: v3(WX, 2.6, ozzie.position.z + 2), fov: 54, raw: true }; }
      else { C = { cam: v3(WX + 0.5, 2.6, ozzie.position.z + 5), look: v3(WX, 0.6, ozzie.position.z - 1), fov: 44, raw: true }; }
      break; }
    case 10: { where = 'valley'; ozScarf.visible = true; sky = 'night'; night = 1; mood = 'night'; const oz = 26 - u * 3.2; place(ozzie, VX, oz, Math.PI, 3.6); ozzie.userData.pose(t, { waddle: u < 0.7 ? 1 : 0, lid: 0.4, speed: 5 });
      C = { cam: v3(VX + 0.8, 4.6 + u * 0.8, oz + 3.2 + u * 1.5), look: v3(VX, 4.0 - u * 1.5, oz - 20), fov: 50, raw: true }; break; }
    case 11: { where = 'valley'; ozScarf.visible = true; sky = 'night'; night = 1; mood = 'night'; const su = clamp((t - vs('nothing') - 1.2) / 1.0); place(ozzie, VX, 6, Math.PI, 0); ozzie.userData.pose(t, { sit: su, lid: lerp(0.4, 0.15, su), lookUp: su * 0.2 });
      C = u < 0.55 ? { cam: v3(VX + 0.6, 1.0, 8.6), look: v3(VX, 2.0, -20), fov: 52, raw: true } : cu(ozzie, { dir: 0.45, d: 2.7, h: 0.3, ly: -0.15 }); lo.dofFocus = 3; break; }
    case 12: { where = 'valley'; ozScarf.visible = true; sky = 'dawn'; mood = 'golden'; const n = t < vs('next') + 1.3 ? 2 : 10; place(ozzie, VX, 6, Math.PI, 0); ozzie.userData.pose(t, { sit: 1, lid: 0.15 });
      const crew = [boss, coach, mum, ...workers]; for (let i = 0; i < n - 1; i++) { const p = crew[i]; place(p, VX + (i % 2 ? 1 : -1) * (1.1 + Math.floor(i / 2) * 1.0), 6 + Math.floor(i / 2) * 0.35, Math.PI, 0); p.userData.pose(t, { sit: 1, lid: 0.2, lookUp: 0.3 }); }
      C = { cam: v3(VX, 1.6, 14 - u * 2), look: v3(VX, 0.9, 6), fov: 46, raw: true }; if (n === 2) STICK('two', '2', vs('next') + 0.3, { size: 120, color: '#ffffff' }); else STICK('ten', '10', vs('next') + 1.3, { size: 120, color: '#ffffff' }); break; }
    case 13: { where = 'valley'; ozScarf.visible = true; sky = 'night'; night = 1; mood = 'night'; place(ozzie, VX, 6, Math.PI, 0); ozzie.userData.pose(t, { sit: 1, lid: 0.15, lookUp: 0.5 });
      const crew = [boss, coach, mum, ...workers]; for (let i = 0; i < 12; i++) { const p = crew[i]; place(p, VX + (i % 2 ? 1 : -1) * (1.1 + Math.floor(i / 2) * 1.0), 6 + Math.floor(i / 2) * 0.35, Math.PI, 0); p.userData.pose(t, { sit: 1, lid: 0.2, lookUp: 0.5 }); }
      C = { cam: v3(VX, 2.2 + u * 1.5, 13 + u * 3), look: v3(VX, 4 + u * 4, -10), fov: 56, raw: true }; break; }
  }
  daySky.visible = sky === 'day'; nightBg.visible = sky === 'night'; dawnSky.visible = sky === 'dawn'; stage.sky = sky === 'night' ? nightBg : sky === 'dawn' ? dawnSky : daySky; ns.visible = sky === 'night'; if (ns.visible) ns.userData.update(t, camera); clouds.visible = sky !== 'night' && where !== 'office';
  dome.visible = where === 'office'; blizzard.visible = where === 'walk' && wind > 0; lights.visible = where === 'valley' && sky === 'night'; town1.visible = where === 'town';
  scene.fog.color.setHex(sky === 'night' ? 0x0a1228 : sky === 'dawn' ? 0xe8c0c0 : where === 'walk' && wind ? 0xc8d4e0 : 0xdce8f4); scene.fog.near = where === 'walk' && wind ? 4 : 90; scene.fog.far = where === 'walk' && wind ? 40 : (where === 'valley' ? 2000 : 900);
  if (where === 'town') { updateAll(townLife, t); sea.userData.update?.(t, {}); floes.forEach((f, i) => { f.position.y = -0.1 + Math.sin(t * 0.8 + i) * 0.05; }); }
  else if (where === 'office') updateAll(officeLife, t); else if (where === 'walk') { if (blizzard.visible) blizzard.userData.update(t, wind); } else updateAll(valleyLife, t);
  if (!C) C = { cam: v3(0, 4, 10), look: v3(0, 1, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); where = 'valley'; place(ozzie, VX, 6, Math.PI, 0); ozScarf.visible = true; ozzie.userData.pose(1, { sit: 1, lid: 0.15, lookUp: 0.5 }); C = { cam: v3(VX + 1.2, 1.2, 9), look: v3(VX, 2.6, -10), fov: 50, raw: true }; }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  snowM.color.setHex(night ? 0x7a88a8 : sky === 'dawn' ? 0xc8b8c0 : 0xc4d0e0);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night, HL, bloom: where === 'valley' ? 0.6 : 0.3, lift: night ? 1.0 : 0.82, liftGamma: night ? 0.92 : 1.0, camFill: night ? 6 : undefined }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
