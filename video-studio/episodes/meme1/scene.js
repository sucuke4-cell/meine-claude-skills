// meme1 "In Our Town, Every House Has a Karate Cat… Ours Is Orange" — original story from the viral karate-cat / orange-cat memes. humor: strong.
// Locations: suburban street with porches + Mrs. Pryce's pool (x 0) · our living room at night (x 2600)
// Skill pass (MANDATORY): background → makeWorld town + horizonRing hills + treeWall (big-worlds, mood-skies; night → nightSky);
//   life → birds, butterflies, chimney smoke, leaves, fireflies at night (living-worlds); surfaces → asphalt/sidewalk/grassTufts (fine-details);
//   interior → buildRoom('living') (interiors); water → ripples + splash in the pool (living-water); people → body-motion + acting lookAt;
//   cats → block-style animal avatars (decision log: small animals stay blocky); look → cinematic-lens (DOF close-ups, motion blur on the flight);
//   framing → auto-frame (frameOn); first 2 s → hook-lab (cut at 1.6 s); light → setupStage punch (contrast in the light); ending → comeback-engine end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, treePine, building, contactShadow } from '../../shared/world_kit.js';
import { horizonRing, treeWall, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { fence, rbox, sack } from '../../shared/prop_kit.js';
import { smoke, birds, butterflies, leaves, motes, updateAll } from '../../shared/life_kit.js';
import { splash, ripples } from '../../shared/water_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { lookAt } from '../../shared/acting_kit.js';
import { walk, E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays, dustBurst } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage;
const sky = makeSky(0x6aa6ee, 0xffe2c4, 3000); scene.add(sky); stage.sky = sky; const clouds = cloudField(14, 1100, 150, 5); scene.add(clouds); scene.fog = new THREE.Fog(0xd8e4f0, 140, 1200);
const ns = nightSky({ seed: 12, moonAz: 0.25, moonEl: 0.3, moonSize: 1.4 }); scene.add(ns);

// ================= STREET (x 0): houses at z -14, front yards, sidewalk, road =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 180, style: 'town', seed: 77, clear: [{ x: 0, z: -4, r: 40 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 320, kind: 'hills', color: 0x5a8060, fogColor: 0xc8d8e0, seed: 4 }));
scene.add(treeWall({ center: v3(0, 0, -30), radius: 9, rows: 2, seed: 3, gaps: [{ a: Math.PI / 2, w: 2.6 }] }));
const HOUSES = [[-24, 0xa8d0e8, 0x3a5a7a], [-12, 0xf4dc90, 0x8a4a3a], [0, 0xf2b8a0, 0x5a3a2a], [12, 0xe0b8e0, 0x6a4a6a], [24, 0xb8e0b0, 0x4a6a4a]];
const houses = HOUSES.map(([x, w, r], i) => { const h = building({ w: 7, h: 4.6, d: 7, wallColor: w, roofColor: r, wall: 'siding', windowRows: 2, windowCols: 2, lit: 0.5, doorSide: i % 2 ? 1 : -1, chimney: i % 2 === 0, seed: 40 + i }); h.position.set(x, 0, -14); scene.add(h); return h; });
const road = new THREE.Mesh(new THREE.PlaneGeometry(120, 9), texMat(DT.asphalt(3), 14, 1.2)); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, 4); scene.add(road);
const walkway = new THREE.Mesh(new THREE.PlaneGeometry(120, 2.4), texMat(DT.sidewalk(0xc8c2b6, 4), 30, 0.6)); walkway.rotation.x = -Math.PI / 2; walkway.position.set(0, 0.03, -0.8); scene.add(walkway);
const lawn = new THREE.Mesh(new THREE.PlaneGeometry(120, 9), texMat(DT.grass(0x5aa040, 5), 20, 2)); lawn.rotation.x = -Math.PI / 2; lawn.position.set(0, 0.025, -6.4); scene.add(lawn);
scene.add(grassTufts(260, { x0: -30, x1: 30, z0: -10.5, z1: -10.1 }, { flowers: 0.3, seed: 21 })); scene.add(grassTufts(260, { x0: -30, x1: 30, z0: -2.7, z1: -2.3 }, { flowers: 0.3, seed: 22 }));   // grass only along the house wall + sidewalk: low cat cameras look over the open lawn (meme1 lesson: tufts covered the cats)
for (const x of [-18, -6, 6, 18]) { const f = fence(9.5, 0xf4f0e8); f.rotation.y = Math.PI / 2; f.position.set(x, 0, -6.2); scene.add(f); }

