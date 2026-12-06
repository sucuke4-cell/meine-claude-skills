// scare1 "In this town, you never count the scarecrows." — HORROR, no humor, no blood (user 2026-12-06). Town Wickerby (new).
// Locations: the farm (x 0): porch of Jonah's farmhouse (z +4) → dirt road (z 0) → fence (z -8) → cornfield with scarecrows (z -9.5 …).
// Skill pass (MANDATORY): background → horizonRing forest + pine trees + farmhouses + endless cornfield + nightSky moon (mood-skies, big-worlds);
//   life → crickets/fog motes, crows (birds), chimney smoke, swaying scarecrows (windSway-like update), lantern flicker (living-worlds);
//   surfaces → dry grass tufts, dirt road, corn (fine-details); creatures → NEW scarecrow_kit (creature-craft: readable night = moon key + warm
//   practicals + rim + camera fill, never black); acting → lookAt / flinch / bodyLife / shiver; lens → DOF on close-ups, grain + CA (cinematic-lens);
//   cuts → dip (time jumps), zoomBlur crash zoom on "eight", orbit on the final count, POV-ish over-shoulder (cuts-and-camera); hook-lab →
//   the head turns in the first second + big text; storytime-comedy timing → 1 s silences before reveals; comeback-engine → end card + question.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, makeSky, building, contactShadow, treePine, canvasTex } from '../../shared/world_kit.js';
import { nightSky, horizonRing } from '../../shared/sky_kit.js';
import { fence, rbox } from '../../shared/prop_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { bird } from '../../shared/creature_kit.js';
import { motes, smoke, birds, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { lookAt, flinch, shiver } from '../../shared/acting_kit.js';
import { bodyLife, talkBeats } from '../../shared/body_kit.js';
import { E, clamp, lerp, walk, run } from '../../shared/motion_kit.js';
import { cuts, crashZoom } from '../../shared/cut_kit.js';
import { addLens } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { scarecrow, cornfield } from '../../shared/scarecrow_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur; const SCN = id => TL.scenes.find(s => s.id === id);
const EIGHT0 = ve('eight') - 0.45;   // the word 'eight' sits at the end of 'That makes eight.'
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage;
const sky = makeSky(0x0c1632, 0x3a4a78, 3000); scene.add(sky); stage.sky = sky;
const dawnSky = makeSky(0x6a7a96, 0xc8ccd4, 3000); scene.add(dawnSky);
const ns = nightSky({ seed: 21, moonAz: 0.15, moonEl: 0.3, moonSize: 0.9 }); scene.add(ns);
scene.fog = new THREE.Fog(0x4a5a80, 16, 110);
// ---------- the farm ----------
const ground = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), new THREE.MeshStandardMaterial({ color: 0x4a4a32, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; ground.userData.noBlock = true; scene.add(ground);
let _rs = 7; const rr = () => ((_rs = (_rs * 16807) % 2147483647) / 2147483647);
const roadTex = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#6a5a42'; c.fillRect(0, 0, W, H); for (let i = 0; i < 1600; i++) { c.fillStyle = `rgba(${rr() < 0.5 ? '30,22,12' : '160,140,110'},${0.05 + rr() * 0.12})`; c.fillRect(rr() * W, rr() * H, 2 + rr() * 4, 1 + rr() * 3); } });
roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping; roadTex.repeat.set(30, 1);
const road = new THREE.Mesh(new THREE.PlaneGeometry(200, 3.2), new THREE.MeshStandardMaterial({ color: 0xffffff, map: roadTex, roughness: 1 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, 0); road.userData.noBlock = true; road.name = 'ok:road'; scene.add(road);
const PATHX = -4;   // the path into the field (to scarecrow #8)
const path = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 14), new THREE.MeshStandardMaterial({ color: 0x6a5a42, roughness: 1 })); path.rotation.x = -Math.PI / 2; path.position.set(PATHX, 0.012, -8); path.userData.noBlock = true; scene.add(path);
scene.add(cornfield({ x0: -60, x1: 60, z0: -80, z1: -9.6, path: { x: PATHX, w: 0.9 }, clear: [{ x: PATHX, z: -12.5, r: 3.4 }], seed: 4 }));
scene.add(horizonRing({ center: v3(0, 0, -20), radius: 260, kind: 'forest', color: 0x1a2a2a, fogColor: 0x3a4a6a, seed: 5 }));
for (const [x, z] of [[-26, -70], [-20, -76], [24, -72], [31, -66], [-30, 14], [26, 18], [18, 8]]) { const t = treePine(Math.abs(x * 7 + z), 1.6); t.position.set(x, 0, z); scene.add(t); }
for (const x of [-15, -11, -7, 1, 5, 9, 13]) { const f = fence(3.85); f.position.set(x, 0, -8); scene.add(f); }
// dry grass tufts everywhere outside the road
{ let s = 7; const R = () => (s = (s * 16807) % 2147483647) / 2147483647; const N = 6000; const im = new THREE.InstancedMesh(new THREE.ConeGeometry(0.022, 0.28, 3), new THREE.MeshStandardMaterial({ color: 0x8a7a4a, roughness: 1 }), N); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (let i = 0; i < N; i++) { const x = (R() - 0.5) * 50, z = -9 + R() * 22; if (Math.abs(z) < 1.8 || (z > 2.6 && z < 7.5 && Math.abs(x + 6) < 5)) continue; q.setFromEuler(new THREE.Euler((R() - 0.5) * 0.6, 0, (R() - 0.5) * 0.6)); const k = 0.5 + R() * 0.8; m4.compose(v3(x, 0.14 * k, z), q, v3(k, k, k)); im.setMatrixAt(i, m4); }
  im.userData.noBlock = true; im.name = 'ok:grass'; scene.add(im); }
// Jonah's farmhouse + porch (warm practical light = story anchor)
const house = building({ w: 10, h: 5.6, d: 7, wallColor: 0x8a6a5a, roofColor: 0x3a2a2a, wall: 'siding', windowRows: 2, windowCols: 3, lit: 0.9, doorSide: 1, chimney: true, seed: 77 }); house.position.set(-6, 0, 9.6); house.rotation.y = Math.PI; scene.add(house);
const porch = new THREE.Group(); { const wood = new THREE.MeshStandardMaterial({ color: 0x6a4a32, roughness: 0.9 }); const deck = rbox(9, 0.35, 3.2, 0.03, wood); deck.position.set(0, 0.17, 0); porch.add(deck);
  const roof = rbox(9.4, 0.15, 3.5, 0.03, new THREE.MeshStandardMaterial({ color: 0x3a2a2a })); roof.position.set(0, 3.2, 0.1); porch.add(roof);
  for (const px of [-4.3, -1.5, 1.5, 4.3]) { const p = rbox(0.2, 2.9, 0.2, 0.03, wood); p.position.set(px, 1.75, -1.45); porch.add(p); }
  const rail = rbox(8.8, 0.1, 0.1, 0.02, wood); rail.position.set(0, 1.25, -1.45); porch.add(rail); for (let x = -4.2; x <= 4.2; x += 0.42) { const b = rbox(0.06, 0.9, 0.06, 0.01, wood); b.position.set(x, 0.8, -1.45); porch.add(b); } }
porch.position.set(-6, 0, 4.6); scene.add(porch);
const porchLamp = new THREE.PointLight(0xffb060, 10, 12, 1.6); porchLamp.position.set(-6, 2.8, 4.8); scene.add(porchLamp);
const winLight = new THREE.PointLight(0xffb060, 8, 16, 1.6); winLight.position.set(-6, 2.4, 5.6); scene.add(winLight);
// Mrs. Pell's house across the field edge (one window)
const pellHouse = building({ w: 7, h: 4.6, d: 6, wallColor: 0x5a6a6a, roofColor: 0x2a2a30, wall: 'siding', windowRows: 1, windowCols: 2, lit: 0.8, doorSide: 1, chimney: true, seed: 81 }); pellHouse.position.set(14, 0, 8.5); pellHouse.rotation.y = Math.PI - 0.3; scene.add(pellHouse);
const dawnFill = new THREE.HemisphereLight(0xdfe6f0, 0x6a6458, 0); scene.add(dawnFill);
const chim = [smoke(v3(-8.4, 7.2, 11.5), { height: 5 }), smoke(v3(15.5, 6.0, 10), { height: 4 })]; chim.forEach(c => scene.add(c));
// ---------- scarecrows ----------
const SC = [scarecrow({ seed: 1, hat: 'straw', tilt: 0.25 }), scarecrow({ seed: 2, hat: 'straw', tilt: -0.15 }), scarecrow({ seed: 3, hat: 'none', eyes: 'x', tilt: 0.4 }),
  scarecrow({ seed: 4, hat: 'straw', tilt: -0.3 }), scarecrow({ seed: 5, hat: 'straw', tilt: 0.1 }), scarecrow({ seed: 6, hat: 'none', tilt: -0.45 })];
const S7 = scarecrow({ seed: 9, hat: 'straw', shirt: 0x6a3a5a, tilt: 0.3 });                          // appears night 2
const S8 = scarecrow({ seed: 7, hat: 'none', coat: 0xe8b828, pants: 0x3a3a3a, tilt: 0.18 });          // night 3: Grandpa's yellow coat
const POST = scarecrow({ seed: 8, empty: true, beanie: 0xc8302a });                                   // #9: empty post with Jonah's beanie
const JS = scarecrow({ seed: 12, hat: 'none', coat: 0x2e5a4a, pants: 0x3a3a4a, beanie: 0xc8302a, tilt: -0.2 }); // morning: Jonah's scarecrow
const POST10 = scarecrow({ seed: 13, empty: true });                                                  // morning: a 10th empty post — by the porch
const HOOK = scarecrow({ seed: 14, hat: 'straw', tilt: 0.12, eyes: 'button' });                       // hook close-up (road-side, not counted)
const EXTRA = scarecrow({ seed: 15, hat: 'none', tilt: 0.5 });                                        // 3-frame extra in the aerial (comment bait)
const SPOT = [[-10.5, -17], [-8, -22.5], [-6.4, -15.2], [-2.6, -21], [-0.6, -16.5], [0.8, -23]];
SC.forEach((s, i) => { s.position.set(SPOT[i][0], 0, SPOT[i][1]); s.rotation.y = -SPOT[i][0] * 0.02; });
S7.position.set(-9.2, 0, -12.2); S7.rotation.y = 0.25; S8.position.set(PATHX, 0, -13.4); S8.rotation.y = 0.0; POST.position.set(PATHX + 0.2, 0, -9.0); POST.rotation.y = Math.PI;
JS.position.set(PATHX + 0.2, 0, -9.0); JS.rotation.y = 0; POST10.position.set(-3.2, 0, 2.2); HOOK.position.set(12, 0, -3.4); HOOK.rotation.y = -0.4; EXTRA.position.set(-4.5, 0, -18);
const ALLSC = [...SC, S7, S8, POST, JS, POST10, HOOK, EXTRA]; ALLSC.forEach(s => { scene.add(s); rimShade(s); });
const crow = bird({ kind: 'crow' }); scene.add(crow); rimShade(crow); const crow2 = bird({ kind: 'crow', seed: 2 }); scene.add(crow2); rimShade(crow2);
const flock = birds(5, v3(-3, 16, -30), 10, 6, 0x1a1a22); scene.add(flock);
const fog = motes(500, { x0: -18, x1: 14, y0: 0.1, y1: 2.6, z0: -24, z1: 6 }, 0xc8d4ff, 0.1, 8); scene.add(fog);
// ---------- cast ----------
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const jonah = mk('Jonah', { seed: 201, scale: 0.29, skin: 0xf2d4bc, shirt: 'puffer', color: 0x2e5a4a, sleeve: 0x2e5a4a, pants: 0x3a3a4a, hat: 'beanie', hatColor: 0xc8302a, face: { freckles: true } });
const ruth = mk('Ruth', { seed: 202, scale: 0.41, skin: 0xf2d4bc, shirt: 'coat', color: 0x5a4a6a, sleeve: 0x5a4a6a, pants: 0x2a2a34, hair: { style: 'long', color: 0x6a3a22 }, face: { lashes: true } });
const amos = mk('Grandpa Amos', { seed: 203, scale: 0.42, skin: 0xe8c4a8, shirt: 'coat', color: 0xe8b828, sleeve: 0xe8b828, pants: 0x3a3a3a, hair: { style: 'slick', color: 0xa8a8a8 }, face: { beard: 0x9a9a9a } });
const pell = mk('Mrs. Pell', { seed: 204, scale: 0.39, skin: 0xd8b498, shirt: 'coat', color: 0x2a3a3a, sleeve: 0x2a3a3a, pants: 0x2a2a2a, hair: { style: 'bun', color: 0xb8b8b8 }, glasses: 'round', face: { lashes: true } });
const CAST = [jonah, ruth, amos, pell];
// Jonah's beanie meshes (to take it off his head in the twist)
const beanieParts = []; jonah.traverse(o => { if (o.isMesh && o.material && o.material.color && [0xc8302a, 0xaa2823].includes(o.material.color.getHex())) beanieParts.push(o); }); window.__bp = beanieParts.length;
// props: Grandpa's lantern (warm light that disappears into the fog), Jonah's flashlight (spot)
const lantern = new THREE.Group(); { const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.1, 8), new THREE.MeshStandardMaterial({ color: 0xffd080, emissive: 0xffa040, emissiveIntensity: 3 })); glass.position.y = -0.07; lantern.add(glass);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.05, 8), new THREE.MeshStandardMaterial({ color: 0x2a2a2a })); cap.position.y = -0.0; lantern.add(cap); lantern.userData.hangLen = 0.05; }
scene.add(lantern); const lanternLight = new THREE.PointLight(0xffa040, 0, 9, 1.6); scene.add(lanternLight);
const torch = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.12, 8), new THREE.MeshStandardMaterial({ color: 0x2a2a2a, metalness: 0.6, roughness: 0.4 })); b.position.y = 0.06; torch.add(b);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.02, 10), new THREE.MeshBasicMaterial({ color: 0xfff6d0 })); lens.position.y = 0.121; lens.rotation.x = -Math.PI / 2; torch.add(lens); }
scene.add(torch);
const beam = new THREE.SpotLight(0xfff0d0, 0, 22, 0.32, 0.55, 1.4); beam.castShadow = false; scene.add(beam); scene.add(beam.target);
const lensFx = addLens(stage);
const end = endCard({ t0: vs('you') + 1.2, teaser: 'Comment the number you counted 👇', cta: 'FOLLOW', share: 'Send this to someone who counts everything' });
const T = storyTools(stage, TL, { J: [jonah], R: [ruth], A: [amos], P: [pell] }); const { put, act, headP } = T;
const HL = roleHL({ gold: /grandpa|jonah/i, key: /scarecrow|count|rule|field/i, red: /never|nine|ten|coat|six|seven|eight/i });
const s = id => SCN(id).start;
const CUTS = [['dip', s(2) - 0.05, { half: 0.18 }], ['dip', s(3) - 0.1, { half: 0.22 }], ['dip', s(4) - 0.1, { half: 0.22 }], ['dip', s(5) - 0.15, { half: 0.3 }],
  ['dip', s(6) - 0.15, { half: 0.3 }], ['dip', s(7) - 0.15, { half: 0.3 }], ['zoomBlur', EIGHT0 + 0.3], ['whip', s(8) - 0.06], ['dip', s(9) - 0.1, { half: 0.2 }],
  ['zoomBlur', vs('nine') + 0.7], ['dip', s(11) - 0.2, { half: 0.45 }]];
