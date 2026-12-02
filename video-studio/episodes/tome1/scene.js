// tome1 "The Book That Chose Nobody" — original fantasy comedy inspired by the FEEL of Black Clover (book ceremony, underdog). humor: strong.
// Locations: Ashvale square under the Tower of Pages (x 0, day) · the tower library at night (x 2600) · the guild exam hall (x 5200)
// Skill pass (MANDATORY): background → makeWorld town + timber houses + horizonRing + a 30 m tower (big-worlds, mood-skies; night → nightSky);
//   life → birds, bunting, smoke, leaves, motes, flying books (living-worlds); surfaces → cobble/grassTufts (fine-details); interiors →
//   buildRoom('throne') as library/hall + bookshelves, candles, banners (interiors); people → body-motion + acting lookAt/flinch;
//   magic → fx_kit fire/magicBurst/aura (vfx), the hungry book = a creature-like prop with teeth (creature-craft rules: readable at night,
//   camFill); comedy → reaction close-ups + silence, impact-fx animeImpact once (the book eats the fire), flashes; ending → end card.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treeRound, treePine, contactShadow, canvasTex } from '../../shared/world_kit.js';
import { horizonRing, treeWall, nightSky } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { texMat, grassTufts } from '../../shared/detail_kit.js';
import { rbox, timberHouse, lantern, TEX } from '../../shared/prop_kit.js';
import { smoke, birds, bunting, leaves, motes, updateAll } from '../../shared/life_kit.js';
import { fire, magicBurst, aura } from '../../shared/fx_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { buildRoom, bookshelf, candle, banner } from '../../shared/room_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { lookAt, flinch } from '../../shared/acting_kit.js';
import { walk, E, clamp, lerp } from '../../shared/motion_kit.js';
import { cuts } from '../../shared/cut_kit.js';
import { frameOn } from '../../shared/frame_kit.js';
import { bodyLife, talkBeats, reactTo } from '../../shared/body_kit.js';
import { addLens, godRays } from '../../shared/lens_kit.js';
import { endCard } from '../../shared/comeback_kit.js';
import { animeImpact, flashes, useCanvas } from '../../shared/impact_fx.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL, { far: 4000 }); const { scene, camera } = stage; useCanvas(stage.renderer.domElement);
const sky = makeSky(0x6aa6ee, 0xffe2c4, 3000); scene.add(sky); stage.sky = sky; const clouds = cloudField(14, 1100, 150, 31); scene.add(clouds); scene.fog = new THREE.Fog(0xd8e4f0, 140, 1300);
const ns = nightSky({ seed: 7, moonAz: 0.2, moonEl: 0.35, moonSize: 1.5 }); scene.add(ns);
const txt = (w, h, draw) => { const t = canvasTex(w, h, draw); t.colorSpace = THREE.SRGBColorSpace; return t; };

// ================= ASHVALE SQUARE + TOWER OF PAGES (x 0) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 17, clear: [{ x: 0, z: -8, r: 40 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 330, kind: 'hills', color: 0x5a7a58, fogColor: 0xc8d8e0, seed: 9 }));
scene.add(treeWall({ center: v3(0, 0, -8), radius: 40, rows: 1, seed: 4, gaps: [{ a: Math.PI / 2, w: 2.4 }] }));
for (const [x, z, ry, s] of [[-16, -12, 0.3, 1], [16, -12, -0.3, 2], [-20, 2, Math.PI / 2, 3], [20, 2, -Math.PI / 2, 4]]) { const h = timberHouse({ w: 7, d: 6, floors: 2, seed: s }); h.position.set(x, 0, z); h.rotation.y = ry; scene.add(h); }
const TW = v3(0, 0, -26); const tower = new THREE.Group(); { const st = new THREE.MeshStandardMaterial({ map: TEX.stoneWall(0xb0a890, 5, 3, 6), roughness: 0.95 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(5, 6, 30, 24), st); body.position.y = 15; tower.add(body); const roof = new THREE.Mesh(new THREE.ConeGeometry(6.6, 9, 24), mat(0x3a4a8a)); roof.position.y = 34.5; tower.add(roof);
  for (let i = 0; i < 18; i++) { const a = (i % 6) / 6 * Math.PI * 2 + (i > 5 ? 0.5 : 0), y = 8 + Math.floor(i / 6) * 8; const w = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.8), new THREE.MeshStandardMaterial({ color: 0x2a2010, emissive: 0xffc860, emissiveIntensity: 0.8 }));
    w.position.set(Math.sin(a) * 5.05, y, Math.cos(a) * 5.05); w.rotation.y = a; tower.add(w); }
  const door = rbox(3, 5, 0.4, 0.2, mat(0x5a3418)); door.position.set(0, 2.5, 5.8); tower.add(door); tower.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
