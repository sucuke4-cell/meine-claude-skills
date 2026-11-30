// "The Dragon Who Applied at the Bakery" — original story, town Crumbleford, original cast. humor: strong.
// Market street with Bramble's Bakery (x 0) · inside the bakery (x 2600).
// Skill pass (MANDATORY, story-video-studio):
//  street   → background: makeWorld town + horizonRing hills + cumulus sky (mood-skies/big-worlds); life: birds, chimney smoke, bunting, leaves, walkers (living-worlds);
//             surfaces: grassTufts + scatter + TEX cobbles (fine-details); timberHouse/marketStall/lantern (object-craft)
//  bakery   → buildRoom('kitchen') + brick oven, bread shelves, flour sacks, dough table (interiors/object-craft); life: flour motes, oven/stove fire, steam smoke, window light
//  cast     → acting_kit lookAt/flinch/doubleTake/listen, lip-sync SPEAK map, hand_kit grip for paper/croissant/clipboard, rimShade; Gerald = creature_kit dragon (creature-craft)
//  fx       → fire breath + sneeze fireballs (vfx fx_kit), smokeColumn on the charred hat; cuts-and-camera: whip, crash zoom, flash, dip, swipe
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, contactShadow, treeRound } from '../../shared/world_kit.js';
import { horizonRing } from '../../shared/sky_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX as DT, texMat, grassTufts, scatter } from '../../shared/detail_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { grip } from '../../shared/hand_kit.js';
import { rbox, signboard, timberHouse, marketStall, lantern, bread, sack, barrel, crate, cumulus, TEX } from '../../shared/prop_kit.js';
import { birds, smoke, bunting, leaves, motes, windSway, walker, updateAll } from '../../shared/life_kit.js';
import { buildRoom } from '../../shared/room_kit.js';
import { dragon } from '../../shared/creature_kit.js';
import { fire, explosion, smokeColumn } from '../../shared/fx_kit.js';
import { lookAt, flinch, listen, doubleTake, shiver } from '../../shared/acting_kit.js';
import { cuts, crashZoom, dutch } from '../../shared/cut_kit.js';
import { E, clamp, lerp, walk, camBreath, applyBlock } from '../../shared/motion_kit.js';
import { setupStage, storyTools, roleHL } from '../../shared/story_kit.js';
const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera } = stage;
const sky = makeSky(0x4a9ef0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; scene.fog = new THREE.Fog(0xf0e4d4, 120, 700);
const S16 = o => { o.scale.setScalar(1.6); return o; };

// ================= CRUMBLEFORD market street (x 0) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 200, style: 'town', seed: 131, clear: [{ x: 0, z: -4, r: 30 }] }); scene.add(town.group);
scene.add(horizonRing({ center: v3(0, 0, 0), radius: 330, kind: 'hills', fogColor: 0xd8e0e8 }));
[[-140, 70, -260, 1], [60, 90, -300, 2], [210, 80, -220, 3], [-260, 60, -60, 4]].forEach(([x, y, z, s]) => { const c = cumulus(s, 22); c.position.set(x, y, z); scene.add(c); });
const street = new THREE.Mesh(new THREE.PlaneGeometry(64, 14), texMat(TEX.cobble(0x9a9080, 5), 10, 2.2)); street.rotation.x = -Math.PI / 2; street.position.set(0, 0.02, -2); street.receiveShadow = true; scene.add(street);
const bakery = S16(timberHouse({ w: 7, d: 5, wall: 0xf4e2c0, roof: 0xa8452e, shutters: 0x3a6a8a, seed: 61, lit: 0.9 })); bakery.position.set(0, 0, -16); scene.add(bakery);
const BFRONT = -16 + bakery.userData.front * 1.6;   // z of the bakery front
const bsign = signboard("BRAMBLE'S BAKERY", '#f6d890', 3.2); bsign.scale.setScalar(1.6); bsign.position.set(0, 4.7, BFRONT + 0.25); scene.add(bsign);
const neigh = [[-14, 0xd8e8f0, 0x4a4a6a, 62], [14, 0xf0d0c8, 0x6a3a2a, 63], [-27.5, 0xe8e0b0, 0x8a4a2a, 64], [27.5, 0xd0e0c0, 0x4a5a3a, 65]].map(([x, w, r, s]) => { const h = S16(timberHouse({ w: 6.5, d: 5, wall: w, roof: r, seed: s, lit: 0.6 })); h.position.set(x, 0, -16); scene.add(h); return h; });
[[-10, 0xe0c8e8, 0x5a3a5a, 66], [3, 0xf0e8d0, 0x7a3a2a, 67], [16, 0xc8e0e8, 0x3a4a6a, 68]].forEach(([x, w, r, s]) => { const h = S16(timberHouse({ w: 6.5, d: 5, wall: w, roof: r, seed: s, lit: 0.6 })); h.position.set(x, 0, 21); h.rotation.y = Math.PI; scene.add(h); });
const stall = marketStall({ w: 2.6, goods: 'veg', seed: 4 }); stall.scale.setScalar(1.6); stall.position.set(-9, 0, 5.5); stall.rotation.y = 0.3; scene.add(stall);
for (const x of [-6, 6, 18]) { const l = lantern({ h: 3.4 }); l.scale.setScalar(1.6); l.position.set(x, 0, -8.6); scene.add(l); }
for (const [x, z, s] of [[-18, -9, 31], [9, -9.4, 32], [-30, 6, 33], [30, 5, 34]]) { const t = treeRound(s, 1.1); t.position.set(x, 0, z); scene.add(t); }
const barrels = [barrel({ seed: 1 }), barrel({ seed: 2 }), crate(0.7, 3)]; barrels.forEach((b, i) => { b.scale.setScalar(1.6); b.position.set(-4.6 + i * 0.9, 0, BFRONT + 1.2 + (i === 2 ? 0.3 : 0)); scene.add(b); });
scene.add(grassTufts(500, { x0: -32, x1: 32, z0: -10.4, z1: -8.8 }, { flowers: 0.25, seed: 41 }));
scene.add(scatter(90, { x0: -30, x1: 30, z0: -8, z1: 4 }, { flat: true, colors: [0xd8a030, 0xc8602a, 0xb08a3a, 0x8a8478], seed: 7 }));
const chimSmoke = smoke(bakery.localToWorld(bakery.userData.chimneyTop.clone()), { height: 7, color: 0x3a3634, size: 0.6 });   // broken oven: dark smoke; later light
const streetLife = [birds(8, v3(0, 30, -30), 28, 6), chimSmoke, bunting(v3(-11, 6.2, -7), v3(11, 6.2, -7), { count: 22, sag: 0.8 }), leaves(40, { x0: -18, x1: 18, y0: 0.2, y1: 6, z0: -10, z1: 4 }, undefined, 5)];
streetLife.forEach(o => scene.add(o)); scene.children.filter(o => o.isGroup && o.children.some(c => c.userData && c.userData.isLeaf)).forEach(t => streetLife.push(windSway(t, 3)));

// ================= INSIDE THE BAKERY (x 2600) =================
const KX = 2600; const IN = (x, y, z) => v3(KX + x, y, z);
const shop = buildRoom('kitchen', { w: 16, d: 12, h: 6.6, wall: 0xf6e6c8, floor: 0x9a6a3a }); shop.group.position.set(KX, 0, 0); scene.add(shop.group);
shop.group.traverse(o => { if (o.isMesh) o.castShadow = false; });
// brick oven (left back corner): dome + arch mouth + chimney; the fire inside only burns when Gerald lights it
const oven = new THREE.Group(); { const brick = texMat(DT.brick(0xb0583a), 2, 1, { roughness: 0.9 });
  const base = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.2, 3.0), brick); base.position.y = 0.6; oven.add(base);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1.6, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), brick); dome.scale.set(1, 0.85, 0.9); dome.position.y = 1.2; oven.add(dome);
  const mouth = new THREE.Mesh(new THREE.CircleGeometry(0.62, 24, 0, Math.PI), mat(0x120806)); mouth.position.set(0, 1.25, 1.42); oven.add(mouth);
  const arch = new THREE.Mesh(new THREE.TorusGeometry(0.68, 0.1, 8, 24, Math.PI), mat(0x8a3a24)); arch.position.set(0, 1.25, 1.44); oven.add(arch);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 4, 12), mat(0x2a2a2e, { metalness: 0.5, roughness: 0.5 })); pipe.position.set(0, 4, -0.4); oven.add(pipe);
  const web = new THREE.Mesh(new THREE.RingGeometry(0.05, 0.5, 8, 3), new THREE.MeshBasicMaterial({ color: 0xdddddd, wireframe: true, transparent: true, opacity: 0.6 })); web.position.set(0.35, 1.5, 1.46); web.name = 'ok:web'; oven.add(web); oven.userData.web = web; }
