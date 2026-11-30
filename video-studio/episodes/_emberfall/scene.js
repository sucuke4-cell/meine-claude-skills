// Emberfall — world preview for the dragon story (mountain town under a smoking volcano; everyone has a dragon except Otto)
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { v3, mat, makeSky, cloudField, treePine, contactShadow } from '../../shared/world_kit.js';
import { horizonRing } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts } from '../../shared/detail_kit.js';
import { timberHouse, signboard, haystack, fence, crate, barrel, lantern, TEX } from '../../shared/prop_kit.js';
import { smoke, bunting, birds, updateAll } from '../../shared/life_kit.js';
import { smokeColumn } from '../../shared/fx_kit.js';
import { westernDragon, lungDragon, DRAGON_TYPES } from '../../shared/creature_kit.js';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { rimShade } from '../../shared/light_kit.js';
const stage = await setupStage(TL, { far: 4000 }); const { scene } = stage;
const sky = makeSky(0x3a7ad8, 0xffd8b0, 3000); scene.add(sky); stage.sky = sky; scene.add(cloudField(16, 1200, 160, 7)); scene.fog = new THREE.Fog(0xe8d0c0, 160, 1300);
const S16 = o => { o.scale.setScalar(1.6); return o; }, S12 = o => { o.scale.setScalar(1.2); return o; };
// big world + mountains + volcano
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 211, clear: [{ x: 0, z: 0, r: 30 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 360, kind: 'mountains', color: 0x5a6070, fogColor: 0xc8b8b8, seed: 3 }));
const volcano = new THREE.Group(); { const m = new THREE.MeshStandardMaterial({ color: 0x4a3a34, flatShading: true, roughness: 1 }); const c = new THREE.Mesh(new THREE.CylinderGeometry(28, 150, 190, 11, 3), m); c.position.y = 95; volcano.add(c);
  const lava = new THREE.Mesh(new THREE.CylinderGeometry(24, 24, 2, 11), new THREE.MeshBasicMaterial({ color: 0xff6a20 })); lava.position.y = 190; volcano.add(lava);
  const lavaM = new THREE.MeshBasicMaterial({ color: 0xff5a14 }); for (let k = 0; k < 6; k++) { let a = k * 1.05 + 0.3; for (let y = 185; y > 40; y -= 6) { a += Math.sin(y * 0.07 + k) * 0.02; const r = 150 - 122 * y / 190 + 0.8; const b = new THREE.Mesh(new THREE.BoxGeometry(4 - (185 - y) * 0.01, 7, 2), lavaM); b.position.set(Math.sin(a) * r, y, Math.cos(a) * r); b.rotation.y = a; b.rotation.x = -0.57; volcano.add(b); } }
  const snow = new THREE.Mesh(new THREE.CylinderGeometry(30, 60, 30, 11), new THREE.MeshStandardMaterial({ color: 0x6a5a54, flatShading: true })); snow.position.y = 172; volcano.add(snow); }
volcano.position.set(30, 0, -300); volcano.scale.setScalar(0.85); scene.add(volcano);
const volSmoke = smokeColumn({ size: 14, color: 0x5a5050, wind: 1.2, count: 18 }); volSmoke.position.set(30, 162, -300); scene.add(volSmoke);
// hero street
const houses = [];
[[-9, 0xf0dcc0, 0x8a3a2a, 'fire'], [0, 0xd8e0e8, 0x3a4a6a, null], [9, 0xe8d8b0, 0x4a6a3a, 'forest'], [18, 0xe0c8d8, 0x5a3a6a, 'storm'], [-18, 0xf0e0c8, 0x8a5a2a, 'sand']].forEach(([x, w, r, dt], i) => {
  const h = S12(timberHouse({ w: 6.5, d: 5, wall: w, roof: r, seed: 300 + i, lit: 0.7 })); h.position.set(x, 0, -14); scene.add(h); houses.push(h);
  if (dt) { const d = westernDragon({ ...DRAGON_TYPES[dt], scale: 0.38, seed: i }); d.userData.update(0.3, v3(x + 1.0, h.userData.height * 1.2 + 0.1, -14 - 0.6), 0.6 + i * 0.4); scene.add(d); rimShade(d); } });
[[-10, 0xe8c8b0, 0x6a3a2a], [6, 0xc8d8e8, 0x2a4a6a], [20, 0xf0e8c8, 0x7a4a2a]].forEach(([x, w, r], i) => { const h = S16(timberHouse({ w: 6.5, d: 5, wall: w, roof: r, seed: 320 + i, lit: 0.6 })); h.position.set(x, 0, 27); h.rotation.y = Math.PI; scene.add(h); });
// stables in front of the houses: everyone's has a dragon, Otto's (house at x 0) is empty
const stable = (x, dragonType) => { const g = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ map: TEX.planks(0x7a5030, 4), roughness: 0.8 });
  for (const sx of [-1.8, 1.8]) for (const sz of [-1.2, 1.2]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.2, 3.2, 0.2), wood); p.position.set(sx, 1.6, sz); g.add(p); }
  const roof = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.15, 3.0), wood); roof.position.y = 3.25; roof.rotation.x = 0.12; g.add(roof);
  const hay = haystack(0.9); hay.position.set(-0.9, 0, -0.6); g.add(hay); const f = fence(4); f.position.set(0, 0, 1.3); g.add(f);
  g.position.set(x, 0, -6.8); scene.add(g);
  if (dragonType) { const d = westernDragon({ ...DRAGON_TYPES[dragonType], scale: 0.55, seed: x }); d.userData.update(0.6, v3(x + 0.3, 0, -6.6), 0.7); scene.add(d); rimShade(d); } return g; };
