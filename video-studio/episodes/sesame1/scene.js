// "In This World, Magic Words Open Any Door…" — spark: Ali Baba and the Forty Thieves (1001 Nights, public domain); story + names are ours.
// Sandstone cliff with the Moonstone door (x 0, z -10), the cave of stolen things (x 2400), the town of Dunmore (x 0, z ~70).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound } from '../../shared/world_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, camBreath, popScale } from '../../shared/motion_kit.js';
import { birds, windSway, motes, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style } = stage;
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(10, 900, 110, 6); scene.add(clouds);
scene.fog = new THREE.Fog(0xf0dcc0, 120, 700);
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// ================= THE CLIFF + MOONSTONE DOOR =================
const rockM = mat(0xc8905a, { roughness: 0.95, flatShading: true }), rockD = mat(0xa8703e, { roughness: 0.95, flatShading: true });
const FZ = -9.5; // front face of the cliff
const cliff = new THREE.Group(); scene.add(cliff);
const blk = (w, h, d, x, y, z, m = rockM) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; cliff.add(b); return b; };
blk(30, 16, 10, -16.6, 8, FZ - 5); blk(30, 16, 10, 16.6, 8, FZ - 5); blk(3.36, 11.9, 9.8, 0, 9.95, FZ - 4.95);          // left, right, lintel (opening 3.2 x 4)
for (let i = 0; i < 26; i++) { const s = 1 + rnd() * 3; const g = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), i % 2 ? rockM : rockD); const x = (rnd() - 0.5) * 60; if (Math.abs(x) < 4) continue;
  g.position.set(x, 15 + rnd() * 2, FZ - 4 + (rnd() - 0.5) * 8); g.rotation.set(rnd() * 3, rnd() * 3, 0); g.castShadow = true; cliff.add(g); }
for (const [x, z, s] of [[-6, FZ + 2.4, 1.3], [7.5, FZ + 3.5, 1.6], [-11, FZ + 1.5, 2.0], [12, FZ + 1.2, 1.8]]) { const b = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), rockD); b.position.set(x, s * 0.6, z); b.castShadow = true; cliff.add(b); }
const HIDE = v3(-6, 0, FZ + 3.6); // Rafi's boulder hiding spot (boulder at FZ + 2.4)
// recess behind the door: dark sides + a glowing gold back (the treasure inside)
blk(0.3, 3.96, 2.9, -1.72, 1.98, FZ - 1.56, rockD); blk(0.3, 3.96, 2.9, 1.72, 1.98, FZ - 1.56, rockD);
const goldM = new THREE.MeshStandardMaterial({ color: 0x3a2a10, emissive: 0xffb040, emissiveIntensity: 1.2 }); const back = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 4), goldM); back.position.set(0, 2, FZ - 2.9); scene.add(back);
const doorM = mat(0xd8c8b0, { roughness: 0.8, flatShading: true });
const door = new THREE.Mesh(new THREE.BoxGeometry(3.3, 4.1, 0.7), doorM); door.castShadow = true; scene.add(door);
const moon = new THREE.Mesh(new THREE.CircleGeometry(0.42, 24), new THREE.MeshStandardMaterial({ color: 0xe8f4ff, emissive: 0x9ad0ff, emissiveIntensity: 0.4 })); moon.position.set(0, 0.6, 0.36); door.add(moon);
const doorGlow = new THREE.PointLight(0xffb040, 0, 14, 1.4); doorGlow.position.set(0, 2, FZ + 0.6); scene.add(doorGlow);
const setDoor = k => { door.position.set(k * 3.3, 2.05, FZ + 0.1); doorGlow.intensity = k * 5; moon.material.emissiveIntensity = 0.4 + (k > 0 && k < 1 ? 2 : 0); };
// desert ground + road to town
const sand = new THREE.Mesh(new THREE.PlaneGeometry(240, 120), mat(0xe0b884, { roughness: 1 })); sand.rotation.x = -Math.PI / 2; sand.position.set(0, 0.01, 30); sand.receiveShadow = true; sand.userData.noBlock = true; scene.add(sand);
const road = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 60), mat(0xb08a5a, { roughness: 1 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, 20); road.userData.noBlock = true; road.name = 'ok:road'; scene.add(road);
const cacti = [[-14, 4], [10, 8], [-8, 16], [15, 20], [-18, 26]].map(([x, z], i) => { const g = new THREE.Group(); const cm = mat(0x4a8a4a, { roughness: 0.8 }); const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.4, 2.6, 4, 10), cm); m.position.y = 1.7; g.add(m);
  for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.CapsuleGeometry(0.25, 0.9, 4, 8), cm); a.position.set(s * 0.65, 1.8 + s * 0.3, 0); g.add(a); } g.position.set(x, 0, z); g.rotation.y = i; g.traverse(o => o.castShadow = true); scene.add(g); return g; });