tower.position.copy(TW); scene.add(tower);
const square = new THREE.Mesh(new THREE.PlaneGeometry(90, 50), texMat(TEX.cobble(0xb4a892, 7), 16, 9)); square.rotation.x = -Math.PI / 2; square.position.set(0, 0.02, -6); scene.add(square);
scene.add(grassTufts(260, { x0: -30, x1: 30, z0: -16, z1: -15.6 }, { flowers: 0.4, seed: 22 }));
for (const [x, z, s] of [[-30, -4, 1], [30, -4, 2]]) { const t = treeRound(s, 1.2); t.position.set(x, 0, z); scene.add(t); }
for (const [x, z, s] of [[-42, -30, 5], [42, -32, 6]]) { const t = treePine(s, 1.3); t.position.set(x, 0, z); scene.add(t); }
const sqLife = [birds(10, v3(0, 30, -30), 24, 4), leaves(24, { x0: -14, x1: 14, y0: 0.3, y1: 5, z0: -14, z1: -9 }, undefined, 6), bunting(v3(-14, 5.6, -11), v3(14, 5.6, -11), { count: 30, sag: 0.9, colors: [0x3a4a8a, 0xffd24a, 0xd83a3a, 0x3ab070] }), smoke(v3(-16, 9, -14), { height: 5 })];
sqLife.forEach(o => scene.add(o));
const sun = godRays({ pos: v3(-4, 28, -20), dir: v3(0.2, -1, 0.5), length: 26, radius: 2.4, count: 5, opacity: 0.12 }); scene.add(sun);
// the kids in two rows (Kit front left, Rowan front right) + the flying books
const KIDS = [[-1.0, -4.0], [1.0, -4.0], [-3.0, -4.6], [3.0, -4.6], [-2.0, -6.2], [0.0, -6.6], [2.0, -6.2], [-4.2, -6.4], [4.2, -6.4]];
const BOOKC = [null, 0xffd24a, 0xd83a3a, 0x3a7ad8, 0x3ab070, 0x8a5ae0, 0xd83a3a, 0x3a7ad8, 0x3ab070];
const mkBook = (c, gold = false) => { const g = new THREE.Group(); const cover = rbox(0.5, 0.66, 0.14, 0.03, new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: gold ? 0.45 : 0.2, metalness: gold ? 0.7 : 0.1, roughness: 0.35 })); g.add(cover);
  const pages = rbox(0.44, 0.6, 0.1, 0.01, mat(0xf4ecd8)); pages.position.x = 0.04; g.add(pages);
  if (gold) for (let i = 0; i < 7; i++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 10), mat(0xd83a3a, { metalness: 0.6 })); s.rotation.x = Math.PI / 2; s.position.set(-0.12 + (i % 3) * 0.12, 0.2 - Math.floor(i / 3) * 0.13, 0.08); g.add(s); }
  scene.add(g); return g; };
const books = BOOKC.map((c, i) => c ? mkBook(c, i === 1) : null);
const goldAura = aura({ size: 0.6, color: 0xffd24a }); scene.add(goldAura);
// ================= TOWER LIBRARY AT NIGHT (x 2600) =================
const LX = 2600; const lib = buildRoom('throne', { w: 12, d: 10, h: 6 }); lib.group.position.set(LX, 0, 0); scene.add(lib.group); lib.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
for (let i = 0; i < 8; i++) { const b = bookshelf({ seed: 10 + i, w: 1.6, h: 3.2 }); b.position.set(LX - 5.2 + (i % 4) * 1.7 + (i > 3 ? 0 : 0), 0, i > 3 ? -4.5 : -4.5); if (i > 3) { b.position.set(LX - 5.7, 0, -3 + (i - 4) * 1.7); b.rotation.y = Math.PI / 2; } scene.add(b); }
const lowShelf = bookshelf({ seed: 44, w: 1.6, h: 1.0 }); lowShelf.position.set(LX + 3.2, 0, -3.6); scene.add(lowShelf);
const candles = [[LX - 1, 1.0, -3.9], [LX + 1.6, 1.0, -3.9], [LX + 4.6, 1.0, -1]].map(([x, y, z]) => { const c = candle(); c.position.set(x, y, z); c.scale.setScalar(1.6); scene.add(c); return c; });
lib.lights && lib.lights.forEach(l => { l.intensity *= 0.35; });   // it is NIGHT in the library (lesson: buildRoom lights read as day)
const libLife = [motes(50, { x0: LX - 5, x1: LX + 5, y0: 0.5, y1: 4.5, z0: -4, z1: 4 }, 0xffe0a0, 0.04, 33)]; libLife.forEach(o => scene.add(o));
const moon = godRays({ pos: v3(LX + 5.8, 4.8, 1), dir: v3(-1, -0.6, -0.2), length: 8, radius: 1.0, count: 3, opacity: 0.14, color: 0xb8c8ff }); scene.add(moon);
const broom = new THREE.Group(); { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.4, 8), mat(0x8a5a32)); h.position.y = 0.7; broom.add(h); const b = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.45, 10), mat(0xd8b060)); b.position.y = 1.55; b.rotation.x = Math.PI; broom.add(b); } scene.add(broom);
// THE HUNGRY BOOK: black burnt cover with a broken clasp, two cover halves that open like a mouth, little teeth, a glowing ink eye
const hungry = new THREE.Group(); const HB = {}; { const cm = new THREE.MeshStandardMaterial({ color: 0x1a1414, roughness: 0.7, emissive: 0x2a0808, emissiveIntensity: 0.3 });
  const spine = rbox(0.12, 0.7, 0.5, 0.03, cm); spine.position.set(-0.27, 0, 0); hungry.add(spine);
  HB.top = new THREE.Group(); HB.top.position.set(-0.27, 0.0, 0); hungry.add(HB.top); const c1 = rbox(0.55, 0.7, 0.06, 0.03, cm); c1.position.set(0.28, 0, 0.18); HB.top.add(c1);
  HB.bot = new THREE.Group(); HB.bot.position.set(-0.27, 0.0, 0); hungry.add(HB.bot); const c2 = rbox(0.55, 0.7, 0.06, 0.03, cm); c2.position.set(0.28, 0, -0.18); HB.bot.add(c2);
  const pg = rbox(0.48, 0.64, 0.3, 0.01, mat(0xe8dcc0)); pg.position.set(0.02, 0, 0); hungry.add(pg);
  for (let i = 0; i < 6; i++) { const tooth = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.08, 5), mat(0xf4f0e8)); tooth.position.set(0.52, -0.25 + i * 0.1, 0.15); tooth.rotation.z = -Math.PI / 2; HB.top.add(tooth);
    const t2 = tooth.clone(); t2.position.z = -0.15; HB.bot.add(t2); }
  const eye = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), new THREE.MeshBasicMaterial({ color: 0x9ad8ff })); eye.position.set(0.3, 0.18, 0.22); HB.top.add(eye);
  hungry.rotation.z = Math.PI / 2; }   // lies on its back edge: the "mouth" opens up/down
