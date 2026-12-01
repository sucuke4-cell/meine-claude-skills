// mog1 "In Chiselton, Every Argument Is Settled With a Mog Battle…" — original comedy from the viral TikTok mogging / mog-battle trend. humor: strong.
// Locations: Chiselton town square with the Mog-Off stage + stone jaw statue (x 0) · Wes's bedroom (x 2600)
// Skill pass (MANDATORY): background → makeWorld town + horizonRing hills + treeWall (big-worlds, mood-skies);
//   life → birds, bunting, smoke, leaves, motes, flag-like banner sway (living-worlds); surfaces → cobble + grassTufts (fine-details);
//   interior → buildRoom('bedroom') + mirror (interiors); people → body-motion (bodyLife/talkBeats/reactTo) + acting lookAt/flinch;
//   comedy → storytime-comedy (reaction close-ups + silence after absurd lines), impact-fx (animeImpact once on DOUBLE MOG, flashes, freeze frame),
//   motion-presets (land() for the lifts fall, spring snaps); hud_kit AURA meter; cuts-and-camera (whips, zoomBlur, slow mog push-in);
//   look → cinematic-lens (DOF close-ups) + sepia flashback for "1974" (motion-graphics-styles); framing → auto-frame frameOn;
//   first 2 s → hook-lab (bird gets mogged, cut at 1.4 s); ending → comeback-engine end card. No series badge.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, treePine, building, contactShadow } from '../../shared/world_kit.js';
import { horizonRing, treeWall } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { rbox, bench, table, signboard, TEX } from '../../shared/prop_kit.js';
import { smoke, birds, leaves, bunting, motes, car, updateAll } from '../../shared/life_kit.js';
import { magicBurst, aura } from '../../shared/fx_kit.js';
import { makeBlockAvatar, FLEX } from '../../shared/avatars_block.js';
import { buildRoom } from '../../shared/room_kit.js';
import { bannerArch } from '../../shared/kite_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, flinch } from '../../shared/acting_kit.js';
import { walk, E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays, dustBurst } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { meter } from '../../shared/hud_kit.js';
import { land, spring, SPRING } from '../../shared/motion_presets.js';
import { animeImpact, flashes, freezeFrame, useCanvas } from '../../shared/impact_fx.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const sky = makeSky(0x6aa6ee, 0xffe2c4, 3000); scene.add(sky); stage.sky = sky; scene.add(cloudField(14, 1100, 150, 3)); scene.fog = new THREE.Fog(0xd8e4f0, 140, 1200);

// ================= CHISELTON SQUARE (x 0) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 33, clear: [{ x: 0, z: -3, r: 44 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 330, kind: 'hills', color: 0x5a8060, fogColor: 0xc8d8e0, seed: 8 }));
scene.add(treeWall({ center: v3(0, 0, -4), radius: 40, rows: 1, seed: 5, gaps: [{ a: Math.PI / 2, w: 2.4 }, { a: -Math.PI / 2, w: 2.0 }] }));
const SHOPS = [[-18, 0xf4dc90, 0x8a4a3a, 'FADE ZONE', '#f2d08a'], [-6, 0xa8d0e8, 0x3a5a7a, 'IRON JAW GYM', '#ffd24a'], [6, 0xf2b8a0, 0x5a3a2a, 'SLICE CITY', '#ffb0a0'], [18, 0xe8e0d0, 0x4a5a6a, 'TOWN HALL', '#e8e8f0']];
const shops = SHOPS.map(([x, w, r, name, c], i) => { const h = building({ w: 9, h: 5.6, d: 7, wallColor: w, roofColor: r, wall: i % 2 ? 'brick' : 'plaster', windowRows: 2, windowCols: 3, lit: 0.4, doorSide: 1, chimney: i % 2 === 0, seed: 60 + i }); h.position.set(x, 0, -16); scene.add(h);
  const s = signboard(name, c, 3.4); s.position.set(x, 4.4, -12.35); scene.add(s); return h; });
const square = new THREE.Mesh(new THREE.PlaneGeometry(100, 40), texMat(TEX.cobble(0xb4a892, 7), 18, 7)); square.rotation.x = -Math.PI / 2; square.position.set(0, 0.02, -2); scene.add(square);
scene.add(grassTufts(300, { x0: -34, x1: 34, z0: -12.2, z1: -11.8 }, { flowers: 0.35, seed: 31 }));
for (const [x, z, s] of [[-30, -6, 1], [30, -6, 2], [-34, 6, 3], [34, 6, 4]]) { const t = treeRound(s, 1.2); t.position.set(x, 0, z); scene.add(t); }
for (const [x, z, s] of [[-44, -26, 5], [44, -28, 6]]) { const t = treePine(s, 1.3); t.position.set(x, 0, z); scene.add(t); }
for (const x of [-12, 12]) { const b = bench(2.0); b.position.set(x, 0, -10.2); scene.add(b); }
// the stone jaw statue (town landmark): pedestal + chiselled head with a giant jaw, side profile toward the square
const statue = new THREE.Group(); { const st = mat(0xb8b4ac, { roughness: 0.85 }); const ped = rbox(2.4, 1.6, 2.4, 0.08, st); ped.position.y = 0.8; statue.add(ped);
  const head = rbox(1.6, 1.9, 1.7, 0.2, st); head.position.y = 2.75; statue.add(head); const jaw = rbox(1.9, 0.7, 2.0, 0.12, st); jaw.position.set(0, 1.95, 0.15); statue.add(jaw);
  const chin = rbox(1.0, 0.45, 0.5, 0.1, st); chin.position.set(0, 1.85, 1.15); statue.add(chin); const brow = rbox(1.7, 0.3, 0.4, 0.08, st); brow.position.set(0, 3.25, 0.75); statue.add(brow);
  const nose = rbox(0.3, 0.5, 0.35, 0.06, st); nose.position.set(0, 2.75, 0.95); statue.add(nose); statue.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
statue.position.set(-10, 0, -9.5); statue.scale.setScalar(1.3); statue.rotation.y = 0.5; scene.add(statue);
// MOG-OFF stage
const SZ = -5.6; const stageBox = rbox(11, 0.6, 4.2, 0.05, mat(0x5a3a7a, { roughness: 0.6 })); stageBox.position.set(0, 0.3, SZ); stageBox.castShadow = stageBox.receiveShadow = true; scene.add(stageBox);
const stageTop = new THREE.Mesh(new THREE.PlaneGeometry(10.8, 4.0), texMat(DT.planks ? DT.planks(0x8a6a4a, 3) : TEX.cobble(0x8a6a4a, 3), 4, 2)); stageTop.rotation.x = -Math.PI / 2; stageTop.position.set(0, 0.62, SZ); scene.add(stageTop);
const arch = bannerArch('MOG-OFF  2026', 9.4); arch.position.set(0, 0.6, SZ - 1.9); scene.add(arch);
const SY = 0.62;   // stage floor height
// ribbon posts for the jawline round
const RIB_Y = SY + 2.32, RIB_Z = SZ + 0.78; const posts = [-1, 1].map(s => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, RIB_Y - SY + 0.1, 8), mat(0xd8c040, { metalness: 0.6, roughness: 0.3 })); p.position.set(1.2 + s * 0.95, SY + (RIB_Y - SY + 0.1) / 2, RIB_Z); scene.add(p); return p; });
const ribbonL = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.12, 0.02), mat(0xe82a3a)), ribbonR = ribbonL.clone(); scene.add(ribbonL, ribbonR);
const door = new THREE.Group(); { const dm = mat(0x6a3a1a, { roughness: 0.7 }); const d = rbox(1.5, 3.2, 0.12, 0.04, dm); d.position.y = 1.6; door.add(d); const fr = rbox(1.8, 3.45, 0.08, 0.02, mat(0xf4f0e8)); fr.position.set(0, 1.7, -0.05); door.add(fr);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), mat(0xd8b040, { metalness: 0.8, roughness: 0.25 })); knob.position.set(0.55, 1.55, 0.1); door.add(knob); } door.position.set(-18, 0, -12.42); scene.add(door);
// pizza table, parked cars, podium
const ptable = table({ w: 1.6, d: 1.0 }); ptable.position.set(15, 0, -4); scene.add(ptable);
const pbox = new THREE.Group(); { const b = rbox(0.9, 0.06, 0.9, 0.02, mat(0xf4ecdc)); pbox.add(b); const slice = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.04, 3, 1, false, 0, Math.PI * 2), mat(0xf0b040)); slice.scale.set(1, 1, 0.5); slice.position.y = 0.06; pbox.add(slice);
  for (let i = 0; i < 3; i++) { const pep = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.02, 10), mat(0xc8302a)); pep.position.set(-0.08 + i * 0.09, 0.09, (i % 2) * 0.06 - 0.03); pbox.add(pep); } }
