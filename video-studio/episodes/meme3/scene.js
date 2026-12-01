// meme3 "In Glossbrook, Everything Has to Shine. Even the Dog." — original story in the viral Frutiger Aero look
// (glossy 2000s: aqua glass, bubbles, green hills, blue sky, fish in bubbles). humor: strong.
// Locations: Glossbrook plaza with glass houses (x 0) and the aqua lake east of it (x > 14).
// Skill pass (MANDATORY): background → horizonRing hills + treeWall + glass houses + lake (big-worlds, mood-skies);
//   life → birds, butterflies, motes (sparkles) + floating bubbles + sky fish (living-worlds); surfaces → glossy grass texture + grassTufts (fine-details);
//   water → ocean (calm aqua lake) + ripples + splash (living-water); people → body-motion (bodyLife/talkBeats/reactTo) + acting lookAt;
//   pets → block dog (small animals stay blocky); look → cinematic-lens (DOF close-ups, god rays at noon); framing → auto-frame (frameOn);
//   first 2 s → hook-lab (sparkling dog on frame 0, cut at 1.3 s); light → setupStage punch; ending → comeback-engine end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, contactShadow } from '../../shared/world_kit.js';
import { horizonRing, treeWall } from '../../shared/sky_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { rbox, bench } from '../../shared/prop_kit.js';
import { birds, butterflies, motes, dog, updateAll } from '../../shared/life_kit.js';
import { ocean, ripples, splash } from '../../shared/water_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { lookAt } from '../../shared/acting_kit.js';
import { walk, E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage;
const sky = makeSky(0x4aa8f8, 0xd8f4ff, 3000); scene.add(sky); stage.sky = sky; scene.add(cloudField(18, 1100, 140, 11)); scene.fog = new THREE.Fog(0xd8f0ff, 150, 1300);
// ---- the Frutiger Aero material: glossy (clearcoat, low roughness, strong env reflections) ----
const glossy = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: o.rough ?? 0.12, metalness: o.metal ?? 0.05, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1.6, ...(o.extra || {}) });
const glass = (c, op = 0.55) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.05, metalness: 0.1, clearcoat: 1, transparent: true, opacity: op, envMapIntensity: 2.0, depthWrite: false });
// make any model glossy (or matte): swaps every standard material for a clearcoat copy (k = 1) or a flat grey matte one (k = 0)
const finish = (root, shiny) => { const keep = root.userData.P && root.userData.P.faceM; root.traverse(o => { if (!o.isMesh || !o.material) return; const ms = [].concat(o.material).map(m => { if (!m.isMeshStandardMaterial || m === keep) return m;   // keep the face decal material (setBlockFace swaps its map)
  const n = new THREE.MeshPhysicalMaterial({ color: m.color, map: m.map, roughness: shiny ? 0.15 : 1, metalness: shiny ? 0.08 : 0, clearcoat: shiny ? 1 : 0, clearcoatRoughness: 0.06, envMapIntensity: shiny ? 1.7 : 0.4, transparent: m.transparent, opacity: m.opacity });
  if (!shiny) { const hsl = {}; n.color.getHSL(hsl); n.color.setHSL(hsl.h, hsl.s * 0.15, Math.min(0.62, hsl.l * 0.9 + 0.08)); } n.onBeforeCompile = m.onBeforeCompile; n.customProgramCacheKey = m.customProgramCacheKey; return n; });
  o.material = Array.isArray(o.material) ? ms : ms[0]; }); };
scene.environmentIntensity = 0.6;