const hungryG = new THREE.Group(); hungryG.add(hungry); scene.add(hungryG);
const fireBall = fire({ size: 0.45 }); scene.add(fireBall);
const inkBurst = magicBurst({ t0: vs('fire') + 2.4, size: 0.8, color: 0x2a2a5a }); scene.add(inkBurst);
// ================= EXAM HALL (x 5200) =================
const HX = 5200; const hall = buildRoom('throne', { w: 14, d: 10, h: 6 }); hall.group.position.set(HX, 0, 0); scene.add(hall.group); hall.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
const bans = [0xd83a3a, 0x3a7ad8, 0x3ab070, 0xffd24a, 0x2a2a2a].map((c, i) => { const b = banner({ color: c }); b.position.set(HX - 5 + i * 2.5, 3.4, -4.85); scene.add(b); return b; });
const lantGuild = lantern({ h: 2.8, glow: 1.4 }); lantGuild.position.set(HX + 3.6, 0, -1.2); scene.add(lantGuild);
const hallLife = [motes(40, { x0: HX - 5, x1: HX + 5, y0: 0.5, y1: 4.5, z0: -4, z1: 4 }, 0xfff0c0, 0.04, 44), smoke(v3(HX - 5.5, 0.5, -3), { height: 1.5 })]; hallLife.forEach(o => scene.add(o));
// the final page: the book writes a word on its own
const pageWord = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.6), new THREE.MeshBasicMaterial({ transparent: true })); scene.add(pageWord);
const wordTex = {}; const setWord = w => { wordTex[w] ||= txt(360, 240, (c, W, H) => { c.fillStyle = '#efe2c0'; c.fillRect(0, 0, W, H); c.fillStyle = '#1a1a3a'; c.font = 'italic bold 64px Georgia'; c.textAlign = 'center'; c.fillText(w, W / 2, H / 2 + 20); }); pageWord.material.map = wordTex[w]; pageWord.material.needsUpdate = true; };

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, elbows: true, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x * 0.5)); scene.add(a); rimShade(a); return a; };
const kit = mk('Kit', { seed: 4, scale: 0.37, skin: 0xe8c0a0, shirt: 'tunic', color: 0x6a5a4a, sleeve: 0x6a5a4a, pants: 0x3a3a3a, hair: { style: 'swoop', color: 0xe8e0d0 }, scarf: 0xd83a3a, face: {} });
const rowan = mk('Rowan', { seed: 5, scale: 0.4, skin: 0xd8a878, shirt: 'jacket', color: 0x2a3a6a, sleeve: 0x2a3a6a, pants: 0x2a2a3a, hair: { style: 'slick', color: 0x1a1a2a }, face: {} });
const vell = mk('Archivist Vell', { seed: 6, scale: 0.42, skin: 0xf0d8c8, shirt: 'coat', color: 0x4a2a6a, sleeve: 0x4a2a6a, pants: 0x2a1a3a, hair: { style: 'bun', color: 0xe8e8ec }, glasses: 'round', longBeard: 0xe8e8ec, face: {} });
const thief = mk('Thief', { seed: 7, scale: 0.42, skin: 0xc8946a, shirt: 'tee', color: 0x1a1a22, sleeve: 0x1a1a22, pants: 0x1a1a22, hat: 'bandana', hatColor: 0x1a1a22, face: {} });
const brask = mk('Captain Brask', { seed: 8, scale: 0.5, skin: 0xa86a42, shirt: 'coat', color: 0x8a5a2a, sleeve: 0x8a5a2a, pants: 0x2a2a2a, muscles: 1.0, muscleColor: 0x8a5a2a, hair: { style: 'curly', color: 0x2a1a10 }, face: { beard: 0x2a1a10 } });
const kids = KIDS.slice(2).map((k, i) => mk('Kid ' + i, { seed: 20 + i, scale: 0.36, skin: [0xe8c0a0, 0x8a5a3a, 0xf0d0b8, 0xc8946a, 0xf2d0b0, 0x6a4a2a, 0xe8c0a0][i], shirt: 'tunic', color: [0xd83a3a, 0x3a7ad8, 0x3ab070, 0x8a5ae0, 0xd8b040, 0xff8ab0, 0x5ad0ff][i], sleeve: [0xd83a3a, 0x3a7ad8, 0x3ab070, 0x8a5ae0, 0xd8b040, 0xff8ab0, 0x5ad0ff][i],
  pants: 0x3a3a3a, hair: { style: ['bob', 'curly', 'slick', 'ponytail', 'swoop', 'pixie', 'curly'][i], color: [0xe8c060, 0x1a1010, 0x6a3a1a, 0x2a1a10, 0xc8402a, 0x1a1010, 0x8a5a2a][i] }, face: {} }));