for (const [x, z, s] of [[-30, -3, 1], [30, -3, 2]]) { const t = treeRound(s, 1.1); t.position.set(x, 0, z); scene.add(t); }
for (const [x, z, s] of [[-36, -20, 4], [36, -22, 5]]) { const t = treePine(s, 1.3); t.position.set(x, 0, z); scene.add(t); }
// porch mats for the guard cats
const mats = [-24, -12, 0, 12, 24].map((x, i) => { const m = rbox(1.3, 0.05, 0.9, 0.02, mat([0x8a3a2a, 0x3a5a8a, 0xd8a030, 0x5a8a3a, 0x8a5aa8][i])); m.position.set(x + (i % 2 ? -1.6 : 1.6), 0.03, -9.6); scene.add(m); return m; });
// Mrs. Pryce's pool (her front yard, x 12)
const pool = new THREE.Group(); { const tile = mat(0xe8f0f4, { roughness: 0.4 }); for (const [w, d, x, z] of [[5.6, 0.4, 0, -1.9], [5.6, 0.4, 0, 1.9], [0.4, 4.2, -2.6, 0], [0.4, 4.2, 2.6, 0]]) { const b = rbox(w, 0.35, d, 0.05, tile); b.position.set(x, 0.17, z); pool.add(b); }
  const water = new THREE.Mesh(new THREE.PlaneGeometry(4.8, 3.4), new THREE.MeshStandardMaterial({ color: 0x3ac0e0, roughness: 0.08, metalness: 0.1, emissive: 0x0a4a6a, emissiveIntensity: 0.25 })); water.rotation.x = -Math.PI / 2; water.position.y = 0.22; pool.add(water); pool.userData.water = water;
  const ladderM = mat(0xd8dce0, { metalness: 0.8, roughness: 0.25 }); for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.03, 6, 14, Math.PI), ladderM); r.position.set(2.1 + s * 0.2, 0.4, 1.9); r.rotation.y = Math.PI / 2; pool.add(r); } }
pool.position.set(12, 0, -5.6); scene.add(pool);
const poolRip = ripples({ position: v3(12.6, 0.24, -5.4), t0: 0, radius: 1.8, rings: 4 }); scene.add(poolRip);
const life = [birds(7, v3(0, 26, -30), 24, 4), butterflies(4, v3(-2, 1.2, -6), 2.5, 0xffd040, 5), leaves(24, { x0: -14, x1: 14, y0: 0.3, y1: 5, z0: -10, z1: 2 }, undefined, 6),
  smoke(houses[0].localToWorld(v3(-2, 5.6, -1.5)), { height: 5 }), smoke(houses[2].localToWorld(v3(-2, 5.6, -1.5)), { height: 5 })];
