// meme2 "In Our Town, You Never Say I Love You. You Flex It." — original story from the viral "bicep heart" flex trend. humor: strong.
// Locations: town square (x 0) · Leo's bedroom (x 2600) · Mia's birthday party in a backyard at golden hour (x 700)
// Skill pass (MANDATORY): background → makeWorld town + horizonRing hills + treeWall (big-worlds, mood-skies);
//   life → birds, bunting, butterflies, leaves, chimney smoke, sparkles (living-worlds); surfaces → cobble/grass + grassTufts (fine-details);
//   interior → buildRoom('bedroom') (interiors); people → body-motion (bodyLife/talkBeats/reactTo) + acting lookAt; NEW: elbows + biceps (avatars_block o.elbows, FLEX poses);
//   props → hand-props (dumbbell, spoon, cat); fx → magicBurst confetti on Brock's flex (vfx); look → cinematic-lens (DOF close-ups);
//   framing → auto-frame (frameOn); first 2 s → hook-lab (cut at 1.4 s); light → setupStage punch; ending → comeback-engine end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, treePine, building, contactShadow } from '../../shared/world_kit.js';
import { horizonRing, treeWall } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { fence, rbox, bench, table, TEX } from '../../shared/prop_kit.js';
import { smoke, birds, butterflies, leaves, bunting, motes, updateAll } from '../../shared/life_kit.js';
import { magicBurst } from '../../shared/fx_kit.js';
import { makeBlockAvatar, FLEX } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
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
const sky = makeSky(0x6aa6ee, 0xffe2c4, 3000); scene.add(sky); stage.sky = sky; scene.add(cloudField(14, 1100, 150, 8)); scene.fog = new THREE.Fog(0xd8e4f0, 140, 1200);

// ================= TOWN SQUARE (x 0) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 180, style: 'town', seed: 91, clear: [{ x: 0, z: -4, r: 36 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 320, kind: 'hills', color: 0x5a8060, fogColor: 0xc8d8e0, seed: 6 }));
const SQH = [[-16, 0xf4dc90, 0x8a4a3a], [-5, 0xa8d0e8, 0x3a5a7a], [6, 0xf2b8a0, 0x5a3a2a], [17, 0xb8e0b0, 0x4a6a4a]];
const houses = SQH.map(([x, w, r], i) => { const h = building({ w: 8, h: 5.2, d: 7, wallColor: w, roofColor: r, wall: i % 2 ? 'brick' : 'plaster', windowRows: 2, windowCols: 3, lit: 0.4, doorSide: 1, chimney: i % 2 === 0, seed: 70 + i }); h.position.set(x, 0, -15); scene.add(h); return h; });
const square = new THREE.Mesh(new THREE.PlaneGeometry(90, 26), texMat(TEX.cobble(0xb0a490, 7), 16, 4.6)); square.rotation.x = -Math.PI / 2; square.position.set(0, 0.02, -2); scene.add(square);
scene.add(grassTufts(260, { x0: -30, x1: 30, z0: -11.4, z1: -10.9 }, { flowers: 0.35, seed: 31 }));
for (const x of [-10, 10]) { const b = bench(2.0); b.position.set(x, 0, -8.6); scene.add(b); }
for (const [x, z, s] of [[-26, -6, 1], [26, -6, 2], [-30, 6, 3], [30, 6, 4]]) { const t = treeRound(s, 1.2); t.position.set(x, 0, z); scene.add(t); }
for (const [x, z, s] of [[-40, -24, 5], [40, -26, 6]]) { const t = treePine(s, 1.3); t.position.set(x, 0, z); scene.add(t); }
const stroller = new THREE.Group(); { const bm = mat(0x5ab0d8), wm = mat(0x2a2a2a); const tub = rbox(0.9, 0.55, 0.6, 0.12, bm); tub.position.y = 0.75; stroller.add(tub); const hood = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), bm); hood.scale.set(1, 0.9, 0.8); hood.rotation.z = Math.PI / 2; hood.position.set(-0.35, 0.95, 0); hood.visible = false; stroller.add(hood);   // hood off: it covered the baby
  for (const [x, z] of [[-0.35, 0.3], [0.35, 0.3], [-0.35, -0.3], [0.35, -0.3]]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.04, 6, 14), wm); w.position.set(x, 0.17, z); stroller.add(w); }
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.8, 8), wm); handle.rotation.z = 0.6; handle.position.set(0.6, 1.1, 0); stroller.add(handle); }
stroller.position.set(3.4, 0, -5.4); stroller.rotation.y = -0.4; scene.add(stroller);
const squareLife = [birds(8, v3(0, 26, -30), 24, 4), butterflies(4, v3(0, 1.4, -6), 3, 0xffd040, 5), leaves(24, { x0: -14, x1: 14, y0: 0.3, y1: 5, z0: -10, z1: 4 }, undefined, 6),
  bunting(v3(-14, 5.6, -9), v3(14, 5.6, -9), { count: 26, sag: 0.8, colors: [0xff5a8a, 0xffd24a, 0x5ad0ff] }), smoke(houses[0].localToWorld(v3(-2.5, 6.2, -1.5)), { height: 5 })];
