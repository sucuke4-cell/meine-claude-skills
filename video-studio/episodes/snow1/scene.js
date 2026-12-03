// snow1 "In This Town, Snowmen Come Alive at Night" — batch 2026-12-03, story 4. humor: A BIT (funny snowmen early), emotional ending. No badge.
// Locations: Pinecone Lane, Frostbury (x 0) — day (building the snowmen, the last morning) and night (the snowmen, the fire) · Gus's bedroom (x 2600)
// Skill pass (MANDATORY): background → makeWorld({snow}) + horizonRing + pine hill + porch houses + fire station (big-worlds, mood-skies, nightSky);
//   life → snowfall, chimney smoke, swaying porch lights, birds by day, motes (living-worlds); surfaces → snow texture + footprints (fine-details,
//   cinematic-lens); interiors → buildRoom('bedroom') (interiors); snowmen → NEW snow_kit (stick arms on dance-rig 2-bone IK: shovel, push-ups,
//   door knocks, bell rope, wave), creature-craft night readability (rim + camera fill); vfx → fx_kit fire + sparks, steam, melt + puddle
//   (living-water: wet puddle); comedy (a bit) → storytime-comedy timing on the falling-over + flying arm; emotion → music drop, DOF; end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treePine, building, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { rbox } from '../../shared/prop_kit.js';
import { smoke, bunting, birds, motes, windSway, updateAll } from '../../shared/life_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { streetLamp } from '../../shared/interior_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, listen } from '../../shared/acting_kit.js';
import { E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, footprints } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { fire } from '../../shared/fx_kit.js';
import { useCanvas, flashes } from '../../shared/impact_fx.js';
import { grip } from '../../shared/hand_kit.js';
import { snowman, looseArm, carrot } from '../../shared/snow_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const daySky = makeSky(0x8ab4e8, 0xf0f4fa, 3000), nightSkyBg = makeSky(0x0a1430, 0x2a3a6a, 3000); scene.add(daySky, nightSkyBg); stage.sky = daySky;
const clouds = cloudField(10, 1100, 150, 41); scene.add(clouds); const ns = nightSky({ seed: 33, moonAz: 0.4, moonEl: 0.42, moonSize: 1.5 }); scene.add(ns);
scene.fog = new THREE.Fog(0xdde6f0, 80, 800);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };
const hash = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function fallField(count, w, h, color, size, speed) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.9, depthWrite: false }));
  p.userData.update = (t, wind = 0) => { for (let i = 0; i < count; i++) { const a = hash(i + 1), b = hash(i * 3 + 2), c = hash(i * 7 + 5); const y = ((b * h - t * speed * (0.7 + c * 0.6)) % h + h) % h;
    pos[i * 3] = ((a - 0.5) * w + Math.sin(t * 1.3 + i) * 0.2 + wind * t * 4 % w + w * 1.5) % w - w / 2; pos[i * 3 + 1] = y; pos[i * 3 + 2] = (c - 0.5) * w; } geo.attributes.position.needsUpdate = true; };
  p.frustumCulled = false; p.userData.noBlock = true; p.userData.noGuard = true; scene.add(p); return p; }
const snowTex = txt(512, 512, (c, W, H) => { c.fillStyle = '#eef3fa'; c.fillRect(0, 0, W, H); for (let i = 0; i < 9000; i++) { const a = hash(i), b = hash(i * 3 + 1), k = hash(i * 7 + 2); c.fillStyle = k < 0.5 ? `rgba(150,170,205,${0.05 + k * 0.08})` : `rgba(255,255,255,${0.3 + k * 0.4})`; c.fillRect(a * W, b * H, 1 + k * 3, 1 + k * 2); } });
snowTex.wrapS = snowTex.wrapT = THREE.RepeatWrapping; snowTex.repeat.set(8, 6);