life.forEach(o => scene.add(o));
const nightFlies = motes(40, { x0: -8, x1: 18, y0: 0.4, y1: 3, z0: -9, z1: -2 }, 0xd8ff80, 0.05, 9); scene.add(nightFlies);
const rays = godRays({ pos: v3(-4, 20, -12), dir: v3(0.3, -1, 0.4), length: 22, radius: 2.0, count: 5, opacity: 0.1 }); scene.add(rays);
// ================= LIVING ROOM (x 2600), night =================
const KX = 2600; const room = buildRoom('living', { w: 11, d: 9, h: 4.8 }); room.group.position.set(KX, 0, 0); scene.add(room.group); room.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const WIN = v3(KX - 5.5 + 0.3, 0, -1.8); const MX = KX + 1.6, MZ = 2.4;   // Mango's sleeping spot: open floor in front of the table   // window in the left wall (room_kit windowWall 'left')
const moonBeam = godRays({ pos: v3(KX - 5.6, 3.6, -1.8), dir: v3(1, -0.55, 0.15), length: 7, radius: 0.7, count: 3, opacity: 0.12, color: 0xb8c8ff }); scene.add(moonBeam);

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const cat = (name, fur, gi, belt, seed, o = {}) => mk(name, { seed, scale: 0.2, skin: fur, animal: { kind: 'cat', inner: 0xf0a8a0, light: o.light ?? 0xfff0dc }, shirt: gi ? 'tunic' : 'tee', color: gi ? 0xf6f4ee : fur, sleeve: gi ? 0xf6f4ee : fur, pants: gi ? 0xf6f4ee : fur, shoes: o.paws ?? 0xfff0dc, belt, face: {}, ...o });
const mango = cat('Mango', 0xec8a2c, false, null, 5, { paws: 0xec8a2c, light: 0xf8e4c8 }); mango.userData.P.tail.scale.setScalar(1.7);   // a big tail the burglar can step on
const blackCat = cat('Blackbelt', 0x2e2e34, true, 0x111111, 6, { light: 0x5a5a62, paws: 0x2e2e34 });
const brownCat = cat('Brownbelt', 0x9a9aa0, true, 0x6a3a1a, 7, { light: 0xe8e8ec, paws: 0xe8e8ec });
const blueCat = cat('Bluebelt', 0xe8dcc8, true, 0x2a5ad0, 8, { light: 0x6a5040, paws: 0x6a5040 });
const pryce = mk('Mrs. Pryce', { seed: 21, scale: 0.4, skin: 0xf2d8c8, shirt: 'coat', color: 0xb08ac8, sleeve: 0xb08ac8, pants: 0x4a3a5a, hair: { style: 'bun', color: 0xd8d8dc }, glasses: 'round', face: {} });
const burglar = mk('Burglar', { seed: 22, scale: 0.42, skin: 0xe8c0a0, shirt: 'tee', color: 0x1e1e24, sleeve: 0x1e1e24, stripe: 0xf0f0f0, pants: 0x1a1a20, hat: 'beanie', hatColor: 0x18181c, gloves: 0x101012, face: {} });
const officer = mk('Officer', { seed: 23, scale: 0.42, skin: 0xb07a52, shirt: 'uniform', color: 0x1e2e5a, sleeve: 0x1e2e5a, pants: 0x1a2440, hat: 'cap', hatColor: 0x1e2e5a, hair: { style: 'slick', color: 0x1a1010 }, face: {} });
const loot = sack(0x8a7a5a); loot.scale.setScalar(0.6); scene.add(loot);
// Mango's belts: the one he is chewing (hook / scene 2) and the black belt (scene 10)
const beltStrip = c => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.02, 0.55), mat(c, { roughness: 0.6 })); b.position.z = 0.25; g.add(b); scene.add(g); return g; };
const chewBelt = beltStrip(0x8a8a8a), newBelt = beltStrip(0x111111);
const medal = new THREE.Group(); { const ribbon = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.06, 0.02), mat(0xd83a3a)); medal.add(ribbon); } scene.add(medal);
const flash = new THREE.PointLight(0xffffff, 0, 10, 1.5); scene.add(flash);
const sirenR = new THREE.PointLight(0xff2a2a, 0, 16, 1.4), sirenB = new THREE.PointLight(0x2a5aff, 0, 16, 1.4); scene.add(sirenR, sirenB);
const splashBig = splash({ position: v3(12.3, 0.25, -5.6), t0: vs('kick') + 4.25, power: 1.3, count: 90 }); scene.add(splashBig);
const poolRip2 = ripples({ position: v3(12.3, 0.24, -5.6), t0: vs('kick') + 4.3, radius: 2.0, rings: 5, period: 1.2 }); scene.add(poolRip2);
const dustKick = dustBurst({ pos: v3(KX + 1.6, 0, 2.4), t0: vs('hiyah') + 0.05, size: 0.6, color: 0xc8b8a0 }); scene.add(dustKick);
const lens = addLens(stage);
const end = endCard({ t0: vs('question') + 0.6, teaser: 'Another meme town tomorrow', cta: 'FOLLOW', share: 'Send this to someone with an orange cat' });
const T = storyTools(stage, TL, { P: [pryce], B: [burglar], O: [officer], C: [mango] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /mango|orange/i, key: /karate|belt/i, red: /burglar|mistake|pool/i, green: /black/i });
const cut = cuts(stage.renderer.domElement, [['whip', 1.6], ['whip', vs('belts') - 0.08], ['whip', vs('belts') + 1.7, { dir: -1 }], ['zoomBlur', vs('ate') - 0.05], ['swipe', vs('sleeps') - 0.1, { color: '#ffd24a' }],
  ['dip', vs('night') - 0.2, { half: 0.3 }], ['zoomBlur', vs('mistake') - 0.05], ['flash', vs('hiyah') - 0.05, { half: 0.1 }], ['whip', vs('kick') + 3.0], ['dip', vs('who') - 0.2, { half: 0.2 }], ['swipe', vs('blackbelt') - 0.12, { color: '#7dffa8' }]]);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];   // close-up box (head + shoulders)
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
// karate poses for block avatars (cats): guard, punch (alternating), front kick, spin kick (k 0..1)
const KA = {
  guard: t => ({ armLx: -1.5, armRx: -1.1, armLz: 0.35, armRz: -0.35, legL: 0.35, legR: -0.35, bodyX: 0.08, hipY: -0.12 + Math.sin(t * 6) * 0.02 }),
  punch: t => { const s = Math.sin(t * 13); return { armLx: s > 0 ? -1.6 : -1.0, armRx: s > 0 ? -1.0 : -1.6, armLz: 0.1, armRz: -0.1, legL: 0.35, legR: -0.35, bodyY: s * 0.25, hipY: -0.1 }; },
  kick: (t, k = 1) => ({ armLx: -1.3, armRx: -0.4, armLz: 0.5, armRz: -0.7, legR: -1.75 * k, legL: 0.15, bodyX: -0.25 * k, hipY: 0.15 * k }),
  sleep: t => ({ legL: -1.5, legR: -1.5, headX: 0.4, bodyX: 0.3 + Math.sin(t * 1.7) * 0.025, armLx: -0.35, armRx: -0.35, armLz: 0.1, armRz: -0.1 }),
};
const catAct = (c, face, pose, y = 0) => { act(c, face, pose, 0.5); if (y) c.position.y = y; };
const sitY = c => -2.0 * c.scale.x;
const hideAll = () => { [mango, blackCat, brownCat, blueCat, pryce, burglar, officer, loot, chewBelt, newBelt, medal].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); flash.intensity = 0; sirenR.intensity = sirenB.intensity = 0; };
const guards = (t, mode) => { [[blackCat, -10.4, 'punch'], [brownCat, -22.4, 'kick'], [blueCat, 22.4, 'guard']].forEach(([c, x, m], i) => { put(c, x, -9.4, 0.15, 0); const mm = mode || m;
  act(c, 'determined', mm === 'kick' ? KA.kick(t, 0.5 + 0.5 * Math.abs(Math.sin(t * 3 + i))) : KA[mm](t + i), 0.5); }); };