squareLife.forEach(o => scene.add(o));
const rays = godRays({ pos: v3(-4, 20, -12), dir: v3(0.3, -1, 0.4), length: 22, radius: 2.0, count: 5, opacity: 0.1 }); scene.add(rays);
// ================= LEO'S BEDROOM (x 2600) =================
const KX = 2600; const room = buildRoom('bedroom', { w: 11, d: 9, h: 4.8 }); room.group.position.set(KX, 0, 0); scene.add(room.group); room.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const calendar = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.4), new THREE.MeshStandardMaterial({ map: (() => { const c = document.createElement('canvas'); c.width = 240; c.height = 280; const g = c.getContext('2d');
  g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, 240, 280); g.fillStyle = '#d83a3a'; g.fillRect(0, 0, 240, 56); g.fillStyle = '#fff'; g.font = 'bold 34px Arial'; g.fillText('DECEMBER', 28, 40);
  g.fillStyle = '#ccc'; for (let r = 0; r < 4; r++) for (let k = 0; k < 6; k++) g.fillRect(14 + k * 37, 72 + r * 50, 30, 40); g.strokeStyle = '#ff3a8a'; g.lineWidth = 6; g.beginPath(); g.arc(14 + 37 + 15, 72 + 20, 26, 0, 7); g.stroke();
  g.fillStyle = '#ff3a8a'; g.font = 'bold 26px Arial'; g.fillText('MIA ♥', 120, 268); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })() }));
calendar.position.set(KX + 2.0, 2.6, -4.44); scene.add(calendar);
// ================= PARTY BACKYARD (x 700) =================
const PX = 700; const P = (x, y, z) => v3(PX + x, y, z);
const yard = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), texMat(DT.grass(0x5aa040, 9), 30, 30)); yard.rotation.x = -Math.PI / 2; yard.position.set(PX, 0.01, 0); scene.add(yard);
scene.add(treeWall({ center: P(0, 0, -2), radius: 15, rows: 2, seed: 12, gaps: [{ a: Math.PI / 2, w: 1.6 }] }));
scene.add(horizonRing({ center: P(0, 0, 0), radius: 300, kind: 'hills', color: 0x6a7a50, fogColor: 0xe8c8a8, seed: 9 }));
const backHouse = building({ w: 10, h: 5, d: 8, wallColor: 0xf0d8c0, roofColor: 0x7a4a3a, wall: 'siding', windowRows: 2, windowCols: 3, lit: 0.8, seed: 99 }); backHouse.position.copy(P(0, 0, -11)); scene.add(backHouse);
for (const x of [-8, 8]) { const f = fence(10, 0xf4f0e8); f.rotation.y = Math.PI / 2; f.position.copy(P(x, 0, -3)); scene.add(f); }
scene.add(grassTufts(500, { x0: PX - 7.5, x1: PX + 7.5, z0: -7.5, z1: -5.5 }, { flowers: 0.4, seed: 41 }));
const ptable = table({ w: 2.2, d: 1.0 }); ptable.position.copy(P(-3.2, 0, -4.2)); scene.add(ptable);
const cake = new THREE.Group(); { const c1 = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.32, 24), mat(0xfff0f4)); c1.position.y = 0.16; cake.add(c1); const c2 = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.26, 24), mat(0xff8ab0)); c2.position.y = 0.45; cake.add(c2);
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; const cd = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.16, 6), mat(0x5ad0ff)); cd.position.set(Math.sin(a) * 0.18, 0.66, Math.cos(a) * 0.18); cake.add(cd); const fl = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffc040 })); fl.position.set(Math.sin(a) * 0.18, 0.77, Math.cos(a) * 0.18); cake.add(fl); } }
cake.position.copy(P(-3.2, 0.8, -4.2)); scene.add(cake);
const balloons = [[-6, -6, 0xff5a8a], [-5.3, -6.4, 0xffd24a], [5.6, -6.2, 0x5ad0ff], [6.3, -5.8, 0x8a5ae0], [-4.4, -6.6, 0x5ae08a]].map(([x, z, c], i) => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.35, 16, 12), mat(c, { roughness: 0.25 })); b.scale.y = 1.2; b.position.y = 2.6; g.add(b);
  const s = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 2.2, 4), mat(0xffffff)); s.position.y = 1.3; g.add(s); g.position.copy(P(x, 0, z)); scene.add(g); return g; });
