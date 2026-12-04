// pink1 "In This Town, Christmas Trees Change Colour With Your Feelings… Mine Turned Pink" — trend batch 2026-12-04 (Pinksmas). humor: a bit.
// Locations: Holly Row, Lumenbrook at dusk/night (x 0): Lia's house (z -14, facing +z) and Noah's house straight across (z +16, facing -z),
//   every house with a big bay window and its mood tree · Lia's living room (x 2600).
// Skill pass (MANDATORY): background → makeWorld({snow}) + horizonRing + nightSky (big-worlds, mood-skies); life → snowfall, chimney smoke,
//   porch lights, twinkling tree bulbs, glitter motes (living-worlds); surfaces → snow texture (fine-details); interiors → buildRoom('living')
//   (interiors); people → body-motion + acting (lookAt, reactTo); objects → xmasTree (cones + bulbs + star + halo, object-craft), blanket,
//   spray can, wardrobe with light leaking through the cracks; comedy (a bit) → storytime-comedy (the hiding escalation, "NO!" flash);
//   cuts → whip/zoomBlur/dip (cuts-and-camera); cinematic-lens DOF on the final two-shot; end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, treePine, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { smoke, bunting, motes, windSway, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { streetLamp } from '../../shared/interior_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { talkBeats } from '../../shared/body_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { flashes, useCanvas } from '../../shared/impact_fx.js';
import { handPos } from '../../shared/hand_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const duskSky = makeSky(0x1a2450, 0x6a5a8a, 3000); scene.add(duskSky); stage.sky = duskSky;
const ns = nightSky({ seed: 52, moonAz: -0.6, moonEl: 0.45, moonSize: 1.3 }); scene.add(ns);
scene.fog = new THREE.Fog(0x4a4a6a, 60, 600);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const COL = { gold: new THREE.Color(0xffc23a), blue: new THREE.Color(0x3a8aff), red: new THREE.Color(0xff3a2a), pink: new THREE.Color(0xff4ab8) };
// ---------- the mood tree: stacked cones, bulbs that twinkle, a star, a halo sprite, a point light; setMood(colour, glow) ----------
const haloTex = txt(128, 128, (g, W) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,0.9)'); r.addColorStop(0.35, 'rgba(255,255,255,0.35)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
function xmasTree(seed = 1, s = 1) {
  const g = new THREE.Group(); const green = new THREE.MeshStandardMaterial({ color: 0x1f5a34, roughness: 0.85 }); g.userData.green = green;
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 0.35, 8), mat(0x5a3a20)); trunk.position.y = 0.17; g.add(trunk);
  const pot = rbox(0.5, 0.3, 0.5, 0.03, mat(0xb83a2a)); pot.position.y = 0.15; g.add(pot);
  [[0.75, 0.75, 0.55], [0.6, 0.65, 0.95], [0.45, 0.55, 1.3], [0.28, 0.45, 1.6]].forEach(([r, h, y]) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 14), green); c.position.y = y; c.castShadow = true; g.add(c); });
  const bulbM = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffc23a, emissiveIntensity: 2.2 }); g.userData.bulbM = bulbM;
  const bulbs = []; for (let i = 0; i < 46; i++) { const y = 0.4 + (i / 46) * 1.35, r = 0.72 * (1 - (y - 0.3) / 1.6) + 0.05, a = i * 2.4 + seed; const b = new THREE.Mesh(new THREE.SphereGeometry(0.035, 6, 5), bulbM); b.position.set(Math.cos(a) * r, y, Math.sin(a) * r); g.add(b); bulbs.push(b); }
  const ornM = [0xd83a3a, 0xf4f0e8, 0x3a6ad8, 0xe8c04a].map(c => new THREE.MeshStandardMaterial({ color: c, metalness: 0.5, roughness: 0.25 }));
  for (let i = 0; i < 14; i++) { const y = 0.45 + hash(i + seed) * 1.15, r = 0.7 * (1 - (y - 0.3) / 1.6) + 0.04, a = hash(i * 3 + seed) * 6.3; const o = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), ornM[i % 4]); o.position.set(Math.cos(a) * r, y, Math.sin(a) * r); g.add(o); }
  const starM = new THREE.MeshStandardMaterial({ color: 0xfff0a0, emissive: 0xffd23a, emissiveIntensity: 2.5 }); const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.12, 0), starM); star.position.y = 1.9; star.scale.set(1, 1.3, 0.5); g.add(star); g.userData.starM = starM;
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex, color: 0xffc23a, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false })); halo.scale.set(3.2, 3.6, 1); halo.position.y = 1.1; g.add(halo); g.userData.halo = halo;
  const L = new THREE.PointLight(0xffc23a, 4, 7, 1.6); L.position.set(0, 1.2, 0.6); g.add(L); g.userData.light = L;
  g.userData.setMood = (c, glow = 1, t = 0) => { bulbM.emissive.copy(c); bulbM.emissiveIntensity = 1.6 * glow + 0.4 * Math.sin(t * 5 + seed); starM.emissive.copy(c).lerp(new THREE.Color(0xffffff), 0.3); starM.emissiveIntensity = 2 * glow;
    halo.material.color.copy(c); halo.material.opacity = Math.min(1, 0.3 * glow); halo.scale.set(2.6 + glow * 0.8, 3 + glow * 0.9, 1); L.color.copy(c); L.intensity = 1.6 * glow; };
  g.scale.setScalar(s); return g;
}
// ================= HOLLY ROW (x 0) =================
const snowTex = txt(512, 512, (c, W, H) => { c.fillStyle = '#eef3fa'; c.fillRect(0, 0, W, H); for (let i = 0; i < 9000; i++) { const a = hash(i), b = hash(i * 3 + 1), k = hash(i * 7 + 2); c.fillStyle = k < 0.5 ? `rgba(150,170,205,${0.05 + k * 0.08})` : `rgba(255,255,255,${0.3 + k * 0.4})`; c.fillRect(a * W, b * H, 1 + k * 3, 1 + k * 2); } });
snowTex.wrapS = snowTex.wrapT = THREE.RepeatWrapping; snowTex.repeat.set(8, 8);
const town = makeWorld({ center: v3(0, 0, 0), radius: 170, style: 'town', seed: 77, snow: true, clear: [{ x: 0, z: 0, r: 40 }] }); scene.add(town.group); town.setNight?.(1);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 330, kind: 'forest', color: 0x1a2a3a, fogColor: 0x4a4a6a, seed: 5 }));
const ground = new THREE.Mesh(new THREE.PlaneGeometry(140, 120), new THREE.MeshStandardMaterial({ color: 0xd8e2f0, roughness: 0.95, map: snowTex })); ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0.02, 0); ground.receiveShadow = true; ground.name = 'ok:snow'; scene.add(ground);
const road = new THREE.Mesh(new THREE.PlaneGeometry(140, 7), mat(0x8a92a4, { roughness: 0.9 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.03, 1); road.name = 'ok:road'; scene.add(road);
// a house with a big lit bay window; the tree stands inside the bay (visible from the street)
const bayTrees = []; const winMats = [];
function moodHouse(x, z, face, wallColor, seed, people = []) {
  const root = new THREE.Group(); root.position.set(x, 0, z); root.rotation.y = face; scene.add(root);
  const h = building({ w: 9, h: 5.6, d: 7, wallColor, roofColor: 0xeef2f8, wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.7, doorSide: 1, chimney: true, seed }); root.add(h);
  h.traverse(o => { if (o.isMesh && o.material && o.material.emissive && o.material.emissiveIntensity > 0) { o.material = o.material.clone(); winMats.push(o.material); } });
  const bay = new THREE.Group(); bay.position.set(-1.6, 0, 3.5 + 0.02); root.add(bay);
  const inner = new THREE.MeshStandardMaterial({ color: 0xa88a6a, roughness: 0.9, side: THREE.DoubleSide });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 3.0), inner); back.position.set(0, 1.9, 0.02); bay.add(back);
  for (const sx of [-1, 1]) { const side = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 3.0), inner); side.rotation.y = Math.PI / 2; side.position.set(sx * 1.8, 1.9, 0.8); bay.add(side); }
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 1.6), mat(0x8a5a3a)); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0.42, 0.8); bay.add(floor);
  const sill = rbox(3.9, 0.4, 1.8, 0.04, mat(0xf4f0e8)); sill.position.set(0, 0.2, 0.8); bay.add(sill); const top = rbox(3.9, 0.3, 1.8, 0.04, mat(0xf4f0e8)); top.position.set(0, 3.55, 0.8); bay.add(top);
  const roofB = rbox(4.1, 0.12, 2.0, 0.03, mat(0xeef2f8)); roofB.position.set(0, 3.76, 0.85); bay.add(roofB);
  for (const px of [-1.85, 1.85]) { const m = rbox(0.1, 3.0, 0.1, 0.02, mat(0xf4f0e8)); m.position.set(px, 1.9, 1.62); bay.add(m); }
  const glass = null;   // no glass pane: a transparent physical pane reflected the sky and washed every bay shot white (pink1 stills)
  const curtM = mat(0xb84a4a); for (const sx of [-1, 1]) { const c = rbox(0.45, 2.9, 0.08, 0.02, curtM); c.position.set(sx * 1.55, 1.9, 0.2); bay.add(c); }
  const tree = xmasTree(seed, 1.05); tree.position.set(0.6, 0.42, 0.55); bay.add(tree); bayTrees.push(tree);
  const lamp = new THREE.PointLight(0xffd8a0, 0.8, 6, 1.8); lamp.position.set(-0.8, 2.8, 1.0); bay.add(lamp);
  return { root, bay, tree, glass };
}
const LIA = moodHouse(-4, -13, 0, 0x8ab0d8, 301), NOAH = moodHouse(-7.2, 15, Math.PI, 0xc8a07a, 302);   // bays exactly opposite (world x -5.6)
const NB = [moodHouse(-16, -13, 0, 0xf2d08a, 303), moodHouse(8, -13, 0, 0xd88a7a, 304), moodHouse(20, -13, 0, 0x9ad8a8, 305), moodHouse(-19, 15, Math.PI, 0xa8a0d8, 306), moodHouse(11, 15, Math.PI, 0xe0c0a0, 307)];
const neighbourMood = [COL.gold, COL.red, COL.blue, COL.gold, COL.blue];
const porchLights = [LIA, NOAH, ...NB].map((h, i) => { const p = new THREE.Vector3(); h.root.getWorldPosition(p); const f = h.root.rotation.y ? -1 : 1;
  const b = bunting(v3(p.x - 4.3, 5.4, p.z + f * 3.6), v3(p.x + 4.3, 5.4, p.z + f * 3.6), { count: 18, sag: 0.3, colors: [0xff3a3a, 0x3aff6a, 0xffd23a, 0x3aa0ff] });
  b.traverse(o => { if (o.isMesh && o.material) { o.material = o.material.clone(); o.material.emissive = o.material.color.clone(); o.material.emissiveIntensity = 1.2; } }); scene.add(b); windSway(b, i + 2, 0.12); return b; });
