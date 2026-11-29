// "In This Town, Two Tailors Sell a Magic Suit…" — spark: The Emperor's New Clothes (Andersen 1837, public domain); story + characters are ours.
// Parade street (x 0) · Bo's house (x 34) · the tailors' shop (x 2400).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { room, rug, counter, streetLamp, sign } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, run, travel, gestureW, take, mixPose, addPose, camBreath, hash } from '../../shared/motion_kit.js';
import { birds, windSway, motes, bunting, flag, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [hangerM, tapeM, mirrorM] = await Promise.all(['hanger', 'tape', 'mirror'].map(n => glb(n, 1.8)));
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 900, 110, 8); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e4ec, 140, 800);

// ================= PARADE STREET =================
const BX = 34;
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 88, clear: [{ x: 0, z: -6, r: 24 }, { x: BX, z: -6, r: 12 }] }); scene.add(town.group);
[[-15, 0xe8c890, 'plaster', 'gable', 151], [0, 0xa8c8e0, 'siding', 'hip', 152], [15, 0xd8a8b8, 'brick', 'gable', 153]].forEach(([x, c, w, rk, s]) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a3a3a, roofKind: rk, wall: w, windowRows: 2, windowCols: 2, lit: 0.5, seed: s }); b.scale.setScalar(1.55); b.position.set(x, 0, -16); scene.add(b); });
[[-9, 0xc8e0a8, 'plaster'], [9, 0xe0c0e0, 'siding']].forEach(([x, c, w], i) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a3a3a, roofKind: 'hip', wall: w, windowRows: 2, windowCols: 2, lit: 0.5, seed: 155 + i }); b.scale.setScalar(1.55); b.position.set(x, 0, 12); b.rotation.y = Math.PI; scene.add(b); });
const flags = [bunting(v3(-18, 4.6, -9.6), v3(18, 4.6, -9.6)), bunting(v3(-18, 4.6, -2.4), v3(18, 4.6, -2.4)), bunting(v3(-14, 5.0, -9.6), v3(-14, 5.0, -2.4)), bunting(v3(14, 5.0, -9.6), v3(14, 5.0, -2.4))]; flags.forEach(f => scene.add(f));
const banner = sign(['MAYOR\'S PARADE'], 6, 1.1, '#c0392b', '#ffffff', 'bold 120px Inter, Arial', '#ffd23a'); banner.position.set(0, 6.0, -6.2); scene.add(banner);
for (const x of [-3.2, 3.2]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 6.4, 8), mat(0x7a5a3a)); p.position.set(x, 3.2, -6.25); scene.add(p); }
const bohouse = building({ w: 5, h: 4.4, d: 5, wallColor: 0xf0d8c0, roofColor: 0x3a6a8a, roofKind: 'gable', wall: 'siding', windowRows: 1, windowCols: 2, lit: 0.6, seed: 160 }); bohouse.scale.setScalar(1.5); bohouse.position.set(BX, 0, -16); scene.add(bohouse);
const porch = new THREE.Mesh(new THREE.BoxGeometry(6, 0.3, 3), mat(0x9a7a5a, { roughness: 0.8 })); porch.position.set(BX, 0.15, -10.8); porch.receiveShadow = true; scene.add(porch);
const trees = [[-24, -11], [24, -11], [BX + 7, -11], [BX - 7, -11]].map(([x, z], i) => { const t = treeRound(i + 71, 1.0); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
scene.add(grassTufts(500, { x0: -26, x1: 42, z0: -12.6, z1: -8.8 }, { flowers: 0.25, keepOut: (x, z) => Math.abs(x - BX) < 3.2, seed: 12 }));
const confetti = motes(160, { x0: -8, x1: 8, y0: 0.5, y1: 7, z0: -10, z1: -2 }, 0xff6a8a, 0.07, 5); scene.add(confetti);
const outLife = [birds(8, v3(0, 34, -30), 26, 3), ...flags, ...trees];

// ================= THE TAILORS' SHOP (x 2400) =================
const RX = 2400; const shop = room({ w: 9, d: 7, h: 4.4, wall: 0xe0c8e8, stripe: 0x8a5aa0, floor: 'wood', floorColor: 0x7a5a4a, windowWall: 'left', windows: 2 }); shop.position.set(RX, 0, 0); scene.add(shop); shop.traverse(o => { if (o.isMesh) o.castShadow = false; });
const mirror = mirrorM; mirror.position.set(RX - 0.4, 0, -2.6); mirror.rotation.y = 0.15; scene.add(mirror);
const srug = rug(0xa83a6a); srug.scale.setScalar(1.8); srug.position.set(RX, 0.01, -0.4); scene.add(srug);
const cnt = counter(2.6); cnt.scale.set(1, 1.35, 1.2); cnt.position.set(RX + 2.8, 0, -2.6); scene.add(cnt);
const shopSparkle = motes(50, { x0: RX - 1.6, x1: RX + 1.6, y0: 1.2, y1: 3.4, z0: -1, z1: 1 }, 0xffe890, 0.05, 4); scene.add(shopSparkle);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const heartsTex = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#ff6a8a'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffffff'; for (let i = 0; i < 9; i++) { const x = (i % 3) * 44 + 20, y = Math.floor(i / 3) * 44 + 20; g.beginPath(); g.moveTo(x, y + 8); g.bezierCurveTo(x - 12, y - 2, x - 6, y - 12, x, y - 4); g.bezierCurveTo(x + 6, y - 12, x + 12, y - 2, x, y + 8); g.fill(); } });
const mayor = mk({ seed: 1, scale: 0.64, skin: 0xf2c8a8, shirt: 'tee', color: 0xf8f8f8, sleeve: 0xf2c8a8, pants: 0xf2c8a8, shoes: 0x1a1a1a, hair: { style: 'slick', color: 0x6a5a4a }, hat: 'tophat', hatColor: 0x1a1a1a, face: { mustache: 0x6a5a4a } });
{ const bx = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.9, 1.1), new THREE.MeshStandardMaterial({ map: heartsTex, roughness: 0.8 })); bx.position.y = -0.35; mayor.userData.P.hip.add(bx); }
const tailorA = mk({ seed: 2, scale: 0.6, skin: 0xe0ac69, shirt: 'suit', color: 0x6a3a8a, tie: 0xf2c230, pants: 0x6a3a8a, hair: { style: 'slick', color: 0x1a1010 }, face: { mustache: 0x1a1010 } });
const tailorB = mk({ seed: 3, scale: 0.6, skin: 0xf2d2b4, shirt: 'suit', color: 0x2a7a5a, tie: 0xd82a2a, pants: 0x2a7a5a, hair: { style: 'swoop', color: 0xc8602a }, glasses: 'round' });
[tailorA, tailorB].forEach(tl => { const tp = tapeM.clone(); tp.scale.setScalar(2.2); tp.position.set(0.55, 0.9, 0.55); tp.rotation.z = 0.1; tl.userData.P.body.add(tp); });
const hangerHeld = hangerM.clone(); hangerHeld.scale.setScalar(2.4); hangerHeld.position.set(0, -2.1, 0.4); tailorA.userData.P.armR.add(hangerHeld);
const bo = mk({ seed: 4, scale: 0.38, skin: 0x8d5524, shirt: 'tee', color: 0xf28a2a, sleeve: 0xf28a2a, pants: 0x3a4a7a, shoes: 0xffffff, hair: { style: 'curly', color: 0x1a1010 }, hat: 'cap', hatColor: 0x2a6ad8 });
const mom = mk({ seed: 5, scale: 0.54, skin: 0x8d5524, shirt: 'coat', color: 0x3a9a6a, sleeve: 0x3a9a6a, pants: 0x3a3a5a, hair: { style: 'bob', color: 0x1a1010 }, face: { lashes: true } });
const CROWD = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0x6a8a5a, 'puffer', 'curly', 0x2a1a10, 0xc68642], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4], [0x4a4a5a, 'jacket', 'swoop', 0x6a3a1a, 0x6b4226], [0xd8a040, 'tee', 'bun', 0x2a1a10, 0xe0ac69], [0x3a8ab0, 'puffer', 'pixie', 0xd86a2a, 0xf2d2b4], [0x9a6ad0, 'coat', 'bob', 0x1a1010, 0x8d5524], [0xe85a3a, 'tee', 'ponytail', 0x6a3a1a, 0xf2d2b4], [0x2a8a8a, 'jacket', 'slick', 0x2a1a10, 0xc68642]]
  .map(([c, sh, hs, hc, sk], i) => mk({ seed: 40 + i, scale: 0.56, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x4a4a5a][i % 2], hair: { style: hs, color: hc }, face: { lashes: i % 2 === 1 } }));