const partyLife = [bunting(P(-7.5, 4.6, -4.5), P(7.5, 4.6, -4.5), { count: 24, sag: 0.7, colors: [0xff5a8a, 0xffd24a, 0x5ad0ff, 0x7dffa8] }),   // only behind the guests: a string in front hung in the close-ups
  motes(50, { x0: PX - 7, x1: PX + 7, y0: 0.5, y1: 4, z0: -6, z1: 4 }, 0xffe0a0, 0.05, 13), birds(5, P(0, 24, -30), 18, 7)];
partyLife.forEach(o => scene.add(o));
const confetti = magicBurst({ t0: vs('watch') + 1.8, size: 2.2, color: 0xff5a8a }); confetti.position.copy(P(0.3, 3.6, -1.0)); scene.add(confetti);
const confetti2 = magicBurst({ t0: vs('finally') + 0.4, size: 1.2, color: 0xffd24a }); confetti2.position.copy(P(0.4, 2.4, 0.6)); scene.add(confetti2);

// ================= CAST (all with elbows) =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const leo = mk('Leo', { seed: 4, scale: 0.4, skin: 0xf2d0b0, shirt: 'tee', color: 0x3a8ad0, sleeve: 0xf2d0b0, pants: 0x4a4a5a, hair: { style: 'curly', color: 0x6a3a1a }, freckles: true, face: {} });
const mia = mk('Mia', { seed: 5, scale: 0.4, skin: 0xc8946a, shirt: 'tee', color: 0xff8ab0, sleeve: 0xff8ab0, pants: 0x3a3a6a, hair: { style: 'ponytail', color: 0x2a1a10 }, lashes: true, face: {} });
const brock = mk('Brock', { seed: 6, scale: 0.52, skin: 0xd8a070, shirt: 'tee', color: 0xd83a3a, sleeve: 0xd8a070, pants: 0x2a2a3a, muscles: 1.5, muscleColor: 0xd8a070, hair: { style: 'slick', color: 0x2a1a10 }, face: {} });
const guy = mk('Guy', { seed: 7, scale: 0.42, skin: 0xe8c0a0, shirt: 'tee', color: 0x3ab070, sleeve: 0xe8c0a0, pants: 0x3a3a3a, muscles: 0.8, muscleColor: 0xe8c0a0, hair: { style: 'swoop', color: 0x8a5a2a }, face: {} });
const girl = mk('Girl', { seed: 8, scale: 0.4, skin: 0xf0d8c8, shirt: 'tee', color: 0xffd24a, sleeve: 0xf0d8c8, pants: 0x5a3a6a, muscles: 0.6, muscleColor: 0xf0d8c8, hair: { style: 'bob', color: 0xc8402a }, face: {} });
const mailman = mk('Mailman', { seed: 9, scale: 0.42, skin: 0xb07a52, shirt: 'uniform', color: 0x3a5a9a, sleeve: 0xb07a52, pants: 0x2a3a5a, hat: 'cap', hatColor: 0x3a5a9a, satchel: 0x8a5a2a, muscles: 1.0, muscleColor: 0xb07a52, face: {} });
const grandma = mk('Grandma', { seed: 10, scale: 0.38, skin: 0xf2d8c8, shirt: 'tee', color: 0xb08ac8, sleeve: 0xf2d8c8, pants: 0x4a3a5a, hair: { style: 'bun', color: 0xd8d8dc }, glasses: 'round', muscles: 1.2, muscleColor: 0xf2d8c8, face: {} });
const baby = mk('Baby', { seed: 11, scale: 0.16, skin: 0xf6d8c0, shirt: 'tee', color: 0xfff0a0, sleeve: 0xf6d8c0, pants: 0xfff0a0, muscles: 1.5, muscleColor: 0xf6d8c0, face: {} });
const crowd = [0, 1, 2].map(i => mk('Guest ' + i, { seed: 30 + i, scale: 0.4, skin: [0xe8c0a0, 0x8a5a3a, 0xf0d0b8][i], shirt: 'tee', color: [0x8a5ae0, 0x5ad0ff, 0xff7a2a][i], sleeve: [0x8a5ae0, 0x5ad0ff, 0xff7a2a][i], pants: 0x3a3a4a, hair: { style: ['bob', 'curly', 'slick'][i], color: [0xe8c060, 0x1a1010, 0x6a3a1a][i] }, face: {} }));
const pet = makeBlockAvatar({ seed: 12, scale: 0.18, skin: 0x9a9aa0, animal: { kind: 'cat', light: 0xe8e8ec }, shirt: 'tee', color: 0x9a9aa0, sleeve: 0x9a9aa0, pants: 0x9a9aa0, shoes: 0x9a9aa0, face: {} }); scene.add(pet); rimShade(pet);
// props: dumbbell + spoon
const dumbbell = new THREE.Group(); { const m = mat(0x2a2a30, { metalness: 0.6, roughness: 0.35 }); const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 8), m); dumbbell.add(bar); for (const s of [-1, 1]) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.08, 16), m); d.position.y = s * 0.22; dumbbell.add(d); } dumbbell.userData.hangLen = 0; } scene.add(dumbbell);
const spoon = new THREE.Group(); { const m = mat(0xd8dce4, { metalness: 0.9, roughness: 0.2 }); const h = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.22, 0.01), m); h.position.y = 0.11; spoon.add(h); const b = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 8), m); b.scale.set(1, 1.4, 0.4); b.position.y = 0.25; spoon.add(b); } scene.add(spoon);
const lens = addLens(stage);
const end = endCard({ t0: vs('question') + 0.6, teaser: 'Another meme town tomorrow', cta: 'FOLLOW', share: 'Send this to someone with noodle arms' });
const T = storyTools(stage, TL, { L: [leo], M: [mia], B: [brock] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /leo|noodle/i, key: /flex|heart/i, red: /stuck|spoon|paperclip/i, green: /smiled|hands/i });
const cut = cuts(stage.renderer.domElement, [['whip', 1.4], ['whip', vs('everyone') - 0.08], ['whip', vs('everyone') + 1.25], ['whip', vs('everyone') + 2.4, { dir: -1 }], ['swipe', vs('noodle') - 0.1, { color: '#ffd24a' }],
  ['dip', vs('birthday') - 0.15, { half: 0.2 }], ['whip', vs('lifted') + 1.0], ['whip', vs('lifted') + 1.95, { dir: -1 }], ['zoomBlur', vs('spoon') - 0.05], ['dip', vs('party') - 0.2, { half: 0.25 }], ['flash', vs('watch') + 1.75, { half: 0.12 }],
  ['zoomBlur', vs('turn') - 0.05], ['zoomBlur', vs('finally') - 0.08], ['whip', vs('stuck') - 0.1]]);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const heartAt = (id, at, t0, dur = 1.4, size = 110, color = '#ff3a7a') => T.S(id, '♥', at, t0, { dur, size, color });