pbox.position.set(15, 0.8, -4); scene.add(pbox);
const cars = [[22.2, -2.4, 0xd83a3a], [26.6, -2.4, 0x3a7ad0]].map(([x, z, c], i) => { const k = car(c, i); k.position.set(x, 0, z); scene.add(k); return k; });
const podium = rbox(1.2, 1.2, 0.8, 0.05, mat(0x2a4a8a)); podium.position.set(-24, 0.6, -6); scene.add(podium);
const sqLife = [birds(8, v3(0, 26, -30), 24, 4), leaves(24, { x0: -14, x1: 14, y0: 0.3, y1: 5, z0: -10, z1: 4 }, undefined, 6),
  bunting(v3(-16, 5.8, -10.6), v3(16, 5.8, -10.6), { count: 30, sag: 0.9, colors: [0xff5a8a, 0xffd24a, 0x5ad0ff, 0x8a5ae0] }), smoke(shops[0].localToWorld(v3(-3, 6.6, -1.5)), { height: 5 }), smoke(shops[2].localToWorld(v3(-3, 6.6, -1.5)), { height: 5 })];
sqLife.forEach(o => scene.add(o));
const rays = godRays({ pos: v3(-4, 20, -12), dir: v3(0.3, -1, 0.4), length: 22, radius: 2.0, count: 5, opacity: 0.1 }); scene.add(rays);
// ================= WES'S BEDROOM (x 2600) =================
const KX = 2600; const room = buildRoom('bedroom', { w: 11, d: 9, h: 4.8 }); room.group.position.set(KX, 0, 0); scene.add(room.group); room.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const mirror = new THREE.Group(); { const fr = rbox(1.5, 2.6, 0.12, 0.05, mat(0xd8b040, { metalness: 0.7, roughness: 0.3 })); mirror.add(fr); const gl = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 2.4), new THREE.MeshStandardMaterial({ color: 0xd8e8f8, metalness: 0.25, roughness: 0.12, emissive: 0x6a8aa8, emissiveIntensity: 0.35 })); gl.position.z = 0.07; mirror.add(gl); }
mirror.position.set(KX + 5.35, 1.9, 0.6); mirror.rotation.y = -Math.PI / 2; scene.add(mirror);
const poster = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.5), new THREE.MeshStandardMaterial({ map: (() => { const c = document.createElement('canvas'); c.width = 220; c.height = 300; const g = c.getContext('2d');
  g.fillStyle = '#1e1e2a'; g.fillRect(0, 0, 220, 300); g.fillStyle = '#ffd24a'; g.font = 'bold 38px Arial'; g.fillText('MOG', 60, 60); g.fillText('GOALS', 40, 104); g.fillStyle = '#d8d8e0'; g.fillRect(70, 130, 80, 90); g.fillRect(60, 210, 100, 40);
  g.fillStyle = '#ff5a8a'; g.font = 'bold 24px Arial'; g.fillText('100% JAW', 50, 285); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })() }));
poster.position.set(KX + 1.0, 2.7, -4.44); scene.add(poster);
const roomMotes = motes(40, { x0: KX - 4, x1: KX + 5, y0: 0.5, y1: 4, z0: -4, z1: 4 }, 0xffe8c0, 0.04, 17); scene.add(roomMotes);
const roomRays = godRays({ pos: v3(KX - 5.4, 3.6, -1.0), dir: v3(1, -0.5, 0.25), length: 7, radius: 0.8, count: 3, opacity: 0.1 }); scene.add(roomRays);

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const wes = mk('Wes', { seed: 4, scale: 0.34, skin: 0xf2d0b0, shirt: 'jacket', color: 0x5a7ad0, sleeve: 0x5a7ad0, pants: 0x4a4a5a, hair: { style: 'curly', color: 0x6a3a1a }, glasses: 'round', freckles: true, face: {} });
const thorne = mk('Thorne', { seed: 5, scale: 0.5, skin: 0xd8a878, shirt: 'tee', color: 0x1e1e24, sleeve: 0xd8a878, pants: 0x2a2a3a, muscles: 1.2, muscleColor: 0xd8a878, hair: { style: 'slick', color: 0x1a1010 }, chain: true, face: {} });
const nana = mk('Nana Dot', { seed: 6, scale: 0.34, skin: 0xf2d8c8, shirt: 'coat', color: 0xd83a8a, sleeve: 0xd83a8a, pants: 0x3a2a4a, hair: { style: 'bun', color: 0xe8e8ec }, glasses: 'sunglasses', face: {} });
const greg = mk('Greg', { seed: 7, scale: 0.42, skin: 0xb07a52, shirt: 'tee', color: 0xf4f4f4, sleeve: 0xf4f4f4, stripe: 0x111111, pants: 0x1a1a20, hat: 'cap', hatColor: 0x111111, face: {} });
const jax = mk('Jax', { seed: 8, scale: 0.44, skin: 0xe8c0a0, shirt: 'tee', color: 0xd83a3a, sleeve: 0xe8c0a0, pants: 0x2a2a3a, muscles: 0.9, muscleColor: 0xe8c0a0, hair: { style: 'swoop', color: 0xc8902a }, face: {} });
const rico = mk('Rico', { seed: 9, scale: 0.42, skin: 0x8a5a3a, shirt: 'tee', color: 0x3ab070, sleeve: 0x8a5a3a, pants: 0x3a3a4a, hair: { style: 'curly', color: 0x1a1010 }, face: {} });
const mayor = mk('Mayor', { seed: 10, scale: 0.44, skin: 0xf0d0b8, shirt: 'suit', color: 0x2a2a3a, sleeve: 0x2a2a3a, tie: 0xd83a3a, pants: 0x2a2a3a, hat: 'tophat', hatColor: 0x1a1a1a, face: {} });
const rival = mk('Candidate', { seed: 11, scale: 0.42, skin: 0xe8c0a0, shirt: 'suit', color: 0x6a5a3a, sleeve: 0x6a5a3a, tie: 0x3a7ad0, pants: 0x4a3a2a, hair: { style: 'slick', color: 0x8a6a3a }, face: {} });
const toddler = mk('Toddler', { seed: 12, scale: 0.17, skin: 0xf6d8c0, shirt: 'tee', color: 0xfff0a0, sleeve: 0xf6d8c0, pants: 0x5ad0ff, glasses: 'sunglasses', face: {} });
const crowd = [0, 1, 2, 3, 4, 5].map(i => mk('Fan ' + i, { seed: 30 + i, scale: 0.4, skin: [0xe8c0a0, 0x8a5a3a, 0xf0d0b8, 0xc8946a, 0xf2d0b0, 0x6a4a2a][i], shirt: 'tee', color: [0x8a5ae0, 0x5ad0ff, 0xff7a2a, 0xffd24a, 0x3ab070, 0xff5a8a][i],
  sleeve: [0x8a5ae0, 0x5ad0ff, 0xff7a2a, 0xffd24a, 0x3ab070, 0xff5a8a][i], pants: 0x3a3a4a, hair: { style: ['bob', 'curly', 'slick', 'ponytail', 'swoop', 'pixie'][i], color: [0xe8c060, 0x1a1010, 0x6a3a1a, 0x2a1a10, 0xc8402a, 0x1a1010][i] }, face: {} }));