oven.position.copy(IN(-5.4, 0, -4.2)); oven.rotation.y = 0.35; scene.add(oven);
const ovenFire = fire({ size: 0.45 }); ovenFire.position.copy(IN(-5.4, 1.2, -4.2).add(v3(Math.sin(0.35) * 0.9, 0, Math.cos(0.35) * 0.9))); scene.add(ovenFire);
// bread shelves along the right of the back wall
const loaves = [];
for (const [x, z, ry] of [[3.2, -5.45, 0], [6.0, -5.45, 0]]) { const sh = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ map: TEX.planks(0x7a4a2a, 5), roughness: 0.8 });
  for (const s of [-1, 1]) { const p = rbox(0.12, 3.4, 0.7, 0.03, wood); p.position.set(s * 1.0, 1.7, 0); sh.add(p); }
  for (let k = 0; k < 4; k++) { const b = rbox(2.1, 0.08, 0.7, 0.02, wood); b.position.set(0, 0.3 + k * 0.95, 0); sh.add(b); if (k) for (let j = 0; j < 4; j++) { const l = bread(0.42); l.position.set(-0.7 + j * 0.47, 0.42 + k * 0.95, 0.05); l.rotation.y = 0.2 * (j % 2); sh.add(l); } }
  sh.position.copy(IN(x, 0, z)); sh.rotation.y = ry; sh.scale.setScalar(1.3); scene.add(sh); }
const flour = []; for (const [x, z, s] of [[6.6, -2.6, 1.6], [6.9, -1.4, 1.5], [6.4, -0.3, 1.6], [6.7, -2.0, 1.4]]) { const f = sack(0xe8dcc0); f.scale.setScalar(s); f.position.copy(IN(x, x === 6.7 ? 0.9 : 0, z)); f.rotation.y = x; scene.add(f); flour.push(f); }
const flourSign = signboard('FLOUR', '#fff4dc', 1.2); flourSign.scale.setScalar(1.2); flourSign.position.copy(IN(7.6, 1.5, -1.4)); flourSign.rotation.y = -Math.PI / 2; scene.add(flourSign);
const shopWindowSign = signboard('BAKERY', '#f6d890', 2.2); shopWindowSign.scale.setScalar(1.2); shopWindowSign.position.copy(IN(0, 4.9, -5.85)); scene.add(shopWindowSign);
// dough on the table (kitchen preset table at local 0, 0.5): pale → golden bread
const TABLE_Y = 1.02; const dough = new THREE.Mesh(new THREE.SphereGeometry(0.42, 22, 14), mat(0xf0e2c8, { roughness: 0.85 })); dough.scale.set(1.25, 0.5, 0.8); dough.position.copy(IN(0, TABLE_Y + 0.12, 0.5)); scene.add(dough);
const dough2 = dough.clone(); dough2.material = dough.material.clone(); dough2.position.copy(IN(-0.75, TABLE_Y + 0.1, 0.35)); dough2.scale.multiplyScalar(0.7); scene.add(dough2);
const breadCol = new THREE.Color(0xc8843a), doughCol = new THREE.Color(0xf0e2c8);
const flourDust = motes(70, { x0: KX - 7, x1: KX + 7, y0: 0.4, y1: 5.5, z0: -5.5, z1: 5 }, 0xfff8e8, 0.04, 21); scene.add(flourDust);
const sneezeDust = motes(60, { x0: -0.8, x1: 0.8, y0: -0.3, y1: 0.8, z0: -0.6, z1: 0.6 }, 0xffffff, 0.07, 22); scene.add(sneezeDust);
const steam = smoke(IN(0, TABLE_Y + 0.3, 0.5), { height: 1.6, color: 0xffffff, size: 0.07, count: 8, rate: 0.5, drift: 0.2 }); scene.add(steam);
const insideLife = [flourDust, ovenFire, steam];