const cut = cuts(stage.renderer.domElement, CUTS);
// ---------- helpers ----------
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const scHead = sc => sc.localToWorld(v3(0, 3.3 - 0.95 + 0.2 + 0.35, 0));
const cuCam = (av, o = {}) => { const h = headP(av), k = av.scale.x / 0.4, yaw = av.rotation.y + (o.dir ?? 0), d = (o.d ?? 4.6) * k; return { cam: h.clone().add(v3(Math.sin(yaw) * d, (o.h ?? 0.15) * k, Math.cos(yaw) * d)), look: h.clone().add(v3(0, (o.ly ?? -0.45) * k, 0)), fov: o.fov ?? 36, raw: true }; };
const scCam = (sc, o = {}) => { const h = scHead(sc), yaw = sc.rotation.y + (o.dir ?? 0), d = o.d ?? 2.4; return { cam: h.clone().add(v3(Math.sin(yaw) * d, o.h ?? 0.0, Math.cos(yaw) * d)), look: h.clone().add(v3(0, o.ly ?? -0.1, 0)), fov: o.fov ?? 38, raw: true }; };
const NUM = (id, text, sc, t0, o = {}) => T.S(id, text, scHead(sc).add(v3(0, 1.0, 0)), t0, { size: (o.size ?? 74) * 1.5, color: o.color ?? '#ffffff', dur: o.dur ?? 9, rot: 0, anim: 'auto' });
const POV = { cam: v3(-5.9, 2.5, 5.9), look: v3(-5.3, 1.9, -14), fov: 48, raw: true };   // the porch shot (same every night)
const hideAll = () => { CAST.forEach(a => { a.visible = false; }); [S7, S8, POST, JS, POST10, EXTRA, crow, crow2].forEach(o => o.visible = false); lantern.visible = false; torch.visible = false; lanternLight.intensity = 0; beam.intensity = 0; beanieParts.forEach(m => m.visible = true); };