const biscuit = makeBlockAvatar({ seed: 13, scale: 0.2, skin: 0x9a9aa0, animal: { kind: 'cat', inner: 0xf0a8a0, light: 0xe8e8ec }, shirt: 'tee', color: 0x9a9aa0, sleeve: 0x9a9aa0, pants: 0x9a9aa0, shoes: 0xe8e8ec, face: {} });
biscuit.name = 'Biscuit'; biscuit.add(contactShadow(1.7 / 0.2 * 0.5)); scene.add(biscuit); rimShade(biscuit);
// Thorne's legendary jawline: angular jaw corners + chin under the face (below the mouth, so lip-sync stays visible)
{ const H = thorne.userData.P.head, sk = mat(0xd8a878, { roughness: 0.55 }); for (const s of [-1, 1]) { const c = rbox(0.24, 0.42, 0.95, 0.05, sk); c.position.set(0.6 * s, -0.42, 0.05); c.rotation.z = -0.28 * s; c.castShadow = true; H.add(c); }
  const chin = rbox(0.78, 0.2, 0.4, 0.05, sk); chin.position.set(0, -0.68, 0.42); chin.castShadow = true; H.add(chin); }
// shoe lifts (7 slabs) and pillows (4) for Wes
const lifts = new THREE.Group(); for (let i = 0; i < 7; i++) { const s = rbox(0.95, 0.15, 0.6, 0.03, mat(i % 2 ? 0xf4f4f4 : 0xe0e0e8)); s.position.set(Math.sin(i * 2.1) * 0.04, 0.075 + i * 0.155, 0); s.castShadow = true; lifts.add(s); } scene.add(lifts); const LIFT_H = 7 * 0.155;
const liftBits = Array.from({ length: 7 }, (_, i) => { const s = rbox(0.95, 0.15, 0.6, 0.03, mat(i % 2 ? 0xf4f4f4 : 0xe0e0e8)); s.castShadow = true; scene.add(s); return s; });
const pillows = new THREE.Group(); { const pm = mat(0xfafaf4, { roughness: 0.9 }); for (const [x, y, z, sx] of [[0, 1.0, 0.75, 1], [0, 1.0, -0.75, 1], [1.2, 1.1, 0, 0.6], [-1.2, 1.1, 0, 0.6]]) { const p = rbox(2.0 * sx, 1.6, 0.6, 0.28, pm); p.position.set(x, y, z); if (sx < 1) p.rotation.y = Math.PI / 2; p.castShadow = true; pillows.add(p); } }
wes.userData.P.body.add(pillows);
const feathers = magicBurst({ t0: vs('pillows') + 2.05, size: 0.7, color: 0xfff4e0 }); scene.add(feathers);
const featherFall = motes(60, { x0: -1.6, x1: -0.2, y0: SY + 0.3, y1: SY + 3.2, z0: SZ - 0.4, z1: SZ + 1.4 }, 0xffffff, 0.06, 23); scene.add(featherFall);
const goldAura = aura({ size: 0.9, color: 0xffd24a }); scene.add(goldAura);
const confetti = magicBurst({ t0: vs('infinite') + 0.2, size: 2.4, color: 0xffd24a }); confetti.position.set(-0.8, SY + 3.4, SZ + 0.6); scene.add(confetti);
const dustFall = dustBurst({ pos: v3(-1.2, SY, SZ + 0.9), t0: vs('fell') + 2.0, size: 0.9, color: 0xc8b8a0 }); scene.add(dustFall);
const bird = new THREE.Group(); { const wm = mat(0xb8bcc8, { roughness: 0.8 }), bm = mat(0xffb030); const b = rbox(0.28, 0.2, 0.42, 0.08, wm); bird.add(b); const h = rbox(0.18, 0.18, 0.18, 0.06, wm); h.position.set(0, 0.12, 0.24); bird.add(h); const beak = rbox(0.06, 0.05, 0.12, 0.01, bm); beak.position.set(0, 0.1, 0.36); bird.add(beak);
  for (const s of [-1, 1]) { const w = rbox(0.34, 0.04, 0.24, 0.02, wm); w.position.set(0.2 * s, 0.05, 0); bird.add(w); bird.userData['w' + s] = w; } } scene.add(bird);
const lens = addLens(stage);
const end = endCard({ t0: vs('question') + 0.6, teaser: 'Another meme town tomorrow', cta: 'FOLLOW', share: 'Send this to the person who mogs your family' });
const T = storyTools(stage, TL, { W: [wes], T: [thorne], D: [nana], G: [greg] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /wes|nana|aura|infinite/i, key: /mog|mogging|looksmaxxing|mewing|jawline/i, red: /lost|over|cooked|fell|fainted/i, green: /laughed|fun|fair/i });
const cut = cuts(stage.renderer.domElement, [['whip', 1.4], ['whip', vs('pizza') - 0.08], ['whip', vs('pizza') + 1.55, { dir: -1 }], ['whip', vs('mayor') - 0.1], ['swipe', vs('wes') - 0.1, { color: '#ffd24a' }],
  ['whip', vs('lost') - 0.08], ['whip', vs('lost') + 1.05, { dir: -1 }], ['dip', vs('cat') - 0.12, { half: 0.12 }], ['flash', vs('mogoff') - 0.08, { half: 0.12 }], ['zoomBlur', vs('thorne') - 0.06], ['zoomBlur', vs('next') - 0.06],
  ['swipe', vs('looks') - 0.1, { color: '#7dffa8' }], ['whip', vs('hunter') - 0.08], ['whip', vs('lifts') - 0.08], ['whip', vs('neck') - 0.08], ['dip', vs('over') - 0.15, { half: 0.18 }],
  ['flash', vs('height') - 0.08, { half: 0.12 }], ['whip', vs('frame') - 0.08], ['whip', vs('jaw') - 0.08], ['flash', vs('finalround') - 0.08, { half: 0.12 }], ['whip', vs('excuse') - 0.1],
  ['zoomBlur', vs('nana') - 0.06], ['zoomBlur', vs('laughed') - 0.06], ['whip', vs('farming') - 0.08], ['swipe', vs('fun') - 0.1, { color: '#ffd24a' }], ['dip', vs('biscuit') - 0.15, { half: 0.15 }], ['zoomBlur', vs('fair') - 0.25]]);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
// the MOG STANCE: chin up, chest out, lean back a little, arms loose (the trend's "stand next to each other and stare at the camera")
const MOG = (k = 1) => ({ headX: -0.16 * k, bodyX: -0.08 * k, armLz: 0.12 * k, armRz: -0.12 * k, legL: 0.06 * k, legR: -0.06 * k });
const SIDE = (k = 1) => ({ headY: 1.35 * k, headX: -0.12 * k });   // side profile: head turned 90°
const MOGGED = (id, av, t0, o = {}) => T.S(id, 'MOGGED', null, t0, { x: o.x ?? 540, y: o.y ?? 470, ...{},  dur: 1.3, size: o.size ?? 100, color: '#ff4a3a', rot: o.rot ?? -7, anim: 'auto' });
const loser = (t, t0) => t > t0 ? { headX: 0.14, bodyX: 0.1, armLz: 0.05, armRz: -0.05, hipY: -0.04 } : {};
// a slow mog push-in (the trend's dramatic zoom): pad shrinks over the shot
const mogShot = (avs, t, a, b, o = {}) => { const u = E.inOut(clamp((t - a) / Math.max(0.2, b - a))); return frameOn(pts(...avs), { dir: o.dir ?? 0, elev: o.elev ?? 0.04, fov: (o.fov ?? 42) - u * (o.zoom ?? 6) * 0.6, pad: (o.pad ?? 1.42) - u * 0.1 }); };
const CROWD = [[-4.2, -1.6], [-5.6, -0.4], [-4.6, 0.9], [4.2, -1.6], [5.6, -0.4], [4.6, 0.9]];
const crowdAt = (t, cheer = 0, faint = -1) => crowd.forEach((c, i) => { const [x, z] = CROWD[i]; put(c, x, z, Math.atan2(0.6 - x, SZ - z), 0);
  const fK = faint >= 0 && i === 3 ? E.out(clamp((t - faint) / 0.5)) : 0; act(c, fK > 0 ? 'blank' : cheer > 0.5 ? 'laugh' : 'surprise', mix(bodyLife(t, 40 + i), cheer > 0.5 ? { armLz: -2.6 * cheer, armRz: 2.6 * cheer, hipY: Math.abs(Math.sin(t * 7 + i)) * 0.25 * cheer } : {}), 0.5);
  if (fK > 0) { c.rotation.x = -1.45 * fK; c.position.y = 0.1 * fK; } });