// ================= CAST =================
const mk = (name, o) => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.name = name; a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const bramble = mk('Mr. Bramble', { seed: 71, scale: 0.5, skin: 0xf0c8a8, shirt: 'tee', color: 0xf4f0e6, sleeve: 0xf4f0e6, pants: 0x4a3a2a, apron: 0xf8f6f0, hair: { style: 'slick', color: 0x6a5a4a }, brows: 0x3a2a1a, hat: 'chef', face: {} });
const poppy = mk('Poppy', { seed: 72, scale: 0.4, skin: 0xf2d0b0, shirt: 'tee', color: 0xe85a8a, sleeve: 0xe85a8a, pants: 0x3a5a9a, apron: 0xfff0c8, hair: { style: 'ponytail', color: 0xc8602a }, freckles: true, face: { lashes: true } });
const prim = mk('Inspector Prim', { seed: 73, scale: 0.52, skin: 0xe0b890, shirt: 'suit', color: 0x3a4a5a, sleeve: 0x3a4a5a, pants: 0x2a3440, tie: 0xb02a2a, hair: { style: 'bun', color: 0x2a1a14 }, glasses: 'square', face: { lashes: true } });
const crowdLook = [[0x3a7ad0, 'curly', 0x2a1a10, 0xc8946a], [0xe8b030, 'bob', 0xf0d080, 0xf0d0b0], [0x5aa05a, 'slick', 0x1a1a1a, 0x8a5a3a], [0xd05a3a, 'long', 0x5a3a2a, 0xf0c8a0], [0x8a5ab0, 'swoop', 0x2a2020, 0xe8c0a0], [0x3aa0a0, 'pixie', 0xa83a2a, 0xd8a880]];
const crowd = crowdLook.map(([c, st, hc, sk], i) => mk('Customer ' + i, { seed: 80 + i, scale: 0.44 + (i % 3) * 0.03, skin: sk, shirt: i % 2 ? 'jacket' : 'tee', color: c, sleeve: c, pants: [0x2a3a6a, 0x4a3a2a, 0x3a3a3a][i % 3], hair: { style: st, color: hc }, hat: i === 2 ? 'cap' : null, hatColor: 0xd8302a, scarf: i === 4 ? 0xe8c040 : undefined, face: {} }));
const walkers = [0, 1].map(i => { const a = mk('Walker ' + i, { seed: 90 + i, scale: 0.46, skin: [0xf0c8a0, 0xa8744a][i], shirt: 'coat', color: [0x6a3a2a, 0x2a4a6a][i], sleeve: [0x6a3a2a, 0x2a4a6a][i], pants: 0x2a2a2a, hair: { style: ['bun', 'curly'][i], color: 0x2a1a10 }, face: {} });
  return walker(a, i ? [v3(26, 0, 8), v3(-26, 0, 8)] : [v3(-26, 0, -8.2), v3(26, 0, -8.2)], 1.3, i + 3, applyBlock); });
const gerald = dragon({ scale: 1.0, seed: 5, color: 0xd8742a, belly: 0xf4d890, eyes: 0x2a8a4a, wingSpan: 2.6 }); gerald.name = 'Gerald'; scene.add(gerald); rimShade(gerald);
const GH = gerald.userData.head, GJ = gerald.userData.jaw;
// Gerald's chef hat (on top of his head: head local +z is "up", +y is the snout)
const gHat = new THREE.Group(); { const m = mat(0xf8f6f0, { roughness: 0.85 }); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.25, 0.18, 24), m); gHat.add(b); const c = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), m); c.position.y = 0.24; gHat.add(c);
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, s = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 10), m); s.position.set(Math.cos(a) * 0.18, 0.2, Math.sin(a) * 0.18); gHat.add(s); } }
GH.add(gHat);
// "oven" disguise: iron door held in front + stovepipe on his head
const ovenDoor = new THREE.Group(); { const iron = mat(0x26262a, { metalness: 0.6, roughness: 0.45 }); const p = rbox(1.9, 1.6, 0.12, 0.08, iron); ovenDoor.add(p);
  const win = new THREE.Mesh(new THREE.CircleGeometry(0.42, 28), mat(0xff8a30, { emissive: 0xff6a10, emissiveIntensity: 1.2 })); win.position.z = 0.07; ovenDoor.add(win);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.44, 0.05, 8, 28), mat(0xb8b8c0, { metalness: 0.8, roughness: 0.3 })); rim.position.z = 0.08; ovenDoor.add(rim);
  const hd = rbox(1.0, 0.1, 0.12, 0.04, mat(0xb8b8c0, { metalness: 0.8, roughness: 0.3 })); hd.position.set(0, 0.62, 0.14); ovenDoor.add(hd);
  const lbl = signboard('OVEN', '#ffd24a', 0.7); lbl.position.set(0, -0.82, 0.1); ovenDoor.add(lbl); }
ovenDoor.userData.noBlock = true; scene.add(ovenDoor);
const pipeHat = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.9, 14), mat(0x2a2a2e, { metalness: 0.5, roughness: 0.5 })); GH.add(pipeHat);
const pipeSmoke = smoke(v3(0, 0, 0), { height: 2, color: 0x8a8a8a, size: 0.12, count: 8, rate: 0.4, drift: 0.3 }); scene.add(pipeSmoke);
// props in hands
const paper = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.46), new THREE.MeshStandardMaterial({ map: (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 170; const g = c.getContext('2d'); g.fillStyle = '#fbf6e8'; g.fillRect(0, 0, 128, 170); g.fillStyle = '#2a2a2a'; g.font = 'bold 18px Arial'; g.fillText('GERALD', 22, 26); g.fillStyle = '#888'; for (let i = 0; i < 7; i++) g.fillRect(14, 44 + i * 16, 100 - (i % 3) * 18, 4); g.fillStyle = '#d8342c'; g.font = 'bold 15px Arial'; g.fillText('2 CASTLES', 18, 160); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })(), side: THREE.DoubleSide, roughness: 0.9 }));
scene.add(paper);
const clip = new THREE.Group(); { const b = rbox(0.34, 0.46, 0.03, 0.02, mat(0x8a5a2a)); clip.add(b); const p = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.38), mat(0xfbf6e8)); p.position.z = 0.02; clip.add(p); const c = rbox(0.14, 0.05, 0.05, 0.01, mat(0xc0c0c8, { metalness: 0.8 })); c.position.set(0, 0.22, 0.03); clip.add(c); } scene.add(clip);
const croissant = new THREE.Group(); { const m = mat(0xd8903a, { roughness: 0.55 }); for (let i = 0; i < 5; i++) { const a = (i - 2) * 0.42; const s = new THREE.Mesh(new THREE.SphereGeometry(0.11 - Math.abs(i - 2) * 0.02, 14, 10), m); s.position.set(Math.sin(a) * 0.2, 0, Math.cos(a) * 0.2 - 0.2); s.scale.set(1, 0.8, 1.2); croissant.add(s); } } scene.add(croissant);
const loafHand = bread(0.4); scene.add(loafHand);
// fx: fire breath on the dough, sneeze #1 (at Bramble's hat), sneeze #2 (at Prim's clipboard)
const breaths = [0.45, 0.65, 0.85].map(s0 => { const f = fire({ size: s0, colors: [0xff5a10, 0xff9a20, 0xffd040, 0xfff4b0] }); scene.add(f); return f; }); const breath = breaths[0];
const SNEEZE1 = vs('hat') - 0.55, SNEEZE2 = vs('gone') - 0.05;
const boom1 = explosion({ t0: SNEEZE1, size: 0.55, color: 0xff7a20 }); scene.add(boom1);
const boom2 = explosion({ t0: SNEEZE2, size: 0.75, color: 0xff7a20 }); scene.add(boom2);
const hatSmoke = smokeColumn({ size: 0.25, color: 0x3a3634, wind: 0.3 }); scene.add(hatSmoke);
const ash = motes(40, { x0: -0.5, x1: 0.5, y0: -0.5, y1: 1.0, z0: -0.4, z1: 0.4 }, 0x3a3634, 0.05, 31); scene.add(ash);