const lamps = [-10, 3, 16].map(x => { const l = streetLamp(); l.position.set(x, 0, -4.6); scene.add(l); return l; });
for (const [x, z, s] of [[-28, -8, 1], [28, -8, 2], [-26, 10, 3], [27, 9, 4], [0, -26, 5], [-10, 26, 6], [12, 27, 7]]) { const tr = treePine(s, 1.3); tr.position.set(x, 0, z); scene.add(tr); }
function fallField(count, w, h, color, size, speed) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.9, depthWrite: false }));
  p.userData.update = t => { for (let i = 0; i < count; i++) { const a = hash(i + 1), b = hash(i * 3 + 2), c = hash(i * 7 + 5); const y = ((b * h - t * speed * (0.7 + c * 0.6)) % h + h) % h;
    pos[i * 3] = (a - 0.5) * w + Math.sin(t * 1.3 + i) * 0.2; pos[i * 3 + 1] = y; pos[i * 3 + 2] = (c - 0.5) * w; } geo.attributes.position.needsUpdate = true; };
  p.frustumCulled = false; p.userData.noBlock = true; p.userData.noGuard = true; scene.add(p); return p; }
const snow = fallField(2400, 70, 24, 0xffffff, 0.11, 0.9);
const chimneys = [LIA, NOAH, ...NB].map(h => { const w = h.root.localToWorld(v3(-2.6, 7.0, -1.5)); const s = smoke(w, { height: 5 }); scene.add(s); return s; });
const glitter = motes(160, { x0: -20, x1: 20, y0: 0.3, y1: 5, z0: -12, z1: 14 }, 0xdfefff, 0.05, 5); scene.add(glitter);
const streetLife = [snow, ...chimneys, glitter, ...porchLights];
// ================= LIA'S LIVING ROOM (x 2600) =================
const RX = 2600; const R = buildRoom('living', { w: 12, d: 10, seed: 4 }); R.group.position.set(RX, 0, 0); scene.add(R.group);
const roomTree = xmasTree(7, 1.25); roomTree.position.set(RX + 2.8, 0, -3.2); scene.add(roomTree);
const sofa = new THREE.Group(); { const m = mat(0x5a7a9a); const b = rbox(3.2, 0.5, 1.1, 0.08, m); b.position.y = 0.45; sofa.add(b); const bk = rbox(3.2, 0.9, 0.3, 0.08, m); bk.position.set(0, 0.95, -0.45); sofa.add(bk); for (const s of [-1, 1]) { const a = rbox(0.3, 0.7, 1.1, 0.08, m); a.position.set(s * 1.6, 0.6, 0); sofa.add(a); } }
sofa.position.set(RX - 2, 0, -2.6); scene.add(sofa);
const wardrobe = new THREE.Group(); { const w = mat(0x8a5a3a); const body = rbox(2.0, 3.2, 1.0, 0.04, w); body.position.y = 1.6; wardrobe.add(body); }
const wDoorL = rbox(0.98, 3.0, 0.06, 0.02, mat(0x9a6a44)), wDoorR = wDoorL.clone(); wDoorL.position.set(-0.5, 1.6, 0.53); wDoorR.position.set(0.5, 1.6, 0.53); wardrobe.add(wDoorL, wDoorR);
const leakM = new THREE.MeshBasicMaterial({ color: 0xff4ab8, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
const leaks = [[0, 1.6, 0.04, 3.0], [0, 3.15, 2.0, 0.05], [0, 0.08, 2.0, 0.05]].map(([x, y, w, h]) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), leakM); p.position.set(x, y, 0.57); wardrobe.add(p); return p; });
const beams = new THREE.Mesh(new THREE.ConeGeometry(2.2, 5, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xff4ab8, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); beams.rotation.x = -Math.PI / 2; beams.position.set(0, 1.6, 3.0); wardrobe.add(beams);
wardrobe.position.set(RX - 4.6, 0, -3.6); scene.add(wardrobe); const wardLight = new THREE.PointLight(0xff4ab8, 0, 6, 1.6); wardLight.position.set(RX - 4.6, 1.6, -2.4); scene.add(wardLight);
const blanket = new THREE.Mesh(new THREE.ConeGeometry(1.15, 2.5, 16, 3), new THREE.MeshStandardMaterial({ color: 0x8a6ab0, roughness: 0.95, emissive: 0xff4ab8, emissiveIntensity: 0 })); blanket.position.set(RX + 2.8, 1.25, -3.2); scene.add(blanket);
const can = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.26, 10), mat(0x2a9a4a)); can.add(b); const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.05, 8), mat(0xf4f4f4)); cap.position.y = 0.15; can.add(cap); } scene.add(can);
const spray = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(80 * 3), 3)), new THREE.PointsMaterial({ color: 0x3ad86a, size: 0.05, transparent: true, opacity: 0.8 })); spray.frustumCulled = false; scene.add(spray);
const roomLife = [motes(80, { x0: RX - 5, x1: RX + 5, y0: 0.5, y1: 4, z0: -4, z1: 4 }, 0xffe0c0, 0.035, 3)]; roomLife.forEach(o => scene.add(o));
// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const lia = mk('Lia', { seed: 501, scale: 0.34, skin: 0xf2d0b0, shirt: 'puffer', color: 0xf4f0e8, sleeve: 0xf4f0e8, stripe: 0x2a8a5a, pants: 0x2a3a5a, hair: { style: 'long', color: 0x7a3a1a }, freckles: true, lashes: true, blush: true, face: {} });
const mia = mk('Mia', { seed: 502, scale: 0.25, skin: 0xf2d0b0, shirt: 'tee', color: 0xffd23a, sleeve: 0xffd23a, pants: 0xd83a6a, hair: { style: 'bob', color: 0x7a3a1a }, freckles: true, lashes: true, blush: true, face: {} });
const noah = mk('Noah', { seed: 503, scale: 0.35, skin: 0xc8946a, shirt: 'puffer', color: 0x3a6ad8, sleeve: 0x3a6ad8, pants: 0x2a2a3a, hair: { style: 'curly', color: 0x1a1008 }, glasses: 'round', face: {} });
const peck = mk('Mr. Peck', { seed: 504, scale: 0.4, skin: 0xf0d0b8, shirt: 'tee', color: 0xf4f0e8, sleeve: 0xf4f0e8, apron: 0xd83a3a, pants: 0x3a3a4a, hat: 'chef', mustache: true, face: {} });
const happyNb = mk('Gold neighbour', { seed: 505, scale: 0.38, skin: 0x8a5a3a, shirt: 'coat', color: 0x3ab07a, sleeve: 0x3ab07a, pants: 0x2a2a3a, hat: 'beanie', hatColor: 0xd83a3a, face: {} });
const sadNb = mk('Blue neighbour', { seed: 506, scale: 0.38, skin: 0xf2d0b0, shirt: 'coat', color: 0x6a6a7a, sleeve: 0x6a6a7a, pants: 0x2a2a3a, hair: { style: 'slick', color: 0x4a3a2a }, face: {} });
const crowd = [0, 1, 2, 3, 4].map(i => mk('Neighbour ' + i, { seed: 510 + i, scale: 0.3 + (i % 3) * 0.04, skin: [0xf2d0b0, 0xc8946a, 0x8a5a3a, 0xe0b890, 0xf0d0b8][i], shirt: 'puffer', color: [0xd83a3a, 0x3a8ad8, 0xffd23a, 0x3ab07a, 0x8a5ab0][i], sleeve: [0xd83a3a, 0x3a8ad8, 0xffd23a, 0x3ab07a, 0x8a5ab0][i], pants: 0x2a2a3a, hat: i % 2 ? 'beanie' : 'earmuffs', hatColor: 0xf4f0e8, face: {} }));
const tray = new THREE.Group(); { const t = rbox(0.6, 0.03, 0.4, 0.01, mat(0x9a9aa4, { metalness: 0.7 })); tray.add(t); for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.02, 10), mat(0x1a1210)); c.position.set(-0.2 + (i % 3) * 0.2, 0.025, -0.1 + Math.floor(i / 3) * 0.2); tray.add(c); } } scene.add(tray);
const traySmoke = smoke(v3(0, 0, 0), { height: 1.5 }); scene.add(traySmoke);
const ALL = [lia, mia, noah, peck, happyNb, sadNb, ...crowd];
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.3, teaser: 'Comment YOUR tree colour 🎄', cta: 'FOLLOW', share: 'Send this to your pink-tree person 💗' });
const T = storyTools(stage, TL, { L: [lia], M: [mia], D: [peck], O: [noah] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /lia|noah/i, key: /pink|love|tree/i, red: /red|hide|no!/i, green: /gold/i });
const CUTS = [['zoomBlur', vs('gold') - 0.06], ['whip', vs('red') - 0.08], ['zoomBlur', vs('oops') - 0.06], ['dip', vs('always') - 0.15, { half: 0.2 }], ['zoomBlur', vs('pink') - 0.06],
  ['whip', vs('love') - 0.08], ['whip', vs('street') - 0.08], ['whip', vs('hide') - 0.08], ['zoomBlur', vs('brighter') - 0.06], ['whip', vs('noah') - 0.08], ['flash', vs('no') + 0.05, { half: 0.12 }],
  ['dip', vs('across') - 0.2, { half: 0.25 }], ['zoomBlur', vs('too') - 0.06]];