const onLifts = (av, x, z, wob = 0, y0 = 0) => { lifts.visible = true; lifts.position.set(x, y0, z); lifts.rotation.set(0, 0, wob * 0.5); av.position.y = y0 + LIFT_H; av.rotation.z = wob; };
const hideAll = () => { [wes, thorne, nana, greg, jax, rico, mayor, rival, toddler, ...crowd, biscuit, lifts, ...liftBits, bird, ribbonL, ribbonR, goldAura].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); });
  pillows.visible = false; ribbonL.visible = ribbonR.visible = posts[0].visible = posts[1].visible = false; };

window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(sqLife, t); rays.userData.update(t); roomMotes.userData.update(t); roomRays.userData.update(t); feathers.userData.update(t, camera); confetti.userData.update(t, camera); dustFall.userData.update(t);
  featherFall.userData.update(t); end.update(t); room.update && room.update(t); goldAura.userData.update(t);
  // the ribbon: whole until Thorne's jaw cuts it, then both halves drop and swing
  { const cutT = vs('ribbon') + 1.25, d = t - cutT; ribbonL.position.set(posts[0].position.x + 0.475, RIB_Y, RIB_Z); ribbonR.position.set(posts[1].position.x - 0.475, RIB_Y, RIB_Z); ribbonL.rotation.z = ribbonR.rotation.z = 0;
    if (d > 0) { const sw = Math.min(1.35, d * 5) - Math.sin(d * 9) * 0.25 * Math.exp(-d * 2); ribbonL.rotation.z = -sw; ribbonR.rotation.z = sw; ribbonL.position.x -= 0.45 - 0.45 * Math.cos(sw); ribbonR.position.x += 0.45 - 0.45 * Math.cos(sw); ribbonL.position.y -= 0.45 * Math.sin(sw); ribbonR.position.y -= 0.45 * Math.sin(sw); } }
  meter('aura', '⚡', '', { x: -999, y: -999 }, 0);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.25 }, kin = null, shake = null, inside = false, sty = 'none', styAmt = 0;
  switch (sc.id) {
    case 1: { // HOOK: frame 0 = Jax vs Rico, side by side, mog stance, slow push-in. A bird flies between them … gets mogged, drops. Rico loses.
      put(jax, -13.2, -3.0, -0.12, 0); put(rico, -14.9, -3.0, 0.12, 0); const ricoLose = ve('hook') - 0.2;
      act(jax, 'smug', mix(bodyLife(t, 1, { calm: 0.8 }), MOG(1)), 0.3); act(rico, t > ricoLose ? 'sad' : 'determined', mix(bodyLife(t, 2, { calm: 0.8 }), MOG(t > ricoLose ? 0 : 1), loser(t, ricoLose)), 0.3);
      const bt = clamp((t - 0.35) / 1.0); bird.visible = t < 3.2; const stop = 1.15;
      if (t < stop) { bird.position.set(lerp(-17.5, -14.05, E.out(bt)), 2.2 + Math.sin(t * 6) * 0.1, -1.8); bird.rotation.y = Math.PI / 2; const f = Math.sin(t * 40) * 0.6; bird.userData['w-1'].rotation.z = f; bird.userData['w1'].rotation.z = -f; }
      else { const y = land(t, stop + 0.55, 2.2, 0.12, SPRING.bouncy); bird.position.set(-14.05, t < stop + 0.55 ? 2.2 : y, -1.8); bird.rotation.y = Math.PI / 2 + (t > stop + 0.55 ? 0.3 : 0); bird.rotation.z = t > stop + 0.55 ? Math.PI / 2 * clamp((t - stop - 0.55) / 0.3) : 0;
        bird.userData['w-1'].rotation.z = bird.userData['w1'].rotation.z = 0; bird.lookAt && bird.rotateY(0); }
      if (t < 1.4) C = mogShot([jax, rico], t, 0, 1.4, { fov: 44, zoom: 4 });
      else if (t < 2.6) { const bp = bird.position.clone(); C = { cam: v3(-14.05 + 0.9, Math.max(0.6, bp.y) + 0.35, -1.8 + 2.6), look: v3(-14.05, Math.max(0.3, bp.y * 0.85), -1.8), fov: 42, raw: true }; lo.focusOn = bp;
        T.S('birdm', 'MOGGED', null, stop + 0.15, { x: 540, y: 470, dur: 1.2, size: 110, color: '#ff4a3a', rot: -8, anim: 'auto' }); T.S('xx', 'x_x', bird.position.clone().add(v3(0, 0.6, 0)), stop + 0.8, { dur: 1.0, size: 60, color: '#ffffff' }); }
      else { C = mogShot([jax, rico], t, 2.6, sc.end, { fov: 42, zoom: 5 }); if (t > ricoLose) MOGGED('m1', rico, ricoLose); }
      break; }
    case 2: { // pizza (two fans), parking (two drivers by the cars), the mayor wins with his side profile
      const p = vs('pizza'), park = p + 1.55, m = vs('mayor');
      if (t < park) { put(crowd[0], 14.2, -3.0, 0.15, 0); put(crowd[2], 15.8, -3.0, -0.15, 0); act(crowd[0], 'determined', mix(bodyLife(t, 3, { calm: 0.8 }), MOG(1)), 0.3); act(crowd[2], t > park - 0.5 ? 'sad' : 'smug', mix(MOG(t > park - 0.5 ? 0 : 1), loser(t, park - 0.5)), 0.3);
        C = frameOn([...pts(crowd[0], crowd[2]), pbox.position], { dir: 0.05, elev: 0.1, fov: 44, pad: 1.2 }); T.S('pz', '🍕 LAST SLICE', null, p + 0.15, { x: 540, y: 420, dur: 1.3, size: 72, color: '#ffd24a', anim: 'auto' }); }
      else if (t < m - 0.1) { put(crowd[1], 23.6, 0.4, 0.1, 0); put(crowd[3], 25.2, 0.4, -0.1, 0); act(crowd[1], t > m - 0.6 ? 'sad' : 'smug', mix(MOG(t > m - 0.6 ? 0 : 1), loser(t, m - 0.6)), 0.3); act(crowd[3], 'determined', MOG(1), 0.3);
        C = frameOn([...pts(crowd[1], crowd[3])], { dir: 0.15, elev: 0.08, fov: 46, pad: 1.4 }); T.S('pk', '🅿️ PARKING', null, park + 0.1, { x: 540, y: 420, dur: 1.2, size: 72, color: '#5ad0ff', anim: 'auto' }); }
      else { put(mayor, -24.0, -4.9, 0, 0); put(rival, -22.4, -4.9, 0, 0); const prof = clamp((t - m - 0.9) / 0.25);
        act(mayor, 'smug', mix(bodyLife(t, 5, { calm: 0.8 }), MOG(1), SIDE(E.out(prof))), 0.3); act(rival, t > m + 1.4 ? 'cry' : 'worried', mix(lookAt(rival, headP(mayor)), loser(t, m + 1.4)), 0.3);
        C = prof < 1 ? frameOn(pts(mayor, rival), { dir: 0.1, elev: 0.06, fov: 42, pad: 1.2 }) : frameOn(face(mayor), { dir: 0.45, elev: 0.04, fov: 36, pad: 1.35 }); if (prof >= 1) lo.focusOn = headP(mayor);
        T.S('vote', '🗳️ ELECTED', null, m + 1.2, { x: 540, y: 420, dur: 1.4, size: 80, color: '#7dffa8', anim: 'auto' }); }
      break; }
    case 3: { // Wes: never won · lost to a door · lost to a toddler · (bedroom) lost to his own cat → silence on his face
      const w = vs('wes'), l = vs('lost'), l2 = l + 1.05, c = vs('cat');
      if (t < l - 0.08) { put(wes, -1.6, -2.4, 0.15, 0); act(wes, 'beam', mix(bodyLife(t, 4), MOG(clamp((t - w) / 0.3)), { armRz: -0.3, armRx: -0.6 }), 0.6);
        C = frameOn(pts(wes), { dir: 0.15, elev: 0.08, fov: 42, pad: 1.45 }); T.S('rec', 'W: 0   L: 847', null, w + 1.1, { x: 540, y: 420, dur: 1.3, size: 78, color: '#ff4a3a', anim: 'auto' }); }
      else if (t < l2) { put(wes, -16.5, -11.6, -0.1, 0); act(wes, t > l + 0.6 ? 'sad' : 'determined', mix(MOG(t > l + 0.6 ? 0 : 1), loser(t, l + 0.6)), 0.4);
        C = frameOn([...pts(wes), v3(-18, 0, -12.3), v3(-18, 3.5, -12.3)], { dir: 0.1, elev: 0.06, fov: 44, pad: 1.3 }); if (t > l + 0.6) MOGGED('m2', wes, l + 0.6, { size: 80 }); T.S('door', '🚪 1 – 0', null, l + 0.3, { x: 540, y: 420, dur: 0.75, size: 70, color: '#ffffff' }); }
      else if (t < c - 0.12) { put(wes, 11.6, -2.6, -0.1, 0); put(toddler, 10.6, -2.6, 0.1, 0); act(toddler, 'smug', mix(MOG(1), { legL: 0.1, legR: -0.1 }), 0.3); act(wes, t > l2 + 0.5 ? 'sad' : 'worried', mix(t < l2 + 0.5 ? lookAt(wes, headP(toddler), { maxX: 0.12 }) : {}, loser(t, l2 + 0.5)), 0.4);
        C = frameOn([...pts(wes, toddler)], { dir: 0.0, elev: 0.02, fov: 44, pad: 1.4 }); if (t > l2 + 0.5) MOGGED('m3', wes, l2 + 0.5, { size: 80 }); }
      else { inside = true; const B = room.anchors?.bed ?? v3(-1.65, 0, -2.4); const bx = KX + B.x, bz = B.z;
        put(biscuit, bx + 0.2, bz + 0.6, 0.15, 0.75); act(biscuit, 'smug', { legL: -1.5, legR: -1.5, headX: -0.15 }, 0.2); biscuit.position.y = 0.75 - 2.0 * 0.2 + 0.4;
        put(wes, bx + 1.0, bz + 1.75, -0.1, 0); act(wes, t > c + 0.8 ? 'sad' : 'flat', mix(bodyLife(t, 4, { calm: 0.6 }), t > c + 0.8 ? loser(t, c + 0.8) : lookAt(wes, headP(biscuit), { maxX: 0.15 })), 0.4);
        if (t < c + 1.25) { const L = v3(bx + 0.6, 1.35, bz + 1.1); C = { cam: L.clone().add(v3(0.3, 1.1, 3.3)), look: L, fov: 50, raw: true }; }
        else { C = frameOn(face(wes), { dir: -0.2, elev: 0.02, fov: 34, pad: 1.35 }); lo.focusOn = headP(wes); }   // storytime: silence on the face
        if (t > c + 0.8) MOGGED('m4', wes, c + 0.8, { size: 84 }); T.S('cat', '🐱 ×1', null, c + 0.3, { x: 820, y: 560, dur: 0.9, size: 60 }); }
      break; }
    case 4: { // Greg on the stage announces the Mog-Off → Thorne reveal (jaw shadow, zip code) → "Who's next?" (crowd faints a little)
      put(greg, -2.6, SZ + 0.6, 0.25, SY); act(greg, 'beam', mix(bodyLife(t, 7), talkBeats(t, VO.mogoff), { armRx: -2.6, armRz: -0.4 }), 0.7); crowdAt(t, t < vs('thorne') ? 1 : 0);
      put(thorne, 1.6, SZ + 0.4, -0.2, SY); act(thorne, 'smug', mix(bodyLife(t, 8, { calm: 0.9 }), MOG(1), T.talking('T') ? talkBeats(t, VO.next) : {}), 0.3);
      if (t < vs('thorne') - 0.06) { C = frameOn([...pts(greg), arch.position.clone().add(v3(0, 4.6, 0)), ...crowd.slice(1, 5).map(c => topP(c))], { dir: 0.0, elev: 0.12, fov: 50, pad: 1.05 }); T.S('mil', '1,000,000 ⚡', null, vs('mogoff') + 1.6, { x: 540, y: 420, dur: 1.1, size: 84, color: '#ffd24a', anim: 'auto' }); thorne.visible = false; }
      else if (t < vs('next') - 0.06) { const u = clamp((t - vs('thorne')) / 2.4); C = frameOn(face(thorne, 0.8, 1.1), { dir: 0.25 - u * 0.2, elev: -0.06, fov: 36, pad: 1.4 - u * 0.15 }); lo.focusOn = headP(thorne);
        T.S('zip', '📮 ZIP CODE: JAW-001', null, vs('thorne') + 1.6, { x: 540, y: 430, dur: 1.4, size: 62, color: '#ffffff', anim: 'auto' }); T.S('champ', '👑 CHAMPION', null, vs('thorne') + 0.3, { x: 540, y: 1300, dur: 1.2, size: 70, color: '#ffd24a' }); }
      else { C = frameOn(face(thorne), { dir: 0.05, elev: 0.02, fov: 34, pad: 1.3 }); lo.focusOn = headP(thorne); }
      break; }
    case 5: { // bedroom mirror: "So Wes started looksmaxxing. Step one: mewing." → mouth shut, cheeks… "Mm-hmm."
      inside = true; put(wes, KX + 2.2, 0.6, Math.PI / 2, 0); const mew = t > vs('mew') + 1.4;
      act(wes, mew ? 'determined' : 'beam', mix(bodyLife(t, 4), MOG(0.8), mew ? { headX: -0.25 + Math.sin(t * 3) * 0.03 } : {}), 0.4);
      if (t < vs('mew') - 0.05) C = { cam: v3(KX + 0.2, 2.0, 1.6), look: v3(KX + 5.3, 1.6, 0.3), fov: 52, raw: true };
      else { C = frameOn(face(wes, 0.45, 0.6), { dir: Math.PI / 2 - 0.1, elev: 0.02, fov: 32, pad: 1.35 }); lo.focusOn = headP(wes); }   // from the mirror's side: his face
      T.S('step1', 'STEP 1: MEWING', null, vs('looks') + 1.4, { x: 540, y: 420, dur: 1.3, size: 72, color: '#7dffa8', anim: 'auto' });
      if (mew) T.S('streak', 'MEWING STREAK: 4 SEC 🔥', null, vs('mew') + 1.5, { x: 540, y: 420, dur: 1.6, size: 60, color: '#ffd24a', anim: 'auto' });
      break; }
    case 6: { // hunter eyes squint → Nana in the doorway: "Sweetie, do you need glasses?" → "I HAVE glasses!" (points at them)
      inside = true; put(wes, KX + 2.2, 0.6, Math.PI / 2, 0); put(nana, KX + 0.2, 2.6, Math.PI / 2 - 0.6, 0);
      const have = T.talking('W'); act(wes, have ? 'angry' : 'suspicious', mix(bodyLife(t, 4), MOG(0.6), have ? { armRx: -1.1, armRz: -0.55, elbowRx: -1.9, elbowRz: 0.4 } : {}, t > vs('have') - 0.3 && t < vs('have') ? flinch(t, vs('have') - 0.3) : {}, t > vs('glasses') - 0.2 ? lookAt(wes, headP(nana)) : {}), 0.5);
      act(nana, 'flat', mix(bodyLife(t, 6, { calm: 0.7 }), talkBeats(t, VO.glasses), lookAt(nana, headP(wes), { maxX: 0.1 })), 0.3); nana.visible = t > vs('glasses') - 0.6;
      if (have) T.S('these', '👓 ← THESE', null, vs('have') + 0.1, { x: 540, y: 430, dur: 1.0, size: 70, color: '#ffd24a', anim: 'auto' });
      if (t < vs('glasses') - 0.08) { C = frameOn(face(wes, 0.4, 0.5), { dir: Math.PI / 2 - 0.05, elev: 0.0, fov: 28, pad: 1.3 }); lo.focusOn = headP(wes); T.S('hunt', '👁️ HUNTER EYES', null, vs('hunter') + 0.3, { x: 540, y: 420, dur: 1.3, size: 70, color: '#ffd24a', anim: 'auto' }); }
      else if (t < vs('have') - 0.08) { C = frameOn(face(nana), { dir: nana.rotation.y + 0.25, elev: 0.04, fov: 36, pad: 1.35 }); lo.focusOn = headP(nana); }
      else { C = frameOn(face(wes, 0.7, 1.3), { dir: Math.PI / 2 - 0.5, elev: 0.02, fov: 36, pad: 1.3 }); lo.focusOn = headP(wes); shake = v3(Math.sin(t * 60), 0, 0).multiplyScalar(t < vs('have') + 0.3 ? 0.015 : 0); }
      break; }
    case 7: { // seven shoe lifts (he scrapes the ceiling lamp) → side profile until his neck gets stuck
      inside = true; const n = vs('neck');
      if (t < n - 0.08) { put(wes, KX + 1.0, 1.0, 0.1, 0); onLifts(wes, KX + 1.0, 1.0, Math.sin(t * 5) * 0.06); act(wes, 'determined', mix(MOG(1), { armLz: 0.9 + Math.sin(t * 9) * 0.3, armRz: -0.9 - Math.sin(t * 9 + 1) * 0.3 }), 0.4);
        C = frameOn([wes.position.clone().add(v3(0, 5.6 * 0.34, 0)), v3(KX + 1.0, 0, 1.0)], { dir: 0.25, elev: 0.06, fov: 46, pad: 1.2 }); T.S('lift', 'STEP 3: SHOE LIFTS ×7', null, vs('lifts') + 0.2, { x: 540, y: 420, dur: 1.4, size: 62, color: '#7dffa8', anim: 'auto' });
        T.S('tall', '+1.1 m', wes.position.clone().add(v3(0.9, 1.5, 0)), vs('lifts') + 1.3, { dur: 0.9, size: 64, color: '#ffd24a' }); }
      else { put(wes, KX + 1.2, 0.6, 0, 0); const stuck = t > n + 1.6; act(wes, stuck ? 'worried' : 'smug', mix(SIDE(1), MOG(0.7), stuck ? { armLx: -1.8, armLz: 0.2, headZ: Math.sin(t * 30) * 0.02 } : {}), 0.3);
        C = frameOn(pts(wes), { dir: 0.0, elev: 0.06, fov: 42, pad: 1.35 }); if (stuck) { T.S('neck', 'NECK.EXE HAS STOPPED', null, n + 1.65, { x: 540, y: 420, dur: 1.4, size: 58, color: '#ff4a3a', anim: 'auto' }); shake = v3(Math.sin(t * 50), 0, 0).multiplyScalar(0.01); } }
      break; }
    case 8: { // on the bed: "It's over. I'm cooked." → Nana sits down next to him, lowers her sunglasses: "You're just doing it wrong."
      inside = true; const B = room.anchors?.bed ?? v3(-1.65, 0, -2.4); const bx = KX + B.x, bz = B.z + 1.4;
      put(wes, bx - 0.3, bz, 0, T.sitY(wes, 0.72)); act(wes, 'cry', mix(T.SIT, { headX: 0.35, bodyX: 0.15, armLx: -0.6, armRx: -0.6 }, talkBeats(t, VO.over)), 0.3);
      put(nana, bx + 0.55, bz, -0.1, T.sitY(nana, 0.72)); act(nana, t > vs('wrong') + 1.2 ? 'smug' : 'flat', mix(T.SIT, talkBeats(t, VO.wrong), T.talking('D') ? {} : lookAt(nana, headP(wes)), { armRx: -0.8 }), 0.3); nana.visible = t > vs('wrong') - 0.4;
      if (t < vs('wrong') - 0.08) { C = frameOn(face(wes, 0.8, 1.3), { dir: 0.15, elev: 0.16, fov: 38, pad: 1.4 }); lo.focusOn = headP(wes); T.S('ovr', "IT'S OVER 💀", null, vs('over') + 0.2, { x: 540, y: 420, dur: 1.2, size: 76, color: '#ff4a3a', anim: 'auto' }); }
      else { C = frameOn([...face(wes), ...face(nana)], { dir: 0.1, elev: 0.14, fov: 40, pad: 1.45 }); T.S('back', "WE'RE SO BACK?", null, vs('wrong') + 1.4, { x: 540, y: 420, dur: 1.2, size: 70, color: '#7dffa8', anim: 'auto' }); }
      break; }
    case 9: { // ROUND 1 height mog: Wes on 7 lifts next to Thorne, wobbles … falls off all seven (lifts scatter, he lands, dust)
      put(greg, -4.4, SZ + 0.4, 0.4, SY); act(greg, 'beam', mix(talkBeats(t, VO.height), { armRx: -2.6, armRz: -0.4 }), 0.6); crowdAt(t, 0);
      put(thorne, 0.6, SZ + 0.5, -0.05, SY); act(thorne, 'smug', mix(bodyLife(t, 8, { calm: 0.9 }), MOG(1)), 0.3);
      const fallT = vs('fell') + 1.6, d = t - fallT; put(wes, -1.2, SZ + 0.6, 0.05, SY);
      if (d < 0) { onLifts(wes, -1.2, SZ + 0.6, Math.sin(t * (4 + Math.max(0, t - vs('fell')) * 6)) * 0.08, SY); act(wes, 'determined', mix(MOG(1), { armLz: 0.6 + Math.sin(t * 10) * 0.4, armRz: -0.6 - Math.sin(t * 11) * 0.4 }), 0.4); }
      else { const y = land(t, fallT, SY + LIFT_H, SY, SPRING.bouncy); wes.position.y = y; wes.rotation.z = -Math.min(1.45, d * 4); wes.position.x = -1.2 - Math.min(0.8, d * 2); act(wes, 'scared', { armLx: -2.8, armRx: -2.8, legL: 0.5, legR: -0.4 }, 0.3);
        liftBits.forEach((b, i) => { b.visible = true; const a = i * 0.9 + 0.4, r = Math.min(1, d * 2.5) * (0.6 + i * 0.12); b.position.set(-1.2 + Math.cos(a) * r, Math.max(SY + 0.08, land(t, fallT + i * 0.03, SY + 0.08 + i * 0.155, SY + 0.08, SPRING.bouncy)), SZ + 0.6 + Math.sin(a) * r * 0.6); b.rotation.set(0, a, d < 0.6 ? d * 3 * (i % 2 ? 1 : -1) : 0); }); }
      if (t < vs('fell') - 0.08) C = frameOn([...pts(greg, thorne), wes.position.clone().add(v3(0, 1.9, 0))], { dir: 0.0, elev: 0.08, fov: 46, pad: 1.1 });
      else { C = frameOn([v3(-1.2, SY + LIFT_H + 2.0, SZ + 0.6), v3(-1.2, SY, SZ + 0.6), ...pts(thorne)], { dir: 0.1, elev: 0.06, fov: 44, pad: 1.15 }); if (d > 0 && d < 0.25) shake = v3(Math.sin(t * 70), Math.cos(t * 60), 0).multiplyScalar(0.05); }
      flashes(t, [fallT + 0.05]); if (d > 0.1) T.S('crash', 'CRASH', null, fallT + 0.1, { x: 540, y: 470, dur: 1.0, size: 100, color: '#ff4a3a', anim: 'auto' });
      break; }
    case 10: { // ROUND 2 frame mog: four pillows in the hoodie (looks huge) … they burst into feathers
      put(greg, -4.4, SZ + 0.4, 0.4, SY); act(greg, 'beam', mix(talkBeats(t, VO.frame), { armRx: -2.6, armRz: -0.4 }), 0.6); crowdAt(t, 0);
      put(thorne, 0.6, SZ + 0.5, -0.05, SY); act(thorne, t > vs('pillows') + 2.1 ? 'surprise' : 'smug', mix(bodyLife(t, 8, { calm: 0.9 }), MOG(1)), 0.3);
      put(wes, -1.0, SZ + 0.6, 0.05, SY); const pop = vs('pillows') + 2.05, popped = t > pop; pillows.visible = !popped;
      if (!popped) { const k = clamp((t - vs('pillows')) / 0.6); pillows.scale.setScalar(0.4 + 0.6 * E.out(k) + Math.max(0, t - pop + 0.8) * 0.12); }
      act(wes, popped ? 'blank' : 'smug', mix(popped ? {} : FLEX.doubleBiceps(1), popped ? { armLz: 0.2, armRz: -0.2 } : {}), 0.4);
      feathers.position.copy(wes.position).add(v3(0, 1.6, 0.2)); featherFall.visible = popped;
      if (t < vs('pillows') - 0.08) C = frameOn([...pts(greg, thorne, wes)], { dir: 0.0, elev: 0.08, fov: 46, pad: 1.1 });
      else C = frameOn([...pts(wes, thorne)], { dir: 0.05, elev: 0.05, fov: 42, pad: 1.2 });
      flashes(t, [pop]); if (!popped) T.S('frm', 'FRAME: 💪💪💪', null, vs('pillows') + 0.4, { x: 540, y: 420, dur: 1.3, size: 64, color: '#ffd24a', anim: 'auto' }); else T.S('poof', 'POOF', null, pop + 0.05, { x: 540, y: 470, dur: 1.0, size: 100, color: '#ffffff', anim: 'auto' });
      break; }
    case 11: { // ROUND 3 jawline: Thorne turns his head into side profile → his jaw cuts the ribbon
      put(greg, -4.4, SZ + 0.4, 0.4, SY); act(greg, t > vs('ribbon') + 1.4 ? 'surprise' : 'beam', mix(talkBeats(t, VO.jaw), { armRx: -2.6, armRz: -0.4 }), 0.6); crowdAt(t, 0);
      put(wes, -1.6, SZ + 0.5, 0.15, SY); act(wes, t > vs('ribbon') + 1.4 ? 'surprise' : 'worried', mix(bodyLife(t, 4), lookAt(wes, headP(thorne))), 0.4);
      ribbonL.visible = ribbonR.visible = posts[0].visible = posts[1].visible = true; put(thorne, 1.2, SZ + 0.35, 0, SY); const turn = E.out(clamp((t - vs('ribbon') - 0.95) / 0.3)); act(thorne, 'smug', mix(MOG(1), SIDE(-turn)), 0.3);
      if (t < vs('ribbon') - 0.08) C = frameOn([...pts(greg, wes, thorne)], { dir: 0.0, elev: 0.08, fov: 46, pad: 1.1 });
      else { C = frameOn([...face(thorne, 0.8, 1.2), ribbonL.position, ribbonR.position], { dir: -0.25, elev: 0.02, fov: 36, pad: 1.3 }); lo.focusOn = headP(thorne); }
      flashes(t, [vs('ribbon') + 1.25]); T.S('snip', '✂️ SNIP', null, vs('ribbon') + 1.3, { x: 540, y: 430, dur: 1.1, size: 96, color: '#ffffff', anim: 'auto' });
      break; }
    case 12: { // FINAL: Wes vs Thorne, side by side, slow dramatic push-in, phonk gets louder, somebody in the back faints
      put(wes, -0.8, SZ + 0.8, 0.08, SY); put(thorne, 0.8, SZ + 0.8, -0.08, SY); act(wes, 'determined', mix(bodyLife(t, 4, { calm: 0.9 }), MOG(1)), 0.3); act(thorne, 'smug', mix(bodyLife(t, 8, { calm: 0.9 }), MOG(1)), 0.3);
      const faintT = vs('stared') + 2.0; crowdAt(t, 0, faintT); put(greg, -4.4, SZ + 0.4, 0.4, SY); act(greg, 'beam', mix(talkBeats(t, VO.finalround), { armRx: -2.6, armRz: -0.4 }), 0.6);
      if (t < vs('stared') - 0.08) C = frameOn([...pts(greg, wes, thorne)], { dir: 0.0, elev: 0.08, fov: 46, pad: 1.1 });
      else if (t < faintT - 0.05) { C = mogShot([wes, thorne], t, vs('stared'), faintT, { fov: 40, zoom: 9 }); shake = v3(Math.sin(t * 23), Math.cos(t * 19), 0).multiplyScalar(0.006 * clamp((t - vs('stared')) / 2)); }
      else { C = { cam: v3(2.1, SY + 2.3, SZ + 1.2), look: v3(4.8, 0.45, -0.9), fov: 54, raw: true }; T.S('faint', '*faints*', null, faintT + 0.1, { x: 540, y: 470, dur: 1.2, size: 72, color: '#bfe4ff', anim: 'auto' }); }
      T.S('vs', 'WES  VS  THORNE', null, vs('finalround') + 0.6, { x: 540, y: 420, dur: 1.0, size: 76, color: '#ffd24a', anim: 'auto' });
      break; }
    case 13: { // "Excuse me, boys." Nana walks BETWEEN them → sepia flash "1974" → DOUBLE MOG (anime impact, the one big hit) → "I invented this, sweetie."
      const walkU = clamp((t - (vs('excuse') - 0.6)) / 1.8); put(wes, -1.0, SZ + 0.8, 0.08, SY); put(thorne, 1.0, SZ + 0.8, -0.08, SY); put(nana, lerp(-5.2, 0, E.out(walkU)), SZ + 1.0, walkU < 1 ? Math.PI / 2 : 0, SY);
      const dbl = vs('double'); act(nana, 'smug', mix(walkU < 1 ? walk(t * 1.6, 0.8) : MOG(1), talkBeats(t, VO.excuse), talkBeats(t, VO.invented)), 0.3);
      act(wes, t > dbl ? 'surprise' : 'determined', mix(t < dbl ? MOG(1) : loser(t, dbl), lookAt(wes, headP(nana))), 0.4); act(thorne, t > dbl ? 'surprise' : 'smug', mix(t < dbl ? MOG(1) : loser(t, dbl), lookAt(thorne, headP(nana))), 0.4);
      crowdAt(t, t > dbl ? 1 : 0, vs('stared') + 2.0); put(greg, -4.4, SZ + 0.4, 0.4, SY); act(greg, t > dbl - 0.3 ? 'surprise' : 'flat', mix(talkBeats(t, VO.double), lookAt(greg, headP(nana))), 0.6);
      const y74 = vs('nana') + 2.0;
      if (t < vs('nana') - 0.06) C = frameOn([...pts(wes, thorne), nana.position.clone().add(v3(0, 2, 0))], { dir: 0.0, elev: 0.06, fov: 44, pad: 1.15 });
      else if (t < dbl - 0.08) { C = frameOn(face(nana, 0.8, 1.6), { dir: 0.1, elev: -0.04, fov: 36, pad: 1.35 }); lo.focusOn = headP(nana); if (t > y74) { sty = 'sepia'; styAmt = 1; T.S('1974', '1974', null, y74, { x: 540, y: 420, dur: 1.6, size: 110, color: '#f2d08a', anim: 'auto' }); } T.S('age', '78', null, vs('nana') + 0.9, { x: 820, y: 560, dur: 0.9, size: 80, color: '#ffffff' }); }
      else if (t < vs('invented') - 0.08) { C = mogShot([wes, nana, thorne], t, dbl, vs('invented'), { fov: 44, zoom: 3, pad: 1.55 }); T.S('dbl', 'DOUBLE MOG', null, dbl + 0.05, { x: 540, y: 430, dur: 1.2, size: 104, color: '#ff4a3a', anim: 'auto' }); if (t < dbl + 0.3) shake = v3(Math.sin(t * 70), Math.cos(t * 60), 0).multiplyScalar(0.05); }
      else { C = frameOn(face(nana), { dir: 0.2, elev: 0.02, fov: 34, pad: 1.3 }); lo.focusOn = headP(nana); }
      animeImpact(t, dbl + 0.02, { x: 540, y: 1000 });
      if (t > dbl) { meter('aura', '⚡', 'NANA: 9,999,999', { x: 300, y: 1590 }, clamp((t - dbl) / 0.3), '#ffd24a'); }
      break; }
    case 14: { // Wes laughs (a real laugh, not a pose) → Thorne: "Is he… aura farming?" → Greg: "Aura level: infinite!" (gold aura, confetti, meter → ∞)
      put(wes, -1.0, SZ + 0.8, 0.12, SY); put(thorne, 1.0, SZ + 0.8, -0.15, SY); put(nana, 0.0, SZ + 1.0, 0, SY); put(greg, -4.4, SZ + 0.4, 0.4, SY);
      const lt = vs('laughed') + 0.3; act(wes, 'laugh', mix(bodyLife(t, 4), reactTo(t, lt, 'laugh'), reactTo(t, lt + 1.2, 'laugh'), reactTo(t, lt + 2.4, 'laugh'), { bodyX: 0.12 + Math.sin(t * 16) * 0.05 }), 0.6);
      act(thorne, 'confused', mix(bodyLife(t, 8), talkBeats(t, VO.farming), lookAt(thorne, headP(wes))), 0.4); act(nana, 'smug', mix(MOG(0.6), lookAt(nana, headP(wes))), 0.3);
      act(greg, 'beam', mix(talkBeats(t, VO.infinite), { armRx: -2.6, armRz: -0.4 }), 0.6); crowdAt(t, t > vs('infinite') ? 1 : 0);
      if (t > vs('farming') + 0.8) { goldAura.visible = true; goldAura.position.copy(wes.position); }
      if (t < vs('farming') - 0.08) { C = frameOn(face(wes, 0.9, 1.6), { dir: 0.15, elev: 0.04, fov: 36, pad: 1.35 }); lo.focusOn = headP(wes); }
      else if (t < vs('infinite') - 0.08) { C = frameOn([...face(thorne, 0.8, 1.2), ...face(wes)], { dir: -0.35, elev: 0.04, fov: 40, pad: 1.2 }); T.S('farm', '🌾 AURA FARMING?', null, vs('farming') + 0.9, { x: 540, y: 420, dur: 1.4, size: 66, color: '#ffd24a', anim: 'auto' }); }
      else { C = frameOn([...pts(wes, thorne, nana), ...crowd.slice(1, 5).map(c => topP(c))], { dir: 0.0, elev: 0.1, fov: 48, pad: 1.08 }); }
      const ak = clamp((t - vs('laughed') - 0.5) / Math.max(0.5, vs('infinite') + 0.5 - vs('laughed') - 0.5)); const val = ak >= 1 ? '∞' : Math.round(10 + ak * ak * 9989990).toLocaleString('en-US');
      meter('aura', '⚡', 'WES: ' + val, { x: 300, y: 1590 }, 1, ak >= 1 ? '#7dffa8' : '#ffd24a');
      break; }
    case 15: { // the lesson: wide happy shot — Thorne laughs too, crowd cheers, Nana gives Wes a thumbs up
      put(wes, -1.0, SZ + 0.8, 0.12, SY); put(thorne, 1.0, SZ + 0.8, -0.15, SY); put(nana, 0.0, SZ + 1.0, 0, SY); put(greg, -4.4, SZ + 0.4, 0.4, SY); crowdAt(t, 1);
      act(wes, 'laugh', mix(bodyLife(t, 4), reactTo(t, vs('fun'), 'laugh'), reactTo(t, vs('fun') + 1.2, 'laugh')), 0.6); act(thorne, 'laugh', mix(bodyLife(t, 8), reactTo(t, vs('fun') + 0.4, 'laugh'), { armLx: -0.4 }), 0.6);
      act(nana, 'beam', mix(MOG(0.4), { armRx: -1.6, elbowRx: -1.2 }), 0.3); act(greg, 'beam', { armRx: -2.6, armLx: -2.6, armRz: -0.4, armLz: 0.4 }, 0.6); goldAura.visible = true; goldAura.position.copy(wes.position);
      const u = clamp((t - vs('fun')) / 3); C = { cam: v3(lerp(-1.5, 1.5, u), SY + 2.6, SZ + 9.5 - u * 1.2), look: v3(0, SY + 1.4, SZ + 0.5), fov: 46, raw: true };
      meter('aura', '⚡', 'WES: ∞', { x: 300, y: 1590 }, 1, '#7dffa8');
      break; }
    case 16: { // Biscuit walks onto the stage and sits next to Nana → slow mog push-in on both → Nana: "Okay. That's fair."
      put(wes, -1.6, SZ + 0.8, 0.12, SY); put(thorne, 1.6, SZ + 0.8, -0.15, SY); put(nana, 0.0, SZ + 1.0, 0, SY); crowdAt(t, 0);
      const wu = clamp((t - vs('biscuit')) / 1.6); put(biscuit, lerp(-3.2, 0.7, wu), SZ + 1.1, wu < 1 ? Math.PI / 2 : 0, SY); act(biscuit, wu < 1 ? 'flat' : 'smug', wu < 1 ? walk(t * 2.2, 0.9) : mix({ legL: -1.5, legR: -1.5 }, MOG(1)), 0.3); if (wu >= 1) biscuit.position.y = SY - 2.0 * 0.2 + 0.4;
      const lose = vs('fair') - 0.6; act(nana, t > lose ? 'flat' : 'smug', mix(t < lose ? MOG(1) : { bodyX: 0.05 }, talkBeats(t, VO.fair), t < lose ? lookAt(nana, headP(biscuit), { maxX: 0.12 }) : {}), 0.3);
      act(wes, 'surprise', lookAt(wes, headP(biscuit)), 0.4); act(thorne, 'surprise', lookAt(thorne, headP(biscuit)), 0.4);
      if (t < vs('biscuit') + 1.7) C = frameOn([...pts(wes, nana, thorne), biscuit.position], { dir: 0.0, elev: 0.08, fov: 46, pad: 1.3 });
      else if (t < vs('fair') - 0.25) C = mogShot([nana, biscuit], t, vs('biscuit') + 1.7, vs('fair'), { fov: 42, zoom: 5, pad: 1.75, elev: 0.1 });
      else { C = frameOn([...face(nana), headP(biscuit)], { dir: 0.15, elev: 0.06, fov: 36, pad: 1.35 }); lo.focusOn = headP(nana); }
      if (t > lose) MOGGED('m5', nana, lose, { size: 90 }); meter('aura', '⚡', 'BISCUIT: ∞+1', { x: 300, y: 1590 }, clamp((t - lose) / 0.3), '#ff8ab0');
      break; }
    case 17: { // the question + end card: Biscuit on the stage in mog stance, everyone behind
      put(wes, -1.6, SZ + 0.8, 0.12, SY); put(thorne, 1.6, SZ + 0.8, -0.15, SY); put(nana, 0.0, SZ + 1.0, 0, SY); crowdAt(t, 1);
      put(biscuit, 0.7, SZ + 1.1, 0, SY); biscuit.position.y = SY - 2.0 * 0.2 + 0.4; act(biscuit, 'smug', mix({ legL: -1.5, legR: -1.5 }, MOG(1)), 0.2);
      act(wes, 'laugh', reactTo(t, sc.start + 0.4, 'laugh'), 0.5); act(thorne, 'beam', {}, 0.4); act(nana, 'flat', lookAt(nana, headP(biscuit), { maxX: 0.1 }), 0.3);
      C = { cam: v3(0.4, SY + 1.4, SZ + 6.2).lerp(v3(0.6, SY + 1.1, SZ + 4.8), clamp((t - sc.start) / 3)), look: v3(0.4, SY + 0.9, SZ + 0.8), fov: 46, raw: true };
      kin = ['Who', 'mogs', 'YOUR', 'whole', 'family?']; break; }
  }
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 1, -8), fov: 55, raw: true };
  if (window.COVER) { hideAll(); mood = 'bright'; lo = { t, grain: 0.02, ca: 0.2 }; kin = null; sty = 'none'; crowdAt(70, 1);
    put(wes, -1.0, SZ + 0.8, 0.08, SY); put(thorne, 1.0, SZ + 0.8, -0.08, SY); put(nana, 0.0, SZ + 1.0, 0, SY);
    act(wes, 'surprise', loser(10, 0), 0.1); act(thorne, 'surprise', loser(10, 0), 0.1); act(nana, 'smug', MOG(1), 0.1); }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, kin, kinT0: vs('question'), HL, shake, sty, styAmt, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