const ALL = [bramble, poppy, prim, ...crowd];
const T = storyTools(stage, TL, { B: [bramble], P: [poppy], I: [prim] }); const { put, act, cu, headP, push, glide } = T;
const HL = roleHL({ key: /dragon|oven/i, red: /flour|allergic|crumb|cold/i, gold: /gerald/i, green: /perfect|golden|stars/i });
const cut = cuts(stage.renderer.domElement, [['zoomBlur', 1.95], ['whip', vs('gerald') - 0.12], ['dip', vs('line') - 0.15, { half: 0.25 }], ['whip', vs('breathed') - 0.1, { dir: -1 }],
  ['flash', SNEEZE1, { half: 0.12 }], ['dip', vs('door') - 0.15, { half: 0.25 }], ['whip', vs('oven') - 0.1], ['flash', SNEEZE2, { half: 0.14 }], ['swipe', vs('sign') - 0.1, { color: '#ffd24a' }]]);

// ================= helpers =================
// Floor plan (bakery, local x/z; the camera side is +z, the front wall z = +6 is see-through from outside):
//   oven (-5.4,-4.2) · bread shelves back right · flour sacks right wall · dough table (0,0.5) · door front right (6.5,5)
//   Gerald at the table GSPOT, Bramble left of the table, Poppy front left · oven scenes: Gerald OSPOT, Prim mid, Bramble + Poppy right
const GSPOT = IN(2.9, 0, 0.1), GYAW = -1.3;     // 3/4 profile from the camera side (a dragon seen head-on hides its face behind the snout)
const DOOR_G = IN(3.6, 0, 2.6), DYAW = -1.35;
const OSPOT = IN(-2.6, 0, -3.2), OYAW = 0.9;    // Gerald "being an oven", turned toward Prim
const gAt = (p, yaw, o = {}) => { gerald.visible = true; gerald.userData.update(T.T, p, yaw, o.dist ?? 0, o.mode ?? 'stand', o.k ?? 1);
  const talk = T.talking('G'); GJ.rotation.x = o.jaw ?? (talk ? -0.12 - 0.22 * Math.abs(Math.sin(T.T * 13)) : -0.04); GH.rotation.z = o.tilt ?? 0;
  GH.parent.rotation.x = -0.2 - (o.lift ?? 0); /* set EVERY frame: frames render out of order */ gerald.position.y = o.y ?? 0; gerald.updateMatrixWorld(true);
  // hats sit on the REAL top of the head: world up expressed in head space (the head pitch changes with the pose)
  const up = v3(0, 1, 0).applyQuaternion(GH.getWorldQuaternion(new THREE.Quaternion()).invert()); const q = new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), up);
  gHat.position.copy(up).multiplyScalar(0.06);   /* head origin = top of the skull (tested) */ gHat.quaternion.copy(q); pipeHat.position.copy(up).multiplyScalar(0.42); pipeHat.quaternion.copy(q); GH.userData.up = up; };
const gHead = () => { GH.updateMatrixWorld(true); return GH.localToWorld(v3(0, 0.3, 0.1)); };
const gSnout = () => { GH.updateMatrixWorld(true); return GH.localToWorld(v3(0, 1.0, 0.08)); };
// camera by WORLD angle (0 = from +z, the open side of every set): no more guessing what "ang" means after a character turns
const gcuW = (wa, o = {}) => { const h = gHead(), d = (o.d ?? 4.4) * 1.45; return { cam: h.clone().add(v3(Math.sin(wa) * d, o.h ?? 0.3, Math.cos(wa) * d)).add(camBreath(T.T, 0.012)), look: h.clone().add(v3(0, o.ly ?? -0.75, 0)), fov: o.fov ?? 44, raw: true }; };
const cuW = (av, wa, o = {}) => u => ({ ...cu(av, { ...o, ang: wa - av.rotation.y, d: o.d ?? 5.6, ly: o.ly ?? -0.5, up: o.up ?? 0.06, fov: o.fov ?? 42 })(u), raw: true });
const hide = () => { ALL.forEach(a => a.visible = false); walkers.forEach(w => w.visible = false); gerald.visible = false; [paper, clip, croissant, loafHand, ovenDoor, ...breaths, sneezeDust, hatSmoke, ash, pipeSmoke].forEach(o => o.visible = false); gHat.visible = false; pipeHat.visible = false; };
const crowdLine = (t, cheer = 0) => crowd.forEach((a, i) => { const x = 3.2 + i * 1.9, z = -5.2 + (i % 2) * 0.5; put(a, x, z, -Math.PI / 2 + 0.35 + (i % 3 - 1) * 0.25, 0);
  const hop = cheer ? Math.abs(Math.sin(t * 7 + i)) * 0.25 * cheer : 0; a.position.y = hop; act(a, cheer ? 'laugh' : ['bored', 'stern', 'sleepy', 'angry', 'bored', 'sideeye'][i], cheer ? { armLx: -2.6 * cheer, armRx: -2.6 * cheer } : { armLz: 0.2 + 0.2 * Math.sin(t * 2 + i), headY: Math.sin(t * 0.7 + i) * 0.3 }, 0.6); });