// ================= DUNMORE (town square at z 64) =================
const TOWN = v3(0, 0, 64);
const town = makeWorld({ center: v3(0, 0, 76), radius: 120, style: 'town', seed: 77, clear: [{ x: 0, z: 64, r: 16 }, { x: 0, z: 30, r: 26 }] }); scene.add(town.group);
const fountain = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.4, 0.7, 24), mat(0xd8d0c0)); b.position.y = 0.35; fountain.add(b); const w = new THREE.Mesh(new THREE.CylinderGeometry(2.0, 2.0, 0.05, 24), mat(0x5ab0e0, { roughness: 0.1 })); w.position.y = 0.66; fountain.add(w); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.3, 1.8, 12), mat(0xd8d0c0)); p.position.y = 1.2; fountain.add(p); }
fountain.position.set(0, 0, TOWN.z - 4); scene.add(fountain);
const trees = [[-9, 58], [9, 58], [-12, 70], [12, 70]].map(([x, z], i) => { const t = treeRound(i + 31, 1.0); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
const bunting = []; for (let i = 0; i < 14; i++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.45, 3), mat([0xd83a3a, 0xf2c230, 0x3a8ad8, 0x3aa86a][i % 4])); f.rotation.x = Math.PI; f.position.set(-7 + i, 4.4 - Math.sin(i / 13 * Math.PI) * 0.6, TOWN.z - 8); scene.add(f); bunting.push(f); }
const outLife = [birds(8, v3(0, 30, 20), 26, 3), ...trees];

// ================= STOLEN THINGS (bikes, bells, teddies) =================
const thingM = { frame: [0xd83a3a, 0x3a8ad8, 0x2aa86a, 0xf2c230].map(c => mat(c, { roughness: 0.4, metalness: 0.3 })), tyre: mat(0x1a1a1a), bell: mat(0xe8b830, { metalness: 0.8, roughness: 0.25 }), bear: mat(0xa86a3a, { roughness: 0.95 }), bearIn: mat(0xe8c8a0) };
function bike(i) { const g = new THREE.Group(); for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.04, 6, 20), thingM.tyre); w.position.set(s * 0.5, 0.34, 0); g.add(w); }
  const f = thingM.frame[i % 4]; const t1 = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.0, 6), f); t1.rotation.z = Math.PI / 2; t1.position.set(0, 0.62, 0); g.add(t1);
  for (const s of [-1, 1]) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 6), f); t.position.set(s * 0.45, 0.5, 0); t.rotation.z = s * 0.3; g.add(t); }
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.4, 6), thingM.tyre); bar.rotation.x = Math.PI / 2; bar.position.set(0.5, 0.78, 0); g.add(bar); return g; }
function bell() { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.2, 0.28, 16, 1, true), thingM.bell); b.material.side = THREE.DoubleSide; b.position.y = 0.14; g.add(b); const k = new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 6), thingM.bell); k.position.y = 0.3; g.add(k); return g; }
function teddy() { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.22, 14, 10), thingM.bear); b.position.y = 0.22; b.scale.set(1, 1.1, 0.9); g.add(b); const h = new THREE.Mesh(new THREE.SphereGeometry(0.16, 14, 10), thingM.bear); h.position.y = 0.52; g.add(h);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), thingM.bear); e.position.set(s * 0.12, 0.65, 0); g.add(e); const ey = new THREE.Mesh(new THREE.SphereGeometry(0.022, 6, 4), mat(0x1a1010)); ey.position.set(s * 0.055, 0.55, 0.14); g.add(ey); }
  const sn = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), thingM.bearIn); sn.position.set(0, 0.49, 0.14); g.add(sn); return g; }