const lens = addLens(stage);
const end = endCard({ t0: vs('question') + 0.6, teaser: 'Kit vs. Rowan — Part 2?', cta: 'FOLLOW', share: 'Tag the friend with the golden book' });
const T = storyTools(stage, TL, { K: [kit], R: [rowan], V: [vell], T: [thief], B: [brask] }); const { put, act, headP, topP } = T;
const HL = roleHL({ gold: /kit|rowan|golden/i, key: /book|spellbook|magic|seals?/i, red: /nothing|thief|fire|no\b|bit/i, green: /appetite|welcome|deal|name/i });
const cut = cuts(stage.renderer.domElement, [['whip', 1.5], ['whip', vs('books') - 0.08], ['zoomBlur', vs('nothing') - 0.06], ['whip', vs('traffic') - 0.08], ['whip', vs('golden') - 0.08], ['whip', vs('sorry') - 0.08], ['whip', vs('late') - 0.08],
  ['dip', vs('night') - 0.2, { half: 0.25 }], ['whip', vs('handover') - 0.08], ['whip', vs('broom') - 0.08], ['zoomBlur', vs('broomq') - 0.06], ['whip', vs('shelf') - 0.08], ['zoomBlur', vs('bite') - 0.06], ['whip', vs('fire') - 0.08],
  ['zoomBlur', vs('notwork') - 0.06], ['whip', vs('isnow') - 0.08], ['whip', vs('ran') - 0.08], ['whip', vs('eats') - 0.08], ['zoomBlur', vs('appetite') - 0.06], ['dip', vs('exam') - 0.15, { half: 0.2 }], ['whip', vs('no') - 0.05], ['whip', vs('no2') - 0.05],
  ['whip', vs('notever') - 0.05], ['whip', vs('brask') - 0.08], ['zoomBlur', vs('welcome') - 0.06], ['dip', vs('archmage') - 0.15, { half: 0.15 }], ['whip', vs('deal') - 0.08], ['dip', vs('word') - 0.2, { half: 0.25 }], ['zoomBlur', vs('hungry') - 0.06]]);
// ================= helpers =================
const face = (av, up = 0.55, down = 0.9) => [headP(av).add(v3(0, up * av.scale.x / 0.4, 0)), headP(av).add(v3(0, -down * av.scale.x / 0.4, 0))];
const pts = (...avs) => avs.flatMap(a => [a.position.clone(), topP(a)]);
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + (p[k] || 0); return a; }, {});
const cam = (av, o = {}) => frameOn(face(av, o.up ?? 0.7, o.down ?? 1.5), { dir: (o.dir ?? 0) + av.rotation.y, elev: o.elev ?? 0.05, fov: o.fov ?? 38, pad: o.pad ?? 1.4 });
const STICK = (id, text, t0, o = {}) => T.S(id, text, null, t0, { x: o.x ?? 540, y: o.y ?? 450, dur: o.dur ?? 1.3, size: o.size ?? 82, color: o.color ?? '#ffd24a', rot: o.rot ?? -5, anim: 'auto' });
const HOLD = { armLx: -1.2, armRx: -1.2, elbowLx: -0.6, elbowRx: -0.6, armLz: 0.15, armRz: -0.15 };   // both hands out (to catch / hold a book)
const flyBook = (b, i, t, t0, to) => { const u = clamp((t - t0) / 2.2); const from = TW.clone().add(v3(Math.sin(i * 2.3) * 4, 24 + (i % 3) * 2, 5)); const p = from.clone().lerp(to, E.inOut(u)); p.y += Math.sin(u * Math.PI) * 3;
  p.x += Math.sin(u * Math.PI * 2 + i) * 1.2 * (1 - u); b.position.copy(p); b.rotation.set(Math.sin(t * 3 + i) * 0.4 * (1 - u), t * 4 * (1 - u) + i, 0); b.visible = true; return u; };
const hideAll = () => { [kit, rowan, vell, thief, brask, ...kids, broom, hungryG, fireBall, pageWord, goldAura].forEach(a => { a.visible = false; a.rotation.set(0, 0, 0); }); books.forEach(b => b && (b.visible = false)); };
const squareScene = (t, fcKit = 'flat', fcRow = 'beam', cheer = 0) => { put(kit, KIDS[0][0], KIDS[0][1], 0, 0); put(rowan, KIDS[1][0], KIDS[1][1], 0, 0); put(vell, 0, -9.0, 0, 0); act(vell, 'stern', mix(bodyLife(t, 6), talkBeats(t, VO.no)), 0.3);
  kids.forEach((k, i) => { put(k, KIDS[i + 2][0], KIDS[i + 2][1], 0, 0); act(k, cheer > 0.5 ? 'laugh' : 'beam', mix(bodyLife(t, 30 + i), HOLD), 0.5); }); };
