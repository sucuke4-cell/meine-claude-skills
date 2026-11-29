// "In This World, a Tower Has No Door…" — spark: Rapunzel (Grimm, public domain); story, names + twist are ours.
// Meadow with the doorless tower (x 0, z -10), a river (z 8), the village of Fernlow (x 24) and the hill (x -26). Tower room interior at x 2400.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, boat, canvasTex } from '../../shared/world_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, camBreath } from '../../shared/motion_kit.js';
import { birds, windSway, motes, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style } = stage;
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(14, 900, 110, 7); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e8f0, 120, 700);
let seed = 3; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// ================= MEADOW, RIVER, HILL =================
const grass = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), mat(0x5aa040, { roughness: 1 })); grass.rotation.x = -Math.PI / 2; grass.receiveShadow = true; grass.userData.noBlock = true; scene.add(grass);
const river = new THREE.Mesh(new THREE.PlaneGeometry(400, 5), mat(0x3a8ac8, { roughness: 0.65, metalness: 0.0 })); river.rotation.x = -Math.PI / 2; river.position.set(0, 0.03, 9); river.userData.noBlock = true; river.name = 'ok:river'; scene.add(river);
const hill = new THREE.Mesh(new THREE.SphereGeometry(16, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), mat(0x6ab04a, { roughness: 1 })); hill.scale.y = 0.42; hill.position.set(-30, -0.2, 4); hill.receiveShadow = true; scene.add(hill);
const HILLTOP = v3(-30, 6.5, 4);
scene.add(grassTufts(700, { x0: -14, x1: 14, z0: -6, z1: 6 }, { flowers: 0.4, keepOut: (x, z) => Math.hypot(x, z + 10) < 3.4, seed: 6 }));
// trees with old flood marks (blue stripes high up the trunk)
const markTex = canvasTex(64, 256, (g, w, h) => { g.fillStyle = '#6a4a2a'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(0,0,0,0.2)'; for (let i = 0; i < 20; i++) g.fillRect((i * 13) % w, 0, 2, h); g.fillStyle = '#3a7ac8'; g.fillRect(0, 70, w, 10); g.fillRect(0, 96, w, 6); });
const marked = [[7, 2], [10, 5], [-8, 3]].map(([x, z], i) => { const g = new THREE.Group(); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.45, 6, 10), new THREE.MeshStandardMaterial({ map: markTex, roughness: 0.9 })); tr.position.y = 3; g.add(tr);
  const top = new THREE.Mesh(new THREE.IcosahedronGeometry(2.4, 0), mat(0x3a8a3a, { flatShading: true })); top.position.y = 7; g.add(top); g.position.set(x, 0, z); g.traverse(o => o.castShadow = true); scene.add(g); return g; });