const makePile = (n, area, sd) => { const g = new THREE.Group(); seed = sd; for (let i = 0; i < n; i++) { const k = i % 5; const o = k === 0 ? bike(i) : k < 3 ? teddy() : bell(); o.position.set((rnd() - 0.5) * area[0], k === 0 ? 0 : rnd() * 0.3, (rnd() - 0.5) * area[1]); o.rotation.y = rnd() * 6.28; if (k === 0) o.rotation.z = (rnd() - 0.5) * 0.4; g.add(o); } g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; };

// ================= THE CAVE (x 2400) =================
const RX = 2400, caveM = mat(0x6a4a32, { roughness: 1, flatShading: true });
const cave = new THREE.Group(); scene.add(cave); { const fl = new THREE.Mesh(new THREE.PlaneGeometry(16, 14), mat(0x5a4030, { roughness: 1 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; fl.userData.noBlock = true; cave.add(fl);
  seed = 5; for (let i = 0; i < 34; i++) { const a = (i / 34) * Math.PI * 2; const r = 6.5 + rnd() * 0.8; const s = 1.6 + rnd() * 1.4; const m = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), caveM); m.position.set(Math.cos(a) * r, rnd() * 3, Math.sin(a) * r * 0.85); if (Math.sin(a) > 0.8 && Math.abs(Math.cos(a)) < 0.35) continue; m.receiveShadow = true; cave.add(m); }
  const roof = new THREE.Mesh(new THREE.SphereGeometry(8, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), mat(0x4a3424, { roughness: 1, side: THREE.BackSide, flatShading: true })); roof.scale.set(1, 0.7, 0.9); roof.userData.noBlock = true; cave.add(roof); }
cave.position.set(RX, 0, 0);
const pile = makePile(34, [7, 4], 21); pile.position.set(RX, 0, -2.4); scene.add(pile);
const torchL = [-4.5, 4.5].map(x => { const l = new THREE.PointLight(0xffa040, 4, 16, 1.5); l.position.set(RX + x, 3, -3); scene.add(l); const f = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.4, 8), new THREE.MeshBasicMaterial({ color: 0xffc060 })); f.position.copy(l.position); scene.add(f); return l; });
const caveFill = new THREE.PointLight(0xffc070, 0, 18, 1.2); caveFill.position.set(RX, 4.0, 3.0); scene.add(caveFill);
const moonFill = new THREE.PointLight(0x9ab8ff, 0, 20, 1.2); moonFill.position.set(0.8, 3.4, FZ + 1.2); scene.add(moonFill);
const caveGold = motes(60, { x0: RX - 4, x1: RX + 4, y0: 0.4, y1: 3.5, z0: -4, z1: 2 }, 0xffd890, 0.04, 9); scene.add(caveGold);
// inside of the door (cave mouth at z +5.6): a slab that slams shut in front of the daylight/moonlight gap
const mouthLight = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 4), new THREE.MeshBasicMaterial({ color: 0x9ab8e8 })); mouthLight.position.set(RX, 2, 6.2); mouthLight.rotation.y = Math.PI; mouthLight.name = 'ok:mouth'; scene.add(mouthLight);
const inDoor = new THREE.Mesh(new THREE.BoxGeometry(3.4, 4.2, 0.6), doorM); scene.add(inDoor); { const m2 = moon.clone(); m2.material = moon.material.clone(); m2.position.set(0, 0.6, -0.31); m2.rotation.y = Math.PI; inDoor.add(m2); }
for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(6, 6, 0.8), caveM); w.position.set(RX + s * 4.7, 3, 6.4); scene.add(w); } { const w = new THREE.Mesh(new THREE.BoxGeometry(3.6, 2.5, 0.74), caveM); w.position.set(RX, 5.2, 6.42); scene.add(w); }

// cart for the way home
const cart = new THREE.Group(); { const bx = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.6, 3.0), mat(0x8a5a32)); bx.position.y = 0.9; cart.add(bx); for (const [x, z] of [[-1.05, -0.9], [1.05, -0.9], [-1.05, 0.9], [1.05, 0.9]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.12, 16), mat(0x5a3a20)); w.rotation.z = Math.PI / 2; w.position.set(x, 0.45, z); w.userData.wheel = true; cart.add(w); }
  const load = makePile(16, [1.6, 2.4], 33); load.position.y = 1.15; cart.add(load); const h = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.2, 8), mat(0x5a3a20)); h.rotation.z = Math.PI / 2; h.position.set(0, 1.2, 1.9); cart.add(h); cart.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