const KX0 = LX + 0.5, KZ0 = 1.2;   // Kit in the library

window.renderAt = function (t) {
  T.begin(t); hideAll(); updateAll(sqLife, t); updateAll(libLife, t); updateAll(hallLife, t); sun.userData.update(t); moon.userData.update(t); end.update(t); goldAura.userData.update(t);
  inkBurst.userData.update(t, camera); fireBall.userData.update && fireBall.userData.update(t); [lib, hall].forEach(r => r.update && r.update(t));
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C, mood = 'bright', lo = { t, grain: 0.03, ca: 0.25 }, kin = null, shake = null, inside = false, night = 0;
  switch (sc.id) {
    case 1: { // HOOK: frame 0 = the tower, books already pouring out of the top windows → whip at 1.5 s to the kids reaching up
      squareScene(t); books.forEach((b, i) => { if (!b) return; const to = v3(KIDS[i][0], 1.3, KIDS[i][1] + 0.3); flyBook(b, i, t, -0.6 + i * 0.12, to); });
      kids.forEach((k, i) => act(k, 'surprise', mix(bodyLife(t, 30 + i), { armLx: -2.4, armRx: -2.4 }), 0.5)); act(kit, 'beam', { armLx: -2.4, armRx: -2.4 }, 0.5); act(rowan, 'surprise', { armLx: -2.4, armRx: -2.4 }, 0.5);
      C = t < 1.5 ? { cam: v3(3, 2.2, 6), look: v3(0, 16, -24), fov: 54, raw: true } : { cam: v3(lerp(-1, 1, clamp((t - 1.5) / 3)), 1.2, 2.6), look: v3(0, 3.5, -8), fov: 56, raw: true };
      break; }
    case 2: { // "Fire. Storm. Thorns. 200 kids, 200 books." → "Kit got… nothing." (empty hands, silence) → "Maybe it's stuck in traffic."
      squareScene(t); books.forEach((b, i) => { if (!b) return; const to = v3(KIDS[i][0], 1.25, KIDS[i][1] + 0.35); const u = flyBook(b, i, t, vs('books') - 2.0 + i * 0.1, to); if (u >= 1) { b.position.copy(to); b.rotation.set(-0.4, 0, 0); } });
      act(rowan, 'beam', HOLD, 0.4); act(kit, t > vs('nothing') + 0.9 ? 'flat' : 'beam', mix(HOLD, t > vs('traffic') ? talkBeats(t, VO.traffic) : {}), 0.4);
      if (t < vs('nothing') - 0.08) { C = { cam: v3(0.5, 2.0, 2.2), look: v3(0, 1.3, -5), fov: 52, raw: true }; ['🔥 FIRE', '⚡ STORM', '🌿 THORNS'].forEach((w, i) => STICK('el' + i, w, vs('books') + i * 0.55, { y: 430 + i * 70, size: 64, dur: 1.2, color: ['#ff7a2a', '#9ad8ff', '#7dffa8'][i] })); }
      else if (t < vs('traffic') - 0.08) { const hand = kit.position.clone().add(v3(0, 1.3, 0.4)); C = t < vs('nothing') + 1.0 ? cam(kit, { dir: 0.3, fov: 40, pad: 1.5, down: 2.4 }) : cam(kit, { dir: 0.05, fov: 30, pad: 1.4 }); lo.focusOn = headP(kit);
        STICK('zero', '📖 × 0', vs('nothing') + 0.9, { color: '#ff4a3a', size: 96 }); }
      else { C = cam(kit, { dir: -0.2, fov: 36, pad: 1.45 }); lo.focusOn = headP(kit); }
      break; }
    case 3: { // Rowan's golden book with SEVEN seals (crowd gasps) → "Kit… I'm sorry." → "Mine is just… fashionably late."
      squareScene(t, 'flat', 'surprise', 0); books.forEach((b, i) => { if (!b) return; b.visible = true; b.position.set(KIDS[i][0], 1.25, KIDS[i][1] + 0.35); b.rotation.set(-0.4, 0, 0); });
      const gb = books[1]; gb.position.copy(rowan.position).add(v3(0, 2.0 + Math.sin(t * 2) * 0.08, 0.5)); gb.rotation.set(0, Math.sin(t) * 0.3, 0); goldAura.visible = true; goldAura.position.copy(gb.position).add(v3(0, -1.1, 0));
      act(rowan, t < vs('sorry') - 0.1 ? 'surprise' : 'sad', mix(bodyLife(t, 5), { armLx: -2.0, armRx: -2.0 }, t > vs('sorry') - 0.2 ? lookAt(rowan, headP(kit)) : {}), 0.4); act(kit, t > vs('late') ? 'grin' : 'flat', mix(bodyLife(t, 4), t > vs('sorry') ? lookAt(kit, headP(rowan)) : {}), 0.4);
      kids.forEach((k, i) => act(k, 'surprise', mix(lookAt(k, gb.position), reactTo(t, vs('golden') + 0.6, 'startle')), 0.4));
      if (t < vs('sorry') - 0.08) { C = t < vs('golden') + 2.6 ? frameOn([gb.position.clone().add(v3(0, 0.6, 0)), ...face(rowan, 0.6, 1.6)], { dir: 0.15, elev: 0.08, fov: 40, pad: 1.5 }) : cam(rowan, { dir: 0.1, fov: 40, pad: 1.5, down: 2.2 }); lo.focusOn = headP(rowan); STICK('seals', '🔒 × 7', vs('golden') + 1.4, { color: '#ffd24a', size: 96 }); STICK('300', 'FIRST IN 300 YEARS', vs('golden') + 3.2, { color: '#ffffff', size: 60, y: 540 }); }
      else if (t < vs('late') - 0.08) { C = cam(rowan, { dir: -0.3, fov: 36, pad: 1.45 }); lo.focusOn = headP(rowan); }
      else { C = cam(kit, { dir: 0.25, fov: 36, pad: 1.45 }); lo.focusOn = headP(kit); }
      break; }
    case 4: case 5: case 6: case 7: case 8: { // NIGHT in the tower library: thief + golden book · Kit with a broom · the hungry book bites · eats the fire · burps
      inside = true; mood = 'night'; night = 1; const gb = books[1];
      const thiefX = LX - 1.6, thiefZ = -1.0; put(thief, thiefX, thiefZ, 0.7, 0); put(kit, KX0, KZ0, -0.6, 0);
      const s = sc.id, fT = vs('fire') + 1.2, eatT = fT + 0.9;
      gb.visible = true; grip(thief, gb, { hand: 'L', kind: 'palm', size: 0.9 });
      broom.visible = s >= 5; if (s >= 5) grip(kit, broom, { hand: 'R', kind: 'up', size: 0.7 });
      act(thief, s === 4 ? 'smug' : s === 7 && t > vs('notwork') - 0.2 ? 'angry' : s >= 8 ? 'scared' : 'smug', mix(bodyLife(t, 7), talkBeats(t, VO.handover), talkBeats(t, VO.broomq), talkBeats(t, VO.notwork), s === 7 && t > vs('fire') + 0.6 && t < eatT ? { armRx: -1.6, elbowRx: -0.2 } : {}, lookAt(thief, headP(kit))), 0.5);
      if (s >= 8 && t > vs('ran') + 2.0) { const u = clamp((t - vs('ran') - 2.0) / 1.2); thief.position.x -= u * 6; thief.rotation.y = -Math.PI / 2; act(thief, 'scared', walk(t * 2.2, 1.2), 0.6); }
      act(kit, s === 6 && t > vs('bite') - 0.3 ? 'scared' : s === 7 ? (t > vs('isnow') ? 'smug' : 'surprise') : s === 8 ? 'grin' : 'determined', mix(bodyLife(t, 4), s >= 5 ? { armRx: -0.9, elbowRx: -0.6 } : {}, s === 6 && t > vs('shelf') + 3.0 ? { armLx: -1.4, armLz: 0.5 } : {}, s === 6 ? flinch(t, vs('shelf') + 3.4) : {}, lookAt(kit, headP(thief))), 0.5);
      // the hungry book: crawls out of the low shelf (scene 6), sits in Kit's left hand from the bite on
      const mouth = s >= 6 ? 0.25 + 0.25 * Math.max(0, Math.sin(t * 7)) * (s === 6 ? 1 : 0.4) + (s === 7 && t > fT - 0.2 && t < eatT + 0.4 ? 0.7 : 0) : 0;
      if (s === 6) { hungryG.visible = t > vs('shelf') + 1.2; const u = clamp((t - vs('shelf') - 1.2) / 1.8); const A = v3(LX + 3.2, 0.25, -3.3), B = kit.position.clone().add(v3(0.35, 0.25, 0.2)); hungryG.position.copy(A.clone().lerp(B, u)); hungryG.position.y = 0.25 + Math.abs(Math.sin(t * 9)) * 0.12 * (1 - u) + (u > 0.95 ? (t - vs('shelf') - 3.0) * 1.2 : 0); hungryG.rotation.y = -0.6 + Math.sin(t * 5) * 0.2; }
      else if (s >= 7) { hungryG.visible = true; grip(kit, hungryG, { hand: 'L', kind: 'palm', size: 0.9 }); hungryG.rotation.y += Math.PI / 2; }
      HB.top.rotation.y = -mouth; HB.bot.rotation.y = mouth;
      if (s === 7 && t > fT - 0.6 && t < eatT) { fireBall.visible = true; const from = thief.position.clone().add(v3(0.4, 1.5, 0.3)), to = hungryG.position.clone(); const u = E.in(clamp((t - fT + 0.6) / 1.5)); fireBall.position.copy(from.lerp(to, u)); fireBall.scale.setScalar(1 - u * 0.6); }
      if (s === 4) { C = t < vs('handover') - 0.08 ? { cam: v3(LX - 4.6, 2.0, 4.0), look: v3(LX - 1.2, 1.3, -1.2), fov: 48, raw: true } : cam(thief, { dir: -0.5, fov: 38, pad: 1.45 }); }
      else if (s === 5) { C = t < vs('broomq') - 0.08 ? cam(kit, { dir: 0.1, fov: 38, pad: 1.5, down: 2.2 }) : cam(thief, { dir: -0.5, fov: 32, pad: 1.4 }); lo.focusOn = headP(t < vs('broomq') ? kit : thief); }
      else if (s === 6) { C = t < vs('bite') - 0.08 ? { cam: v3(LX + 2.6, 0.7, -0.6), look: v3(LX + 2.8, 0.35, -3.2), fov: 50, raw: true } : cam(kit, { dir: 0.15, fov: 38, pad: 1.5, down: 2.0 }); if (t >= vs('bite') - 0.08) { lo.focusOn = headP(kit); STICK('chomp', 'CHOMP', vs('shelf') + 3.4, { color: '#ff4a3a', size: 100 }); } }
      else if (s === 7) { C = t < eatT + 0.6 ? frameOn([...pts(kit, thief)], { dir: -0.8, elev: 0.06, fov: 44, pad: 1.35 }) : t < vs('isnow') - 0.08 ? cam(thief, { dir: -0.5, fov: 34, pad: 1.4 }) : cam(kit, { dir: 0.3, fov: 34, pad: 1.4 });
        if (t > eatT && t < eatT + 0.3) shake = v3(Math.sin(t * 70), Math.cos(t * 60), 0).multiplyScalar(0.04); STICK('gulp', 'GULP.', eatT + 0.1, { color: '#ffd24a', size: 110 }); }
      else { const burp = vs('ran') + 1.6; C = t < vs('eats') - 0.08 ? frameOn([...pts(kit, thief)], { dir: -0.8, elev: 0.06, fov: 46, pad: 1.4 }) : (put(rowan, KX0 + 1.2, KZ0 + 0.6, -1.4, 0), act(rowan, t > vs('appetite') ? 'laugh' : 'surprise', mix(talkBeats(t, VO.eats), lookAt(rowan, hungryG.position)), 0.5), t < vs('appetite') - 0.08 ? cam(rowan, { dir: 0.1, fov: 36, pad: 1.45 }) : cam(kit, { dir: 0.2, fov: 34, pad: 1.4 }));
        STICK('burp', '*BURP*', burp, { color: '#9ad8ff', size: 100 }); if (t > vs('ran') + 2.0 && t < vs('eats')) STICK('run', '🏃💨', vs('ran') + 2.1, { size: 90 }); }
      animeImpact(t, eatT, { x: 540, y: 1000 });
      break; }
    case 9: { // exam hall: "No." "No." "Absolutely not. It bit the judges." (each NO = a hard cut to Vell, the book gnaws a judge's quill)
      inside = true; put(vell, HX, -2.6, 0, 0); put(kit, HX - 2.8, 1.6, Math.PI + 0.6, 0); act(kit, 'worried', mix(HOLD), 0.4); hungryG.visible = true; grip(kit, hungryG, { hand: 'L', kind: 'palm', size: 0.9 });
      const k = [vs('no'), vs('no2'), vs('notever')].filter(x => t >= x - 0.05).length; act(vell, k === 3 ? 'angry' : 'stern', mix(talkBeats(t, VO.no), talkBeats(t, VO.no2), talkBeats(t, VO.notever), k === 3 ? { armRx: -1.4 } : {}), 0.4);
      HB.top.rotation.y = -0.3 - 0.3 * Math.max(0, Math.sin(t * 9)); HB.bot.rotation.y = 0.3 + 0.3 * Math.max(0, Math.sin(t * 9));
      C = t < vs('no') - 0.05 ? { cam: v3(HX + 0.6, 2.2, 5.6), look: v3(HX, 1.5, -1.5), fov: 50, raw: true } : cam(vell, { dir: [0.1, 0.45, 0.2, 0.3][k], fov: [38, 36, 34, 30][k], pad: 1.45 }); if (k > 0) lo.focusOn = headP(vell);
      if (k >= 1) STICK('n1', '❌', vs('no') + 0.1, { x: 260, y: 460, size: 110, dur: 3.5, color: '#ff4a3a' }); if (k >= 2) STICK('n2', '❌', vs('no2') + 0.1, { x: 540, y: 460, size: 110, dur: 3.0, color: '#ff4a3a' }); if (k >= 3) STICK('n3', '❌', vs('notever') + 0.1, { x: 820, y: 460, size: 110, dur: 2.6, color: '#ff4a3a' });
      break; }
    case 10: { // Captain Brask (Lantern Guild, the guild nobody wants) grins: "We could use a book with an appetite."
      inside = true; put(brask, HX + 3.0, -0.6, -0.5, 0); put(kit, HX + 0.6, 0.3, 1.1, 0); act(kit, t > vs('welcome') ? 'beam' : 'surprise', mix(HOLD, lookAt(kit, headP(brask))), 0.4); hungryG.visible = true; grip(kit, hungryG, { hand: 'L', kind: 'palm', size: 0.9 });
      act(brask, 'grin', mix(bodyLife(t, 8), talkBeats(t, VO.brask), talkBeats(t, VO.welcome), t > vs('welcome') ? { armRx: -1.5, armRz: 0.3 } : { armLz: 0.5, armRz: -0.5, elbowLz: -1.2, elbowRz: 1.2 }), 0.5);
      C = t < vs('welcome') - 0.08 ? cam(brask, { dir: 0.35, fov: 38, pad: 1.45, down: 1.8 }) : frameOn([...pts(kit, brask)], { dir: -0.2, elev: 0.06, fov: 44, pad: 1.35 }); lo.focusOn = headP(brask);
      if (t > vs('welcome')) STICK('lg', '🏮 LANTERN GUILD', vs('welcome') + 0.4, { color: '#ffd24a', size: 74 });
      break; }
    case 11: { // rooftop at dusk under the tower: "First one to become Archmage?" — "Deal." (fist bump)
      put(kit, -0.7, 2, 0.5, 0); put(rowan, 0.7, 2, -0.5, 0); const bump = vs('deal') + 0.4; const k = E.out(clamp((t - bump + 0.4) / 0.4));
      act(kit, 'grin', mix(lookAt(kit, headP(rowan)), { armRx: -1.4 * k, armRz: -0.4 * k }), 0.4); act(rowan, 'grin', mix(talkBeats(t, VO.archmage), lookAt(rowan, headP(kit)), { armLx: -1.4 * k, armLz: 0.4 * k }), 0.4);
      books[1].visible = true; grip(rowan, books[1], { hand: 'R', kind: 'palm', size: 0.8 }); hungryG.visible = true; grip(kit, hungryG, { hand: 'L', kind: 'palm', size: 0.9 });
      C = { cam: v3(0, 1.4, 6.2), look: v3(0, 3.8, -6), fov: 50, raw: true }; mood = 'golden'; if (t > bump) STICK('deal', 'DEAL.', bump + 0.1, { color: '#ffffff', size: 100 });
      flashes(t, [bump + 0.05]);
      break; }
    case 12: { // night, Kit's lamp-shop room = the library corner: the book writes its first word … KIT … then HUNGRY
      inside = true; mood = 'night'; night = 1; put(kit, KX0, KZ0, -0.3, T.sitY(kit, 0.5)); act(kit, t > vs('hungry') + 0.6 ? 'scared' : 'beam', mix(T.SIT, { headX: 0.25 }), 0.3);
      hungryG.visible = true; hungryG.position.set(KX0 + 0.1, 0.55, KZ0 + 0.8); hungryG.rotation.set(0, 0, 0); HB.top.rotation.y = -1.2; HB.bot.rotation.y = 1.2;
      pageWord.visible = true; pageWord.position.set(KX0 + 0.1, 0.95, KZ0 + 0.85); pageWord.rotation.set(-1.1, 0, 0); setWord(t < vs('hungry') + 0.3 ? 'Kit' : 'HUNGRY');
      C = { cam: v3(KX0 + 0.1, 1.9, KZ0 + 2.0), look: v3(KX0 + 0.1, 0.9, KZ0 + 0.8), fov: 44, raw: true };
      if (t > vs('hungry') + 0.4) { C = cam(kit, { dir: 0.0, fov: 32, pad: 1.4 }); lo.focusOn = headP(kit); STICK('hg', 'HUNGRY.', vs('hungry') + 0.5, { color: '#ff4a3a', size: 110 }); }
      break; }
    case 13: { // question + end card: the square at dusk, Kit + Rowan with their books, the tower glowing
      squareScene(t, 'grin', 'grin', 1); hungryG.visible = true; grip(kit, hungryG, { hand: 'L', kind: 'palm', size: 0.9 }); books[1].visible = true; grip(rowan, books[1], { hand: 'R', kind: 'palm', size: 0.8 });
      HB.top.rotation.y = -0.3 - 0.2 * Math.max(0, Math.sin(t * 6)); HB.bot.rotation.y = 0.3 + 0.2 * Math.max(0, Math.sin(t * 6)); mood = 'golden';
      C = { cam: v3(0.2, 1.6, 2.4).lerp(v3(0.1, 1.4, 1.2), clamp((t - sc.start) / 3)), look: v3(0, 2.2, -6), fov: 52, raw: true }; kin = ['What', 'would', 'YOUR', 'spellbook', 'be?']; break; }
  }
  if (!C) C = { cam: v3(0, 3, 10), look: v3(0, 1, -8), fov: 55, raw: true };
  ns.visible = !!night && !inside; if (ns.visible) ns.userData.update(t, camera); clouds.visible = !night;
  if (window.COVER) { hideAll(); lo = { t, grain: 0.02, ca: 0.2 }; inside = false; mood = 'golden'; night = 0; put(kit, -0.8, -4.0, 0.25, 0); act(kit, 'scared', { armLx: -1.6, elbowLx: -0.6, armRx: -0.4, bodyX: -0.15 }, 0.1); hungryG.visible = true; hungryG.position.copy(kit.position).add(v3(-0.75, 1.0, 0.55)); hungryG.rotation.set(0, 0.4, 0); hungryG.scale.setScalar(1.35); HB.top.rotation.y = -1.0; HB.bot.rotation.y = 1.0;
    put(rowan, 0.9, -4.3, -0.3, 0); act(rowan, 'surprise', { armRx: -2.0, armLx: -2.0 }, 0.1); books[1].visible = true; books[1].position.copy(rowan.position).add(v3(0, 2.1, 0.4)); goldAura.visible = true; goldAura.position.copy(books[1].position).add(v3(0, -1.1, 0)); }
  else hungryG.scale.setScalar(1);
  if (window.CAMOVR) C = window.CAMOVR(t, C, v3);
  lens.set(lo); const r = T.finish(t, C, { mood, inside, night, kin, kinT0: vs('question'), HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