const ALL = [mayor, tailorA, tailorB, bo, mom, ...CROWD];
const T = storyTools(stage, TL, { M: [mayor], B: [bo], T: [tailorA], R: [mom] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /foolish|underwear/i.test(w) ? '#ff6a8a' : /honest|free/i.test(w) ? '#7dffa8' : /magnificent/i.test(w) ? '#ffd24a' : null;
const CLAP = (t, i) => ({ armLx: -1.3, armRx: -1.3, armLz: -0.25 + Math.max(0, Math.sin(t * 14 + i)) * 0.35, armRz: 0.25 - Math.max(0, Math.sin(t * 14 + i)) * 0.35 });
const crowdLine = (face, clapK, freeze = false) => CROWD.forEach((c, i) => { const side = i % 2 ? 1 : -1; const x = -11 + Math.floor(i / 2) * 5 + (side > 0 ? 1.2 : 0); put(c, x, -6 + side * 3.4, side > 0 ? Math.PI : 0); T.act(c, typeof face === 'function' ? face(i) : face, freeze ? { armLx: -1.6, armRx: -1.6 } : clapK ? CLAP(T.T, i) : {}, freeze ? 0.1 : 1); });

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); hangerHeld.visible = true; confetti.visible = false; shopSparkle.visible = false;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', inside = false, kin = null, life = outLife, sky2 = [0x5aa8f0, 0xfff0dc];
  const inShop = () => { inside = true; mood = 'golden'; life = [shopSparkle]; shopSparkle.visible = true; };
  switch (sc.id) {
    case 1: { inShop(); put(tailorA, RX - 0.4, 0.6, 0.15); put(tailorB, RX + 1.2, 0.3, -0.3); T.act(tailorA, 'smug', { armRx: -1.9 + Math.sin(t * 3) * 0.1 }, 0.8); T.act(tailorB, 'grin', mixPose({}, { armLz: 1.8, armRz: -1.8 }, gestureW(t, 1.0, 1.6)), 1);
      S('magic', '✨ MAGIC ✨', null, 0.5, { x: 540, y: 320, size: 84, color: '#ffd24a', banner: true, dur: 2.2 });
      C = shots(t, 0, [[1.8, cu(tailorA, { ang: 0.25, d: 6.4, zoom: 0.18 })], [99, push(v3(RX + 1.4, 2.8, 5.4), v3(RX, 2.0, -0.6), 52, 0.15)]]); break; }
    case 2: { inShop(); put(mayor, RX - 0.3, -1.2, Math.PI - 0.15); put(tailorA, RX - 2.0, -0.2, 1.2); put(tailorB, RX + 1.5, -0.2, -1.1); hangerHeld.visible = true;
      const mag = t > vs('magnificent'); T.act(mayor, mag ? 'beam' : t > vs('buys') + 1.6 ? 'confused' : 'smile', mag ? { armLz: 2.5, armRz: -2.5 } : { headY: Math.sin(t * 2) * 0.3 }, 0.6); T.act(tailorA, 'smug', { armLz: 1.0 }, 0.8); T.act(tailorB, 'grin', { armRz: -1.0 }, 0.8);
      if (mag) S('mag', '✨', headP(mayor).add(v3(0.6, 0.6, 0)), vs('magnificent') + 0.1, { size: 120, color: '#ffd24a', dur: 1.2 });
      C = shots(t, sc.start, [[vs('buys') + 1.6, push(v3(RX + 0.4, 2.6, 4.6), v3(RX - 0.3, 2.2, -1.2), 50, 0.15)], [vs('magnificent'), cu(mayor, { ang: 0.75, d: 6.0, zoom: 0.2 })], [99, objCam(v3(RX - 0.3, 2.4, -1.2), 0.3, 6.0, 0.6, 50, 0.15)]]); break; }
    case 3: { const x = -14 + (t - sc.start) * 3.2; put(mayor, x, -6, Math.PI / 2); T.act(mayor, 'beam', addPose(walk(x * 1.3, 2.4 * mayor.scale.x), { armRz: -2.4 + Math.sin(t * 5) * 0.3 }), 0.8); crowdLine(i => i % 3 ? 'smile' : 'worried', true); confetti.visible = true; life = [...outLife, confetti];
      C = shots(t, sc.start, [[vs('parade') + 1.5, glide(v3(-2, 6, 10), v3(2, 5.4, 8), v3(x, 2, -6), v3(x + 2, 2, -6), 56)], [99, cu(CROWD[2], { ang: 0.3, d: 6.4, zoom: 0.18 })]]); break; }
    case 4: case 5: { const x = -14 + (vs('except') - TL.scenes[2].start) * 3.2 + Math.min(t - vs('except'), 1.0) * 3.2; const frozen = t > vs('silence');
      put(mayor, x, -6, Math.PI / 2 + (frozen ? 0.6 : 0)); T.act(mayor, frozen ? 'surprise' : 'beam', frozen ? {} : { armRz: -2.4 + Math.sin(t * 5) * 0.3 }, 0.6);
      crowdLine(frozen ? 'surprise' : 'smile', !frozen, frozen); confetti.visible = !frozen; life = [...outLife, confetti];
      const bx = 1.8, home = sc.id === 5 && t > vs('silence') + 1.3; const bk = home ? travel(t, vs('silence') + 1.3, 1.4, 4) : 0; put(bo, bx + bk, -9.8 - bk * 0.3, home ? -Math.PI / 2 - 0.6 : Math.PI); T.act(bo, home ? 'sad' : t > vs('underwear') ? 'confused' : 'smile', home ? walk(bk * 2, 2.4 * bo.scale.x) : t > vs('underwear') ? { armRx: -2.0, armRz: -0.3 } : {}, 1.2);
      if (t > vs('underwear') + 0.2 && !frozen) S('q', '?!', headP(bo).add(v3(0, 0.6, 0)), vs('underwear') + 0.2, { size: 110, color: '#ffd24a' });
      if (frozen && !home) S('gasp', 'GASP!', null, vs('silence') + 0.05, { x: 540, y: 320, size: 100, color: '#ff5a4a', banner: true, dur: 1.1 });
      C = sc.id === 4 ? shots(t, sc.start, [[vs('underwear'), cu(bo, { ang: 0.1, d: 7.0, zoom: 0.18 })], [99, push(v3(bx - 1.6, 1.6, -11.6), v3(x, 2.4, -6), 46, 0.12)]])
        : shots(t, sc.start, [[vs('silence') + 1.3, push(v3(x + 5, 4.6, 0.6), v3(x, 2.0, -6), 54, 0.15)], [99, cu(bo, { ang: 0.6, d: 7.0, zoom: 0.15 })]]); break; }
    case 6: { const knockT = vs('knock') + 0.3; put(tailorA, BX - 0.8, -8.6, Math.PI); put(tailorB, BX + 0.9, -8.4, Math.PI - 0.2); T.act(tailorA, 'smug', t < knockT + 1.0 ? { armLx: -1.4 + Math.max(0, Math.sin(t * 16)) * -0.4 } : { armRx: -1.6 }, 0.8); T.act(tailorB, 'grin', {}, 0.8);
      const op = clamp((t - knockT - 1.0) / 0.6); put(mom, BX, -11.2 + op * 0.3, 0); mom.visible = op > 0; T.act(mom, 'suspicious', {}, 0.6); put(bo, BX + 1.0, -11.0, -0.3); bo.visible = op > 0.5; T.act(bo, 'sad', {}, 0.5);
      if (t < knockT + 1.0) S('knock', 'KNOCK KNOCK', null, knockT, { x: 540, y: 320, size: 80, banner: true, dur: 1.0 });
      C = shots(t, sc.start, [[knockT + 1.6, push(v3(BX + 3.4, 2.8, -3.6), v3(BX, 2.2, -10.4), 50, 0.15)], [vs('smart'), push(v3(BX - 2.0, 2.4, -12.6), v3(BX - 0.4, 2.4, -8.6), 48, 0.15)], [99, cu(tailorA, { ang: 0.2, d: 6.2, zoom: 0.2 })]]); break; }
    case 7: { put(tailorA, BX - 0.8, -8.6, Math.PI); put(tailorB, BX + 0.9, -8.4, Math.PI - 0.2); T.act(tailorA, 'smug', { armRx: -1.6 }, 0.6); T.act(tailorB, 'grin', {}, 0.6);
      put(mom, BX, -10.9, t > vs('looks') + 1.2 ? 0.7 : 0); put(bo, BX + 1.0, -11.0, -0.4); T.act(mom, t > vs('metoo') ? 'laugh' : t > vs('what') ? 'suspicious' : 'confused', {}, 0.6); T.act(bo, t > vs('metoo') ? 'grin' : 'worried', {}, 1);
      C = shots(t, sc.start, [[vs('looks') + 1.2, push(v3(BX - 2.0, 2.4, -12.6), v3(BX - 0.4, 2.8, -8.6), 46, 0.12)], [vs('nothing'), cu(mom, { ang: -0.1, d: 6.2, zoom: 0.2 })], [vs('metoo'), cu(bo, { ang: -0.3, d: 7.0, zoom: 0.2 })], [99, cu(mom, { ang: 0.0, d: 5.8, zoom: 0.25 })]]); break; }
    case 8: { const runT = vs('laughed') + 1.6; put(mom, BX, -10.9, 0.7); put(bo, BX + 1.0, -11.0, -0.4); T.act(mom, 'laugh', { armLx: -1.4 }, 1.6); T.act(bo, 'laugh', { armRz: -0.5 }, 2);
      if (t < runT) { put(tailorA, BX - 0.8, -8.6, Math.PI); put(tailorB, BX + 0.9, -8.4, Math.PI - 0.2); T.act(tailorA, 'surprise', {}, 1); T.act(tailorB, 'scared', {}, 1); }
      else { const d = (t - runT) * 6; put(tailorA, BX - 0.8 - d, -7.6, -Math.PI / 2); put(tailorB, BX + 0.0 - d * 1.05, -6.6, -Math.PI / 2); T.act(tailorA, 'scared', run(d, 2.4 * 0.6 * 1.3), 2); T.act(tailorB, 'scared', run(d, 2.4 * 0.6 * 1.3), 2); }
      const town2 = t > vs('laughed') + 2.6; if (town2) { crowdLine('laugh', false); put(mayor, 0, -6, 0.2); T.act(mayor, 'laugh', { armLz: 2.0 + Math.sin(t * 9) * 0.3, armRz: -2.0 }, 1.6); confetti.visible = true; life = [...outLife, confetti]; }
      S('ha', 'HA HA HA', null, vs('laughed') + 0.2, { x: 540, y: 320, size: 92, color: '#ffd24a', banner: true, dur: 2.2 });
      C = shots(t, sc.start, [[runT, push(v3(BX + 3.6, 2.4, -8.6), v3(BX + 0.4, 2.1, -10.9), 48, 0.12)], [vs('laughed') + 2.6, push(v3(BX - 9, 2.6, -1.6), v3(BX - 4, 1.6, -7), 54, 0.12)], [99, cu(mayor, { ang: 0.2, d: 6.4, zoom: 0.18 })]]); break; }
    case 9: { mood = 'golden'; sky2 = [0xff9a5e, 0xffe8c0]; crowdLine('laugh', true); put(mayor, 0, -6, 0.2); T.act(mayor, 'laugh', { armLz: 2.2, armRz: -2.2 }, 1.4); put(bo, 1.6, -5.2, 0.2); put(mom, 2.6, -5.6, -0.2); T.act(bo, 'laugh', { armRz: -2.4 }, 1.6); T.act(mom, 'beam', {}, 1); confetti.visible = true; life = [...outLife, confetti];
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(3, 3, 2), v3(8, 16, 22), v3(0.8, 2, -6), v3(0, 2, -10), 52, 'in')], [99, glide(v3(8, 16, 22), v3(12, 30, 46), v3(0, 2, -10), v3(0, 0, -30), 52)]]);
      kin = ['Would', 'YOU', 'have', 'said', 'it?']; break; }
  }
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x2a1a24 : 0xd8e4ec);
  updateAll(life, t); outLife.forEach(o => { if (o !== confetti) o.visible = !inside; }); clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#ffd24a', '#fff', '#fff', '#fff'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