scene.add(cart);
const townPile = makePile(12, [5, 3], 44); townPile.position.set(0, 0, TOWN.z - 1); scene.add(townPile);
const sparkle = motes(40, { x0: -1.6, x1: 1.6, y0: 0.2, y1: 4, z0: -0.5, z1: 0.5 }, 0xffe890, 0.05, 6); scene.add(sparkle);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x3a2a1a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const rafi = mk({ seed: 1, scale: 0.42, skin: 0xc68642, shirt: 'tee', color: 0xf2c230, sleeve: 0xf2c230, stripe: 0xd83a3a, pants: 0x3a5a8a, shoes: 0xd83a3a, hair: { style: 'curly', color: 0x1a1010 }, scarf: 0xd83a3a, face: { freckles: true } });
const dex = mk({ seed: 2, scale: 0.5, skin: 0xc68642, shirt: 'puffer', color: 0x8a3ad8, sleeve: 0x8a3ad8, pants: 0x2a2a3a, hair: { style: 'swoop', color: 0x1a1010 }, chain: true, backpack: 0x3a3a3a });
const thieves = [0, 1, 2].map(i => mk({ seed: 10 + i, scale: 0.58, skin: [0xe0ac69, 0x8d5524, 0xf2d2b4][i], shirt: 'coat', color: 0x2a2a34, sleeve: 0x2a2a34, pants: 0x1a1a22, hat: 'hood', hatColor: [0x3a2a4a, 0x2a3a3a, 0x4a2a2a][i], cape: [0x3a2a4a, 0x2a3a3a, 0x4a2a2a][i], face: { mustache: i === 0 ? 0x1a1010 : undefined, brows: true } }));
const FOLK = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69, 0.58], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524, 0.58], [0x6a8a5a, 'tee', 'curly', 0x2a1a10, 0xc68642, 0.42], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4, 0.58], [0xd8a040, 'tee', 'bun', 0x2a1a10, 0xe0ac69, 0.42], [0x3a8ab0, 'puffer', 'pixie', 0xd86a2a, 0xf2d2b4, 0.42], [0x9a6ad0, 'jacket', 'swoop', 0x1a1010, 0x6b4226, 0.58]]
  .map(([c, sh, hs, hc, sk, sc], i) => mk({ seed: 40 + i, scale: sc, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x4a4a5a][i % 2], hair: { style: hs, color: hc }, face: { lashes: i % 2 === 1 } }));