// ================= PINECONE LANE (x 0) =================
const town = makeWorld({ center: v3(0, 0, -24), radius: 170, style: 'town', seed: 101, snow: true, clear: [{ x: 0, z: -8, r: 36 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, -24), radius: 330, kind: 'forest', color: 0x2a4a3a, fogColor: 0x8a9ab0, seed: 9 }));
const ground = new THREE.Mesh(new THREE.PlaneGeometry(140, 90), new THREE.MeshStandardMaterial({ color: 0xdde6f2, roughness: 0.95, map: snowTex })); ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0.02, -10); ground.receiveShadow = true; ground.name = 'ok:snow'; scene.add(ground);
const road = new THREE.Mesh(new THREE.PlaneGeometry(140, 5), mat(0xb8c0cc, { roughness: 0.9 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.03, 1.5); road.name = 'ok:road'; scene.add(road);
const LANE = [[-14, 0x8ab0d8, 'Hollis'], [-4, 0x6a9ad8, 'Gus'], [6, 0xf2d08a, 'Twins'], [16, 0xd88a7a, 'Shades']];
const winMats = [];
const houses = LANE.map(([x, c], i) => { const h = building({ w: 8, h: 5.4, d: 7, wallColor: c, roofColor: 0xeef2f8, wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.8, doorSide: 1, chimney: true, seed: 120 + i }); h.position.set(x, 0, -14); scene.add(h);
  h.traverse(o => { if (o.isMesh && o.material && o.material.emissive && o.material.emissiveIntensity > 0) { o.material = o.material.clone(); winMats.push(o.material); } }); return h; });
// porches (deck + roof + posts + string lights)
const porchLights = []; const porches = LANE.map(([x], i) => { const g = new THREE.Group(); const deck = rbox(5, 0.35, 2.2, 0.03, mat(0x8a6a4a)); deck.position.set(0, 0.17, 0); g.add(deck);
  const roof = rbox(5.4, 0.15, 2.5, 0.03, mat(0xeef2f8)); roof.position.set(0, 2.9, 0.05); g.add(roof); for (const px of [-2.3, 2.3]) { const p = rbox(0.18, 2.7, 0.18, 0.03, mat(0xf4f0e8)); p.position.set(px, 1.5, 0.95); g.add(p); }
  g.position.set(x, 0, -9.4); scene.add(g); const b = bunting(v3(x - 2.4, 2.75, -8.4), v3(x + 2.4, 2.75, -8.4), { count: 14, sag: 0.25, colors: [0xff3a3a, 0x3aff6a, 0xffd23a, 0x3aa0ff] });
  b.traverse(o => { if (o.isMesh && o.material) { o.material = o.material.clone(); o.material.emissive = o.material.color.clone(); o.material.emissiveIntensity = 1.2; } }); scene.add(b); porchLights.push(b); return g; });
for (const [x, z, s] of [[-26, -6, 1], [27, -8, 2], [-33, -26, 3], [33, -28, 4], [-9, -25, 5], [11, -26, 6], [0, -30, 7]]) { const tr = treePine(s, 1.3); tr.position.set(x, 0, z); scene.add(tr); }
const lamps = [-9, 1, 11].map(x => { const l = streetLamp(); l.position.set(x, 0, -0.6); scene.add(l); return l; });
// fire station at the end of the lane: red building + bell on a post with a rope
const station = building({ w: 8, h: 5, d: 7, wallColor: 0xc83a2a, roofColor: 0xeef2f8, wall: 'brick', windowRows: 1, windowCols: 2, lit: 0.4, doorSide: 1, chimney: false, seed: 140 }); station.position.set(28, 0, -12); scene.add(station);
const bellPost = new THREE.Group(); { const p = rbox(0.25, 4, 0.25, 0.03, mat(0x5a3a22)); p.position.y = 2; bellPost.add(p); const arm = rbox(1.2, 0.2, 0.2, 0.03, mat(0x5a3a22)); arm.position.set(0.5, 3.9, 0); bellPost.add(arm); }
const bell = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.4, 0.55, 18, 1, true), new THREE.MeshStandardMaterial({ color: 0xd8b040, metalness: 0.85, roughness: 0.25, side: THREE.DoubleSide })); b.position.y = -0.3; bell.add(b); const rope = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 2.2, 6), mat(0xd8c8a0)); rope.position.y = -1.6; bell.add(rope); }
bell.position.set(1.0, 3.8, 0); bellPost.add(bell); bellPost.position.set(23, 0, -6.5); scene.add(bellPost);
const snow = fallField(2200, 70, 24, 0xffffff, 0.12, 0.9); snow.position.set(0, 0, -6);
const chimneys = houses.map(h => smoke(h.localToWorld(v3(-2.6, 6.8, -1.5)), { height: 5 })); chimneys.forEach(s => scene.add(s));
const glitter = motes(140, { x0: -16, x1: 18, y0: 0.3, y1: 4, z0: -10, z1: 4 }, 0xdfefff, 0.05, 5); scene.add(glitter);
const dayBirds = birds(6, v3(0, 22, -30), 20, 8); scene.add(dayBirds);
porchLights.forEach((b, i) => windSway(b, i + 3, 0.15));
const laneLife = [snow, ...chimneys, glitter, ...porchLights];
const prints = footprints(scene, [v3(-4.3, 0, -5.2), v3(-4.0, 0, -4.2), v3(-3.7, 0, -3.2), v3(-3.3, 0, -2.2)], { color: 0xa8b8d0 });
// the fire on the twins' porch + steam afterwards
const TWX = 6; const porchFire = fire({ size: 0.9, position: v3(TWX + 1.2, 0.35, -9.6) }); scene.add(porchFire);
const steam = smoke(v3(TWX + 1.2, 0.4, -9.6), { height: 3 }); scene.add(steam);
const scorch = new THREE.Mesh(new THREE.CircleGeometry(0.9, 20), new THREE.MeshBasicMaterial({ color: 0x1a1410, transparent: true, opacity: 0.6 })); scorch.rotation.x = -Math.PI / 2; scorch.position.set(TWX + 1.2, 0.36, -9.6); scene.add(scorch);
// fire truck (simple, with flashing lights)
const truck = new THREE.Group(); { const b = rbox(5.2, 1.9, 2.2, 0.1, mat(0xc8201a, { roughness: 0.4 })); b.position.y = 1.35; truck.add(b); const cab = rbox(1.8, 1.2, 2.1, 0.1, mat(0xc8201a, { roughness: 0.4 })); cab.position.set(2.6, 1.0, 0); truck.add(cab);
  for (const [x, z] of [[-1.6, 1.05], [-1.6, -1.05], [1.9, 1.05], [1.9, -1.05]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.35, 16), mat(0x1a1a1a)); w.rotation.x = Math.PI / 2; w.position.set(x, 0.45, z); truck.add(w); }
  truck.userData.beacons = [-0.4, 0.4].map(z => { const l = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), new THREE.MeshStandardMaterial({ color: 0xff2020, emissive: 0xff2020, emissiveIntensity: 2 })); l.position.set(2.6, 1.75, z); truck.add(l); return l; });
  truck.userData.light = new THREE.PointLight(0xff3030, 0, 18, 1.6); truck.userData.light.position.set(2.6, 2.4, 0); truck.add(truck.userData.light); } scene.add(truck);