// ================= GLOSSBROOK PLAZA (x 0) =================
const ground = new THREE.Mesh(new THREE.PlaneGeometry(220, 220), new THREE.MeshPhysicalMaterial({ map: (() => { const t = DT.grass(0x5ad040, 21); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(40, 40); return t; })(), roughness: 0.25, clearcoat: 0.8, clearcoatRoughness: 0.1 }));
ground.rotation.x = -Math.PI / 2; ground.position.set(-96, 0.01, 0); scene.add(ground);   // ends at x = 14: the lake begins there
const path = new THREE.Mesh(new THREE.PlaneGeometry(34, 5), glossy(0x8acce0, { rough: 0.35 })); path.rotation.x = -Math.PI / 2; path.position.set(0, 0.03, -1); scene.add(path);   // pale aqua: a white glossy path blew out every shot
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 300, kind: 'hills', color: 0x3ab040, fogColor: 0xc8ecff, seed: 14 }));
scene.add(treeWall({ center: v3(-6, 0, -6), radius: 28, rows: 2, seed: 17, gaps: [{ a: Math.PI / 2, w: 1.4 }, { a: 0, w: 1.2 }] }));
scene.add(grassTufts(400, { x0: -14, x1: 12, z0: -9.5, z1: -7.5 }, { flowers: 0.3, seed: 33 }));
// glass houses: rounded aqua towers with white trim and a dome
const glassHouse = (x, z, h, c, seed) => { const g = new THREE.Group(); const body = rbox(4.2, h, 4.2, 0.9, glass(c, 0.62)); body.position.y = h / 2; g.add(body);
  const core = rbox(3.4, h - 0.4, 3.4, 0.6, glossy(0xf4fbff, { rough: 0.3 })); core.position.y = h / 2; g.add(core);
  for (let y = 1.2; y < h; y += 1.6) { const band = rbox(4.3, 0.12, 4.3, 0.06, glossy(0xffffff)); band.position.y = y; g.add(band); }
  const dome = new THREE.Mesh(new THREE.SphereGeometry(2.2, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), glass(0x9ae8ff, 0.7)); dome.position.y = h; g.add(dome);
  const door = rbox(1.0, 1.8, 0.1, 0.2, glossy(0x2a8ad8)); door.position.set(0, 0.9, 2.12); g.add(door); g.position.set(x, 0, z); scene.add(g); return g; };
const houses = [[-13, -12, 7, 0x6ad8ff], [-6.5, -13, 9, 0x8af0c8], [0.5, -12.5, 6.5, 0x7ac8ff], [7, -13, 8.5, 0x9ae8e0], [-19, -4, 6, 0x8ad0ff]].map(([x, z, h, c], i) => glassHouse(x, z, h, c, i));
const trees = [[-10, -6.5, 1], [4, -7, 2], [10, -5, 3], [-16, 2, 4]].map(([x, z, s]) => { const t = treeRound(s, 1.1); finish(t, true); t.position.set(x, 0, z); scene.add(t); return t; });
for (const x of [-5, 5]) { const b = bench(1.8, 0xffffff); finish(b, true); b.position.set(x, 0, -4.2); scene.add(b); }
// the lake (x > 14): calm aqua water
const lake = ocean({ size: 400, segments: 120, deep: 0x0a8ab8, shallow: 0x3ae0e8, sky: 0xc8f0ff, calm: 0.35, seed: 5 }); lake.position.set(214, 0.02, 0); scene.add(lake);
const shore = rbox(1.2, 0.3, 60, 0.15, glossy(0xf8f0d8, { rough: 0.3 })); shore.position.set(14.1, 0.08, 0); scene.add(shore);
const lakeRip = ripples({ position: v3(16.5, 0.06, 0), t0: 0, radius: 2.4, rings: 4 }); scene.add(lakeRip);
// bubbles everywhere (iridescent glass spheres) + fish swimming in bubbles in the sky
const bubbleM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0, metalness: 0, transparent: true, opacity: 0.28, iridescence: 1, iridescenceIOR: 1.3, clearcoat: 1, envMapIntensity: 2.5, depthWrite: false });
const BUB = Array.from({ length: 26 }, (_, i) => { const r = 0.25 + ((i * 37) % 10) / 14; const m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), bubbleM); m.userData.noBlock = m.userData.noGuard = true; m.renderOrder = 3;
  m.userData.p0 = v3(-16 + ((i * 53) % 32), 1.2 + ((i * 29) % 9), -9 + ((i * 17) % 13)); scene.add(m); return m; });
const fishM = c => glossy(c, { rough: 0.15 });
const skyFish = [[0xff8a20, -4, 9, -6, 1.4], [0xffd040, 5, 11, -9, 1.2], [0xff5a8a, -9, 12, -10, 1.0], [0x3ae0ff, 9, 8, -4, 1.0]].map(([c, x, y, z, s], i) => { const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.3, 18, 12), fishM(c)); b.scale.set(1.5, 1, 0.6); g.add(b); const tl = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.35, 4), fishM(c)); tl.rotation.z = Math.PI / 2; tl.position.x = -0.55; g.add(tl);
  for (const sd of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), mat(0x101010)); e.position.set(0.3, 0.07, sd * 0.15); g.add(e); }
  const bub = new THREE.Mesh(new THREE.SphereGeometry(0.85, 28, 18), bubbleM); bub.renderOrder = 3; g.add(bub); g.scale.setScalar(s); g.userData.p0 = v3(x, y, z); g.userData.noBlock = true; scene.add(g); return { g, tail: tl }; });