const wood = new THREE.Group(); for (let i = 0; i < 4; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 1.4, 8), mat(0x7a4a2a)); l.rotation.z = Math.PI / 2; l.position.set(0, i * 0.15, (i % 2) * 0.12); wood.add(l); } wood.position.set(0, -1.9, 0.5); rafi.userData.P.armL.add(wood);
const loot = [bell(), teddy()]; loot[0].position.set(0.35, 1.4, 0.55); loot[1].position.set(-0.4, 1.3, 0.6); loot.forEach(o => { o.scale.setScalar(1.6); dex.add(o); });
const ALL = [rafi, dex, ...thieves, ...FOLK];
const T = storyTools(stage, TL, { R: [rafi], D: [dex], X: [thieves[0]] }); const { put, act, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /moonstone/i.test(w) ? '#9ad0ff' : /thieves|stuffed|kept/i.test(w) ? '#ff8a5a' : /honest|hearts|home/i.test(w) ? '#ffd24a' : null;
const DOORX = v3(0, 0, FZ + 3.2); // where people stand in front of the door

window.renderAt = function (t) {
  caveFill.intensity = 0; moonFill.intensity = 0; T.begin(t); ALL.forEach(a => a.visible = false); sparkle.visible = false; cart.visible = false; townPile.visible = false; wood.visible = false; loot.forEach(o => o.visible = false); pile.visible = true; setDoor(0);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', inside = false, night = 0, kin = null, life = outLife, sky2 = [0x5aa8f0, 0xfff0dc], fog = 0xf0dcc0, shake = v3();
  let inK = 1; // inside door: 1 = open (light), 0 = shut
  const nightOut = () => { night = 0; mood = 'night'; moonFill.intensity = 3; sky2 = [0x0a1430, 0x2a3a6a]; fog = 0x1a2440; };
  const dawnOut = () => { mood = 'golden'; sky2 = [0xff9a6e, 0xffe0b0]; fog = 0xf0c8a0; };
  const caveIn = () => { inside = true; mood = 'golden'; life = [caveGold]; caveFill.intensity = 6; };
  switch (sc.id) {
    case 1: { const k = clamp((t - 0.8) / 1.6); setDoor(E.inOut(k)); sparkle.visible = k > 0.3; sparkle.position.set(0, 0, FZ - 1); if (t > 0.8 && t < 2.6) shake = v3(Math.sin(t * 40) * 0.02, Math.sin(t * 33) * 0.02, 0);
      C = shots(t, 0, [[1.8, push(v3(0, 2.6, FZ + 16), v3(0, 3.4, FZ), 52, 0.2)], [99, push(v3(0.8, 2.0, FZ + 4.5), v3(0, 2.0, FZ - 2), 48, 0.18)]]); break; }
    case 2: { wood.visible = true; put(rafi, HIDE.x, HIDE.z, -0.4); T.act(rafi, t > vs('open1') ? 'surprise' : 'suspicious', { armLx: -0.6, headY: 0.5 }, 0.8);
      const arr = clamp((t - sc.start) / 2.6); thieves.forEach((th, i) => { const x = DOORX.x + (i - 1) * 1.6, z = DOORX.z + 0.6 + Math.abs(i - 1) * 0.8 + (1 - arr) * 10; put(th, x, z, Math.PI); T.act(th, i === 0 && t > vs('open1') ? 'evil' : 'stern', arr < 1 ? walk(t * 4 + i, 2.4 * th.scale.x) : i === 0 && t > vs('open1') ? mixPose({}, { armLz: 2.6, armRz: -2.6 }, gestureW(t, vs('open1'), 1.2)) : {}, 0.8); });
      const k = clamp((t - vs('open1') - 0.8) / 1.0); setDoor(E.inOut(k));
      C = shots(t, sc.start, [[vs('wood') + 1.4, cu(rafi, { ang: 0.1, d: 4.6, zoom: 0.18 })], [vs('open1'), glide(v3(-9, 3.6, FZ + 9), v3(-8, 3.4, FZ + 10), v3(0, 1.6, FZ + 5), v3(0, 1.8, FZ + 3.4), 50)], [vs('open1') + 0.9, cu(thieves[0], { ang: 0.0, d: 5.4, zoom: 0.15 })], [99, push(v3(4.5, 1.6, FZ + 6.5), v3(0, 2.2, FZ - 1), 50, 0.12)]]); break; }
    case 3: { caveIn(); C = shots(t, sc.start, [[vs('inside') + 1.3, glide(v3(RX - 3.5, 2.4, 3.2), v3(RX - 1, 2.2, 2.6), v3(RX - 2, 0.6, -2.4), v3(RX + 1, 0.6, -2.4), 48)], [vs('inside') + 2.3, objCam(v3(RX + 1.4, 0.5, -1.2), 0.3, 1.8, 0.5, 42, 0.15)], [99, push(v3(RX, 4.2, 4.2), v3(RX, 0.6, -2.2), 56, 0.15)]]); break; }
    case 4: { const nightK = t > vs('open2') - 0.6;
      if (!nightK) { put(rafi, -4, 18, 0.4); put(dex, -2.8, 18.3, -0.5); T.act(rafi, 'worried', { armRx: -1.2, headY: -0.3 }, 1); T.act(dex, t > vs('dex') + 1.2 ? 'smug' : 'surprise', { armLz: 0.4, headY: 0.3 }, 0.7); C = T.twoShot(rafi, dex, { side: 1, dist: 0.8, min: 4.2, h: 0.6, lookY: 1.8, fov: 50 })(clamp((t - sc.start) / 3)); }
      else { nightOut(); put(dex, DOORX.x, DOORX.z, Math.PI + 0.3); T.act(dex, 'evil', mixPose({}, { armLz: 2.6, armRz: -2.6 }, gestureW(t, vs('open2'), 0.8)), 1); setDoor(E.inOut(clamp((t - vs('open2') - 0.6) / 0.9)));
        C = shots(t, vs('open2') - 0.6, [[ve('open2') + 0.1, cu(dex, { ang: 0.15, d: 5.0, zoom: 0.18 })], [99, push(v3(3, 2.2, FZ + 9), v3(0, 2.2, FZ), 48, 0.15)]]); }
      break; }
    case 5: { caveIn(); loot.forEach(o => o.visible = true); const shutT = vs('shut') + 1.4; inK = 1 - E.in(clamp((t - shutT) / 0.3)); if (t > shutT + 0.3 && t < shutT + 0.6) shake = v3(Math.sin(t * 50) * 0.06, Math.sin(t * 41) * 0.06, 0);
      put(dex, RX + 0.6, 0.4, t < shutT ? 0.4 : Math.PI - 0.3); T.act(dex, t < shutT ? 'grin' : t < vs('forgot') ? 'scared' : 'confused', t < shutT ? { armLx: -1.6 + Math.sin(t * 9) * 0.4, armRx: -1.6 - Math.sin(t * 9) * 0.4 } : mixPose({}, { armLz: 2.4, armRz: -2.4 }, gestureW(t, vs('forgot'), 1.6)), 1.2);
      if (t > vs('forgot') + 0.2) S('m1', 'MUSHROOM?', null, vs('forgot') + 0.2, { x: 540, y: 330, size: 84, color: '#ffd24a', banner: true, dur: 0.8 });
      if (t > vs('forgot') + 1.0) S('m2', 'MARSHMALLOW?!', null, vs('forgot') + 1.0, { x: 540, y: 330, size: 84, color: '#ff8a5a', banner: true, dur: 0.9 });
      C = shots(t, sc.start, [[shutT, cu(dex, { ang: -0.3, d: 5.2, zoom: 0.15 })], [vs('forgot'), push(v3(RX + 1.6, 2.2, 1.6), v3(RX, 2.0, 6.0), 50, 0.15)], [99, cu(dex, { ang: 0.0, d: 4.4, zoom: 0.2 })]]); break; }
    case 6: { dawnOut(); const op = vs('open3') + 0.3; put(rafi, DOORX.x - 0.6, DOORX.z, Math.PI + 0.3); T.act(rafi, t < vs('open3') ? 'worried' : 'determined', t < vs('open3') ? { headY: -0.8 } : mixPose({}, { armLz: 2.6, armRz: -2.6 }, gestureW(t, vs('open3'), 0.8)), 1.2);
      const k = clamp((t - op) / 0.7); setDoor(E.inOut(k)); thieves.forEach((th, i) => { put(th, 22 + i * 1.6, 26 - (t - sc.start) * 1.2, -0.9); T.act(th, 'stern', walk(t * 4 + i, 2.4 * th.scale.x), 0.6); });
      if (k > 0.6) { const r = travel(t, op + 0.4, 1.2, 4); put(dex, DOORX.x + 0.4, FZ + 0.4 + r, 0); loot.forEach(o => o.visible = true); T.act(dex, 'scared', walk(r * 2, 2.4 * dex.scale.x), 1.2); }
      C = shots(t, sc.start, [[vs('dawn') + 1.7, glide(v3(-3, 2.0, FZ + 9), v3(-2, 2.1, FZ + 8), v3(0, 1.6, FZ + 3), null, 50)], [vs('open3'), push(v3(12, 3, 10), v3(22, 1.8, 20), 44, 0.15)], [99, cu(rafi, { ang: 0.4, d: 5.0, zoom: 0.15 })]]); break; }
    case 7: { mood = 'bright'; cart.visible = true; const p = (t - sc.start) * 1.7; cart.position.set(0, 0, 8 + p); cart.rotation.y = 0; cart.children.forEach(c => { if (c.userData.wheel) c.rotation.x = p / 0.45; });
      put(rafi, -0.6, 8 + p + 2.4, 0); put(dex, 0.6, 8 + p + 2.4, 0); T.act(rafi, 'determined', mixPose(walk(t * 5, 2.4 * rafi.scale.x), { armLx: -1.4, armRx: -1.4 }, 0.7), 1); T.act(dex, 'smile', mixPose(walk(t * 5 + 1, 2.4 * dex.scale.x), { armLx: -1.4, armRx: -1.4 }, 0.7), 0.8);
      C = shots(t, sc.start, [[vs('cart') + 1.6, () => ({ cam: v3(-3.2, 2.0, 8 + p + 6).add(camBreath(t, 0.03)), look: v3(0, 1.4, 8 + p + 1), fov: 50 })], [99, glide(v3(10, 7, 22), v3(9, 8, 26), v3(0, 1, 8 + p), v3(0, 1, 8 + p), 52)]]); break; }
    case 8: { const empty = t > vs('cheer') + 1.7;
      if (!empty) { townPile.visible = true; FOLK.forEach((f, i) => { const a = (i / FOLK.length) * Math.PI * 1.2 - 0.6 + Math.PI; put(f, Math.sin(a) * 4, TOWN.z - 1 + Math.cos(a) * 3.4 + 3, a + Math.PI); T.act(f, i % 2 ? 'laugh' : 'beam', { armLz: 2.4 + Math.sin(t * 9 + i) * 0.3, armRz: -2.4 - Math.sin(t * 9 + i) * 0.3 }, 1); f.position.y = Math.abs(Math.sin(t * 7 + i)) * 0.15; });
        put(rafi, -0.8, TOWN.z + 2.6, 0); put(dex, 0.8, TOWN.z + 2.6, 0); T.act(rafi, 'beam', {}, 1); T.act(dex, 'smile', { armRz: -0.4 }, 0.6);
        C = shots(t, sc.start, [[vs('cheer') + 0.9, glide(v3(0, 3, TOWN.z + 10), v3(0, 3.6, TOWN.z + 11), v3(0, 1.6, TOWN.z + 1), null, 54)], [99, cu(rafi, { ang: 0.2, d: 5.0, zoom: 0.15 })]]); }
      else { caveIn(); pile.visible = false; thieves.forEach((th, i) => { put(th, RX - 1.6 + i * 1.6, -1.2 + Math.abs(i - 1) * 0.4, 0); T.act(th, i === 1 ? 'confused' : 'surprise', { armLz: 1.2, armRz: -1.2, headY: Math.sin(t * 3 + i) * 0.4 }, 1); });
        S('q', '?!', null, vs('cheer') + 1.9, { x: 540, y: 330, size: 130, color: '#ffd24a', banner: true, dur: 1.0 }); C = push(v3(RX, 2.6, 4.6), v3(RX, 2.0, -1), 50, 0.15)(clamp((t - vs('cheer') - 1.7) / 1.5)); }
      break; }
    case 9: { dawnOut(); townPile.visible = true; put(rafi, -0.7, TOWN.z + 2.6, 0); put(dex, 0.8, TOWN.z + 2.6, -0.1); T.act(rafi, 'laugh', { armRz: -2.5 + Math.sin(t * 8) * 0.3 }, 1); T.act(dex, 'beam', { armLz: 2.4 + Math.sin(t * 7) * 0.3 }, 0.8);
      FOLK.forEach((f, i) => { put(f, -5 + i * 1.6, TOWN.z - 3 - (i % 2), 0); T.act(f, 'beam', { armRz: -2.4 + Math.sin(t * 6 + i) * 0.3 }, 0.8); });
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(0, 2.2, TOWN.z + 7.5), v3(2, 6, TOWN.z + 14), v3(0, 1.4, TOWN.z + 2.6), v3(0, 2.0, TOWN.z), 50, 'in')], [99, glide(v3(2, 6, TOWN.z + 14), v3(4, 22, TOWN.z + 36), v3(0, 2.0, TOWN.z), v3(0, 0, TOWN.z - 16), 52)]]);
      kin = ['What', 'would', 'YOU', 'have', 'kept?']; break; }
  }
  inDoor.position.set(RX + inK * 3.3, 2.1, 5.9); mouthLight.material.color.setHex(night ? 0x2a3a6a : 0x9ab8e8);
  torchL.forEach((l, i) => l.intensity = 4 + Math.sin(t * 11 + i * 3) * 0.6);
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x1a1008 : fog);
  updateAll(life, t); if (sparkle.visible) updateAll([sparkle], t); outLife[0].visible = !inside && !night; caveGold.visible = inside; clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, night, kin, kinT0: vs('question') - 0.1, HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