const trees = [[-16, -14], [16, -16], [-20, -2], [20, 0], [-12, 16], [14, 18]].map(([x, z], i) => { const t = treeRound(i + 41, 1.2); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
// village (x 24..40)
const houses = []; for (let i = 0; i < 6; i++) { const b = building({ w: 4, h: 3.6, d: 4, wallColor: [0xe8d8b0, 0xd8b0a0, 0xb0c8d8][i % 3], roofColor: [0x8a3a2a, 0x3a5a8a, 0x5a4a3a][i % 3], roofKind: 'hip', wall: 'plaster', windowRows: 1, windowCols: 1, lit: 0.6, chimney: i % 2 === 0, seed: 60 + i }); b.scale.setScalar(1.2); b.position.set(26 + (i % 3) * 6.5, 0, -6 + Math.floor(i / 3) * 9); b.rotation.y = -Math.PI / 2 + 0.2; scene.add(b); houses.push(b); }

// ================= THE TOWER =================
const TZ = -10, TR = 2.6, TH = 20, WIN_Y = 17.2;
const stoneTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#c8bca8'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 24) for (let x = (y / 24) % 2 ? -20 : 0; x < w; x += 40) { g.strokeStyle = 'rgba(80,60,40,0.35)'; g.lineWidth = 2; g.strokeRect(x, y, 40, 24); } });
stoneTex.wrapS = stoneTex.wrapT = THREE.RepeatWrapping; stoneTex.repeat.set(4, 6);
const tower = new THREE.Group(); scene.add(tower); tower.position.set(0, 0, TZ);
{ const body = new THREE.Mesh(new THREE.CylinderGeometry(TR, TR * 1.08, TH, 28), new THREE.MeshStandardMaterial({ map: stoneTex, roughness: 0.9 })); body.position.y = TH / 2; body.castShadow = body.receiveShadow = true; tower.add(body);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(TR * 1.35, 6, 28), mat(0x5a3a8a, { roughness: 0.7 })); roof.position.y = TH + 3; roof.castShadow = true; tower.add(roof);
  const ledge = new THREE.Mesh(new THREE.CylinderGeometry(TR * 1.12, TR * 1.12, 0.4, 28), mat(0xa89c88)); ledge.position.y = TH - 0.2; tower.add(ledge);
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 2.0), new THREE.MeshBasicMaterial({ color: 0x1a120c })); hole.position.set(0, WIN_Y + 0.4, TR + 0.02); hole.name = 'ok:window'; tower.add(hole);
  const sill = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.18, 0.5), mat(0xa89c88)); sill.position.set(0, WIN_Y - 0.65, TR + 0.15); tower.add(sill);
  const arch = new THREE.Mesh(new THREE.TorusGeometry(0.85, 0.12, 8, 20, Math.PI), mat(0xa89c88)); arch.position.set(0, WIN_Y + 1.35, TR + 0.05); tower.add(arch);
  const flood = new THREE.Mesh(new THREE.CylinderGeometry(TR * 1.09, TR * 1.09, 0.25, 28, 1, true), mat(0x3a7ac8)); flood.position.y = 3.4; flood.name = 'ok:floodmark'; tower.add(flood); }
// the braid hanging from the window (tube along the wall), golden with criss-cross texture
const braidTex = canvasTex(64, 128, (g, w, h) => { g.fillStyle = '#e8b840'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b8862a'; g.lineWidth = 6; for (let y = -64; y < h + 64; y += 22) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + 22); g.stroke(); g.beginPath(); g.moveTo(w, y); g.lineTo(0, y + 22); g.stroke(); } });
braidTex.wrapS = braidTex.wrapT = THREE.RepeatWrapping; braidTex.repeat.set(1, 40);
const braidM = new THREE.MeshStandardMaterial({ map: braidTex, roughness: 0.55 });
const BRAID_TOP = v3(0, WIN_Y - 0.6, TZ + TR + 0.35);
const braid = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.11, 1, 10), braidM); braid.geometry.translate(0, -0.5, 0); braid.position.copy(BRAID_TOP); braid.castShadow = true; scene.add(braid);
const setBraid = L => { braid.visible = L > 0.05; braid.scale.set(1, Math.max(0.01, L), 1); braidTex.repeat.set(1, Math.max(1, L * 2.4)); };
// interior (x 2400): round stone room, window facing +z, bed, books
const RX = 2400;
const roomM = new THREE.MeshStandardMaterial({ map: stoneTex, roughness: 0.9, side: THREE.BackSide });
const room = new THREE.Mesh(new THREE.CylinderGeometry(4.2, 4.2, 4.6, 28, 1, true), roomM); room.position.set(RX, 2.3, 0); room.userData.noBlock = true; scene.add(room);
const floor = new THREE.Mesh(new THREE.CircleGeometry(4.2, 28), mat(0x8a5a32, { roughness: 0.8 })); floor.rotation.x = -Math.PI / 2; floor.position.set(RX, 0.01, 0); floor.userData.noBlock = true; scene.add(floor);
const ceil = new THREE.Mesh(new THREE.CircleGeometry(4.2, 28), mat(0x5a3a8a)); ceil.rotation.x = Math.PI / 2; ceil.position.set(RX, 4.6, 0); ceil.userData.noBlock = true; scene.add(ceil);
const winIn = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 2.1), new THREE.MeshBasicMaterial({ color: 0xbfe0ff })); winIn.position.set(RX, 2.2, 4.12); winIn.rotation.y = Math.PI; winIn.name = 'ok:winin'; scene.add(winIn);
const bed = new THREE.Group(); { const b = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.5, 2.6), mat(0x7a4a2a)); b.position.y = 0.25; bed.add(b); const m = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.2, 2.5), mat(0xe8a0c0)); m.position.y = 0.6; bed.add(m); } bed.position.set(RX - 2.4, 0, -1.4); scene.add(bed);
const books = new THREE.Group(); for (let i = 0; i < 14; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.5 + (i % 3) * 0.08, 0.36), mat([0xd83a3a, 0x3a8ad8, 0xf2c230, 0x3aa86a][i % 4])); b.position.set(i * 0.14, 0.27, 0); books.add(b); } books.position.set(RX + 1.2, 0, -3.6); scene.add(books);
const coil = new THREE.Mesh(new THREE.TorusGeometry(0.7, 0.16, 8, 24), braidM); coil.rotation.x = -Math.PI / 2; coil.position.set(RX + 0.9, 0.16, 1.4); scene.add(coil); // braid coiled on the floor
const inMotes = motes(50, { x0: RX - 3, x1: RX + 3, y0: 0.4, y1: 4, z0: -3, z1: 3 }, 0xfff0d0, 0.03, 4); scene.add(inMotes);