stable(-9, 'fire'); stable(9, 'forest'); stable(18, 'frost'); stable(-18, 'sand'); const ottoStable = stable(0, null);
const ottoSign = signboard('OTTO', '#f6d890', 1.4); ottoSign.scale.setScalar(1.2); ottoSign.position.set(0, 3.5, -5.4); scene.add(ottoSign);
const street = new THREE.Mesh(new THREE.PlaneGeometry(80, 14), texMat(TEX.cobble(0x9a9080, 5), 12, 2.2)); street.rotation.x = -Math.PI / 2; street.position.set(0, 0.02, 2); scene.add(street);
scene.add(grassTufts(500, { x0: -32, x1: 32, z0: -9.6, z1: -8.2 }, { flowers: 0.2, seed: 41 }));
for (const x of [-18, -6, 6, 18]) { const l = lantern({ h: 3.4 }); l.scale.setScalar(1.6); l.position.set(x, 0, -4.8); scene.add(l); }
const life = [bunting(v3(-14, 6.5, -5), v3(14, 6.5, -5), { count: 22, sag: 0.9 }), smoke(houses[0].localToWorld(houses[0].userData.chimneyTop.clone()), { height: 6 }), birds(6, v3(0, 30, -30), 26, 4)]; life.forEach(o => scene.add(o));
for (const [x, z, s] of [[-40, -20, 1], [40, -22, 2], [-46, 10, 3], [46, 12, 4]]) { const t = treePine(s, 1.4); t.position.set(x, 0, z); scene.add(t); }
// dragons in the sky
const flyers = [['fire', -30, 34, -60, 1.6], ['frost', 20, 44, -90, 1.4], ['storm', 55, 30, -40, 1.2], ['shadow', -60, 52, -120, 1.8], ['forest', 8, 26, -30, 0.9]].map(([k, x, y, z, s], i) => { const d = westernDragon({ ...DRAGON_TYPES[k], scale: s, seed: i + 20 }); d.userData.update(0.4 + i, v3(x, y, z), 0.8 + i * 0.9, 0, 'fly'); scene.add(d); return d; });
const lung = lungDragon({ scale: 1.6, height: 0 }); lung.userData.update(1.2, v3(-25, 40, -150), 1.3); scene.add(lung);
// Otto + rival Lucius with his shadow dragon Nightfang
const otto = makeBlockAvatar({ seed: 41, scale: 0.4, skin: 0xf2d0b0, shirt: 'tee', color: 0x3a8a5a, sleeve: 0x3a8a5a, pants: 0x5a4a3a, hair: { style: 'curly', color: 0xc8702a }, freckles: true, face: {} }); otto.add(contactShadow(1.7 / 0.4)); scene.add(otto); rimShade(otto);
const lucius = makeBlockAvatar({ seed: 42, scale: 0.44, skin: 0xf0d8c8, shirt: 'coat', color: 0x2a2a3a, sleeve: 0x2a2a3a, pants: 0x1a1a24, hair: { style: 'slick', color: 0xe8e0c0 }, face: {} }); lucius.add(contactShadow(1.7 / 0.44)); scene.add(lucius); rimShade(lucius);
const night = westernDragon({ ...DRAGON_TYPES.shadow, scale: 0.75, seed: 66 }); scene.add(night); rimShade(night);
const T = storyTools(stage, TL, {}); const { put, act } = T;
window.renderAt = function (t) { T.begin(t); updateAll(life, t); volSmoke.userData.update(t);
  put(otto, 0.4, -3.6, 0.3, 0); act(otto, 'sad', { headX: 0.25, armLz: 0.15, armRz: -0.15 }, 0.4);
  put(lucius, 4.4, -1.2, -0.9, 0); act(lucius, 'smug', { armLx: -1.2, armLz: 0.9, armRx: -1.2, armRz: -0.9 }, 0.4); night.userData.update(t, v3(6.6, 0, -1.6), -0.9, 0, 'stand');
  let C;
  if (t < 1) C = { cam: v3(30, 40, 60), look: v3(18, 40, -200), fov: 60, raw: true };          // aerial: town, dragons in the sky, volcano
  else if (t < 2) C = { cam: v3(1.8, 4.2, 15), look: v3(1.8, 4.6, -8), fov: 62, raw: true };  // street: Otto at his empty stable, Lucius + Nightfang
  else C = { cam: v3(-4, 1.6, 8), look: v3(-2, 9, -14), fov: 66, raw: true };                  // low angle: roof dragons + flying dragons
  return T.finish(t, C, { mood: 'golden' }); };
window.__scene = scene; window.DURATION = 10; window.READY = true;