const mangoSleep = (t, x = 1.6, z = -9.5, ry = 0.2) => { put(mango, x, z, ry, 0); act(mango, 'sleep', KA.sleep(t), 0.2); mango.position.y = -2.0 * mango.scale.x; mango.userData.P.tail.rotation.y = Math.sin(t * 0.7) * 0.2; };
const zzz = (id, at, t0, dur = 1.6) => T.S(id, 'Z z z', at, t0, { dur, size: 64, color: '#bfe4ff' });

window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(life, t); nightFlies.userData.update(t); rays.userData.update(t); moonBeam.userData.update(t); poolRip.userData.update(t); poolRip2.userData.update(t); splashBig.userData.update(t); dustKick.userData.update(t); end.update(t); room.update && room.update(t);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.25 }, kin = null, shake = null, inside = false, night = 0;
  switch (sc.id) {
    case 1: { // HOOK: frame 0 = black-belt cat punching on its porch (big, colourful, action) → whip at 1.6 s → street of karate cats → "Ours is orange": Mango asleep
      guards(t);
      if (t < 1.6) { C = frameOn([headP(blackCat).add(v3(0, 0.2, 0)), blackCat.position], { dir: 0.25, elev: 0.06, fov: 40, pad: 2.2 }); lo.focusOn = headP(blackCat); T.S('hiya1', 'HI-YAH!', null, 0.15, { x: 760, y: 560, dur: 1.3, size: 84, color: '#ffd24a', rot: 8 }); }
      else if (t < vs('hook') + 2.75) { const u = (t - 1.6) / (vs('hook') + 2.75 - 1.6); C = frameOn([headP(blueCat).add(v3(0, 0.3, 0)), blueCat.position], { dir: -0.35 + u * 0.3, elev: 0.08, fov: 40, pad: 2.0 }); lo.focusOn = headP(blueCat); }
      else { mangoSleep(t); C = frameOn([headP(mango).add(v3(0, 0.3, 0)), mango.position], { dir: 0.2, elev: 0.15, fov: 38, pad: 2.6 }); lo.focusOn = headP(mango); zzz('z1', headP(mango).add(v3(0.2, 0.4, 0)), vs('hook') + 2.9); }
      break; }
    case 2: { // belts: black belt (punch) · brown belt (kick) · Mango ate his belt
      guards(t); const b = vs('belts');
      if (t < b + 1.7) { C = frameOn([headP(blackCat), blackCat.position], { dir: -0.3, elev: 0.05, fov: 40, pad: 2.0 }); lo.focusOn = headP(blackCat); T.S('bb', 'BLACK BELT', null, b + 0.1, { x: 540, y: 420, dur: 1.5, size: 74, color: '#ffffff' }); }
      else if (t < vs('ate') - 0.05) { C = frameOn([headP(brownCat), brownCat.position], { dir: 0.35, elev: 0.05, fov: 40, pad: 2.0 }); lo.focusOn = headP(brownCat); T.S('brb', 'BROWN BELT', null, b + 1.75, { x: 540, y: 420, dur: 1.5, size: 74, color: '#c8864a' }); }
      else { put(mango, 1.6, -9.5, 0.2, 0); act(mango, 'grin', mix(KA.sleep(t), { headX: -0.05, armLx: -1.3, armRx: -1.3 }), 0.4); mango.position.y = -2.0 * mango.scale.x;
        chewBelt.visible = true; chewBelt.position.copy(headP(mango)).add(v3(0, -0.16, 0.1)); chewBelt.rotation.set(0.9 + Math.sin(t * 14) * 0.15, 0.2, 0);
        C = frameOn([headP(mango).add(v3(0, 0.2, 0)), mango.position], { dir: 0.15, elev: 0.08, fov: 36, pad: 2.4 }); lo.focusOn = headP(mango); T.S('belt0', 'BELT: 0', null, vs('ate') + 0.3, { x: 540, y: 420, dur: 1.4, size: 84, color: '#ff4a3a' }); T.S('chomp', 'CHOMP', headP(mango).add(v3(0.3, 0.2, 0)), vs('ate') + 0.5, { dur: 0.8, size: 60 }); }
      break; }
    case 3: { // Mrs. Pryce over the fence: "That cat failed karate school. Twice. He fell asleep during the exam."
      mangoSleep(t, 3.2, -8.6, -0.5); put(pryce, 7.4, -7.4, -0.35, 0);
      act(pryce, 'suspicious', mix(bodyLife(t, 4, { mood: 'proud' }), talkBeats(t, VO.failed), { armLx: -1.6, armLz: 0.2 }), 0.5);
      const cu = t > vs('failed') + 2.6;
      C = cu ? frameOn(face(pryce), { dir: -0.15, elev: 0.02, fov: 36, pad: 1.3 }) : frameOn([...pts(pryce), mango.position], { dir: -0.25, elev: 0.1, fov: 48, pad: 1.2 });
      if (cu) lo.focusOn = headP(pryce); T.S('x2', 'FAILED ×2', null, vs('failed') + 1.6, { x: 540, y: 420, dur: 1.2, size: 80, color: '#ff4a3a' });
      if (t > vs('failed') + 3.0) T.S('exam', 'EXAM: 💤', null, vs('failed') + 3.0, { x: 540, y: 560, dur: 1.8, size: 72 });
      break; }
    case 4: { // 19 hours a day: asleep on the fence post, in a flowerpot spot, on the mailbox → the other 5: staring at nothing
      const a = vs('sleeps'), w = (ve('sleeps') - a);
      if (t < a + w * 0.33) { mangoSleep(t, 12, -2.1, 0.0); mango.position.y = 0.82; C = frameOn([headP(mango), mango.position], { dir: 0.15, elev: 0.05, fov: 38, pad: 2.4 }); T.S('h19', '19 HOURS', null, a + 0.1, { x: 540, y: 400, dur: w * 0.66, size: 96, color: '#ffd24a' }); }
      else if (t < a + w * 0.62) { put(mango, -2.4, 2.4, 0.3, 0); mango.rotation.x = -Math.PI / 2; mango.position.y = 0.2; act(mango, 'sleep', { legL: -0.6, legR: -0.9, armLx: -2.6, armRx: -2.4 }, 0.1);
        C = { cam: v3(-2.4, 2.6, 4.2), look: v3(-2.4, 0.1, 1.9), fov: 44, raw: true }; zzz('z2', v3(-2.2, 0.8, 1.9), a + w * 0.35); T.S('road', 'IN THE ROAD', null, a + w * 0.36, { x: 540, y: 560, dur: 1.0, size: 68, color: '#ff4a3a' }); }
      else { put(mango, 1.6, -9.5, 0.1, 0); act(mango, 'bored', mix(KA.sleep(t), { headX: -0.1, bodyX: 0 }), 0.3); mango.position.y = -2.0 * mango.scale.x;
        C = frameOn([headP(mango).add(v3(0, 0.25, 0)), mango.position], { dir: 0.1, elev: 0.05, fov: 36, pad: 2.3 }); lo.focusOn = headP(mango); T.S('think', '…sleep?', headP(mango).add(v3(0.35, 0.45, 0)), a + w * 0.66, { dur: 2.0, size: 58, color: '#bfe4ff' }); }
      break; }
    case 5: { // NIGHT, living room: the window opens, the burglar climbs in: "Nice kitty. Good, sleepy kitty."
      inside = true; mood = 'night'; night = 1; mangoSleep(t, KX + 1.6, 2.4, 1.1);
      const inT = vs('night') + 0.6, u = clamp((t - inT) / 1.6), bx = lerp(KX - 5.6, KX - 3.4, u);
      if (t < vs('kitty') - 0.05) { put(burglar, bx, -1.4 + u * 0.6, Math.PI / 2 - 0.2, 0); burglar.position.y = lerp(1.2, 0, E.out(u)); } else put(burglar, MX - 1.7, MZ - 0.9, Math.PI / 2 - 0.4, 0); loot.visible = true; grip(burglar, loot, { kind: 'hang', hand: 'R', size: 0.9 });
      act(burglar, 'smug', mix(u < 1 ? walk(u * 4, 0.8) : bodyLife(t, 6, { mood: 'nervous' }), talkBeats(t, VO.kitty), { bodyX: 0.35, armRx: -0.6 }, T.talking('B') ? {} : lookAt(burglar, headP(mango))), 0.4);
      if (t < vs('kitty') - 0.05) { C = { cam: v3(KX + 1.5, 2.2, 4.2), look: v3(KX - 3.6, 1.4, -1.2), fov: 50, raw: true }; T.S('creak', 'creeeak…', null, vs('night') + 0.5, { x: 300, y: 560, dur: 1.4, size: 58, color: '#bfe4ff', rot: -6 }); }
      else { C = frameOn([headP(burglar), headP(mango)], { dir: 0.9, elev: 0.08, fov: 44, pad: 1.4 }); lo.focusOn = headP(burglar); }
      break; }
    case 6: { // the burglar steps on Mango's tail … "Big mistake."
      inside = true; mood = 'night'; night = 1; mangoSleep(t, KX + 1.6, 2.4, 1.1); const step = vs('tail') + 0.9, pressed = t > step;
      put(burglar, lerp(MX - 2.2, MX - 1.05, clamp((t - vs('tail')) / 0.9)), MZ - 0.45, Math.PI / 2, 0); loot.visible = true; grip(burglar, loot, { kind: 'hang', hand: 'R', size: 0.9 });
      act(burglar, pressed ? 'worried' : 'smug', mix(walk(clamp((t - vs('tail')) / 0.9) * 3, 0.7), { bodyX: 0.3 }, pressed ? reactTo(t, step + 0.1, 'startle') : {}), 0.4);
      if (pressed) mango.userData.P.tail.rotation.y = 0;
      if (t < vs('mistake') - 0.05) { C = { cam: v3(MX + 0.2, 0.75, MZ + 2.3), look: v3(MX - 0.3, 0.3, MZ - 0.2), fov: 50, raw: true }; T.S('squish', 'SQUISH', v3(MX - 0.9, 0.7, MZ - 0.4), step, { dur: 0.9, size: 74, color: '#ff4a3a' }); }
      else { C = frameOn(face(mango), { dir: 0.9, elev: 0.0, fov: 34, pad: 1.4 }); lo.focusOn = headP(mango); }
      break; }
    case 7: { // "But Mango wasn't asleep. He opened one eye." → crash zoom → "HI-YAH!" (Mango leaps into his karate stance)
      inside = true; mood = 'night'; night = 1; put(burglar, MX - 0.8, MZ - 0.7, Math.PI / 2 - 0.3, 0); loot.visible = true; grip(burglar, loot, { kind: 'hang', hand: 'R', size: 0.9 });
      const up = t > vs('hiyah') - 0.1;
      act(burglar, up ? 'scared' : 'worried', mix(up ? reactTo(t, vs('hiyah'), 'startle') : {}, { bodyX: up ? -0.2 : 0.2 }), 0.4);
      if (!up) { mangoSleep(t, KX + 1.6, 2.4, 1.1); act(mango, t > vs('eye') + 1.3 ? 'sideeye' : 'sleep', KA.sleep(t), 0.2); mango.position.y = -2.0 * mango.scale.x;
        const z = clamp((t - vs('eye') - 1.2) / 0.4); C = frameOn(face(mango), { dir: 0.9, elev: 0.0, fov: 34 - z * 12, pad: 1.4 - z * 0.3 }); lo.focusOn = headP(mango); if (z > 0) shake = v3(Math.sin(t * 50), 0, 0).multiplyScalar(0.01); }
      else { const j = clamp((t - vs('hiyah') + 0.1) / 0.35); put(mango, MX + 0.2, MZ - 0.2, -1.4, 0); act(mango, 'angry', KA.guard(t), 0.6); mango.position.y = Math.sin(j * Math.PI) * 0.6;
        C = frameOn([headP(mango), mango.position, headP(burglar)], { dir: 0.15, elev: -0.05, fov: 46, pad: 1.25 }); T.S('hiyah', 'HI-YAH!', null, vs('hiyah'), { x: 540, y: 470, dur: 0.9, size: 120, color: '#ffd24a', rot: -6 }); flash.intensity = 6 * (1 - j); flash.position.set(MX, 1.5, MZ + 1); }
      break; }
    case 8: { // "Kick. Then another kick. Then a spin kick." → the burglar flies out of the window, over the fence, into Mrs. Pryce's pool (exterior, night)
      const k0 = vs('kick'), k1 = k0 + 0.85, k2 = k0 + 1.95, out = k0 + 3.0;
      if (t < out) { inside = true; mood = 'night'; night = 1; loot.visible = true;
        const hit = t < k1 ? (t - k0) / 0.85 : t < k2 ? (t - k1) / 1.1 : (t - k2) / 1.05, n = t < k1 ? 0 : t < k2 ? 1 : 2;
        const bx = MX - 0.8 - n * 0.9 - E.out(clamp(hit * 2)) * 0.6; put(burglar, bx, MZ - 0.7, Math.PI / 2 - 0.3, 0); grip(burglar, loot, { kind: 'hang', hand: 'R', size: 0.9 });
        act(burglar, 'scared', mix(reactTo(t, [k0, k1, k2][n] + 0.25, 'startle'), { bodyX: -0.3 * Math.sin(clamp(hit * 2) * Math.PI) }), 0.4);
        const mx = bx + 0.9; put(mango, mx, MZ - 0.5, -Math.PI / 2 + 0.3, 0); mango.position.y = n === 2 ? Math.sin(clamp(hit * 1.4) * Math.PI) * 0.7 : 0;
        if (n === 2) mango.rotation.y = -Math.PI / 2 + clamp(hit * 1.4) * Math.PI * 2;
        act(mango, 'angry', KA.kick(t, Math.sin(clamp(hit * 2.2) * Math.PI)), 0.5);
        C = frameOn([headP(mango), mango.position, headP(burglar), burglar.position], { dir: 0.45 + n * 0.2, elev: 0.04, fov: 46, pad: 1.25 });
        T.S('k1', 'KICK!', null, k0 + 0.25, { x: 330, y: 480, dur: 0.6, size: 90, color: '#ffffff', rot: -8 }); T.S('k2', 'KICK!', null, k1 + 0.25, { x: 750, y: 480, dur: 0.6, size: 90, color: '#ffffff', rot: 8 });
        T.S('k3', 'SPIN KICK!!', null, k2 + 0.3, { x: 540, y: 430, dur: 0.75, size: 96, color: '#ffd24a' }); if ([k0, k1, k2].some(x => t > x + 0.25 && t < x + 0.4)) shake = v3(Math.sin(t * 70), Math.cos(t * 60), 0).multiplyScalar(0.06); }
      else { mood = 'night'; night = 1; const u = clamp((t - out) / 1.25); const A = v3(0, 2.6, -10.4), B = v3(12.3, 0.1, -5.6);
        const p = A.clone().lerp(B, u); p.y = lerp(A.y, B.y, u) + Math.sin(u * Math.PI) * 4.2; put(burglar, p.x, p.z, -Math.PI / 2, 0); burglar.position.y = p.y; burglar.rotation.z = u * Math.PI * 3;
        act(burglar, 'scared', { armLx: -2.8, armRx: -2.8, legL: 0.6, legR: -0.6 }, 0.3); if (u >= 1) { burglar.position.y = -0.55; burglar.rotation.z = 0; act(burglar, 'confused', { armLx: -2.9, armRx: -0.2 }, 0.3); }
        const bp = burglar.position.clone(); C = { cam: bp.clone().add(v3(1.5, 2.6, 6.8)), look: bp.clone().add(v3(0, 0.6, 0)), fov: 52, raw: true }; if (u < 1) lo.blur = { x: 1, y: -0.2, amt: 0.3 };
        T.S('wee', 'WHEEEE', null, out + 0.1, { x: 300, y: 420, dur: 1.0, size: 70, color: '#bfe4ff', rot: -10 }); T.S('splash', 'SPLASH', null, out + 1.25, { x: 700, y: 560, dur: 1.0, size: 90, color: '#46d6e0' }); }
      break; }
    case 9: { // police at the pool, red/blue lights: "Okay. Who did this?" → Mango on the edge, licking his paw: "Meow."
      mood = 'night'; night = 1; put(burglar, 12.6, -5.2, 0.4, 0); burglar.position.y = -0.55; act(burglar, 'cry', { armLx: -0.3, armRx: -0.3 }, 0.3);
      put(officer, 8.0, -4.4, 1.2, 0); act(officer, 'confused', mix(bodyLife(t, 7), talkBeats(t, VO.who), { armRx: -1.0, armRz: 0.3 }, T.talking('O') ? {} : lookAt(officer, headP(mango))), 0.5);
      put(mango, 10.1, -3.4, -0.4, 0); mango.position.y = 0.0; act(mango, t > vs('meow') - 0.1 && t < ve('meow') + 0.2 ? 'flat' : 'sleepy', mix(KA.sleep(t), { headX: 0.1, armRx: -1.5 + Math.sin(t * 9) * 0.2, armRz: 0.35 }), 0.3); mango.position.y = -2.0 * mango.scale.x;
      sirenR.intensity = 8 * Math.max(0, Math.sin(t * 9)); sirenB.intensity = 8 * Math.max(0, -Math.sin(t * 9)); sirenR.position.set(6, 3, 0); sirenB.position.set(8, 3, 1);
      if (t < vs('meow') - 0.15) C = frameOn([headP(officer), officer.position, burglar.position.clone().add(v3(0, 1, 0))], { dir: 0.45, elev: 0.08, fov: 48, pad: 1.2 });
      else { C = frameOn(face(mango), { dir: -0.35, elev: 0.15, fov: 36, pad: 1.5 }); lo.focusOn = headP(mango); }
      break; }
    case 10: { // next day: Mrs. Pryce ties a black belt on Mango → he eats it → she doesn't trust him
      guards(t, 'guard'); put(pryce, 3.3, -9.2, -1.1, 0); const eatT = vs('blackbelt') + 2.0;
      act(pryce, t > eatT + 0.6 ? 'suspicious' : 'flat', mix(bodyLife(t, 4), { armLx: -1.2, armRx: -1.2 }, lookAt(pryce, headP(mango))), 0.4);
      put(mango, 1.6, -8.6, 0.4, 0); act(mango, t > eatT ? 'grin' : 'beam', { armLx: -2.6, armRx: -2.6 }, 0.6);
      if (t < eatT) { newBelt.visible = true; newBelt.position.copy(mango.position).add(v3(0, 0.34, 0.17)); newBelt.rotation.set(0, Math.PI / 2, 0); newBelt.scale.set(1, 1, 0.8); T.S('bb2', 'BLACK BELT ✓', null, vs('blackbelt') + 0.6, { x: 540, y: 420, dur: 1.4, size: 74, color: '#7dffa8' }); }
      else { newBelt.visible = true; newBelt.position.copy(headP(mango)).add(v3(0, -0.16, 0.1)); newBelt.rotation.set(0.9 + Math.sin(t * 14) * 0.15, 0.2, 0); newBelt.scale.set(1, 1, Math.max(0.2, 1 - (t - eatT) * 0.6)); T.S('ate2', 'CHOMP', headP(mango).add(v3(0.3, 0.2, 0)), eatT + 0.1, { dur: 0.8, size: 64 }); }
      C = t < eatT + 1.2 ? frameOn([headP(mango).add(v3(0, 0.3, 0)), mango.position, headP(pryce)], { dir: 0.15, elev: 0.06, fov: 44, pad: 1.2 }) : frameOn(face(pryce), { dir: -0.75, elev: 0.02, fov: 36, pad: 1.3 });
      if (t >= eatT + 1.2) lo.focusOn = headP(pryce);
      break; }
    case 11: { // the question + end card: Mango asleep again on his mat, the karate cats training behind him
      guards(t); mangoSleep(t); C = { cam: v3(2.4, 1.0, -5.6).lerp(v3(2.6, 1.6, -4.2), (t - sc.start) / 3), look: v3(1.2, 0.5, -9.6), fov: 46, raw: true };
      zzz('z3', headP(mango).add(v3(0.2, 0.4, 0)), sc.start + 0.2, 3); kin = ['Be', 'honest.', 'Guard', 'cat,', 'or', 'pillow?']; break; }
  }
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 1, -8), fov: 55, raw: true };
  // night sky only outside at night; day sky + clouds otherwise
  ns.visible = !!night && !inside; if (ns.visible) ns.userData.update(t, camera); clouds.visible = !night; nightFlies.visible = !!night;
  sky.userData.setColors(night ? 0x1a2a50 : 0x6aa6ee, night ? 0x3a4a70 : 0xffe2c4); scene.fog.color.setHex(night ? 0x2a3450 : 0xd8e4f0);
  houses.forEach(h => (h.userData.windowMats || []).forEach((m, i) => { if (m.emissiveIntensity !== undefined) m.emissiveIntensity = night ? (i % 3 ? 1.4 : 0.3) : 0.3; }));
  if (window.COVER) { hideAll(); mood = 'bright'; night = 0; lo = { t, grain: 0.02, ca: 0.2 }; kin = null; guards(5.3);
    put(mango, 0.15, 2.0, 0.45, 0); act(mango, 'angry', KA.kick(5.3, 1), 0.2); mango.position.y = 0.25; put(burglar, -0.9, -0.6, 0.5, 0); act(burglar, 'scared', { armLx: -2.9, armRx: -2.9, armLz: -0.3, armRz: 0.3, bodyX: -0.3 }, 0.2); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night, kin, kinT0: vs('question'), HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff', '#46d6e0'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