// ================= FLOOD =================
const flood = new THREE.Mesh(new THREE.PlaneGeometry(400, 400, 60, 60), new THREE.MeshStandardMaterial({ color: 0x4a7a9a, roughness: 0.65, flatShading: true, transparent: true, opacity: 0.92 })); flood.rotation.x = -Math.PI / 2; flood.userData.noBlock = true; scene.add(flood);
const fBase = flood.geometry.attributes.position.array.slice();
const floodWave = t => { const p = flood.geometry.attributes.position.array; for (let i = 0; i < p.length; i += 3) p[i + 2] = Math.sin(fBase[i] * 0.2 + t * 1.6) * 0.15 + Math.sin(fBase[i + 1] * 0.17 - t * 1.2) * 0.12; flood.geometry.attributes.position.needsUpdate = true; };
const rowboat = boat(0xc86a2a); rowboat.children.slice(2).forEach(c => c.visible = false); rowboat.scale.setScalar(1.6); scene.add(rowboat);
const oars = [-1, 1].map(s => { const o = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 2.2, 6), mat(0x8a5a32)); o.rotation.z = s * 1.1; o.position.set(s * 0.9, 0.9, 0); rowboat.add(o); return o; });
// boat building props (planks + hammer) for the montage
const planks = new THREE.Group(); for (let i = 0; i < 5; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.06, 2.6), mat(0xb8864a)); p.position.set(i * 0.34 - 0.7, 0.03 + (i % 2) * 0.06, 0); p.rotation.y = (i - 2) * 0.05; planks.add(p); } planks.position.set(3.2, 0, 2.0); scene.add(planks);
const sparkle = motes(40, { x0: -1.2, x1: 1.2, y0: 0.2, y1: 3, z0: -1, z1: 1 }, 0xffe890, 0.05, 6); scene.add(sparkle);
const life = [birds(9, v3(0, 30, -10), 26, 5), ...trees];

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x3a2a1a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const lyra = mk({ seed: 1, scale: 0.46, skin: 0xf2d2b4, shirt: 'tee', color: 0x8ac8e8, sleeve: 0x8ac8e8, stripe: 0xffffff, pants: 0x6a4a8a, shoes: 0xf2d2b4, sole: 0xf2d2b4, hair: { style: 'long', color: 0xe8b840 }, face: { lashes: true, freckles: true } });
const lyraBoots = mk({ seed: 1, scale: 0.46, skin: 0xf2d2b4, shirt: 'jacket', color: 0x2a8a6a, sleeve: 0x2a8a6a, pants: 0x6a4a8a, boots: true, shoes: 0x5a3a1a, hair: { style: 'long', color: 0xe8b840 }, scarf: 0xf2c230, face: { lashes: true, freckles: true } }); // "ready" outfit = second avatar
const wren = mk({ seed: 2, scale: 0.54, skin: 0xe0ac69, shirt: 'coat', color: 0x5a3a5a, sleeve: 0x5a3a5a, pants: 0x3a2a3a, hair: { style: 'bun', color: 0xe8e8e8 }, scarf: 0x8a6ac8, glasses: 'round', face: { lashes: true } });
const VILL = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69, 0.56], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524, 0.58], [0x6a8a5a, 'tee', 'curly', 0x2a1a10, 0xc68642, 0.42], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4, 0.56], [0xd8a040, 'tee', 'bun', 0x2a1a10, 0xe0ac69, 0.42]]
  .map(([c, sh, hs, hc, sk, sc], i) => mk({ seed: 40 + i, scale: sc, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x4a4a5a][i % 2], hair: { style: hs, color: hc } }));