const life = [birds(6, v3(0, 28, -30), 26, 3, 0xffffff), butterflies(5, v3(-2, 1.4, -5), 3, 0x3ae0ff, 6), motes(70, { x0: -14, x1: 12, y0: 0.4, y1: 6, z0: -10, z1: 4 }, 0xffffff, 0.05, 7)];
life.forEach(o => scene.add(o));
const rays = godRays({ pos: v3(-6, 22, -8), dir: v3(0.3, -1, 0.35), length: 24, radius: 2.4, count: 6, opacity: 0.12, color: 0xf0fcff }); scene.add(rays);
const noonFlare = godRays({ pos: v3(0, 30, -6), dir: v3(0, -1, 0.3), length: 34, radius: 5, count: 7, opacity: 0.0, color: 0xffffff }); scene.add(noonFlare);
const splashLake = splash({ position: v3(15.2, 0.05, 1.6), t0: vs('only') + 2.6, power: 0.6, count: 50 }); scene.add(splashLake);

// ================= CAST =================
const mk = (name, o, shiny = true) => { const a = makeBlockAvatar({ shoes: 0xffffff, ...o }); a.name = name; a.userData.noBlock = true; finish(a, shiny); a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const dex = mk('Dex', { seed: 3, scale: 0.4, skin: 0xd8b49a, shirt: 'jacket', color: 0x8a8a8a, sleeve: 0x8a8a8a, pants: 0x6a6a6a, shoes: 0x5a5a5a, hair: { style: 'swoop', color: 0x5a5048 }, face: {} }, false);
const mayor = mk('Mayor', { seed: 4, scale: 0.44, skin: 0xf2d0b8, shirt: 'suit', color: 0x2a9ae8, sleeve: 0x2a9ae8, pants: 0x1a6ab8, tie: 0x7dffa8, hat: 'tophat', hatColor: 0x1a8ad8, hair: { style: 'slick', color: 0xf0f0f0 }, glasses: 'sunglasses', face: {} });
const mayorHat = mk('MayorMatte', { seed: 4, scale: 0.44, skin: 0xf2d0b8, shirt: 'suit', color: 0x2a9ae8, sleeve: 0x2a9ae8, pants: 0x1a6ab8, tie: 0x7dffa8, hat: 'tophat', hatColor: 0x1a8ad8, hair: { style: 'slick', color: 0xf0f0f0 }, glasses: 'sunglasses', face: {} });
{ const mm = new THREE.MeshStandardMaterial({ color: 0xa8a8a8, roughness: 1, metalness: 0, envMapIntensity: 0.2 }); mayorHat.userData.P.head.children.forEach(o => { if (o.isMesh && o.geometry.type === 'CylinderGeometry') o.material = mm; }); }   // the same mayor with a MATTE grey hat (scene 9)
const FOLK = [[0xff5aa8, 'bob', 0xffd040], [0x5ad0ff, 'curly', 0x2a1a10], [0x7dffa8, 'ponytail', 0x8a3a1a], [0xffd040, 'pixie', 0x1a1a2a]];
const folks = FOLK.map(([c, st, hc], i) => mk('Folk ' + i, { seed: 20 + i, scale: 0.4, skin: [0xf0d0b8, 0x8a5a3a, 0xe8c0a0, 0xc8946a][i], shirt: 'tee', color: c, sleeve: c, pants: [0x2a6ad8, 0xffffff, 0x2a8a8a, 0x8a5ae0][i], hair: { style: st, color: hc }, glasses: 'sunglasses', face: {} }));
const pup = dog(0xffc040, 5, { belly: 0xfff4d8 }); finish(pup, true); pup.scale.setScalar(1.1); scene.add(pup); rimShade(pup);
// props: polishing cloth, wax tin, spray bottle; matte things for scene 9 (scarf, cap, socks)
const cloth = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.02, 0.25), mat(0xffd040)); scene.add(cloth);
const tin = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.08, 16), glossy(0xff5aa8)); scene.add(tin);
const spray = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.28, 12), glass(0x3ae0ff, 0.8)); b.position.y = 0.14; spray.add(b); const n = rbox(0.06, 0.12, 0.14, 0.02, glossy(0xffffff)); n.position.set(0, 0.33, 0.04); spray.add(n); } scene.add(spray);
const sprayMist = motes(30, { x0: -0.3, x1: 0.3, y0: 0, y1: 0.4, z0: 0, z1: 0.6 }, 0xc8f4ff, 0.04, 19); scene.add(sprayMist);
const lens = addLens(stage);
const end = endCard({ t0: vs('question') + 0.6, teaser: 'Another meme town tomorrow', cta: 'FOLLOW', share: 'Send this to your most matte friend' });
const T = storyTools(stage, TL, { D: [dex], Y: [mayor, mayorHat] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /dex|matte/i, key: /glossy|shine|shiny|glass/i, red: /blind|lake/i, green: /saved|friend/i });
const cut = cuts(stage.renderer.domElement, [['whip', 1.3], ['whip', vs('glossy') - 0.08], ['whip', vs('glossy') + 1.4], ['whip', vs('glossy') + 2.6, { dir: -1 }], ['zoomBlur', vs('dex') + 1.0],
  ['whip', vs('normal') - 0.08], ['swipe', vs('polish') - 0.1, { color: '#3ae0ff' }], ['whip', vs('polish') + 1.25], ['whip', vs('polish') + 2.3, { dir: -1 }], ['flash', vs('noon') + 1.0, { half: 0.35 }],
  ['dip', vs('only') - 0.15, { half: 0.2 }], ['zoomBlur', vs('matte') - 0.05], ['swipe', vs('now') - 0.1, { color: '#7dffa8' }], ['whip', vs('dog') - 0.08]]);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const sparkle = (id, at, t0, dur = 0.9, size = 70) => T.S(id, '✨', at, t0, { dur, size });