const FINGER = (k = 1) => ({ armLx: -0.4 * k, armRx: -0.4 * k, armLz: 0.35 * k, armRz: -0.35 * k, elbowLx: -1.25 * k, elbowRx: -1.25 * k });   // hands at the chest, face stays free
const flexIn = (t, t0, d = 0.35) => E.out(clamp((t - t0) / d));
const hideAll = () => { [leo, mia, brock, guy, girl, mailman, grandma, baby, ...crowd, pet, dumbbell, spoon, stroller].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); stroller.visible = true; stroller.rotation.y = -0.4; };

window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(squareLife, t); updateAll(partyLife, t); rays.userData.update(t); confetti.userData.update(t); confetti2.userData.update(t); end.update(t); room.update && room.update(t);
  balloons.forEach((b, i) => { b.rotation.z = Math.sin(t * 1.3 + i) * 0.06; b.rotation.x = Math.sin(t * 1.1 + i * 2) * 0.05; });
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.25 }, kin = null, shake = null, inside = false;
  switch (sc.id) {
    case 1: { // HOOK: frame 0 = a couple on the square, both already mid-flex → big ♥ pops; 1.4 s whip → close on her flex + "You flex it."
      put(guy, -0.75, -4.0, 0.45, 0); put(girl, 0.75, -4.0, -0.45, 0); const k = 0.6 + 0.4 * flexIn(t, 0);
      act(guy, 'love', mix(bodyLife(t, 1), FLEX.bicepHeart(k)), 0.4); act(girl, 'love', mix(bodyLife(t, 2), FLEX.bicepHeart(k)), 0.4);
      if (t < 1.4) { C = frameOn([...pts(guy, girl), headP(guy).add(v3(-0.9, 0.9, 0)), headP(girl).add(v3(0.9, 0.9, 0))], { dir: 0.0, elev: 0.08, fov: 46, pad: 1.2 }); heartAt('h1', v3(0, 2.9, -4.0), 0.2, 1.2, 150); }
      else { C = frameOn(face(girl, 1.6, 1.4), { dir: -0.45, elev: 0.06, fov: 40, pad: 1.25 }); lo.focusOn = headP(girl); heartAt('h1b', headP(girl).add(v3(0, 0.9, 0)), 1.5, 1.0, 120); }
      break; }
    case 2: { // the mailman flexes it · your grandma flexes it · even the baby flexes it
      const a = vs('everyone'), w1 = a + 1.25, w2 = a + 2.4;
      if (t < w1) { put(mailman, -6, -6.5, 0.3, 0); act(mailman, 'beam', mix(bodyLife(t, 3), FLEX.bicepHeart(flexIn(t, a + 0.1))), 0.5); C = frameOn(pts(mailman), { dir: 0.3, elev: 0.08, fov: 44, pad: 1.4 }); heartAt('h2', headP(mailman).add(v3(0, 1.0, 0)), a + 0.5, 0.8, 100); T.S('mail', '📬', null, a + 0.2, { x: 230, y: 430, dur: 1.0, size: 90 }); }
      else if (t < w2) { put(grandma, 6, -10.2, -0.1, 0); act(grandma, 'grin', mix(bodyLife(t, 4), FLEX.bicepHeart(flexIn(t, w1 + 0.1))), 0.5); C = frameOn(pts(grandma), { dir: -0.15, elev: 0.08, fov: 42, pad: 1.45 }); heartAt('h3', headP(grandma).add(v3(0, 0.9, 0)), w1 + 0.45, 0.7, 100); }
      else { baby.visible = true; put(baby, 3.4, -5.4, 0.2, 0.78); act(baby, 'beam', mix({ legL: -1.5, legR: -1.5 }, FLEX.bicepHeart(flexIn(t, w2 + 0.15))), 0.3);
        C = frameOn([headP(baby).add(v3(0, 0.45, 0)), baby.position.clone().add(v3(0, -0.2, 0))], { dir: 0.2, elev: 0.15, fov: 38, pad: 1.6 }); lo.focusOn = headP(baby); heartAt('h4', headP(baby).add(v3(0, 0.4, 0)), w2 + 0.45, 0.9, 90); T.S('swole', 'SWOLE', null, w2 + 0.4, { x: 540, y: 430, dur: 1.0, size: 90, color: '#ffd24a' }); }
      break; }
    case 3: { // Leo has noodle arms … "looks like a sad paperclip"
      put(leo, -1.0, -5.0, 0.15, 0); put(guy, 2.2, -6.0, -0.4, 0); put(girl, 3.6, -5.6, -0.6, 0);
      const tryK = flexIn(t, vs('noodle') + 1.4, 0.5); act(leo, tryK > 0.1 ? 'determined' : 'flat', mix(bodyLife(t, 5), FLEX.noodle(t, tryK)), 0.4);
      act(guy, 'smug', mix(bodyLife(t, 1), FLEX.doubleBiceps(1)), 0.4); act(girl, 'beam', mix(bodyLife(t, 2), FLEX.doubleBiceps(1)), 0.4);
      if (t < vs('noodle') + 1.4) { C = frameOn([...pts(leo, guy, girl)], { dir: 0.15, elev: 0.08, fov: 48, pad: 1.1 }); T.S('nood', 'NOODLE ARMS', null, vs('noodle') + 0.4, { x: 540, y: 420, dur: 1.0, size: 76, color: '#ffd24a' }); }
      else { C = frameOn(face(leo, 0.9, 1.6), { dir: 0.1, elev: 0.04, fov: 40, pad: 1.25 }); lo.focusOn = headP(leo); T.S('clip', '📎 sad paperclip', null, vs('noodle') + 2.2, { x: 540, y: 430, dur: 1.4, size: 64, color: '#ffffff' }); }
      break; }
    case 4: { // bedroom: the calendar (MIA ♥ tomorrow) → Leo: "I have one day to get biceps."
      inside = true; put(leo, KX + 1.6, -1.6, 0.35, 0);
      act(leo, t > vs('oneday') - 0.1 ? 'scared' : 'worried', mix(bodyLife(t, 5, { mood: 'nervous' }), talkBeats(t, VO.oneday), T.talking('L') ? {} : lookAt(leo, calendar.position)), 0.6);
      if (t < vs('oneday') - 0.1) { C = frameOn([headP(leo), leo.position.clone().add(v3(0, 1, 0)), calendar.position.clone().add(v3(0, 0.7, 0)), calendar.position.clone().add(v3(0, -0.7, 0))], { dir: 0.15, elev: 0.05, fov: 44, pad: 1.1 }); T.S('tmrw', 'TOMORROW!', null, vs('birthday') + 0.3, { x: 540, y: 1250, dur: 1.4, size: 80, color: '#ff3a7a', rot: -4 }); T.S('cal', "📅 MIA'S BIRTHDAY", null, vs('birthday') + 0.05, { x: 540, y: 420, dur: 1.6, size: 70, color: '#ffffff' }); }
      else { C = frameOn(face(leo), { dir: 0.2, elev: 0.02, fov: 36, pad: 1.3 }); lo.focusOn = headP(leo); T.S('24h', '24 HOURS', null, vs('oneday') + 0.2, { x: 540, y: 420, dur: 1.2, size: 84, color: '#ff4a3a' }); }
      break; }
    case 5: { // training montage: weights → his cat → a spoon … "The spoon won." (Leo flat on the floor under a spoon)
      inside = true; const a = vs('lifted'), b1 = a + 1.0, b2 = a + 1.95;
      if (t < b1) { put(leo, KX, 0, 0.2, 0); dumbbell.visible = true; grip(leo, dumbbell, { hand: 'R', kind: 'fist', size: 1.4 }); const rep = 0.5 + 0.5 * Math.sin(t * 5);
        act(leo, 'determined', mix({ armRx: -0.3, elbowRx: -1.9 * rep }, FLEX.noodle(t, 0.3)), 0.4); C = frameOn(face(leo, 0.9, 2.6), { dir: 0.3, elev: 0.04, fov: 42, pad: 1.25 }); T.S('w1', 'WEIGHTS', null, a + 0.1, { x: 540, y: 420, dur: 0.85, size: 80 }); }
      else if (t < b2) { put(leo, KX, 0, 0.2, 0); put(pet, KX, 0.55, 0.2, 0); const up = 0.5 + 0.5 * Math.sin(t * 4); pet.position.y = 1.0 + up * 0.5; pet.position.z = 0.55;
        act(leo, 'worried', mix(FLEX.noodle(t, 0.6), { armLx: -2.4, armRx: -2.4, elbowLx: -0.5 * up, elbowRx: -0.5 * up }), 0.3); act(pet, 'bored', { legL: -0.2, legR: 0.2 }, 0.2);
        C = frameOn([...pts(leo), pet.position.clone().add(v3(0, 1.1, 0))], { dir: 0.35, elev: 0.04, fov: 46, pad: 1.2 }); T.S('w2', 'HIS CAT', null, b1 + 0.1, { x: 540, y: 420, dur: 0.85, size: 80 }); T.S('meh', '…', headP(pet).add(v3(0.2, 0.3, 0)), b1 + 0.4, { dur: 0.6, size: 60 }); }
      else if (t < vs('spoon') - 0.05) { put(leo, KX, 0, 0.2, 0); spoon.visible = true; grip(leo, spoon, { hand: 'R', kind: 'fist', size: 1.6 }); const shake_ = Math.sin(t * 40) * 0.08;
        act(leo, 'scared', mix(FLEX.noodle(t, 1), { armRx: -1.4 + shake_, elbowRx: -0.6 }), 0.3); C = frameOn(face(leo, 0.8, 2.2), { dir: 0.15, elev: 0.04, fov: 40, pad: 1.2 }); T.S('w3', 'A SPOON', null, b2 + 0.1, { x: 540, y: 420, dur: 0.85, size: 80 }); }
      else { put(leo, KX + 1.5, 1.5, 0, 0); leo.rotation.x = -Math.PI / 2; leo.position.y = 0.25; act(leo, 'cry', { armLx: -2.9, armRx: -2.9 }, 0.2); spoon.visible = true; spoon.position.copy(v3(KX + 1.5, 0.66, 0.45)); spoon.rotation.set(0, 0, Math.PI / 2); spoon.scale.setScalar(5);
        C = { cam: v3(KX + 2.1, 3.1, 3.4), look: v3(KX + 1.5, 0.2, 0.8), fov: 46, raw: true }; T.S('won', 'SPOON: 1  LEO: 0', null, vs('spoon') + 0.05, { x: 540, y: 430, dur: 1.4, size: 70, color: '#ff4a3a' }); }
      break; }
    case 6: { // the party (golden hour): Brock: "Watch this, noodle." → giant bicep heart, confetti, crowd OOOH
      mood = 'golden'; put(brock, PX + 0.3, -1.0, 0.05, 0); put(mia, PX + 2.2, 0.8, -0.8, 0); put(leo, PX - 2.0, 1.0, 0.7, 0);
      crowd.forEach((c, i) => { put(c, PX - 4.5 + i * 1.3, -3.2 - (i % 2) * 0.5, 0.2 - i * 0.15, 0); act(c, t > vs('watch') + 1.8 ? 'surprise' : 'beam', mix(bodyLife(t, 20 + i), t > vs('watch') + 1.8 ? reactTo(t, vs('watch') + 1.8 + i * 0.1, 'startle') : {}), 0.4); });
      const fk = flexIn(t, vs('watch') + 1.55, 0.3); act(brock, fk > 0.3 ? 'grin' : 'smug', mix(bodyLife(t, 6, { mood: 'proud' }), talkBeats(t, VO.watch), fk > 0 ? FLEX.bicepHeart(fk) : {}), 0.5);
      act(mia, 'flat', mix(bodyLife(t, 7), lookAt(mia, headP(brock))), 0.4); act(leo, 'worried', mix(bodyLife(t, 5, { mood: 'nervous' }), lookAt(leo, headP(brock))), 0.4);
      if (t < vs('watch') - 0.05) C = frameOn([...pts(brock, mia, leo)], { dir: 0.1, elev: 0.1, fov: 52, pad: 1.1 });
      else if (t < vs('watch') + 1.5) { C = frameOn(face(brock), { dir: 0.2, elev: 0.0, fov: 38, pad: 1.3 }); lo.focusOn = headP(brock); }
      else { C = frameOn([...pts(brock), headP(brock).add(v3(0, 1.6, 0))], { dir: -0.1, elev: -0.12, fov: 46, pad: 1.2 }); heartAt('hb', headP(brock).add(v3(0, 1.0, 0)), vs('watch') + 1.85, 2.2, 170); T.S('ooh', 'OOOOH', null, vs('watch') + 2.0, { x: 540, y: 400, dur: 1.6, size: 96, color: '#ffd24a' }); if (t < vs('watch') + 2.1) shake = v3(Math.sin(t * 60), Math.cos(t * 50), 0).multiplyScalar(0.06); }
      break; }
    case 7: { // Leo's turn — everybody stares (slow push-in, shaking noodle arms)
      mood = 'golden'; put(leo, PX - 0.2, 0.2, 0.0, 0); put(mia, PX + 2.0, -1.2, -0.6, 0); put(brock, PX - 2.6, -1.4, 0.5, 0);
      crowd.forEach((c, i) => { put(c, PX - 3.8 + i * 1.6, -3.4 - (i % 2) * 0.4, 0.1 - (i - 1) * 0.2, 0); act(c, 'suspicious', mix(bodyLife(t, 20 + i), lookAt(c, headP(leo))), 0.3); });
      act(brock, 'smug', mix(FLEX.bicepHeart(1), lookAt(brock, headP(leo))), 0.3); act(mia, 'flat', lookAt(mia, headP(leo)), 0.3);
      const k = flexIn(t, vs('turn') + 0.8, 0.6); act(leo, 'scared', mix(FLEX.noodle(t, k)), 0.3);
      if (t < vs('turn') + 1.2) C = frameOn([...pts(leo, mia, brock)], { dir: 0.05, elev: -0.05, fov: 50, pad: 1.1 });
      else { const u = clamp((t - vs('turn') - 1.2) / 2.0); C = frameOn(face(leo), { dir: 0.0, elev: 0.0, fov: 40 - u * 8, pad: 1.4 }); lo.focusOn = headP(leo); T.S('sweat', '💧', headP(leo).add(v3(0.3, 0.3, 0)), vs('turn') + 1.3, { dur: 1.5, size: 60 }); }
      break; }
    case 8: { // "So Leo did the only thing he could." → a tiny finger heart (silence)
      mood = 'golden'; put(leo, PX - 0.2, 0.2, 0.0, 0); put(mia, PX + 2.0, -1.2, -0.6, 0); put(brock, PX - 2.6, -1.4, 0.5, 0); act(brock, 'smug', FLEX.bicepHeart(1), 0.3); act(mia, 'surprise', lookAt(mia, headP(leo)), 0.3);
      const k = flexIn(t, vs('only') + 0.9, 0.5); act(leo, k > 0.5 ? 'beam' : 'worried', mix(FLEX.noodle(t, 1 - k), FINGER(k)), 0.3);
      C = frameOn(face(leo, 0.8, 1.9), { dir: 0.0, elev: 0.0, fov: 38, pad: 1.25 }); lo.focusOn = headP(leo);
      if (k > 0.6) heartAt('fh', headP(leo).add(v3(0, -1.0, 0.4)), vs('only') + 1.3, 1.8, 56); T.S('silence', '. . .', null, vs('only') + 1.6, { x: 540, y: 430, dur: 1.0, size: 80 });
      break; }
    case 9: { // Mia: "Finally. Someone who uses his hands." → finger heart back; she smiles at Leo, not at Brock
      mood = 'golden'; put(leo, PX - 0.2, 0.2, 0.35, 0); put(mia, PX + 1.4, 0.6, -0.9, 0); put(brock, PX - 2.6, -1.4, 0.5, 0);
      act(mia, 'love', mix(bodyLife(t, 7), talkBeats(t, VO.finally), FINGER(flexIn(t, vs('finally') + 0.6, 0.4))), 0.4); act(leo, 'love', mix(FINGER(1), lookAt(leo, headP(mia))), 0.3);
      act(brock, t > vs('smiled') ? 'sad' : 'surprise', FLEX.bicepHeart(1), 0.3);
      if (t < vs('smiled') - 0.05) { C = frameOn(face(mia, 0.8, 1.9), { dir: -0.2, elev: 0.0, fov: 38, pad: 1.25 }); lo.focusOn = headP(mia); heartAt('fh2', headP(mia).add(v3(0, -0.9, 0.4)), vs('finally') + 0.9, 1.6, 56); }
      else if (t < vs('smiled') + 1.6) { C = frameOn(face(brock), { dir: 0.4, elev: 0.0, fov: 38, pad: 1.3 }); lo.focusOn = headP(brock); T.S('no', '❌', headP(brock).add(v3(0.6, 0.6, 0)), vs('smiled') + 0.2, { dur: 1.2, size: 80 }); }
      else { C = frameOn([...pts(leo, mia)], { dir: 0.0, elev: 0.05, fov: 44, pad: 1.2 }); heartAt('h9', headP(leo).add(v3(1.0, 0.9, 0.2)), vs('smiled') + 1.7, 1.2, 120); }
      break; }
    case 10: { // Brock's arms are stuck: he tries a door, a drink, a selfie … still stuck
      mood = 'golden'; put(brock, PX + 0.5, -2.0 + (t - vs('stuck')) * 0.4, 0.1, 0); act(brock, 'worried', mix(walk((t - vs('stuck')) * 3, 0.5), FLEX.bicepHeart(1), { headZ: Math.sin(t * 6) * 0.1 }), 0.3);
      put(leo, PX - 2.2, 1.6, 0.4, 0); put(mia, PX - 1.0, 1.7, -0.3, 0); act(leo, 'laugh', mix(reactTo(t, vs('stuck') + 1.5, 'laugh'), FINGER(0.5)), 0.4); act(mia, 'laugh', reactTo(t, vs('stuck') + 1.6, 'laugh'), 0.4);
      C = t < vs('stuck') + 1.6 ? frameOn([...pts(brock), headP(brock).add(v3(0, 1.5, 0))], { dir: 0.25, elev: 0.05, fov: 46, pad: 1.2 }) : frameOn([...pts(brock, leo, mia)], { dir: 0.1, elev: 0.08, fov: 50, pad: 1.1 });
      T.S('stuck', 'STUCK', null, vs('stuck') + 1.6, { x: 540, y: 420, dur: 1.4, size: 96, color: '#ff4a3a', rot: -6 }); T.S('still', 'STILL STUCK', null, vs('stuck') + 2.4, { x: 540, y: 560, dur: 1.0, size: 64, color: '#ffffff' });
      break; }
    case 11: { // question + end card: Leo + Mia finger hearts in front, Brock stuck in the back
      mood = 'golden'; put(leo, PX - 0.6, 1.2, 0.3, 0); put(mia, PX + 0.6, 1.2, -0.3, 0); put(brock, PX + 2.4, -2.5, -0.2, 0);
      act(leo, 'beam', mix(bodyLife(t, 5), FINGER(1)), 0.3); act(mia, 'beam', mix(bodyLife(t, 7), FINGER(1)), 0.3); act(brock, 'sad', FLEX.bicepHeart(1), 0.2);
      C = { cam: P(0.2, 2.2, 7.5).lerp(P(0.2, 2.0, 6.2), (t - sc.start) / 4), look: P(0.4, 1.4, 0), fov: 46, raw: true }; kin = ['Bicep', 'heart,', 'or', 'finger', 'heart?']; break; }
  }
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 1, -6), fov: 55, raw: true };
  if (window.COVER) { hideAll(); mood = 'golden'; lo = { t, grain: 0.02, ca: 0.2 }; kin = null; put(brock, PX + 1.4, -0.6, -0.25, 0); act(brock, 'grin', FLEX.bicepHeart(1), 0.1); put(leo, PX - 1.0, 1.0, 0.3, 0); act(leo, 'worried', FLEX.noodle(0.4, 1), 0.1); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night: 0, kin, kinT0: vs('question'), HL, shake, kinColors: ['#ffd24a', '#fff', '#fff', '#ff8ab0', '#fff'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