// the long ponytail on Lyra (her braid, coiled behind; hidden after she uses it)
const tailB = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 2.4, 10), braidM); tailB.position.set(0, -0.9, -0.75); lyra.userData.P.head.add(tailB); tailB.scale.setScalar(0.001); // the ponytail hair already reads as her braid
const ALL = [lyra, lyraBoots, wren, ...VILL];
const T = storyTools(stage, TL, { L: [lyra, lyraBoots], W: [wren] }); const { put, act, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /ground|flood|water/i.test(w) ? '#8ad0ff' : /free|ready/i.test(w) ? '#ffd24a' : /door/i.test(w) ? '#ff8a5a' : null;
const WIN_STAND = v3(0, WIN_Y - 0.55, TZ + TR + 0.12); // Lyra standing in the window (feet)

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); setBraid(0); flood.visible = false; rowboat.visible = false; planks.visible = false; sparkle.visible = false; tailB.visible = true; coil.visible = true;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', inside = false, night = 0, kin = null, sky2 = [0x5aa8f0, 0xfff0dc], fog = 0xd8e8f0, L = life;
  const atWindow = (a, ry = 0) => put(a, WIN_STAND.x, WIN_STAND.z, ry, WIN_STAND.y);
  switch (sc.id) {
    case 1: { mood = 'golden'; sky2 = [0xff9a6e, 0xffe0b0]; atWindow(lyra); T.act(lyra, 'sad', { armLx: -0.8, armRx: -0.8, headX: 0.3 }, 0.4);
      C = shots(t, 0, [[1.9, glide(v3(0, 3, TZ + 30), v3(0, 6, TZ + 22), v3(0, 8, TZ), v3(0, 16, TZ), 50)], [99, push(v3(1.2, WIN_Y + 0.4, TZ + 9), v3(0, WIN_Y - 0.2, TZ + TR), 46, 0.18)]]); break; }
    case 2: { atWindow(lyra); T.act(lyra, 'smile', { armLx: -1.2, armRx: -1.2 }, 0.8); tailB.visible = false; const drop = clamp((t - sc.start - 0.2) / 1.2); setBraid(E.outBack(drop) * (BRAID_TOP.y - 0.2));
      const climb = clamp((t - vs('braid') - 1.0) / 2.4); put(wren, 0, TZ + TR + 0.75, Math.PI, lerp(0, 8, climb)); T.act(wren, t > vs('rope') ? 'grin' : 'determined', { armLz: 2.8 + Math.sin(t * 8) * 0.25, armRz: -2.8 - Math.sin(t * 8) * 0.25, legL: Math.sin(t * 8) * 0.5, legR: -Math.sin(t * 8) * 0.5 }, 0.8);
      if (t < vs('braid') + 1.0) { put(wren, 0.8, TZ + TR + 2.2, Math.PI); T.act(wren, 'grin', mixPose({}, { armLz: 2.6, armRz: -0.4 }, gestureW(t, vs('braid') + 0.1, 0.8)), 1); }
      S('30m', '30 m', null, vs('braid') + 1.2, { x: 540, y: 330, size: 96, color: '#ffd24a', banner: true, dur: 1.0 });
      if (t > vs('rope')) { put(wren, 0, TZ + TR + 0.95, 0, 8); T.act(wren, 'grin', { armLz: 2.8, armRz: -0.3 }, 1); }
      C = shots(t, sc.start, [[vs('braid') + 1.0, glide(v3(3, WIN_Y + 2, TZ + 6), v3(3.4, 6, TZ + 8), v3(0, WIN_Y - 2, TZ + TR), v3(0, 2, TZ + TR), 50)], [vs('rope'), glide(v3(4.5, 2.5, TZ + 9), v3(4.6, 5, TZ + 9.6), v3(0, 3, TZ + TR), v3(0, 7, TZ + TR), 52)], [99, cu(wren, { ang: 0.0, d: 5.0, zoom: 0.15, ly: 0 })]]);
      break; }
    case 3: { inside = true; mood = 'golden'; L = [inMotes]; put(lyra, RX + 0.2, 2.6, Math.PI - 0.2); put(wren, RX - 0.9, 0.6, 0.6);
      T.act(lyra, t < vs('safe') ? 'sad' : 'worried', t < vs('safe') ? mixPose({}, { armLz: 0.8, armRz: -0.8 }, gestureW(t, vs('why'), 1.2)) : { headY: 0.3 }, 0.8); T.act(wren, t < vs('safe') ? 'worried' : 'stern', { armRx: -0.6 }, 0.8);
      C = shots(t, sc.start, [[vs('safe'), cu(lyra, { ang: 0.1, d: 5.0, zoom: 0.18 })], [99, cu(wren, { ang: 0.1, d: 5.6, zoom: 0.18 })]]); break; }
    case 4: { night = 0; mood = 'night'; sky2 = [0x0a1430, 0x2a3a6a]; fog = 0x1a2440; tailB.visible = false; setBraid(BRAID_TOP.y - 0.2); const down = clamp((t - vs('night') - 1.4) / 2.2);
      const y = lerp(WIN_Y - 1.6, 0, E.inOut(down)); put(lyra, 0, TZ + TR + 0.75, Math.PI, y); T.act(lyra, down < 1 ? 'determined' : 'surprise', down < 1 ? { armLz: 2.8 + Math.sin(t * 9) * 0.25, armRz: -2.8 - Math.sin(t * 9) * 0.25, legL: Math.sin(t * 9) * 0.5, legR: -Math.sin(t * 9) * 0.5 } : {}, 1);
      C = shots(t, sc.start, [[vs('night') + 1.4, objCam(BRAID_TOP.clone(), 0.5, 7.5, 0.4, 46, 0.12, -0.8)], [99, () => ({ cam: v3(3.5, Math.max(2.4, y + 0.6), TZ + TR + 6).add(camBreath(t, 0.03)), look: v3(0, y + 1.2, TZ + TR), fov: 50 })]]); break; }
    case 5: { mood = 'bright'; const w = travel(t, sc.start, 2.2, 5); put(lyra, 4 + w * 0.6, 2 - w * 0.2, 0.9); const look = t > vs('grass') + 2.9;
      T.act(lyra, look ? 'scared' : 'beam', look ? { headX: -0.6 } : w < 4.8 ? walk(w * 2, 2.4 * lyra.scale.x) : { armLz: 1.2, armRz: -1.2 }, 1);
      C = shots(t, sc.start, [[vs('grass') + 1.4, glide(v3(4, 0.5, 6), v3(5.5, 0.6, 6.4), v3(5, 0.3, 1), v3(6.5, 0.4, 1), 50)], [vs('grass') + 2.9, glide(v3(0, 2, 14), v3(2, 2.4, 14), v3(6, 1, 8), null, 52)], [vs('grass') + 3.8, cu(lyra, { ang: 0.2, d: 5.0, zoom: 0.15 })], [99, () => ({ cam: v3(6.2, 0.8, 4.2), look: v3(7, 4.2, 2), fov: 54 })]]);
      if (look) S('marks', 'WATER LINE?', v3(7, 5.0, 2.3), vs('grass') + 3.8, { size: 70, color: '#8ad0ff', dur: 1.4 }); break; }
    case 6: { put(lyra, 7.6, 3.6, -1.5); put(wren, 5.4, 3.4, 1.4); T.act(lyra, t < vs('notin') ? 'surprise' : 'sad', { armLx: -0.4 }, 0.8); T.act(wren, 'sad', mixPose({ armRx: -0.4 }, { armRz: -2.2 }, gestureW(t, vs('flood') + 1.4, 1.4)), 0.8);
      C = shots(t, sc.start, [[vs('flood') + 1.4, T.twoShot(wren, lyra, { side: 1, dist: 0.6, min: 4.6, h: 0.5, lookY: 2.0, fov: 46 })], [vs('notin'), push(v3(10, 3, TZ + 19), v3(0, 4.2, TZ), 50, 0.15)], [99, T.twoShot(wren, lyra, { side: 1, dist: 1.0, min: 5.4, h: 0.6, lookY: 1.8, fov: 50 })]]);
      if (t > vs('flood') + 1.4 && t < vs('notin')) S('18', 'EVERY 18 YEARS', null, vs('flood') + 1.5, { x: 540, y: 330, size: 80, color: '#8ad0ff', banner: true, dur: 1.6 }); break; }
    case 7: { put(lyra, 7.6, 3.6, -1.5); put(wren, 5.4, 3.4, 1.4); T.act(lyra, 'determined', mixPose({}, { armLz: 1.6, armRz: -1.6 }, gestureW(t, vs('teach') + 1.2, 1.2)), 1); T.act(wren, t > vs('teach') + 1.8 ? 'beam' : 'surprise', {}, 0.8);
      C = shots(t, sc.start, [[vs('teach') + 1.6, cu(lyra, { ang: 0.8, d: 4.6, zoom: 0.2 })], [99, cu(wren, { ang: -0.8, d: 5.4, zoom: 0.15 })]]); break; }
    case 8: { const fl = t > vs('boat') + 1.6; if (!fl) { planks.visible = true; put(lyraBoots, 2.6, 3.4, 0.6); put(wren, 1.0, 3.8, 0.6); T.act(lyraBoots, 'determined', { armRx: -1.6 + Math.max(0, Math.sin(t * 12)) * -0.9, headX: 0.4 }, 1); T.act(wren, 'smile', { armLx: -1.2, armRx: -1.2 }, 0.6); C = objCam(v3(3.0, 0.8, 2.6), 0.4, 4.2, 2.6, 48, 0.12)(clamp((t - sc.start) / 1.6)); }
      else { mood = 'storm'; sky2 = [0x5a6070, 0x9aa0a8]; fog = 0x8a9098; flood.visible = true; const k = clamp((t - vs('boat') - 1.6) / 2.0); flood.position.y = lerp(0.6, 3.0, E.out(k)); floodWave(t);
        rowboat.visible = true; const bx = lerp(6, -14, clamp((t - vs('boat') - 1.6) / 3.2)); rowboat.position.set(bx, flood.position.y + 0.05 + Math.sin(t * 2) * 0.08, 6); rowboat.rotation.set(Math.sin(t * 1.7) * 0.05, -Math.PI / 2, Math.sin(t * 1.3) * 0.06); rowboat.updateMatrixWorld(true);
        oars.forEach((o, i) => { o.rotation.x = Math.sin(t * 5) * 0.5; });
        const seat = (a, dz, i) => { const p = v3(0, 0.62, dz).applyMatrix4(rowboat.matrixWorld); put(a, p.x, p.z, -Math.PI / 2 + (i === 0 ? 0 : 0.3), p.y); };
        seat(lyraBoots, -0.4, 0); T.act(lyraBoots, 'determined', { armLx: -1.2 + Math.sin(t * 5) * 0.6, armRx: -1.2 + Math.sin(t * 5) * 0.6, legL: -1.4, legR: -1.4 }, 1);
        [wren, VILL[2], VILL[4]].forEach((v, i) => { seat(v, 0.5 + i * 0.6, i + 1); T.act(v, i ? 'scared' : 'smile', { legL: -1.4, legR: -1.4 }, 0.8); });
        C = shots(t, vs('boat') + 1.6, [[vs('boat') + 3.0, glide(v3(10, 8, 22), v3(6, 7, 20), v3(bx, 2.5, 6), null, 52)], [99, () => ({ cam: rowboat.position.clone().add(v3(-4.5, 2.4, 4.5)).add(camBreath(t, 0.05)), look: rowboat.position.clone().add(v3(0, 1.3, 0)), fov: 48 })]]); }
      break; }
    case 9: { mood = 'golden'; sky2 = [0xff9a6e, 0xffe0b0]; fog = 0xf0c8a0; flood.visible = true; flood.position.y = 2.6; floodWave(t); rowboat.visible = true; rowboat.position.set(-18, 2.7, 6); rowboat.rotation.set(0, -Math.PI / 2 - 0.4, 0);
      put(lyraBoots, HILLTOP.x + 0.6, HILLTOP.z + 4, 0.3, HILLTOP.y - 0.2); put(wren, HILLTOP.x - 0.8, HILLTOP.z + 3.6, 0.2, HILLTOP.y - 0.1); T.act(lyraBoots, 'laugh', { armRz: -2.5 + Math.sin(t * 8) * 0.3 }, 1); T.act(wren, 'beam', { armLx: -1.0 }, 0.6);
      VILL.forEach((v, i) => { put(v, HILLTOP.x - 4 + i * 1.8, HILLTOP.z + 1.4 - (i % 2), 0.2, HILLTOP.y + 0.1); T.act(v, 'beam', { armRz: -2.4 + Math.sin(t * 6 + i) * 0.3 }, 0.8); });
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(HILLTOP.x + 1, HILLTOP.y + 1.8, HILLTOP.z + 11), v3(HILLTOP.x + 5, HILLTOP.y + 6, HILLTOP.z + 17), v3(HILLTOP.x, HILLTOP.y + 1.4, HILLTOP.z + 3.6), v3(HILLTOP.x + 4, HILLTOP.y, HILLTOP.z), 50, 'in')], [99, glide(v3(HILLTOP.x + 5, HILLTOP.y + 6, HILLTOP.z + 17), v3(HILLTOP.x + 20, HILLTOP.y + 22, HILLTOP.z + 34), v3(HILLTOP.x + 4, HILLTOP.y, HILLTOP.z), v3(0, 6, TZ), 52)]]);
      kin = ['Would', 'YOU', 'stay', 'in', 'the', 'tower?']; break; }
  }
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x2a1a10 : fog);
  updateAll(L, t); if (sparkle.visible) updateAll([sparkle], t); life[0].visible = !inside && !night && !flood.visible; inMotes.visible = inside; clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, night, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#ffd24a', '#fff', '#fff', '#fff', '#fff'] });
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