const BLIND = { armLx: -2.3, armRx: -2.3, armLz: 0.5, armRz: -0.5, headX: -0.25 };   // hands over the eyes
const hideAll = () => { [dex, mayor, mayorHat, ...folks, pup, cloth, tin, spray].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); sprayMist.visible = false; };
const pupAt = (t, x, z, yaw, mode = 'sit', dist = 0) => { pup.visible = true; pup.userData.update(t, v3(x, 0, z), yaw, dist, mode); };

window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(life, t); rays.userData.update(t); noonFlare.userData.update(t); lakeRip.userData.update(t); splashLake.userData.update(t); end.update(t); lake.userData.update(t, { storm: 0 });
  BUB.forEach((b, i) => { const p = b.userData.p0; b.position.set(p.x + Math.sin(t * 0.4 + i) * 0.8, p.y + ((t * 0.35 + i * 0.7) % 4) - 1, p.z + Math.cos(t * 0.3 + i * 2) * 0.6); b.rotation.y = t * 0.3 + i; });
  skyFish.forEach(({ g, tail }, i) => { const p = g.userData.p0; g.position.set(p.x + Math.sin(t * 0.25 + i) * 3, p.y + Math.sin(t * 0.7 + i) * 0.5, p.z); g.rotation.y = Math.cos(t * 0.25 + i) > 0 ? 0 : Math.PI; tail.rotation.y = Math.sin(t * 9 + i) * 0.4; });
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.02, ca: 0.2 }, kin = null, shake = null, lift = null; noonFlare.visible = false;
  switch (sc.id) {
    case 1: { // HOOK: frame 0 = the glossy golden dog, sparkling (DING) → whip at 1.3 s → the shiny plaza
      pupAt(t, 0, -2, 0.3, 'sit');
      if (t < 1.3) { C = frameOn([pup.position.clone().add(v3(0, 1.35, 0)), pup.position.clone()], { dir: 0.35, elev: 0.08, fov: 40, pad: 1.7 }); lo.focusOn = pup.position.clone().add(v3(0, 1.0, 0.4)); sparkle('s1', pup.position.clone().add(v3(0.4, 1.4, 0.5)), 0.1, 1.1, 110); T.S('ding', 'DING!', null, 0.25, { x: 760, y: 520, dur: 1.0, size: 84, color: '#3ae0ff', rot: 8 }); }
      else { folks.forEach((f, i) => { put(f, -6 + i * 3.6, -5 - (i % 2), 0.3 - i * 0.15, 0); act(f, 'beam', bodyLife(t, 10 + i), 0.5); }); C = { cam: v3(-1, 2.6, 9).lerp(v3(1, 2.4, 7.5), (t - 1.3) / 1.6), look: v3(0, 2.2, -6), fov: 55, raw: true }; sparkle('s2', v3(-0.6, 1.5, -2), 1.5, 1.0, 90); }
      break; }
    case 2: { // glossy grass · glass houses · fish in bubbles, in the sky
      const a = vs('glossy'); pupAt(t, 0, -2, 0.3, 'sit');
      if (t < a + 1.4) { C = { cam: v3(-3, 0.35, 2.5).lerp(v3(-1.5, 0.35, 2.5), (t - a) / 1.4), look: v3(-2, 0.25, -6), fov: 50, raw: true }; sparkle('g1', null, a + 0.2); T.S('gg', 'GLOSSY GRASS', null, a + 0.15, { x: 540, y: 420, dur: 1.2, size: 72, color: '#7dffa8' }); }
      else if (t < a + 2.6) { C = { cam: v3(-2, 2, 4), look: v3(-4, 6, -12), fov: 52, raw: true }; T.S('gh', 'GLASS HOUSES', null, a + 1.45, { x: 540, y: 420, dur: 1.1, size: 72, color: '#3ae0ff' }); }
      else { const f = skyFish[0].g.position; C = { cam: f.clone().add(v3(1.2, -2.2, 6.5)), look: f.clone(), fov: 46, raw: true }; T.S('fs', 'FISH. IN THE SKY.', null, a + 2.7, { x: 540, y: 420, dur: 1.5, size: 66, color: '#ffd040' }); }
      break; }
    case 3: { // "Then Dex moved in. Dex was matte." → everyone gasps, sunglasses slide
      put(dex, lerp(-12, -3, clamp((t - vs('dex')) / 1.5)), 0.5, Math.PI / 2 - 0.4, 0); const arrived = t > vs('dex') + 1.5;
      act(dex, 'flat', arrived ? bodyLife(t, 3) : walk((t - vs('dex')) * 4, 0.6), 0.4);
      folks.forEach((f, i) => { put(f, 1 + i * 1.4, -1.4 - (i % 2) * 1.2, -0.6 - i * 0.1, 0); act(f, arrived ? 'surprise' : 'beam', mix(bodyLife(t, 10 + i), arrived ? reactTo(t, vs('dex') + 1.55 + i * 0.08, 'startle') : {}, lookAt(f, headP(dex))), 0.5); });
      pupAt(t, 0.2, 1.2, -1.2, 'sit');
      if (!arrived) C = frameOn([...pts(dex), ...pts(folks[0], folks[1])], { dir: 0.2, elev: 0.08, fov: 50, pad: 1.1 });
      else { C = frameOn(face(dex), { dir: 1.0, elev: 0.02, fov: 38, pad: 1.3 }); lo.focusOn = headP(dex); T.S('matte', 'MATTE?!', null, vs('dex') + 1.55, { x: 540, y: 420, dur: 1.4, size: 96, color: '#ff4a3a', rot: -6 }); T.S('gasp', 'GASP', null, vs('dex') + 1.7, { x: 760, y: 560, dur: 0.9, size: 60 }); }
      break; }
    case 4: { // the mayor: "Young man. You're not reflecting anything." · Dex: "I'm just a normal color."
      put(dex, -3, 0.5, 0.6, 0); put(mayor, -1.2, 1.4, -1.1, 0); folks.forEach((f, i) => { put(f, 1 + i * 1.4, -1.6 - (i % 2) * 1.2, -0.8, 0); act(f, 'suspicious', mix(bodyLife(t, 10 + i), lookAt(f, headP(dex))), 0.4); });
      act(mayor, 'angry', mix(bodyLife(t, 4, { mood: 'proud' }), talkBeats(t, VO.reflect), { armLx: -0.5, armLz: 0.3 }, T.talking('Y') ? {} : lookAt(mayor, headP(dex))), 0.5);
      act(dex, 'bored', mix(bodyLife(t, 3), talkBeats(t, VO.normal), T.talking('D') ? {} : lookAt(dex, headP(mayor))), 0.4);
      if (t < vs('normal') - 0.05) { C = frameOn(face(mayor), { dir: -0.35, elev: 0.0, fov: 38, pad: 1.3 }); lo.focusOn = headP(mayor); sparkle('m1', headP(mayor).add(v3(0.3, 0.5, 0)), vs('reflect') + 0.3, 1.0, 80); }
      else { C = frameOn(face(dex), { dir: 0.15, elev: 0.0, fov: 38, pad: 1.3 }); lo.focusOn = headP(dex); }
      break; }
    case 5: { // polished → waxed → window cleaner · "Please stop."
      const a = vs('polish'), b1 = a + 1.25, b2 = a + 2.3; put(dex, -2, 0.5, 0.2, 0);
      const helpers = [folks[0], folks[1], folks[2]]; helpers.forEach((f, i) => { put(f, -2 + [-1.1, 1.1, 1.0][i], 0.5 + [0.3, 0.3, 0.7][i], [1.4, -1.4, -2.15][i], 0); });
      if (t < b1) { act(folks[0], 'determined', mix({ armRx: -1.5, armRz: 0.3 * Math.sin(t * 16) }, lookAt(folks[0], headP(dex))), 0.3); cloth.visible = true; grip(folks[0], cloth, { hand: 'R', kind: 'palm', size: 1.4 }); folks[1].visible = folks[2].visible = false;
        C = frameOn([...pts(dex), headP(folks[0])], { dir: 0.4, elev: 0.06, fov: 44, pad: 1.2 }); T.S('p1', 'POLISH', null, a + 0.1, { x: 540, y: 420, dur: 1.0, size: 80, color: '#3ae0ff' }); sparkle('p1s', headP(dex).add(v3(0.4, 0, 0.3)), a + 0.6); }
      else if (t < b2) { act(folks[1], 'determined', mix({ armRx: -1.4, armRz: -0.3 * Math.sin(t * 14) }, lookAt(folks[1], headP(dex))), 0.3); tin.visible = true; grip(folks[1], tin, { hand: 'L', kind: 'palm', size: 1.3 }); cloth.visible = true; grip(folks[1], cloth, { hand: 'R', kind: 'palm', size: 1.4 }); folks[0].visible = folks[2].visible = false;
        C = frameOn([...pts(dex), headP(folks[1])], { dir: -0.4, elev: 0.06, fov: 44, pad: 1.2 }); T.S('p2', 'WAX', null, b1 + 0.1, { x: 540, y: 420, dur: 0.9, size: 80, color: '#ff5aa8' }); }
      else { act(folks[2], 'grin', mix({ armRx: -1.5 }, lookAt(folks[2], headP(dex))), 0.3); spray.visible = true; grip(folks[2], spray, { hand: 'R', kind: 'up', size: 1.4 }); folks[0].visible = folks[1].visible = false;
        sprayMist.visible = true; sprayMist.position.copy(headP(dex)).add(v3(0, -0.4, 0.3)); sprayMist.userData.update(t);
        C = frameOn([...pts(dex), headP(folks[2])], { dir: -0.45, elev: 0.06, fov: 44, pad: 1.2 }); T.S('p3', 'WINDOW CLEANER', null, b2 + 0.1, { x: 540, y: 420, dur: 1.2, size: 66, color: '#7dffa8' }); T.S('psst', 'PSST PSST', headP(dex).add(v3(0.4, 0.2, 0.5)), b2 + 0.3, { dur: 1.0, size: 54 }); }
      act(dex, t > vs('stop') - 0.1 ? 'flat' : 'worried', mix(bodyLife(t, 3), talkBeats(t, VO.stop), { headX: Math.sin(t * 7) * 0.05 }), 0.3);
      if (t > vs('stop') - 0.1) { C = frameOn(face(dex), { dir: -0.4, elev: 0.0, fov: 36, pad: 1.3 }); lo.focusOn = headP(dex); }
      break; }
    case 6: { // NOON: the sun hits Glossbrook, everything reflects it, the whole town goes blind
      const hit = vs('noon') + 1.0, k = clamp((t - hit) / 0.6); noonFlare.visible = true; noonFlare.children.forEach(m => m.material.opacity = 0.25 * k);
      lift = 1.0 + k * 0.3 * (1 - clamp((t - hit - 1.2) / 1.5) * 0.6); /* blinding flash, then readable again */ folks.forEach((f, i) => { put(f, -5 + i * 2.6, -1.8 - (i % 2), 0.2 - i * 0.1, 0); act(f, k > 0.3 ? 'scared' : 'beam', mix(bodyLife(t, 10 + i), k > 0.3 ? BLIND : {}, reactTo(t, hit + 0.1 + i * 0.05, 'startle')), 0.6); });
      put(mayor, 1.4, 0.6, 0.1, 0); act(mayor, k > 0.3 ? 'scared' : 'beam', mix(bodyLife(t, 4), k > 0.3 ? BLIND : {}), 0.5); put(dex, -2.0, 1.4, 0.3, 0); act(dex, 'bored', bodyLife(t, 3), 0.3);
      pupAt(t, 3.2, 0.2, -0.6, 'sit'); if (k > 0.3) sparkle('dogglow', pup.position.clone().add(v3(0, 1.4, 0.4)), hit + 0.4, 1.4, 120);
      if (t < hit) { C = { cam: v3(0, 1.0, 9), look: v3(0, 18, -40), fov: 60, raw: true }; T.S('noon', '12:00', null, vs('noon') + 0.2, { x: 540, y: 420, dur: 1.0, size: 110, color: '#ffd040' }); }
      else if (t < vs('blind') + 1.4) { C = frameOn([...pts(mayor, folks[2], folks[3])], { dir: 0.1, elev: 0.08, fov: 50, pad: 1.1 }); shake = v3(Math.sin(t * 50), 0, 0).multiplyScalar(0.03 * (1 - k * 0.5)); T.S('blind', 'BLIND', null, vs('blind') + 1.4, { x: 540, y: 420, dur: 1.5, size: 110, color: '#ffffff' }); }
      else { C = frameOn([...pts(mayor, dex, folks[0], folks[1])], { dir: 0.2, elev: 0.15, fov: 54, pad: 1.1 }); }
      break; }
    case 7: { // only Dex can see — the mayor walks straight toward the lake (arms forward) → Dex runs and grabs his coat at the shore
      lift = 1.12; const u = clamp((t - vs('only') + 0.1) / 2.6); const mx = lerp(6, 13.4, u); put(mayor, mx, 0.8, Math.PI / 2, 0); act(mayor, 'scared', mix(walk(u * 10, 0.6), { armLx: -1.5, armRx: -1.5 }), 0.4);
      const grab = t > vs('only') + 2.4; put(dex, grab ? mx - 0.9 : lerp(-2, mx - 1.2, clamp((t - vs('only') - 0.6) / 1.8)), 0.8, Math.PI / 2, 0); act(dex, grab ? 'determined' : 'worried', grab ? { armRx: -1.6, armLx: -1.6, bodyX: -0.2 } : walk(t * 9, 1.1), 0.4);
      if (grab) mayor.position.x = Math.min(mayor.position.x, 13.2);
      if (t < vs('only') + 1.3) { C = frameOn(face(dex), { dir: 0.4, elev: 0.0, fov: 38, pad: 1.4 }); lo.focusOn = headP(dex); T.S('see', '👀 ONLY DEX', null, vs('only') + 0.1, { x: 540, y: 420, dur: 1.2, size: 70, color: '#ffd040' }); }
      else { const mid = mayor.position.clone().lerp(dex.position, 0.5); C = { cam: mid.clone().add(v3(-1.0, 1.6, 6.5)), look: mid.clone().add(v3(1.2, 1.0, 0)), fov: 52, raw: true }; T.S('lake', 'LAKE →', null, vs('only') + 1.4, { x: 700, y: 560, dur: 1.2, size: 70, color: '#3ae0ff' }); }
      break; }
    case 8: { // "You saved me! How?" — "Matte."
      put(mayor, 12.4, 0.8, -Math.PI / 2 + 0.5, 0); put(dex, 11.2, 0.9, Math.PI / 2 - 0.5, 0); act(mayor, 'surprise', mix(talkBeats(t, VO.saved), { armLx: -1.4, armRx: -1.4 }), 0.5); act(dex, t > vs('matte') - 0.1 ? 'smug' : 'flat', mix(bodyLife(t, 3), talkBeats(t, VO.matte)), 0.3);
      if (t < vs('matte') - 0.05) { C = frameOn(face(mayor), { dir: -0.45, elev: 0.0, fov: 38, pad: 1.3 }); lo.focusOn = headP(mayor); }
      else { C = frameOn(face(dex), { dir: 0.45, elev: 0.0, fov: 34, pad: 1.25 }); lo.focusOn = headP(dex); T.S('cool', '😎', headP(dex).add(v3(0.5, 0.5, 0)), vs('matte') + 0.2, { dur: 1.2, size: 90 }); }
      break; }
    case 9: { // everyone wears one matte thing now · the mayor picked a hat · Dex has a new best friend · the dog said no (still shining)
      folks.forEach((f, i) => { put(f, -5 + i * 2.2, -2.4 - (i % 2) * 0.8, 0.3 - i * 0.15, 0); act(f, 'beam', bodyLife(t, 10 + i), 0.5); });
      put(mayorHat, -0.6, 0.8, 0.2, 0); put(dex, 0.9, 0.8, -0.2, 0); act(mayorHat, 'beam', mix(bodyLife(t, 4), { armRx: -2.2, armRz: -0.5 }), 0.5); act(dex, 'grin', bodyLife(t, 3), 0.4);
      if (t < vs('now') + 2.6) { C = frameOn([...pts(...folks)], { dir: 0.1, elev: 0.1, fov: 52, pad: 1.05 }); T.S('m1x', 'ONE MATTE THING', null, vs('now') + 0.3, { x: 540, y: 420, dur: 2.0, size: 66, color: '#ffffff' }); }
      else if (t < vs('dog') - 0.05) { C = frameOn([...pts(mayorHat, dex)], { dir: 0.0, elev: 0.06, fov: 46, pad: 1.15 }); T.S('hat', 'MATTE HAT ✓', null, vs('now') + 2.7, { x: 540, y: 420, dur: 1.6, size: 70, color: '#7dffa8' }); T.S('bff', 'BEST FRIEND', null, vs('now') + 3.4, { x: 540, y: 560, dur: 1.4, size: 64, color: '#ffd040' }); }
      else { pupAt(t, 0, 2.0, 0.2, 'sit'); C = frameOn([pup.position.clone().add(v3(0, 1.35, 0)), pup.position.clone()], { dir: 0.2, elev: 0.08, fov: 40, pad: 1.7 }); lo.focusOn = pup.position.clone().add(v3(0, 1.0, 0.4)); sparkle('d1', pup.position.clone().add(v3(0.4, 1.4, 0.5)), vs('dog') + 0.2, 1.8, 120); T.S('no', 'NO.', null, vs('dog') + 0.4, { x: 540, y: 420, dur: 1.4, size: 110, color: '#ff4a3a' }); }
      break; }
    case 10: { // question + end card: the shiny plaza, Dex + the mayor in the middle, the dog sparkling
      folks.forEach((f, i) => { put(f, -4.5 + i * 3.0, -3.0 - (i % 2) * 0.6, 0.2 - i * 0.1, 0); act(f, 'beam', bodyLife(t, 10 + i), 0.5); }); put(mayorHat, -0.8, -0.6, 0.2, 0); put(dex, 0.8, -0.6, -0.2, 0); act(mayorHat, 'beam', bodyLife(t, 4), 0.5); act(dex, 'grin', bodyLife(t, 3), 0.4); pupAt(t, 2.0, 0.4, -0.4, 'sit');
      C = { cam: v3(0, 2.4, 8.5).lerp(v3(0, 2.2, 7.2), (t - sc.start) / 3.8), look: v3(0, 1.6, -2), fov: 50, raw: true }; kin = ['Are', 'YOU', 'glossy,', 'or', 'matte?']; break; }
  }
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 1.5, -4), fov: 55, raw: true };
  if (window.COVER) { hideAll(); mood = 'bright'; lo = { t, grain: 0.02, ca: 0.2 }; kin = null; put(dex, 0, 1.2, 0.1, 0); act(dex, 'bored', {}, 0.1); folks.forEach((f, i) => { put(f, [-2.6, -1.4, 1.4, 2.6][i], -1.0 - (i % 2) * 0.5, [0.5, 0.3, -0.3, -0.5][i], 0); act(f, 'surprise', mix(lookAt(f, headP(dex)), { armLx: -0.8, armRx: -0.8 }), 0.1); }); pupAt(5.0, -1.0, 2.2, 0.4, 'sit'); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside: false, night: 0, kin, kinT0: vs('question'), HL, shake, lift, kinColors: ['#fff', '#ffd24a', '#3ae0ff', '#fff', '#c8c8c8'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