const raccoon = new THREE.Group(); { const g2 = mat(0x6a6a72); const b = rbox(0.4, 0.3, 0.6, 0.08, g2); b.position.y = 0.25; raccoon.add(b); const h = rbox(0.3, 0.26, 0.28, 0.06, g2); h.position.set(0, 0.38, 0.38); raccoon.add(h); const mask = rbox(0.31, 0.08, 0.05, 0.02, mat(0x1a1a1a)); mask.position.set(0, 0.42, 0.52); raccoon.add(mask);
  const tail = rbox(0.12, 0.12, 0.5, 0.05, mat(0x4a4a52)); tail.position.set(0, 0.35, -0.5); tail.rotation.x = 0.5; raccoon.add(tail); } scene.add(raccoon);
const shovel = new THREE.Group(); { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.1, 6), mat(0x8a6a4a)); h.position.y = 0.55; shovel.add(h); const bl = rbox(0.4, 0.04, 0.35, 0.02, mat(0x3a6ad8)); bl.position.set(0, 0.02, 0.12); shovel.add(bl); } scene.add(shovel);
// ================= GUS'S BEDROOM (x 2600) =================
const BX = 2600; const bedroom = buildRoom('bedroom', { w: 9, d: 8, h: 4.2, seed: 6, wall: 0xd8e4f0 }); bedroom.group.position.set(BX, 0, 0); scene.add(bedroom.group);
if (bedroom.group.userData.windowGlass) bedroom.group.userData.windowGlass.material.color.set(0x14204a);
const bLife = [motes(30, { x0: BX - 3, x1: BX + 3, y0: 0.5, y1: 3, z0: -3, z1: 3 }, 0xdfe8ff, 0.03, 2)]; bLife.forEach(o => scene.add(o));
const nightLight = new THREE.PointLight(0x9ab8ff, 4, 8, 1.6); nightLight.position.set(BX - 3.2, 2.2, -1.6); scene.add(nightLight);

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const gus = mk('Gus', { seed: 101, scale: 0.29, skin: 0xf4d8c4, shirt: 'puffer', color: 0x5a7ab0, sleeve: 0x5a7ab0, pants: 0x3a3a4a, hat: 'beanie', hatColor: 0xf2c23a, glasses: 'round', scarf: 0x3a6ad8, freckles: true, face: {} });
const marlow = mk('Marlow', { seed: 102, scale: 0.3, skin: 0xc8946a, shirt: 'puffer', color: 0xd83a5a, sleeve: 0xd83a5a, pants: 0x2a2a3a, hair: { style: 'ponytail', color: 0x1a1a1a }, hat: 'beanie', hatColor: 0xffffff, lashes: true, face: {} });
const cosmo = mk('Cosmo', { seed: 103, scale: 0.3, skin: 0xc8946a, shirt: 'puffer', color: 0x3a9a5a, sleeve: 0x3a9a5a, pants: 0x2a2a3a, hair: { style: 'curly', color: 0x1a1a1a }, face: {} });
const gmom = mk("Gus's mom", { seed: 104, scale: 0.42, skin: 0xf4d8c4, shirt: 'coat', color: 0x8a5a7a, sleeve: 0x8a5a7a, pants: 0x2a2a3a, hair: { style: 'long', color: 0xd8a050 }, lashes: true, face: {} });
const tdad = mk("Twins' dad", { seed: 105, scale: 0.45, skin: 0xb8845a, shirt: 'tee', color: 0x3a3a5a, sleeve: 0x3a3a5a, pants: 0x5a4a3a, hair: { style: 'slick', color: 0x1a1a1a }, face: { beard: 0x1a1a1a } });
const kidsMorning = [0, 1, 2].map(i => mk('Kid ' + i, { seed: 110 + i, scale: 0.29, skin: [0xf2d0b0, 0x8a5a3a, 0xf0d0b8][i], shirt: 'puffer', color: [0xd8b03a, 0x8a3ad8, 0x3aa0b0][i], sleeve: [0xd8b03a, 0x8a3ad8, 0x3aa0b0][i], pants: 0x2a2a3a, hat: 'beanie', hatColor: [0xd83a3a, 0xffffff, 0x3a3a3a][i], face: {} }));
const ALL = [gus, marlow, cosmo, gmom, tdad, ...kidsMorning];
const wobbles = snowman({ seed: 3, crooked: 1, hat: 'bucket', hatColor: 0xb83a2a, scarf: 0x3a6ad8, scarfLen: 0.75, size: 0.95 }); wobbles.name = 'Wobbles'; scene.add(wobbles);
const frost = snowman({ seed: 7, hat: 'tophat', scarf: 0xd02a2a, monocle: true, size: 1.05 }); frost.name = 'Sir Frostington'; scene.add(frost);
const gym = snowman({ seed: 11, hat: 'beanie', hatColor: 0xd83a3a, scarf: null, size: 1.0 }); scene.add(gym);
const shades = snowman({ seed: 13, hat: null, scarf: 0xf2c23a, shades: true, size: 0.95 }); scene.add(shades);
const tiny = snowman({ seed: 17, hat: 'beanie', hatColor: 0x3aa0ff, scarf: 0xff8ad0, size: 0.55 }); scene.add(tiny);
const wobbles2 = snowman({ seed: 23, crooked: 1, hat: 'bucket', hatColor: 0xb83a2a, scarf: 0x3a6ad8, scarfLen: 0.75, size: 0.95 }); scene.add(wobbles2);   // the NEW Wobbles (last morning)
const crooks = [0, 1, 2].map(i => { const s = snowman({ seed: 30 + i, crooked: 0.7 + i * 0.15, hat: ['beanie', 'bucket', null][i], hatColor: [0x8a3ad8, 0x3a8a4a, 0][i], scarf: [0xffd23a, 0xff5a8a, 0x3ad8a0][i], size: 0.8 + i * 0.07 }); scene.add(s); return s; });
const SNOWMEN = [wobbles, frost, gym, shades, tiny, wobbles2, ...crooks];
const arm = looseArm(0.95); scene.add(arm); const carrotP = carrot(0.95); scene.add(carrotP);
const bucketP = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.23, 0.25, 18, 1, true), new THREE.MeshStandardMaterial({ color: 0xb83a2a, metalness: 0.6, roughness: 0.4, side: THREE.DoubleSide })); scene.add(bucketP);
const lens = addLens(stage);
const end = endCard({ t0: vs('you') + 0.3, teaser: 'Describe YOUR snowman in the comments ⛄', cta: 'FOLLOW', share: 'Send this to someone who always stays' });
const T = storyTools(stage, TL, { G: [gus], C: [cosmo], M: [marlow] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /wobbles|gus/i, key: /snowman|snowmen|night/i, red: /fire|flames|crooked|asleep|fell/i, green: /saved|toward|protect/i });
const CUTS = [['zoomBlur', 1.85], ['whip', vs('shovel') - 0.08], ['whip', vs('pushups') - 0.08], ['zoomBlur', vs('head') + 0.8], ['dip', vs('new') - 0.2, { half: 0.25 }], ['whip', vs('straight') - 0.06], ['zoomBlur', vs('purpose') - 0.06],
  ['dip', vs('woke') - 0.2, { half: 0.25 }], ['whip', vs('porch') - 0.08], ['whip', vs('wave') - 0.08], ['dip', vs('wind') - 0.2, { half: 0.25 }], ['zoomBlur', vs('asleep') - 0.06], ['whip', vs('every') - 0.08],
  ['zoomBlur', vs('didnt') - 0.06], ['whip', vs('doors') - 0.08], ['whip', vs('doors') + 1.6], ['whip', vs('threw') - 0.08], ['flash', vs('threw') + 1.6, { half: 0.12 }], ['dip', vs('truck') - 0.2, { half: 0.25 }],
  ['whip', vs('saved') - 0.08], ['dip', vs('morning') - 0.2, { half: 0.3 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
// ================= helpers =================
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const snowCam = (s, o = {}) => { const h = s.userData.headP(), yaw = s.rotation.y + (o.dir ?? 0), d = o.d ?? 2.6; return { cam: h.clone().add(v3(Math.sin(yaw) * d, o.h ?? 0.1, Math.cos(yaw) * d)), look: h.clone().add(v3(0, o.ly ?? -0.15, 0)), fov: o.fov ?? 38, raw: true }; };
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const hideAll = () => { [...ALL, ...SNOWMEN, arm, carrotP, bucketP, raccoon, shovel, truck].forEach(a => { a.visible = false; }); ALL.forEach(a => a.rotation.set(0, 0, 0)); };
const sm = (s, x, z, ry, p, t) => { s.visible = true; s.position.set(x, 0, z); s.rotation.set(0, ry, 0); s.userData.pose(t, p); return s; };
const WX = -4, WZ = -5.8, FX = TWX, FZ = -5.8;   // Wobbles in Gus's yard, Sir Frostington in the twins' yard
const L = (x, y, z) => v3(x, y, z);

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t); bedroom.update && bedroom.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'night', night = 1, lo = { t, grain: 0.035, ca: 0.25 }, inside = false, where = 'lane', shake = null, wind = 0, fireOn = false, puddleK = 0;
  const still = { alive: 0 };
  // default night lane dressing: the snowmen stand in their yards
  const lane = (alive = 0) => { sm(frost, FX, FZ, 0.1, { alive, smile: 0.4 }, t); sm(gym, -14, -5.8, 0.2, { alive }, t); sm(shades, 16, -5.8, -0.2, { alive }, t); sm(tiny, 18.6, -5.4, -0.3, { alive }, t); };
  switch (sc.id) {
    case 1: { // HOOK: night, a snowman turns his head to the lens → wide over the lane
      lane(0); const turn = clamp((t - 0.36) / 0.45);    sm(frost, FX, FZ, 0.1, { alive: 1, headY: lerp(-0.9, 0, E.out(turn)), smile: 0.3, eyes: t > 1.3 && t < 1.42 ? 0.15 : 1 }, t);
      // hook-lab fix (snow1): big text on the first frame, the head turns at once, a zoom cut at ~1.5 s (the video is trimmed by 0.35 s)
      T.S('hook', '⛄ THEY WAKE UP AT NIGHT', null, 0.3, { x: 540, y: 330, size: 76, color: '#ffffff', dur: 2.2, rot: 0, anim: 'none' });
      if (t < vs('protect') - 0.08) { C = snowCam(frost, { dir: 0.0, d: t < 1.85 ? 3.8 : 2.5, h: 0.15, ly: t < 1.85 ? -0.45 : -0.2 }); lo.focusOn = frost.userData.headP(); }
      else { const u = clamp((t - vs('protect')) / 2.5); C = { cam: v3(lerp(2, -2, u), lerp(2.2, 4.5, u), lerp(6, 11, u)), look: v3(2, 1.6, -9), fov: 50, raw: true }; }
      break; }
    case 2: { // montage: shovelling · chasing a raccoon · Mr. Hollis's snowman does push-ups… and loses his head
      lane(0);
      if (t < vs('shovel') + 1.4) { const sw = Math.sin(t * 5); sm(shades, 16, -4.0, -0.6, { alive: 1, lean: 0.6 + sw * 0.3, handR: L(0.35, 0.75 + sw * 0.1, 0.55), handL: L(-0.1, 1.0 + sw * 0.1, 0.45), smile: 0.8 }, t);
        shovel.visible = true; shovel.position.copy(shades.localToWorld(L(0.1, 0.0, 0.75))); shovel.rotation.set(0.5 + sw * 0.25, -0.6, 0); C = snowCam(shades, { dir: 0.5, d: 4.0, h: 0.4, ly: -0.6 }); }
      else if (t < vs('pushups') - 0.08) { const u = clamp((t - vs('shovel') - 1.4) / 2.4); sm(gym, lerp(-10, -5, u), -2.0, Math.PI / 2, { alive: 1, hop: 1, smile: 1, handR: L(0.6, 1.5, 0.5), handL: L(-0.6, 1.5, 0.5) }, t);
        raccoon.visible = true; raccoon.position.set(lerp(-7.6, -1.5, u), 0, -2.0); raccoon.rotation.y = Math.PI / 2; raccoon.position.y = Math.abs(Math.sin(t * 16)) * 0.08;
        C = { cam: v3(lerp(-7, -3, u), 1.4, 3.0), look: v3(lerp(-7.5, -3.5, u), 0.8, -2.0), fov: 44, raw: true }; }
      else { const lost = vs('head') + 0.55; const pu = Math.sin(t * 6); sm(gym, -14, -4.2, 0.35, { alive: 1, lean: 2.6 + pu * 0.35, handR: L(0.55, 1.6, 1.15), handL: L(-0.55, 1.6, 1.15), smile: t > lost ? -0.6 : 1 }, t);
        const hd = gym.userData.parts.head; if (t > lost) { const k = clamp((t - lost) / 0.7); hd.position.set(0, 0.54 + Math.sin(k * Math.PI) * 0.6, k * 0.9); hd.rotation.x = k * 3; } else { hd.position.set(0, 0.54, 0); }
        C = snowCam(gym, { dir: 1.2, d: 3.6, h: 0.2, ly: -0.6 }); if (t > lost + 0.3) STICK('again', 'NIGHT #47 😑', lost + 0.4, { size: 70, color: '#ffffff' }); }
      break; }
    case 3: { // DAY: Gus builds Wobbles alone. The twins + Sir Frostington next door. "He's leaning… on purpose."
      mood = 'bright'; night = 0; lane(0); sm(wobbles, WX, WZ, 0.15, still, t);
      put(gus, WX - 1.1, WZ + 0.9, 0.7, 0); act(gus, t > vs('purpose') ? 'determined' : t > vs('straight') ? 'worried' : 'beam', mix(bodyLife(t, 101), talkBeats(t, VO.crooked), talkBeats(t, VO.purpose), lookAt(gus, t > vs('straight') - 0.1 && t < vs('purpose') ? headP(cosmo) : wobbles.userData.headP()), t < vs('crooked') ? { armLx: -1.3, armRx: -1.3, elbowLx: -0.5, elbowRx: -0.5 } : {}), 0.5);
      put(cosmo, FX - 1.3, FZ + 1.0, -0.6, 0); act(cosmo, 'smug', mix(bodyLife(t, 103), talkBeats(t, VO.straight), lookAt(cosmo, headP(gus))), 0.5); put(marlow, FX + 1.2, FZ + 1.0, -0.3, 0); act(marlow, t > vs('purpose') ? 'beam' : 'flat', mix(bodyLife(t, 102), lookAt(marlow, headP(gus))), 0.4);
      if (t < vs('crooked') - 0.08) C = { cam: v3(WX + 1.0, 1.8, WZ + 6.6), look: v3(WX - 0.6, 1.0, WZ + 0.4), fov: 46, raw: true };
      else if (t < vs('straight') - 0.08) { C = snowCam(wobbles, { dir: 0.2, d: 3.4, ly: -0.4 }); lo.focusOn = wobbles.userData.headP(); }
      else if (t < vs('purpose') - 0.08) { C = cuCam(cosmo, { dir: 0.1, d: 5.2 }); lo.focusOn = headP(cosmo); }
      else { C = cuCam(gus, { dir: -0.25, d: 5.0 }); lo.focusOn = headP(gus); STICK('lean', '“ON PURPOSE.”', vs('purpose') + 1.2, { size: 70, color: '#ffffff' }); }
      break; }
    case 4: { // night: Wobbles wakes up… falls over (twice) → then sits on Gus's porch all night
      lane(0); const w0 = vs('woke') + 0.4, f1 = vs('woke') + 2.0, porch = vs('porch') - 0.08;
      if (t < porch) { const up1 = clamp((t - (f1 + 1.0)) / 0.6), f2 = f1 + 1.9; const fall = t < f1 ? 0 : t < f1 + 1.0 ? E.out(clamp((t - f1) / 0.35)) : t < f2 ? 1 - E.inOut(up1) : E.out(clamp((t - f2) / 0.35));
        sm(wobbles, WX, WZ, 0.15, { alive: t > w0 ? 1 : 0, fall, fallDir: 1, smile: fall > 0.5 ? -0.3 : 0.7, eyes: t > w0 - 0.2 && t < w0 ? 0.2 : 1 }, t);
        C = snowCam(wobbles, { dir: 0.0, d: 4.2, h: 0.3, ly: -0.55 }); if (t > f1 + 0.4) STICK('oof', 'OOF.', f1 + 0.35, { size: 90, color: '#ffffff', dur: 0.8 }); }
      else { sm(wobbles, WX, -9.4, 0.0, { alive: 1, smile: 0.6, lean: -0.15, headY: Math.sin(t * 0.5) * 0.3 }, t); wobbles.position.y = 0.35; const u = clamp((t - porch) / 3);
        C = { cam: v3(WX + 2.6 - u, 1.6, -3.4), look: v3(WX, 1.2, -9.4), fov: 42, raw: true }; }
      break; }
    case 5: { // Gus waves from his window (bedroom) → Wobbles waves back → the arm flies off
      const toGus = vs('wave') + 1.6, off = vs('wave') + 2.6;
      if (t < toGus) { where = 'room'; inside = true; put(gus, BX - 3.6, -1.6, -Math.PI / 2 + 0.25, 0); act(gus, 'beam', mix(bodyLife(t, 101), { armRz: 2.5, elbowRz: 0.4 + Math.sin(t * 9) * 0.4 }), 0.5);
        C = { cam: v3(BX - 2.0, 1.7, 0.6), look: headP(gus).add(v3(-0.2, -0.1, 0)), fov: 44, raw: true }; lo.focusOn = headP(gus); }
      else { sm(wobbles, WX, -9.4, 0.0, { alive: 1, smile: t > off + 0.5 ? -0.4 : 1, handR: t < off ? L(0.6 + Math.sin(t * 10) * 0.15, 1.9, 0.2) : undefined, armOffR: t > off ? 1 : 0, eyes: t > off + 0.3 && t < off + 0.8 ? 1.4 : 1 }, t); wobbles.position.y = 0.35;
        if (t > off) { const k = clamp((t - off) / 0.9); arm.visible = true; arm.position.set(WX + 0.6 + k * 2.2, 0.35 + 1.9 * 0.95 + Math.sin(k * Math.PI) * 1.4 - k * 1.9, -9.4 + k * 1.8); arm.rotation.set(0, 0, k * 9); }
        C = snowCam(wobbles, { dir: 0.0, d: 3.6, h: 0.2, ly: -0.3 }); if (t > off + 0.9) STICK('arm', '…', off + 1.0, { size: 120, color: '#ffffff', dur: 1.0 }); }
      break; }
    case 6: { // Christmas Eve, wind: the twins' old porch lights spark → a small fire. Everyone asleep (dark windows)
      lane(0); sm(wobbles, WX, -9.4, 0.0, { alive: 0 }, t); wobbles.position.y = 0.35; wind = 1; const sp = vs('wind') + 2.6, ign = vs('wind') + 3.4; fireOn = t > ign;
      if (t < vs('asleep') - 0.08) { C = { cam: v3(TWX - 2.2, 1.6, -2.6), look: v3(TWX + 1.0, 1.7, -9.4), fov: 46, raw: true }; flashes(t, [sp, sp + 0.25, sp + 0.6]); }
      else { const u = clamp((t - vs('asleep')) / 2.2); C = { cam: v3(lerp(-4, 2, u), 5.0, 9), look: v3(2, 2.0, -12), fov: 48, raw: true }; }
      break; }
    case 7: { // every snowman wakes up — but snowmen can't go near fire; Sir Frostington steps back
      lane(1); fireOn = true; const back = clamp((t - vs('every') - 1.6) / 1.0);
      sm(frost, FX - 0.2 - back * 1.0, FZ + back * 1.4, 0.4, { alive: 1, smile: -0.8, lean: -0.3 * back, hop: back < 1 && back > 0 ? 0.6 : 0, handL: L(-0.5, 1.4, 0.5), handR: L(0.5, 1.4, 0.5) }, t);
      sm(wobbles, WX, -9.4, 0.5, { alive: 1, smile: -0.4, headY: 0.6 }, t); wobbles.position.y = 0.35;
      [gym, shades, tiny].forEach((s, i) => s.userData.pose(t, { alive: 1, smile: -0.6, headY: [0.6, -0.5, -0.6][i] }));
      if (t < vs('every') + 1.5) C = { cam: v3(-2, 1.4, 1.5), look: v3(4, 1.4, -7), fov: 48, raw: true };
      else { C = snowCam(frost, { dir: -0.4, d: 3.2, ly: -0.4 }); lo.focusOn = frost.userData.headP(); }
      break; }
    case 8: { // Wobbles didn't stop: runs (dripping), knocks on every door, rings the fire bell, throws himself on the flames
      lane(1); fireOn = t < vs('threw') + 1.7; const d0 = vs('doors'), bellT = d0 + 1.6, dive = vs('threw') + 0.5;
      [frost, gym, shades, tiny].forEach((s, i) => s.userData.pose(t, { alive: 1, smile: -0.5, headY: Math.sin(t * 2 + i) * 0.4 }));
      const meltK = clamp((t - vs('didnt')) / 9) * 0.3;
      if (t < d0 - 0.08) { const u = clamp((t - vs('didnt')) / (d0 - vs('didnt'))); sm(wobbles, lerp(WX, WX + 3, u), lerp(-9.4, -6.5, u), 0.9, { alive: 1, hop: 1, smile: -0.2, melt: meltK, lean: 0.4 }, t);
        C = snowCam(wobbles, { dir: 0.4, d: 3.2, ly: -0.35 }); }
      else if (t < bellT) { const knock = Math.max(0, Math.sin(t * 16)); sm(wobbles, 16, -8.4, Math.PI, { alive: 1, smile: -0.2, melt: meltK, handR: L(0.3, 1.45, 0.85 + knock * 0.12), handL: L(-0.3, 1.2, 0.6) }, t);
        C = { cam: v3(14.2, 1.6, -5.6), look: v3(16, 1.4, -9), fov: 44, raw: true }; STICK('knock', 'KNOCK KNOCK KNOCK', d0 + 0.2, { size: 70, color: '#ffffff', dur: 1.2 }); }
      else if (t < vs('threw') - 0.08) { const pull = Math.max(0, Math.sin(t * 9)); sm(wobbles, 24.0, -6.1, -Math.PI / 2 + 0.2, { alive: 1, smile: -0.2, melt: meltK, handR: L(0.15, 1.9 - pull * 0.3, 0.35), handL: L(-0.1, 1.7 - pull * 0.3, 0.35) }, t);
        bell.rotation.z = Math.sin(t * 9) * 0.35; C = { cam: v3(21.5, 2.2, -2.4), look: v3(23.4, 2.4, -6.4), fov: 44, raw: true }; STICK('ding', 'DING! DING! DING!', bellT + 0.2, { size: 74, color: '#ffd24a', dur: 1.2 }); }
      else { const u = clamp((t - vs('threw')) / (dive - vs('threw') + 0.6)); const m = clamp((t - dive) / 1.8);
        sm(wobbles, lerp(TWX - 1.2, TWX + 1.0, u), lerp(-6.8, -9.4, u), -0.4, { alive: 1, hop: u < 1 ? 1 : 0, lean: 0.4 + u * 1.2, melt: meltK + m * (1 - meltK), smile: 0.4, eyes: m > 0.3 ? 0.2 : 1 }, t); wobbles.position.y = u >= 1 ? 0.35 : 0;
        C = { cam: v3(TWX - 1.6, 1.6, -4.6), look: v3(TWX + 0.6, 1.0, -9.2), fov: 44, raw: true }; }
      break; }
    case 9: { // lights on, people outside, the fire truck — the fire is already out. A bucket and a crooked carrot in a puddle.
      lane(0); puddleK = 1; winMats.forEach(m => m.emissiveIntensity = 1.6); const u = clamp((t - sc.start) / 3);
      truck.visible = true; truck.position.set(lerp(30, 14, E.out(u)), 0, 1.5); truck.rotation.y = Math.PI; truck.userData.beacons.forEach((b, i) => b.material.emissiveIntensity = (Math.sin(t * 12 + i * Math.PI) > 0) ? 3 : 0.2); truck.userData.light.intensity = Math.sin(t * 12) > 0 ? 6 : 1;
      put(tdad, TWX - 0.6, -7.0, 0.3, 0); act(tdad, 'surprise', mix(bodyLife(t, 105), lookAt(tdad, v3(TWX + 1.2, 0.4, -9.6))), 0.4); put(gmom, WX + 1.0, -6.4, 0.6, 0); act(gmom, 'worried', lookAt(gmom, v3(TWX + 1.2, 0.4, -9.6)), 0.4);
      bucketP.visible = true; bucketP.position.set(TWX + 1.3, 0.48, -9.5); bucketP.rotation.set(0, 0, 1.4); carrotP.visible = true; carrotP.position.set(TWX + 0.9, 0.4, -9.2); carrotP.rotation.y = 0.6;
      if (t < vs('left') - 0.08) C = { cam: v3(TWX - 3.6, 2.6, 0.2), look: v3(TWX + 4.0, 1.3, -5.0), fov: 50, raw: true };
      else { C = { cam: v3(TWX + 2.6, 1.9, -6.6), look: v3(TWX + 1.1, 0.4, -9.4), fov: 40, raw: true }; }
      break; }
    case 10: { // Gus picks up the carrot. Cosmo: "He saved our house." Marlow: "He wasn't crooked. He was leaning toward us."
      lane(0); frost.visible = false; puddleK = 1; winMats.forEach(m => m.emissiveIntensity = 1.6); bucketP.visible = true; bucketP.position.set(TWX + 1.3, 0.48, -9.5); bucketP.rotation.set(0, 0, 1.4);
      put(gus, TWX + 0.6, -7.6, 0.1, 0); act(gus, 'cry', mix(bodyLife(t, 101, { calm: 1 }), { armRx: -1.3, elbowRx: -0.8, headX: 0.35 }), 0.2); grip(gus, carrotP, { hand: 'R', kind: 'palm', size: 1.0 });
      put(cosmo, TWX - 0.8, -7.9, 0.6, 0); act(cosmo, 'sad', mix(bodyLife(t, 103, { calm: 1 }), talkBeats(t, VO.saved), lookAt(cosmo, headP(gus))), 0.3);
      put(marlow, TWX + 2.0, -7.9, -0.6, 0); act(marlow, 'sad', mix(bodyLife(t, 102, { calm: 1 }), talkBeats(t, VO.leaning), lookAt(marlow, headP(gus))), 0.3);
      if (t < vs('saved') - 0.08) { C = cuCam(gus, { dir: 0.0, d: 6.0, ly: -0.9 }); lo.focusOn = headP(gus); } else if (t < vs('leaning') - 0.08) { C = cuCam(cosmo, { dir: -0.3, d: 5.0 }); lo.focusOn = headP(cosmo); }
      else { C = cuCam(marlow, { dir: 0.3, d: 5.0 }); lo.focusOn = headP(marlow); }
      break; }
    case 11: { // the next morning: every kid on the lane built a crooked snowman — next to a new Wobbles. Gus smiles. Question + end card
      mood = 'golden'; night = 0; lane(0); sm(wobbles2, WX, WZ, 0.1, still, t); crooks.forEach((s, i) => sm(s, WX + 2.2 + i * 2.1, WZ + 0.3 * (i % 2), 0.1 - i * 0.05, still, t));
      put(gus, WX - 1.2, WZ + 1.3, 0.4, 0); act(gus, 'beam', mix(bodyLife(t, 101), lookAt(gus, wobbles2.userData.headP())), 0.5);
      kidsMorning.forEach((k, i) => { put(k, WX + 2.6 + i * 2.1, WZ + 1.4, -0.2, 0); act(k, 'beam', bodyLife(t, 110 + i), 0.5); });
      const u = clamp((t - sc.start) / (sc.end - sc.start)); C = { cam: v3(WX + 2.6 - u * 1.0, 1.9 + u * 0.8, WZ + 6.4 + u * 1.5), look: v3(WX + 1.8, 1.1, WZ), fov: 46, raw: true };
      break; }
  }
  // world state per frame
  const isNight = night > 0; daySky.visible = !isNight && where === 'lane'; nightSkyBg.visible = isNight && where === 'lane'; stage.sky = isNight ? nightSkyBg : daySky; clouds.visible = !isNight && where === 'lane';
  ns.visible = isNight && where === 'lane'; if (ns.visible) ns.userData.update(t, camera); dayBirds.visible = !isNight; scene.fog.color.set(isNight ? 0x2a3658 : 0xdde6f0);
  town.setNight(isNight ? 1 : 0); if (!(sc.id === 9 || sc.id === 10)) winMats.forEach(m => m.emissiveIntensity = isNight ? (sc.id >= 6 && sc.id <= 8 ? 0.0 : 0.9) : 0);
  porchLights.forEach(b => b.visible = isNight);
  porchFire.visible = fireOn; porchFire.userData.update(fireOn ? t : -1); porchFire.visible = fireOn; steam.visible = sc.id === 9 || (sc.id === 8 && t > vs('threw') + 1.2); if (steam.visible) steam.userData.update(t);
  scorch.visible = sc.id >= 9; if (sc.id >= 9) { wobbles.visible = true; wobbles.position.set(TWX + 1.2, 0.36, -9.6); wobbles.userData.pose(t, { alive: 0, melt: 1 }); [wobbles.userData.parts.hat, wobbles.userData.parts.nose, wobbles.userData.parts.scarf].forEach(p => p && (p.visible = false)); }
  else if (wobbles.userData.parts.hat) [wobbles.userData.parts.hat, wobbles.userData.parts.nose, wobbles.userData.parts.scarf].forEach(p => p && (p.visible = true));
  if (sc.id === 11) wobbles.visible = false;
  snow.visible = where === 'lane'; glitter.visible = where === 'lane' && isNight;
  if (where === 'lane') { snow.userData.update(t, wind); updateAll(laneLife.slice(1), t); } else updateAll(bLife, t);
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); mood = 'night'; lane(1); sm(wobbles, WX, -9.4, 0.0, { alive: 1, smile: 1, handR: L(0.6, 1.9, 0.2) }, 1.0); wobbles.position.y = 0.35; C = snowCam(wobbles, { dir: 0.0, d: 3.2, h: 0.2, ly: -0.4 }); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night, HL, shake, bloom: isNight ? 0.32 : 0.28 }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