const bakeK = t => E.inOut(clamp((t - vs('breathed') - 0.6) / 2.2));   // dough → golden
const SPK_OF = new Map([[bramble, 'B'], [poppy, 'P'], [prim, 'I']]);
const LA = (av, p) => T.talking(SPK_OF.get(av)) ? { headY: 0.08 * Math.sin(T.T * 1.7) } : lookAt(av, p);   // a speaker looks at the camera side, not away
const free = o => { if (o.parent !== scene) scene.add(o); o.scale.setScalar(1); return o; };
const paperInMouth = () => { free(paper); paper.visible = true; GJ.updateMatrixWorld(true); paper.position.copy(GJ.localToWorld(v3(0, 0.62, 0.02))); paper.quaternion.copy(GH.getWorldQuaternion(new THREE.Quaternion())); paper.rotateX(-Math.PI / 2); paper.rotateZ(0.2); };
const oven3 = (t, y = -0.55, o = {}) => { gAt(OSPOT, OYAW, { y, ...o }); ovenDoor.visible = true; ovenDoor.position.copy(OSPOT).add(v3(Math.sin(OYAW) * 1.7, 1.35 + y * 0.3, Math.cos(OYAW) * 1.7)); ovenDoor.rotation.set(0, OYAW, 0); pipeHat.visible = true;
  pipeSmoke.visible = true; GH.updateMatrixWorld(true); pipeSmoke.position.copy(GH.localToWorld(GH.userData.up.clone().multiplyScalar(0.95))); pipeSmoke.userData.update(t); };
const FLOUR3 = flour[3].position.clone();
const PRIM = [1.2, -0.4, -0.85], BRAM = [3.0, 1.2, -0.45], POP = [4.2, 2.4, -0.6];   // cheated toward the camera (lesson 7)   // oven-scene marks (x, z, rotY)