const cut = cuts(stage.renderer.domElement, CUTS);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 430, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const hideAll = () => { ALL.forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); tray.visible = false; traySmoke.visible = false; can.visible = false; spray.visible = false; blanket.visible = false; };
const bayPos = (H, dx = 0, dz = 0) => { dx = dx === -0.6 || dx === -0.9 ? -0.95 : dx; return bayPosRaw(H, dx, dz); };
const bayPosRaw = (H, dx = 0, dz = 0) => H.bay.localToWorld(v3(dx, 0.42, 0.8 + dz));   // a spot inside a bay window (world)
const bayCam = (H, d = 6, y = 2.0, side = 0) => { const p = H.bay.localToWorld(v3(side, y, 1.6 + d)), l = H.bay.localToWorld(v3(0, 1.7, 0.6)); return { cam: p, look: l, fov: 40, raw: true }; };
const faceTo = (av, p) => { av.rotation.y = Math.atan2(p.x - av.position.x, p.z - av.position.z); };
let liaMood = COL.gold.clone(), liaGlow = 1;

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'night', night = 1, inside = false, where = 'street', shake = null, lo = { t, grain: 0.03, ca: 0.2 };
  // the mood of Lia's tree over time: gold → pink at "Pink?!" (snap), brighter while she hides it, a flash at "NO!", Noah's tree pink from the start
  const pinkU = clamp((t - (vs('pink') - 0.35)) / 0.25); const col = COL.gold.clone().lerp(COL.pink, pinkU);
  let glow = 1 + pinkU * 0.6 + clamp((t - vs('hide')) / 6) * 1.6 + (t > vs('no') && t < vs('no') + 0.8 ? 2.5 * (1 - (t - vs('no')) / 0.8) : 0);
  if (t > vs('always') + 1.4 && t < vs('pink') - 0.35) glow = 1 + Math.max(0, Math.sin((t - vs('always') - 1.4) * 22)) * 0.6;   // "Until Tuesday": a flicker
  NB.forEach((h, i) => h.tree.userData.setMood(neighbourMood[i], 1, t)); LIA.tree.userData.setMood(col, glow, t); roomTree.userData.setMood(col, glow, t);
  NOAH.tree.userData.setMood(t > vs('too') - 1.5 ? COL.pink : COL.blue, t > vs('too') - 1.5 ? 1.4 + clamp((t - vs('hi')) / 1.5) * 0.8 : 1, t);
  leakM.opacity = 0; beams.material.opacity = 0; wardLight.intensity = 0; wDoorL.rotation.y = 0; wDoorR.rotation.y = 0; roomTree.visible = true; roomTree.userData.green.color.setHex(0x1f5a34);
  switch (sc.id) {
    case 1: { const u = clamp((t - sc.start) / (sc.end - sc.start)); C = { cam: v3(lerp(-14, -6, E.inOut(u)), lerp(9, 4, E.inOut(u)), 10), look: v3(-4, 2.2, -10), fov: 50, raw: true }; break; }
    case 2: { if (t < vs('red') - 0.08) { const H = t < vs('gold') + 1.0 ? NB[0] : NB[2], av = t < vs('gold') + 1.0 ? happyNb : sadNb; av.visible = true; const p = bayPos(H, -0.9, 0.1); put(av, p.x, p.z, H.root.rotation.y, 0.42);
          act(av, av === happyNb ? 'beam' : 'sad', av === happyNb ? { armLz: -2.4, armRz: 0.3 } : { headX: 0.35, armLz: -0.1, armRz: 0.1 }, 0.4); C = bayCam(H, 5.5, 1.9); }
        else { const H = NB[1]; peck.visible = true; const p = bayPos(H, -0.9, 0.2); put(peck, p.x, p.z, H.root.rotation.y, 0.42); act(peck, t > vs('oops') ? 'grin' : 'surprise', mix({ armRx: -1.3, armLx: -1.3, elbowRx: -0.6, elbowLx: -0.6 }, talkBeats(t, VO.oops)), 0.4);
          peck.updateMatrixWorld(true); const hp = handPos(peck, 'R'); tray.visible = true; tray.position.set(hp.x - 0.15, hp.y + 0.05, hp.z + 0.1); traySmoke.visible = true; traySmoke.position.copy(tray.position); traySmoke.scale.setScalar(0.15);
          C = t < vs('oops') - 0.08 ? bayCam(H, 5.5, 1.9) : cuCam(peck, { dir: 0, d: 4.2, ly: -0.5 }); if (t > vs('oops')) STICK('crispy', 'CRISPY 🔥', vs('oops') + 0.5, { color: '#ff5a3a' }); }
      break; }
    case 3: case 4: case 5: case 7: case 8: case 9: { where = 'room'; inside = true; mood = 'golden'; night = 0;
      const tp = roomTree.position;
      if (sc.id === 3) { put(lia, RX + 1.0, -1.6, -0.6, 0); act(lia, t > vs('always') + 1.4 ? 'surprise' : 'beam', mix({ armRx: -1.6, armRz: 0.3, elbowRx: -0.4 }, talkBeats(t, VO.always)), 0.4);
        C = t < vs('always') + 1.4 ? { cam: v3(RX - 0.5, 2.2, 4.2), look: v3(RX + 2, 1.4, -2.6), fov: 46, raw: true } : { cam: v3(RX + 1.2, 1.9, 1.6), look: v3(RX + 2.6, 1.4, -3.0), fov: 40, raw: true }; }
      if (sc.id === 4) { put(lia, RX + 1.0, -1.4, -0.5, 0); act(lia, 'surprise', mix({ armLz: -0.6, armRz: 0.6, armRx: -0.4, armLx: -0.4 }, talkBeats(t, VO.pink)), 0.5);
        C = t < vs('pink') + 0.9 ? cuCam(lia, { dir: -0.2, d: 3.8, ly: -0.4 }) : { cam: v3(RX + 1.6, 1.8, 0.8), look: v3(RX + 2.8, 1.3, -3.2), fov: 42, raw: true };
        if (t > vs('pink') + 0.9) STICK('pinkS', 'PINK?!', vs('pink') + 0.9, { color: '#ff4ab8', size: 110 }); lo.dofFocus = 3; }
      if (sc.id === 5) { put(lia, RX + 1.0, -1.4, -0.5, 0); act(lia, 'worried', { armLz: -0.3, armRz: 0.3 }, 0.4); const mu = clamp((t - vs('means')) / 1.2);
        put(mia, RX - 2 + mu * 1.6, 1.2, 0.6, Math.abs(Math.sin(t * 9)) * 0.15 * (t > vs('love') ? 1 : 0)); act(mia, 'laugh', mix(t > vs('love') ? { armRx: -2.6, armRz: 0.2, armLz: -0.6 } : { legL: Math.sin(t * 9) * 0.5, legR: -Math.sin(t * 9) * 0.5 }, talkBeats(t, VO.love)), 0.5);
        C = t < vs('love') - 0.08 ? { cam: v3(RX - 0.2, 2.0, 3.4), look: v3(RX + 1.6, 1.3, -1.8), fov: 46, raw: true } : cuCam(mia, { dir: 0.3, d: 4.4, ly: -0.3 }); if (t > vs('love')) STICK('loove', 'LOOOVE 💗', vs('love') + 0.3, { color: '#ff4ab8', size: 96 }); }
      if (sc.id === 7) { const k = (t - sc.start) / (sc.end - sc.start);
        if (k < 0.5) { blanket.visible = true; roomTree.visible = false; blanket.material.emissiveIntensity = 0.25 + glow * 0.12; put(lia, RX + 1.4, -2.0, -0.9, 0); act(lia, 'scared', mix({ armRx: -2.2, armLx: -2.2 }, talkBeats(t, VO.hide)), 0.5); C = { cam: v3(RX + 0.2, 2.2, 2.4), look: v3(RX + 2.4, 1.3, -3), fov: 44, raw: true }; }
        else { put(lia, RX + 1.5, -1.9, -0.9, 0); act(lia, 'determined', { armRx: -1.4, armRz: 0.2 }, 0.4); lia.updateMatrixWorld(true); const hp = handPos(lia, 'R'); can.visible = true; can.position.copy(hp); can.rotation.z = -1.2; roomTree.userData.green.color.setHex(0x2ad85a);
          spray.visible = true; const sp = spray.geometry.attributes.position; for (let i = 0; i < 80; i++) { const f = ((t * 3 + hash(i)) % 1); sp.setXYZ(i, lerp(hp.x, tp.x, f) + (hash(i * 3) - 0.5) * f * 0.6, lerp(hp.y, tp.y + 1.2, f) + (hash(i * 5) - 0.5) * f * 0.6, lerp(hp.z, tp.z, f) + (hash(i * 7) - 0.5) * f * 0.3); } sp.needsUpdate = true;
          C = { cam: v3(RX + 0.2, 2.0, 1.8), look: v3(RX + 2.4, 1.3, -3), fov: 44, raw: true }; STICK('paint', 'PAINT IT GREEN', sc.start + (sc.end - sc.start) * 0.55, { color: '#3ad86a', size: 70 }); } }
      if (sc.id === 8) { roomTree.visible = false; leakM.opacity = clamp(0.5 + glow * 0.2, 0, 1); wardLight.intensity = 2 + glow * 2; beams.material.opacity = 0.05 + clamp((t - vs('brighter') - 0.8) / 1.5) * 0.18; wDoorL.rotation.y = Math.sin(t * 13) * 0.04; wDoorR.rotation.y = -Math.sin(t * 11) * 0.04;
        put(lia, RX - 3.0, -2.2, Math.PI * 0.75, 0); act(lia, 'scared', { armRx: -1.7, armLx: -1.7, bodyX: -0.2 }, 0.5); shake = v3(Math.sin(t * 40), 0, 0).multiplyScalar(0.01 * glow);
        C = { cam: v3(RX - 0.8, 2.0, 1.8), look: v3(RX - 4.0, 1.6, -3.2), fov: 48, raw: true }; }
      if (sc.id === 9) { roomTree.visible = true; put(lia, RX + 1.0, -1.4, -0.5, 0); put(mia, RX - 1.4, 1.8, 0.5, 0); act(mia, 'sideeye', mix({ armRx: -0.6 }, talkBeats(t, VO.noah)), 0.4); act(lia, t > vs('no') ? 'angry' : 'surprise', mix({ armLz: -0.9, armRz: 0.9 }, talkBeats(t, VO.no)), 0.5);
        C = t < vs('no') - 0.08 ? { cam: v3(RX - 0.2, 1.3, 4.8), look: v3(RX - 1.4, 0.95, 1.8), fov: 40, raw: true } : { cam: v3(RX - 0.4, 1.9, 2.4), look: v3(RX + 1.8, 1.4, -2.4), fov: 48, raw: true }; if (t > vs('no')) { STICK('noS', 'NO!', vs('no'), { color: '#ff3a3a', size: 120 }); shake = v3(Math.sin(t * 50), Math.cos(t * 43), 0).multiplyScalar(0.03); } }
      break; }
    case 6: { // the whole street sees the pink window
      crowd.forEach((c, i) => { put(c, -8 + i * 2.2, -2.5 + (i % 2) * 0.8, Math.PI + (i - 2) * 0.12, 0); act(c, ['surprise', 'laugh', 'smug', 'surprise', 'beam'][i], i % 2 ? { armRx: -2.4, armRz: 0.1 } : { armLz: -0.4, armRz: 0.4 }, 0.4); });
      const u = clamp((t - sc.start) / (sc.end - sc.start)); C = { cam: v3(lerp(-2, 2, u), 3.0, 9), look: v3(-4, 2.2, -11), fov: 48, raw: true }; STICK('see', '👀', vs('street') + 0.6, { size: 120, x: 760, y: 360 }); break; }
    case 10: { // Lia in her bay window, looking across the street (over her shoulder)
      const p = bayPos(LIA, -0.6, 0.2); put(lia, p.x, p.z, 0, 0.42); act(lia, 'sad', { headX: -0.05 }, 0.3); const u = clamp((t - sc.start) / (sc.end - sc.start));
      C = u < 0.45 ? bayCam(LIA, 5.0, 2.0, -0.6) : { cam: LIA.bay.localToWorld(v3(-0.15, 2.45, 0.3)), look: NOAH.bay.localToWorld(v3(0, 1.6, 0.8)), fov: lerp(46, 30, E.inOut(clamp((u - 0.45) / 0.55))), raw: true }; break; }
    case 11: { const pN = bayPos(NOAH, -0.6, 0.2); put(noah, pN.x, pN.z, Math.PI, 0.42); act(noah, 'worried', mix(t > vs('hi') ? { armRx: -2.7, armRz: 0.3 + Math.sin(t * 9) * 0.25 } : { armLz: -0.2, armRz: 0.2 }, talkBeats(t, VO.hi)), 0.4);
      const pL = bayPos(LIA, -0.6, 0.2); put(lia, pL.x, pL.z, 0, 0.42); act(lia, 'beam', t > vs('hi') + 0.5 ? { armRx: -2.7, armRz: 0.3 + Math.sin(t * 8) * 0.25 } : {}, 0.4);
      C = t < vs('hi') - 0.08 ? bayCam(NOAH, 5.2, 2.0, 0.4) : cuCam(noah, { dir: 0, d: 4.4, ly: -0.4 }); if (t > vs('hi') + 0.6) C = { cam: NOAH.bay.localToWorld(v3(-1.55, 2.3, 0.2)), look: LIA.bay.localToWorld(v3(-0.6, 1.5, 0.8)), fov: 30, raw: true }; break; }
    case 12: { const pN = bayPos(NOAH, -0.6, 0.2); put(noah, pN.x, pN.z, Math.PI, 0.42); act(noah, 'beam', { armRx: -2.7, armRz: 0.3 + Math.sin(t * 9) * 0.25 }, 0.4);
      const pL = bayPos(LIA, -0.6, 0.2); put(lia, pL.x, pL.z, 0, 0.42); act(lia, 'beam', { armRx: -2.7, armRz: 0.3 + Math.sin(t * 8) * 0.25 }, 0.4);
      const u = clamp((t - sc.start) / (sc.end - sc.start)); C = { cam: LIA.bay.localToWorld(v3(-0.15, lerp(2.45, 3.2, E.inOut(u)), lerp(0.3, -0.0, u))), look: NOAH.bay.localToWorld(v3(-0.6, 0.2, 0.8)), fov: lerp(30, 40, E.inOut(u)), raw: true }; lo.dofFocus = 22; break; }
  }
  const out = where === 'street'; ns.visible = out; duskSky.visible = out; if (out) ns.userData.update(t, camera);
  if (out) updateAll(streetLife, t); else updateAll(roomLife, t);
  flashes(t, [vs('no') + 0.05]);
  if (!C) C = { cam: v3(0, 4, 10), look: v3(-4, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); where = 'room'; LIA.tree.userData.setMood(COL.pink, 2, 1); roomTree.userData.setMood(COL.pink, 2, 1); roomTree.visible = true; put(lia, RX + 1.0, -1.4, -0.5, 0); act(lia, 'surprise', { armLz: -0.6, armRz: 0.6 }, 0.1); C = { cam: v3(RX - 0.2, 1.9, 2.6), look: v3(RX + 1.8, 1.4, -2.4), fov: 46, raw: true }; }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night, HL, shake, bloom: out ? 0.55 : 0.45 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