window.renderAt = function (t) {
  T.begin(t); hideAll(); end.update(t);
  const sc = TL.scenes.find(x => t >= x.start && t < x.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'night', night = 1, lo = { t, grain: 0.05, ca: 0.35 }, dawn = false, look8 = null, lookAll = null;
  switch (sc.id) {
    case 1: { // HOOK: extreme close-up of a sack face in moonlight — the head turns to the lens within the first second
      const u = clamp((t - 0.25) / 0.7); HOOK.userData.update(t, camera.position.clone(), E.inOut(u) * 0.9); HOOK.userData.U.head.rotation.y += (1 - E.inOut(u)) * -0.9;
      T.S('hook', "DON'T COUNT THEM.", null, 0.15, { x: 540, y: 330, size: 92, color: '#ffffff', dur: 2.5, rot: 0, anim: 'none' });
      C = scCam(HOOK, { dir: 0, d: lerp(2.9, 2.1, E.inOut(clamp(t / 2.6))), h: 0.1, ly: -0.15, fov: 42 }); lo.focusOn = scHead(HOOK);
      break; }
    case 2: { // aerial over Wickerby in the fog; 3 frames with one scarecrow too many (comment bait)
      const u = clamp((t - sc.start) / (sc.end - sc.start)); EXTRA.visible = t > vs('asks') - 0.6 && t < vs('asks') - 0.5;
      C = { cam: v3(lerp(-1, -6, u), lerp(9, 6.5, E.inOut(u)), lerp(4, -1, u)), look: v3(-5, 1.5, -18), fov: 52, raw: true };
      break; }
    case 3: { // dusk on the road: Mrs. Pell warns Jonah; Grandpa laughs and ruffles Jonah's beanie
      put(jonah, -0.4, 0.3, 0.3); put(amos, -1.8, 0.5, 1.5); put(pell, 1.9, 0.1, -1.0);
      const ruffle = clamp((t - vs('straw') - 0.3) / 0.6);
      act(pell, 'stern', mix(bodyLife(t, 204, { calm: 1 }), talkBeats(t, VO.eyes), lookAt(pell, headP(jonah))), 0.3);
      act(jonah, 'worried', mix(bodyLife(t, 201), lookAt(jonah, t < vs('straw') ? headP(pell) : t < vs('straw') + 0.5 ? headP(amos) : S8.position.clone().add(v3(0, 2.6, 0)))), 0.4);
      act(amos, 'beam', mix(bodyLife(t, 203), talkBeats(t, VO.straw), lookAt(amos, headP(jonah)), ruffle > 0 && ruffle < 1 ? { armRx: -2.2, armRz: 0.5, elbowRx: -0.4, armRy: 0 } : {}), 0.5);
      if (t < vs('eyes') + 2.0) { { const u = E.inOut(clamp((t - sc.start) / 4)); C = { cam: v3(0.75, 1.5, lerp(6.8, 6.0, u)), look: v3(0.75, 1.15, 0.2), fov: 46, raw: true }; } lo.focusOn = headP(pell); }
      else if (t < vs('straw') - 0.08) { C = cuCam(pell, { dir: 0.25, d: 5.2 }); lo.focusOn = headP(pell); }
      else if (t < ve('straw') + 0.3) { C = cuCam(amos, { dir: -0.35, d: 5.2 }); lo.focusOn = headP(amos); }
      else { C = { cam: v3(-1.0, 1.45, 3.6), look: v3(-1.6, 1.6, -10), fov: 44, raw: true }; lo.focusOn = headP(jonah); }  // Jonah glances at the field
      mood = 'whisper'; night = 1;
      break; }
    case 4: { // Grandpa walks into the fog with his lantern; Ruth on the porch; the empty road
      const u = clamp((t - sc.start) / 4.6), dist = u * 9; put(amos, 1 + dist, 0.2, Math.PI / 2); act(amos, 'flat', walk(dist, 1.3, 0.8), 0.4);
      grip(amos, lantern, { hand: 'L', kind: 'hang', size: 1.2 }); lantern.updateMatrixWorld(true); lanternLight.position.setFromMatrixPosition(lantern.matrixWorld); lanternLight.intensity = 3.2 * (1 - clamp((u - 0.7) / 0.3));
      put(ruth, -6.0, 3.9, 2.75, 0.35); act(ruth, 'sad', mix(bodyLife(t, 202, { calm: 1 }), talkBeats(t, VO.honey), lookAt(ruth, v3(-4.5, 1.6, -3))), 0.3);
      scene.fog.near = 6; scene.fog.far = 40;
      if (t < vs('honey') - 0.08) { C = { cam: v3(-1.5, 1.6, 2.6), look: v3(6, 1.4, 0), fov: 44, raw: true }; }
      else if (t < vs('never') - 0.08) { C = { cam: v3(-5.3, 2.0, 0.6), look: headP(ruth).add(v3(0, -0.35, 0)), fov: 38, raw: true }; lo.focusOn = headP(ruth); }
      else { amos.visible = false; lantern.visible = false; C = { cam: v3(-1.5, 1.6, 2.6), look: v3(8, 1.4, 0), fov: 40, raw: true }; }
      break; }
    case 5: case 6: case 7: { // the porch, the same shot every night — numbers pop over the heads
      put(jonah, -6.35, 3.75, Math.PI + 0.05, 0.35); const k = sc.id;
      S7.visible = k >= 6; S8.visible = k >= 7;
      if (k === 5) { const n0 = vs('six'); [0, 1, 2].forEach(i => NUM('n' + i, String(i + 1), SC[i], sc.start + 0.6 + i * 0.4, { size: 60 })); [3, 4, 5].forEach(i => NUM('n' + i, String(i + 1), SC[i], n0 + (i - 3) * 0.32)); }
      if (k === 6) { SC.forEach((x, i) => NUM('m' + i, String(i + 1), x, sc.start + 0.3 + i * 0.12, { size: 54 })); NUM('m7', '7?', S7, vs('seven') + 0.3, { color: '#ff6a5a', size: 84 }); }
      if (k === 7) { SC.forEach((x, i) => NUM('k' + i, String(i + 1), x, sc.start + 0.3 + i * 0.1, { size: 50 })); NUM('k6', '7', S7, sc.start + 1.0, { size: 50 }); if (t < EIGHT0 + 0.3) NUM('k8', '8', S8, EIGHT0, { color: '#ff6a5a', size: 96 }); }
      const scared = k === 7 && t > EIGHT0 + 0.3;
      act(jonah, scared ? 'scared' : 'worried', mix(bodyLife(t, 201, { calm: 1 }), lookAt(jonah, k === 7 ? scHead(S8) : k === 6 ? scHead(S7) : scHead(SC[3])), scared ? mix(flinch(t, EIGHT0 + 0.35), shiver(t, 0.6)) : {}, k < 7 || !scared ? { armRx: -0.5, elbowRx: -1.4 } : {}), 0.3);
      if (k === 7 && t > EIGHT0 + 0.3 && t < vs('coat') - 0.5) { C = crashZoom(scCam(S8, { dir: 0.1, d: 3.6, h: 0.1, ly: -0.6, fov: 44 }), t, EIGHT0 + 0.3, 0.3); lo.focusOn = scHead(S8); }
      else if (k === 7 && t >= vs('coat') - 0.5) { C = cuCam(jonah, { dir: 0.0, d: 4.6 }); lo.focusOn = headP(jonah); }
      else { const dz = k === 6 ? clamp((t - sc.start) / (sc.end - sc.start)) : 0; C = { ...POV, cam: POV.cam.clone().add(v3(0, 0, -dz * 0.8)), fov: POV.fov - dz * 4 }; lo.focusOn = scHead(k === 6 ? S7 : SC[2]); }
      break; }
    case 8: { // Jonah runs into the field with his flashlight; the scarecrow heads turn to follow him
      S7.visible = true; S8.visible = true; const u = clamp((t - sc.start) / (sc.end - sc.start - 0.2));
      const p = u < 0.35 ? v3(lerp(-4.6, PATHX, u / 0.35), 0, lerp(2.4, -1.0, u / 0.35)) : v3(PATHX, 0, lerp(-1.0, -10.3, (u - 0.35) / 0.65));
      put(jonah, p.x, p.z, Math.PI); act(jonah, 'scared', run(u * 14, 1.1, 0.9), 0.6); grip(jonah, torch, { hand: 'R', kind: 'fist', size: 1.0 });
      lookAll = jonah.position.clone().add(v3(0, 1.3, 0));
      if (t < sc.start + 1.6) C = { cam: v3(-2.0, 1.2, -3.0), look: p.clone().add(v3(0, 1.0, 0)), fov: 46, raw: true };
      else C = { cam: p.clone().add(v3(0.6, 1.7, 3.2)), look: p.clone().add(v3(0, 1.2, -6)), fov: 50, raw: true };
      break; }
    case 9: { // in the field: the flashlight on #8 — button eyes, Grandpa's coat. "Grandpa?" A crow flies off. Then: silence.
      S7.visible = true; S8.visible = true; put(jonah, PATHX + 0.2, -10.6, Math.PI); grip(jonah, torch, { hand: 'R', kind: 'fist', size: 1.0 });
      const on = t > sc.start + 0.25; act(jonah, 'scared', mix(bodyLife(t, 201, { calm: 1 }), shiver(t, 0.5), lookAt(jonah, scHead(S8)), { armRx: -1.3, elbowRx: -0.2 }), 0.3);
      const fly = vs('grandpa') + 1.1; crow.visible = true; if (t < fly) { crow.position.copy(S8.localToWorld(v3(0.85, 2.4, 0))); crow.rotation.y = 0.4; crow.userData.update?.(t); }
      else { const k2 = clamp((t - fly) / 1.6); crow.position.copy(S8.localToWorld(v3(0.85 + k2 * 4, 2.4 + k2 * 5, -k2 * 4))); crow.userData.update?.(t, null, null, 0, 'fly'); }
      if (t < vs('grandpa') - 0.1) { C = { cam: v3(PATHX + 1.1, 1.0, -8.6), look: scHead(S8).add(v3(0, -0.5, 0)), fov: 44, raw: true }; lo.focusOn = scHead(S8); }
      else if (t < vs('grandpa') + 0.9) { C = cuCam(jonah, { dir: Math.PI + 0.35, d: 4.4 }); C = cuCam(jonah, { dir: 0.35, d: 4.4 }); lo.focusOn = headP(jonah); }
      else { C = scCam(S8, { dir: 0.15, d: 2.8, h: -0.1, ly: -0.2, fov: 42 }); lo.focusOn = scHead(S8); }
      beam.intensity = on ? 22 : 0;
      break; }
    case 10: { // the count in a circle (orbit) — "Nine." — the empty post right behind him wears HIS beanie
      S7.visible = true; S8.visible = true; const tn = vs('nine'), gone = tn + 0.15; POST.visible = t > gone - 0.5;
      put(jonah, PATHX + 0.2, -10.6, lerp(Math.PI, 0.25, E.inOut(clamp((t - tn - 0.5) / 0.6)))); grip(jonah, torch, { hand: 'R', kind: 'fist', size: 1.0 }); beam.intensity = 45;
      if (t > gone) beanieParts.forEach(m => m.visible = false);
      const touch = t > tn + 1.2; act(jonah, touch ? 'scared' : 'worried', mix(bodyLife(t, 201, { calm: 1 }), shiver(t, 0.6), touch ? { armLx: -2.6, armLz: 0.3, elbowLx: -1.6 } : {}, lookAt(jonah, t < tn ? scHead(S8) : POST.position.clone().add(v3(0, 3.4, 0)))), 0.3);
      if (t < vs('count') + 0.4) NUM('c7', '7', S7, vs('count'), { size: 70 }); if (t < tn) NUM('c8', '8', S8, vs('count') + 0.36, { size: 70 }); NUM('c9', '9', POST, tn + 0.05, { color: '#ff3a3a', size: 110 });
      if (t < tn) { const u = clamp((t - sc.start) / (tn - sc.start)); const ang = lerp(-0.4, -2.0, E.inOut(u)); const c = jonah.position.clone(); C = { cam: c.clone().add(v3(Math.sin(ang) * 2.4, 1.5, Math.cos(ang) * 2.4)), look: c.clone().add(v3(0, 1.1, 0)), fov: 46, raw: true }; }
      else if (t < tn + 1.2) { C = { cam: v3(PATHX + 1.6, 1.5, -14.2), look: v3(PATHX + 0.1, 2.0, -9.4), fov: 40, raw: true }; lo.focusOn = POST.position.clone().add(v3(0, 2, 0)); }   // reveal: the post right behind him
      else if (t < tn + 2.6) { C = cuCam(jonah, { dir: 1.0, d: 4.0 }); lo.focusOn = headP(jonah); }
      else { const u = clamp((t - tn - 2.6) / 1.6); C = { cam: v3(PATHX + 1.8, 1.3, -10.4), look: v3(PATHX + 0.2, lerp(1.6, 3.3, E.inOut(u)), -9.0), fov: 42, raw: true }; lo.focusOn = POST.position.clone().add(v3(0, 3.3, 0)); }
      break; }
    case 11: { // the next morning, fog: Ruth on the porch counts "…eight, nine… ten." The 10th: an empty post by the porch.
      mood = 'whisper'; night = 0; dawn = true; S7.visible = true; S8.visible = true; JS.visible = true; POST10.visible = true;
      put(ruth, -6.3, 3.8, Math.PI + 0.05, 0.35); act(ruth, 'worried', mix(bodyLife(t, 202, { calm: 1 }), lookAt(ruth, t < vs('ten') + 1.1 ? scHead(JS) : POST10.position.clone().add(v3(0, 3, 0)))), 0.3);
      if (t > vs('ten') + 1.0 && t < vs('you') - 0.15) NUM('r10', '10', POST10, vs('ten') + 1.05, { color: '#ff3a3a', size: 100 });
      T.S('q', 'HOW MANY DID YOU COUNT?', null, vs('you') - 0.1, { x: 540, y: 330, size: 84, color: '#ffffff', dur: 6, rot: 0, anim: 'auto' });
      if (t < vs('ten') - 0.1) { C = { cam: v3(-5.9, 2.5, 5.9), look: v3(-5.3, 1.9, -14), fov: 48, raw: true }; lo.focusOn = scHead(JS); }
      else if (t < vs('ten') + 1.0) { C = cuCam(ruth, { dir: 0.0, d: 4.2 }); lo.focusOn = headP(ruth); }
      else { const u = clamp((t - vs('ten') - 1.0) / 3); C = { cam: v3(lerp(2.5, 1.6, u), lerp(1.6, 1.8, u), lerp(-3.4, -2.6, u)), look: v3(-4.0, 2.0, 3.2), fov: 46, raw: true }; lo.focusOn = POST10.position.clone().add(v3(0, 2.6, 0)); }
      break; }
  }
  // world state
  const lookP = lookAll; SC.forEach(x => x.userData.update(t, lookP, 0.5)); [S7, S8, JS, POST, POST10, EXTRA].forEach(x => x.userData.update(t, lookP, 0.5));
  if (sc.id !== 1) HOOK.userData.update(t, null);
  if (torch.visible) { torch.updateMatrixWorld(true); const a = v3(0, 0.12, 0).applyMatrix4(torch.matrixWorld), b = v3(0, 3, 0).applyMatrix4(torch.matrixWorld); beam.position.copy(a); beam.target.position.copy(sc.id >= 9 ? scHead(S8).add(v3(0, -0.4, 0)) : b); beam.target.updateMatrixWorld(); if (sc.id === 8) beam.intensity = 40; }
  if (sc.id !== 4) { scene.fog.near = dawn ? 6 : 16; scene.fog.far = dawn ? 55 : 110; }
  scene.fog.color.set(dawn ? 0xa8b0bc : 0x4a5a80); sky.visible = !dawn; dawnSky.visible = dawn; stage.sky = dawn ? dawnSky : sky; ns.visible = !dawn; if (ns.visible) ns.userData.update?.(t, camera);
  porchLamp.intensity = dawn ? 0 : 10; dawnFill.intensity = dawn ? 1.6 : 0; winLight.intensity = dawn ? 2 : 8; flock.visible = dawn || sc.id === 2;
  updateAll([fog, ...chim, flock], t);
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 2, -10), fov: 50, raw: true };
  if (window.COVER) { hideAll(); S8.visible = true; put(jonah, PATHX + 0.2, -10.6, Math.PI); act(jonah, 'scared', {}, 0); C = { cam: v3(PATHX + 1.6, 1.3, -8.0), look: v3(PATHX - 0.2, 2.2, -12.6), fov: 46, raw: true }; }
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lensFx.set(lo); const r = T.finish(t, C, { mood, night, HL, bloom: 0.32, inside: false, ...(dawn ? { lift: 1.35, liftGamma: 0.85 } : {}) }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