window.renderAt = function (t) {
  T.begin(t); hide();
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let mood = 'bright', C, inside = true, fill = 0, kin = null, shake = null;
  updateAll(streetLife, t); updateAll(walkers, t); updateAll(insideLife, t); shop.update(t);
  const a2 = vs('hated');
  const outside = [1, 11, 12].includes(sc.id) || (sc.id === 4 && t < vs('line') + 1.55) || (sc.id === 2 && t > a2 + 1.75 && t < a2 + 2.75) || (sc.id === 5 && t > vs('breathed') + 2.6);
  if (outside) { inside = false; mood = sc.id >= 11 ? 'golden' : 'bright'; walkers.forEach(w => w.visible = true); }
  // bakery state
  flour[3].position.copy(FLOUR3); flour[3].scale.setScalar(1.4);
  const k = bakeK(t); dough.material.color.copy(doughCol).lerp(breadCol, k); dough2.material.color.copy(doughCol).lerp(breadCol, k); steam.visible = t > vs('breathed') + 0.6;
  ovenFire.visible = t > vs('breathed') && !(t > vs('oven') - 0.2 && t < vs('stars') + 2); oven.userData.web.visible = t < vs('breathed');
  chimSmoke.children.forEach(p => p.material.color.setHex(t > vs('sign') - 1 ? 0xf0f0f0 : 0x3a3634));
  const charred = t > SNEEZE1 + 0.15, hm = bramble.userData.P.head.userData.hatMat; if (hm) hm.color.setHex(charred ? 0x4a3a30 : 0xf8f6f0);
  const brambleHat = () => { if (charred && t < vs('door') + 1) { hatSmoke.visible = true; hatSmoke.position.copy(T.topP(bramble)).add(v3(0, 0.3, 0)); hatSmoke.userData.update(t); } };
  switch (sc.id) {
    case 1: { // hook: the street, broken bakery (dark smoke), a long line … and a dragon with his application in his teeth
      crowdLine(t); gAt(v3(-3.0, 0, -5.4), 0.9); paperInMouth();
      if (t < 1.9) C = { ...glide(v3(7, 4.2, 5.5), v3(5, 3.6, 3.8), v3(-1, 3.0, -9), v3(-2, 2.8, -7), 50)(t / 1.9), raw: true };
      else C = crashZoom(gcuW(1.75, { d: 4.6, h: 0.6, fov: 50 }), t, vs('hook') + 2.55, 0.22);
      T.S('closed', 'OVEN BROKEN!', v3(0, 3.6, BFRONT + 0.4), 0.3, { dur: 1.5, size: 74, color: '#ff4a3a', rot: -6 });
      break; }
    case 2: { // three things he hates: cold bread (clonk), loud customers (outside), dragons (Gerald squeezes in) — "No."
      const b1 = a2 + 1.75, b2 = a2 + 2.75; put(bramble, KX - 1.4, 1.8, 0.5, 0); put(poppy, KX - 2.9, 2.4, 0.6, 0);
      if (t < b1) { const knock = Math.abs(Math.sin((t - a2) * 9)) * (t > a2 + 0.6 ? 1 : 0); loafHand.visible = true; act(bramble, 'stern', { armRx: -1.2 - knock * 0.35, armLx: -1.0 }, 0.4); grip(bramble, loafHand, { kind: 'fist', hand: 'R', size: 1.3 }); act(poppy, 'flat', LA(poppy, headP(bramble)), 0.4);
        C = cuW(bramble, 0.35, { zoom: 0.15 })((t - a2) / 1.7); fill = 2; T.S('cold', 'CLONK', loafHand.position.clone().add(v3(0, 0.4, 0)), a2 + 0.7, { dur: 0.9, size: 70, rot: 8 }); }
      else if (t < b2) { crowdLine(t); crowd.forEach((c, i) => act(c, i % 2 ? 'angry' : 'laugh', { armRx: -2.2 * Math.abs(Math.sin(t * 5 + i)), headX: -0.2 }, 1.2)); C = { cam: v3(0.6, 2.6, -0.6).add(camBreath(t, 0.02)), look: v3(7, 2.0, -5.2), fov: 50, raw: true };
        T.S('loud', 'BLAH BLAH!', v3(6, 3.4, -5), b1 + 0.1, { dur: 0.9, size: 72, rot: -8 }); }
      else { const inU = E.out(clamp((t - b2) / 1.0)); gAt(DOOR_G.clone().add(v3(2.2 * (1 - inU), 0, 1.0 * (1 - inU))), DYAW, { dist: inU * 3, mode: inU < 1 ? 'walk' : 'stand' }); paperInMouth();
        act(bramble, t > vs('no') - 0.05 ? 'flat' : 'stern', LA(bramble, gHead()), 0.3); act(poppy, 'surprise', LA(poppy, gHead()), 0.4);
        if (t < vs('no') - 0.05) { C = { ...glide(IN(-0.4, 4.0, 9.6), IN(0.0, 4.2, 9.0), IN(3.6, 3.7, 2.8), null, 50)((t - b2) / 1.4), raw: true }; fill = 2; }
        else { C = cuW(bramble, 0.2, { zoom: 0 })(0); fill = 2; } }
      break; }
    case 3: { // "I'm Gerald. Two castles. Professionally." — Bramble reads the CV; Poppy: "Dad, he has experience!"
      gAt(DOOR_G, DYAW, { tilt: t > vs('pro') && t < ve('pro') + 0.3 ? 0.3 : 0 });
      put(bramble, KX - 1.4, 1.8, 0.7, 0); paper.visible = true; grip(bramble, paper, { kind: 'pinch', hand: 'R', size: 1.2 });
      act(bramble, t > vs('pro') ? 'suspicious' : 'stern', { armRx: -1.3, ...(t > vs('gerald') + 2.3 ? LA(bramble, gHead()) : { headX: 0.25 }) }, 0.3);
      put(poppy, KX - 2.9, 2.4, 0.7, 0); act(poppy, t > vs('dad') - 0.1 ? 'beam' : 'surprise', t > vs('dad') ? { armLz: -2.5, armRz: 2.5 } : LA(poppy, gHead()), 1);
      if (t < vs('pro') - 0.1) { C = gcuW(0.1, { d: 4.6, fov: 44 }); fill = 3; T.S('castles', '2 CASTLES 🔥', null, vs('gerald') + 2.4, { x: 540, y: 520, dur: 1.4, size: 84, color: '#ffd24a' }); }
      else if (t < vs('dad') - 0.1) { C = gcuW(0.35, { d: 3.6, fov: 38, h: 0.5 }); fill = 3; T.S('pro', '*PROFESSIONALLY*', null, vs('pro') + 0.2, { x: 540, y: 520, dur: 1.3, size: 70, rot: -4 }); }
      else { C = cuW(poppy, 0.4, { d: 5.4, ly: -0.7, zoom: 0.25 })((t - vs('dad')) / 1.0); fill = 3; }
      break; }
    case 4: { // the line is out the door + the oven is stone cold → "One day. ONE."
      const a = vs('line');
      if (t < a + 1.55) { crowdLine(t); C = { ...glide(v3(0.4, 2.6, -0.4), v3(3.2, 3.2, 0.6), v3(6, 2.0, -5.2), v3(13, 2.0, -5.2), 48)((t - a) / 1.55), raw: true }; }
      else if (t < vs('oneday') - 0.1) { C = { cam: IN(-3.4, 1.9, -0.4).add(camBreath(t, 0.01)), look: IN(-5.0, 1.3, -3.4), fov: 42, raw: true }; T.S('cold2', 'STONE COLD ❄', IN(-5.0, 2.8, -3.4), a + 1.7, { dur: 1.1, size: 70, color: '#9ad8ff' }); }
      else { put(bramble, KX - 1.4, 1.8, 0.5, 0); const up = E.out(clamp((t - vs('oneday') - 0.05) / 0.25)); act(bramble, 'angry', { armRx: -2.5 * up, armRz: 0.7 * up, ...LA(bramble, gHead()) }, 0.5); gAt(DOOR_G, DYAW);
        put(poppy, KX - 2.9, 2.4, 0.6, 0); act(poppy, 'beam', {}, 0.5);
        C = cuW(bramble, 0.15, { d: 6.4, ly: -0.3, zoom: 0.2 })((t - vs('oneday')) / 1.4); fill = 2; T.S('one', '1 DAY', null, vs('oneday') + 0.75, { x: 800, y: 330, dur: 0.9, size: 96, color: '#ff4a3a' }); }
      break; }
    case 5: { // Gerald breathes on the dough → golden bread in 4 seconds; outside: a customer bites and cheers
      const a = vs('breathed'); gHat.visible = true;
      if (t < a + 2.6) { gAt(GSPOT, GYAW, { jaw: t > a + 0.5 && t < a + 2.1 ? -0.5 : -0.05 }); put(bramble, KX - 1.4, 1.8, 0.6, 0); act(bramble, k > 0.6 ? 'surprise' : 'stern', LA(bramble, dough.position), 0.4);
        put(poppy, KX - 2.9, 2.4, 0.7, 0); act(poppy, k > 0.6 ? 'beam' : 'surprise', LA(poppy, dough.position), 0.6);
        if (t > a + 0.5 && t < a + 2.1) { const s0 = gSnout(); breaths.forEach((f, i) => { f.visible = true; f.position.copy(s0).lerp(dough.position, 0.3 + i * 0.33); f.position.y -= 0.35; f.userData.update(t + i * 0.37); }); }
        C = { ...glide(IN(1.6, 3.2, 6.6), IN(1.3, 2.9, 5.6), IN(1.2, 1.9, 0.0), IN(1.0, 1.7, 0.3), 46)((t - a) / 2.6), raw: true }; fill = 2;
        T.S('timer', '0:0' + Math.min(4, Math.max(1, Math.ceil((t - a - 0.5) / 0.4))), null, a + 0.6, { x: 860, y: 300, dur: 2.0, size: 80, color: '#ffd24a', rot: 0 }); }
      else { crowdLine(t, 1); const c0 = crowd[0]; loafHand.visible = true; grip(c0, loafHand, { kind: 'up', size: 1.2 }); C = { cam: v3(0.8, 2.6, -1.0).add(camBreath(t, 0.02)), look: v3(5.5, 2.1, -5.0), fov: 46, raw: true };
        T.S('yum', 'MMMM!', v3(3.6, 3.6, -5), a + 2.7, { dur: 0.9, size: 80, rot: 6 }); }
      break; }
    case 6: { // flour allergy: "Ah... ah..." → SNEEZE → Bramble's hat is charred → "My hat."
      const a = vs('allergic'); gHat.visible = true; const wind = clamp((t - vs('ah1')) / 1.2), snz = t > SNEEZE1;
      gAt(GSPOT, GYAW, { lift: snz ? -0.25 * Math.exp(-(t - SNEEZE1) * 4) : wind * 0.35, jaw: snz && t < SNEEZE1 + 0.4 ? -0.55 : t > vs('ah1') ? -0.25 : undefined });
      put(bramble, KX - 1.4, 1.8, 0.5, 0); act(bramble, charred ? 'flat' : t > vs('ah1') ? 'worried' : 'stern', { ...LA(bramble, gHead()), ...flinch(t, SNEEZE1 + 0.05, 1.4) }, 0.3); brambleHat();
      put(poppy, KX - 2.9, 2.4, 0.7, 0); act(poppy, snz ? 'surprise' : 'worried', { ...LA(poppy, gHead()), ...flinch(t, SNEEZE1 + 0.05) }, 0.5);
      sneezeDust.visible = t > a + 1.2 && t < SNEEZE1 + 0.3; sneezeDust.position.copy(gSnout()); sneezeDust.userData.update(t);
      boom1.position.copy(gSnout()).lerp(T.topP(bramble), 0.7); boom1.userData.update(t);
      if (t < vs('ah1') - 0.1) { C = { ...glide(IN(4.0, 2.8, 6.2), IN(4.6, 3.6, 5.6), IN(6.6, 1.2, -1.4), IN(2.4, 3.6, -0.2), 46)((t - a) / 2.9), raw: true }; fill = 2; T.S('flour', 'FLOUR 🤧', IN(6.6, 2.6, -1.4), a + 1.6, { dur: 1.2, size: 70, color: '#ff4a3a' }); }
      else if (t < SNEEZE1) { C = gcuW(0.25, { d: 4.4 - wind * 0.9, fov: 42 }); fill = 3; }
      else if (t < vs('hat') - 0.05) { C = { cam: IN(0.8, 3.2, 7.4).add(camBreath(t, 0.03)), look: IN(0.4, 2.3, 0.8), fov: 54, raw: true }; shake = v3(Math.sin(t * 60), Math.cos(t * 53), 0).multiplyScalar(0.08 * Math.exp(-(t - SNEEZE1) * 5)); fill = 2; }
      else { C = cuW(bramble, 0.25, { d: 6.4, ly: -0.25, zoom: 0 })(0); fill = 2; T.S('hat', 'R.I.P. HAT', null, vs('hat') + 0.5, { x: 540, y: 470, dur: 1.2, size: 64, rot: -5 }); }
      break; }
    case 7: { // the door opens: Inspector Prim (dutch angle, slow push) — Poppy: "Hide him!"
      const a = vs('door'), enter = E.out(clamp((t - a) / 1.4)); put(prim, KX + 6.4 - enter * 1.8, 4.8 - enter * 1.4, -1.0, 0); act(prim, 'stern', { ...walk(enter * 4, 0.8), armLx: -1.2 }, 0.3);
      clip.visible = true; grip(prim, clip, { kind: 'palm', hand: 'L', size: 1.3 });
      put(poppy, KX - 2.9, 2.4, 0.7, 0); act(poppy, 'scared', { ...LA(poppy, headP(prim)), ...shiver(t) }, 0.6); gAt(GSPOT, GYAW); gHat.visible = true;
      put(bramble, KX - 1.4, 1.8, 0.6, 0); act(bramble, 'worried', LA(bramble, headP(prim)), 0.3); brambleHat();
      if (t < vs('hide') - 0.1) { C = dutch({ ...push(IN(1.4, 2.0, 8.6), IN(4.6, 2.4, 3.4), 40, 0.12)((t - a) / 4), raw: true }, -0.12); fill = 2; T.S('crumb', '1 CRUMB = CLOSED', null, a + 2.6, { x: 540, y: 520, dur: 1.5, size: 66, color: '#ff4a3a', rot: -4 }); }
      else { C = cuW(poppy, 0.4, { d: 5.0, ly: -0.7, zoom: 0.3 })((t - vs('hide')) / 0.6); fill = 3; }
      break; }
    case 8: { // "So Gerald became... an oven." — "This oven is breathing." — "It's a very modern oven."
      const a = vs('oven'); const br = Math.sin(t * 3.2) * 0.07; oven3(t, -0.55 + br, { jaw: -0.02 });
      put(prim, KX + PRIM[0], PRIM[1], PRIM[2], 0); act(prim, 'suspicious', { ...LA(prim, gHead()), armLx: -1.2 }, 0.3); clip.visible = true; grip(prim, clip, { kind: 'palm', hand: 'L', size: 1.3 });
      put(bramble, KX + BRAM[0], BRAM[1], BRAM[2], 0); act(bramble, t > vs('modern') ? 'grin' : 'worried', { ...LA(bramble, headP(prim)), armRz: t > vs('modern') ? 0.5 : 0 }, 0.3); brambleHat();
      put(poppy, KX + POP[0], POP[1], POP[2], 0); act(poppy, 'worried', LA(poppy, headP(prim)), 0.4);
      if (t < vs('breathing') - 0.1) { C = { ...glide(IN(-0.6, 3.4, 7.0), IN(-1.0, 3.0, 5.8), IN(-1.0, 1.9, -1.6), IN(-1.6, 2.1, -2.2), 48)((t - a) / 2.8), raw: true }; fill = 2; }
      else if (t < vs('modern') - 0.1) { C = cuW(prim, -0.55, { zoom: 0.2 })((t - vs('breathing')) / 1.6); fill = 2; }
      else { C = cuW(bramble, -0.05, { d: 6.2, ly: -0.3, zoom: 0.15 })((t - vs('modern')) / 2); fill = 2; T.S('modern', 'OVEN 3000™', OSPOT.clone().add(v3(0.8, 3.6, 1.0)), vs('modern') + 0.6, { dur: 1.4, size: 60, color: '#ffd24a' }); }
      break; }
    case 9: { // Prim taps the flour sack … "Ah… ah…" — everyone freezes (slow push, silence)
      const a = vs('tapped'), wind = clamp((t - vs('ah2')) / 1.2); oven3(t, -0.55, { lift: wind * 0.35, jaw: t > vs('ah2') ? -0.3 : -0.02 });
      const tap = t > a + 0.3 && t < a + 0.9; put(prim, KX + PRIM[0], PRIM[1], 0.35, 0); act(prim, 'suspicious', { ...LA(prim, IN(1.9, 0.9, 0.9)), armRx: tap ? -1.0 - 0.3 * Math.sin((t - a) * 20) : -0.3, armLx: -1.2 }, 0.3); clip.visible = true; grip(prim, clip, { kind: 'palm', hand: 'L', size: 1.3 });
      flour[3].position.copy(IN(1.9, 0, 0.9)); flour[3].scale.setScalar(1.3);
      sneezeDust.visible = t > a + 0.5; sneezeDust.position.copy(t < vs('ah2') ? IN(1.9, 1.3, 0.9) : gSnout()); sneezeDust.userData.update(t);
      put(bramble, KX + BRAM[0], BRAM[1], BRAM[2], 0); act(bramble, 'scared', LA(bramble, gHead()), 0.1); brambleHat(); put(poppy, KX + POP[0], POP[1], POP[2], 0); act(poppy, 'scared', LA(poppy, gHead()), 0.1);
      if (t < vs('ah2') - 0.1) { C = { cam: IN(0.2, 2.5, 5.4).add(camBreath(t, 0.01)), look: IN(1.5, 1.6, 0.0), fov: 46, raw: true }; fill = 2; T.S('tap', 'tap tap', IN(1.9, 2.2, 0.9), a + 0.35, { dur: 0.9, size: 60 }); }
      else { C = gcuW(0.0, { d: 4.6 - wind * 1.1, fov: 40, h: 0.9 }); fill = 3; }
      break; }
    case 10: { // SNEEZE #2: clipboard gone … a perfect croissant in her hand → "Five stars. Hire him."
      const a = vs('gone'), snz = t - SNEEZE2; oven3(t, -0.55, { lift: snz < 0.6 && snz > 0 ? -0.2 : 0, jaw: snz < 0.5 ? -0.55 : -0.05 });
      boom2.position.copy(gSnout()).lerp(headP(prim), 0.55); boom2.userData.update(t);
      put(prim, KX + PRIM[0], PRIM[1], PRIM[2] + (t > vs('stars') - 0.3 ? 1.2 : 0), 0); const bite = t > vs('stars') - 0.6 && t < vs('stars') - 0.15;
      act(prim, t > vs('stars') - 0.2 ? 'beam' : snz < 0.4 ? 'surprise' : 'flat', { ...flinch(t, SNEEZE2 + 0.05, 1.5), armRx: -1.5 - (bite ? 0.5 : 0) }, 0.3);
      if (snz < 0.25) { clip.visible = true; grip(prim, clip, { kind: 'palm', hand: 'L', size: 1.3 }); } else { croissant.visible = true; grip(prim, croissant, { kind: 'palm', hand: 'R', size: 0.9 }); ash.visible = snz < 3; ash.position.copy(headP(prim)).add(v3(0, -1.0, 0.3)); ash.userData.update(t); }
      put(bramble, KX + BRAM[0], BRAM[1], BRAM[2], 0); act(bramble, t > vs('stars') + 0.8 ? 'beam' : 'scared', LA(bramble, headP(prim)), 0.3); brambleHat(); put(poppy, KX + POP[0], POP[1], POP[2], 0); act(poppy, t > vs('stars') + 0.8 ? 'laugh' : 'scared', LA(poppy, headP(prim)), 0.5);
      if (t < a + 1.6) { C = { cam: IN(0.2, 3.4, 7.6).add(camBreath(t, 0.02)), look: IN(-0.6, 2.0, -1.2), fov: 50, raw: true }; shake = v3(Math.sin(t * 60), Math.cos(t * 53), 0).multiplyScalar(0.1 * Math.exp(-Math.max(0, snz) * 4)); fill = 2; T.S('gone', '*poof*', null, SNEEZE2 + 0.5, { x: 540, y: 520, dur: 1.0, size: 80 }); }
      else if (t < vs('stars') - 0.1) { C = cuW(prim, -0.5, { d: 5.0, ly: -0.8, zoom: 0.2 })((t - a - 1.6) / 2); fill = 3; }
      else { C = cuW(prim, -0.3, { d: 5.0, ly: -0.6, zoom: 0.25 })((t - vs('stars')) / 1.5); fill = 3; T.S('stars', '★★★★★', null, vs('stars') + 0.1, { x: 540, y: 470, dur: 1.8, size: 96, color: '#ffd24a', rot: 0 }); }
      break; }
    case 11: { // golden afternoon: happy line, white chimney smoke, Gerald in a chef's hat at the door, Bramble (charred hat) proud
      crowdLine(t, 0.4); gAt(v3(-2.8, 0, BFRONT + 2.2), 1.2); gHat.visible = true; free(loafHand); loafHand.visible = true; GJ.updateMatrixWorld(true); loafHand.position.copy(GJ.localToWorld(v3(0, 0.6, 0.05))); loafHand.rotation.set(0, 1.2, 0); loafHand.scale.setScalar(1.6);
      put(bramble, 1.4, BFRONT + 2.6, -0.3, 0); act(bramble, t > vs('stay') ? 'grin' : 'smug', { armLx: -1.2, armLz: 0.9, armRx: -1.2, armRz: -0.9, ...LA(bramble, gHead()) }, 0.3);
      put(poppy, 0.0, BFRONT + 3.6, 0.1, 0); act(poppy, 'laugh', { armLx: -2.4, armRx: -2.4 }, 0.8);
      if (t < vs('stay') - 0.1) C = { ...glide(v3(8, 8.5, 13), v3(3.5, 4.2, 10.5), v3(0, 3.8, -14), v3(-0.6, 2.6, BFRONT + 1.8), 50)((t - sc.start) / (vs('stay') - sc.start)), raw: true };
      else if (t < vs('stay') + 1.25) C = cuW(bramble, 0.1, { d: 6.4, ly: -0.3, zoom: 0.15 })((t - vs('stay')) / 1.6);
      else C = { ...glide(v3(1.2, 5.2, BFRONT + 17), v3(0, 4.6, BFRONT + 15), v3(-0.4, 3.4, BFRONT), null, 50, 'out')((t - vs('stay') - 1.25) / (vs('question') - 0.2 - vs('stay') - 1.25)), raw: true };   /* slow drift: no frozen frames under the sign */
      break; }
    case 12: { // the new sign + question
      crowdLine(t, 0.2); gAt(v3(-2.8, 0, BFRONT + 2.2), 1.2); gHat.visible = true; put(bramble, 1.4, BFRONT + 2.6, -0.3, 0); act(bramble, 'grin', {}, 0.3);
      put(poppy, 0.0, BFRONT + 3.6, 0.1, 0); act(poppy, 'beam', {}, 0.5);
      C = { ...push(v3(0, 4.6, BFRONT + 15), v3(-0.4, 3.4, BFRONT), 50, 0.1)((t - sc.start) / 4), raw: true };
      kin = ['Would', 'YOU', 'hire', 'a', 'dragon?']; break; }
  }
  // the new sign as a 2D card (lesson 14: readable text = HTML overlay)
  const card = document.getElementById('helpCard'); const cardOn = t > vs('stay') + 1.3; card.style.opacity = cardOn ? 1 : 0; card.style.transform = `translate(-50%, 0) rotate(-3deg) scale(${cardOn ? 1 + 0.25 * Math.exp(-(t - vs('stay') - 1.3) * 10) : 1})`;
  const r = T.finish(t, C, { mood, inside, night: 0, camFill: fill, kin, kinT0: vs('question'), HL, shake, kinColors: ['#fff', '#ffd24a', '#fff', '#fff', '#ff7a2a'] }); cut.update(t); return r;
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
