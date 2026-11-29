// "In This World, Tiny Elves Make Shoes at Night…" — spark: The Elves and the Shoemaker (Grimm, public domain); story + characters are ours.
// Ambrose's shoe shop interior (x 2400) + Cobble Lane street (x 0). Uses story_kit, elf hats/ears, Blender props.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { room, shelf, counter, streetLamp, sign } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { TEX, texMat, grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, addPose, camBreath, hash, popScale } from '../../shared/motion_kit.js';
import { birds, windSway, motes, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [shoeM, benchM, candleM, leatherM] = await Promise.all(['shoe', 'workbench', 'candle', 'leather'].map(n => glb(n, 1.8)));
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 900, 110, 2); scene.add(clouds);
scene.fog = new THREE.Fog(0xe0e8f0, 140, 800);

// ================= COBBLE LANE (exterior) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 180, style: 'town', seed: 44, clear: [{ x: 0, z: -6, r: 24 }] }); scene.add(town.group);
const shop = building({ w: 6, h: 4.6, d: 5, wallColor: 0xe8c890, roofColor: 0x6a3a2a, roofKind: 'gable', wall: 'plaster', windowRows: 2, windowCols: 2, lit: 0.5, chimney: true, seed: 81 }); shop.scale.setScalar(1.55); shop.position.set(0, 0, -16); scene.add(shop);
[[-15, 0xa8c0d8, 'siding'], [15, 0xd8a8a0, 'brick']].forEach(([x, c, w], i) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a3a3a, roofKind: 'hip', wall: w, windowRows: 2, windowCols: 2, lit: 0.5, seed: 82 + i }); b.scale.setScalar(1.55); b.position.set(x, 0, -16); scene.add(b); });
[[-9, 0xc8d8a0, 'plaster'], [9, 0xe0b8d8, 'siding']].forEach(([x, c, w], i) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a3a3a, roofKind: 'hip', wall: w, windowRows: 2, windowCols: 2, lit: 0.5, seed: 85 + i }); b.scale.setScalar(1.55); b.position.set(x, 0, 12); b.rotation.y = Math.PI; scene.add(b); });
const shopSign = sign(['AMBROSE · SHOES'], 5.4, 0.9, '#5a2e1c', '#ffe8b0', 'bold 110px Georgia, serif', '#d8a840'); shopSign.position.set(0, 4.4, -12.04); scene.add(shopSign);
const thanks = sign(['THANK YOU ♥'], 2.6, 0.7, '#fff4e0', '#c0392b', 'bold 110px Georgia, serif', '#c0392b'); thanks.position.set(2.6, 2.4, -12.03); scene.add(thanks);
[-20, -6, 8, 22].forEach(x => { const l = streetLamp(); l.scale.setScalar(1.5); l.position.set(x, 0.16, -5.4); scene.add(l); });
const trees = [[-24, -11], [-5.5, -11.6], [6.5, -11.6], [24, -11]].map(([x, z], i) => { const t = treeRound(i + 11, 1.0); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
scene.add(grassTufts(500, { x0: -26, x1: 26, z0: -12.6, z1: -8.8 }, { flowers: 0.25, keepOut: (x, z) => Math.abs(x) < 3.6, seed: 4 }));
const outLife = [birds(8, v3(0, 34, -30), 26, 7), ...trees];

// ================= THE SHOP (x 2400) =================
const RX = 2400;
const shopRoom = room({ w: 10, d: 8, h: 4.4, wall: 0xe8d0b0, stripe: 0x7a4a2a, floor: 'wood', floorColor: 0x8a5a32, windowWall: 'left', windows: 2 }); shopRoom.position.set(RX, 0, 0); scene.add(shopRoom);
shopRoom.traverse(o => { if (o.isMesh) o.castShadow = false; }); const win = shopRoom.userData.winGlow;
const bench = benchM; bench.position.set(RX, 0, -1.2); scene.add(bench); const TOP = 1.55;
const candle = candleM; candle.position.set(RX + 0.95, TOP, -1.35); scene.add(candle); const candleL = new THREE.PointLight(0xffb060, 0, 10, 1.6); candleL.position.set(RX + 0.95, TOP + 0.6, -1.35); scene.add(candleL);
const leather = leatherM; leather.position.set(RX - 0.6, TOP, -1.25); scene.add(leather);
const rackM = mat(0x6a4226, { roughness: 0.7 }); const PLANK = [0.62, 1.37, 2.12]; [-2.6, 0, 2.6].forEach(x => { const g = new THREE.Group();
  const back = new THREE.Mesh(new THREE.BoxGeometry(2.5, 2.6, 0.06), mat(0x5a3820)); back.position.set(0, 1.3, -0.27); g.add(back);
  for (const sx of [-1, 1]) { const side = new THREE.Mesh(new THREE.BoxGeometry(0.07, 2.6, 0.56), rackM); side.position.set(sx * 1.25, 1.3, 0); g.add(side); }
  PLANK.forEach(y => { const pl = new THREE.Mesh(new THREE.BoxGeometry(2.42, 0.06, 0.5), rackM); pl.position.set(0, y, 0.01); g.add(pl); }); g.position.set(RX + x, 0, -3.62); g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } }); scene.add(g); });
const shelfShoes = []; for (let row = 0; row < 3; row++) for (let i = 0; i < 12; i++) { const s = shoeM.clone(); s.scale.setScalar(1.5); s.position.set(RX - 3.65 + i * 0.66, PLANK[row] + 0.032, -3.6); s.rotation.y = Math.PI / 2 * (i % 2 ? 0.85 : 1.15); scene.add(s); shelfShoes.push(s); }
const cnt = counter(2.4); cnt.scale.set(1, 1.35, 1.2); cnt.rotation.y = Math.PI / 2; cnt.position.set(RX + 3.6, 0, 1.4); scene.add(cnt);
const perfect = [0, 1].map(i => { const s = shoeM.clone(); s.position.set(RX + 0.1 + i * 0.28, TOP, -1.1); s.rotation.y = 0.2; scene.add(s); return s; });
// learning: bad → better → perfect shoes (one shoe swapped per stage)
const badShoe = shoeM.clone(); badShoe.scale.set(2.2, 1.3, 1.5); badShoe.rotation.set(0.25, 0.6, 0.3); badShoe.position.set(RX + 0.2, TOP, -1.1); scene.add(badShoe);
// floor hole where the elves come from
const HOLE = v3(RX - 1.9, 0, 0.5); const hole = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.5), new THREE.MeshBasicMaterial({ color: 0x0c0806 })); hole.rotation.x = -Math.PI / 2; hole.position.copy(HOLE).setY(0.012); hole.name = 'ok:hole'; scene.add(hole);
const board = new THREE.Group(); { const b = new THREE.Mesh(new THREE.BoxGeometry(0.84, 0.05, 0.54), mat(0x7a4a2a)); b.position.set(0, 0.025, 0.27); board.add(b); } board.position.set(HOLE.x, 0.0, HOLE.z - 0.27); scene.add(board);
const glowHole = new THREE.PointLight(0xffd890, 0, 4, 1.5); glowHole.position.copy(HOLE).setY(0.2); scene.add(glowHole);
const tinyShoes = [0, 1, 2].map(i => { const g = new THREE.Group(); for (const s of [-1, 1]) { const sh = shoeM.clone(); sh.scale.setScalar(0.32); sh.position.set(s * 0.05, 0, 0); sh.traverse(o => { if (o.isMesh && o.material.name === 'leather') { o.material = o.material.clone(); o.material.color.setHex([0xd82a2a, 0x2a8a4a, 0x2a5ad8][i]); } }); g.add(sh); } g.position.set(RX - 0.9 + i * 0.42, TOP, -0.95); scene.add(g); return g; });
const tinyCoats = [0, 1, 2].map(i => { const c = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.04, 0.26), mat([0xd82a2a, 0x2a8a4a, 0x2a5ad8][i], { roughness: 0.9 })); c.position.set(RX - 0.9 + i * 0.42, TOP + 0.02, -1.45); scene.add(c); return c; });
const noteTex = canvasTex(256, 160, (g, w, h) => { g.fillStyle = '#fbf4e0'; g.fillRect(0, 0, w, h); g.fillStyle = '#3a2a1a'; g.font = 'italic bold 28px Georgia, serif'; g.textAlign = 'center'; g.fillText('Thank you for the shoes.', w / 2, 66); g.font = 'italic bold 30px Georgia, serif'; g.fillText('Now YOU are the magic.', w / 2, 112); });
const note = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.26), new THREE.MeshStandardMaterial({ map: noteTex, roughness: 0.8 })); note.rotation.x = -Math.PI / 2 + 0.05; note.position.set(RX - 0.2, TOP + 0.005, -1.0); note.name = 'ok:note'; scene.add(note);
const shopMotes = motes(60, { x0: RX - 4, x1: RX + 4, y0: 0.4, y1: 4, z0: -3.5, z1: 3 }, 0xffe8b0, 0.03, 4); scene.add(shopMotes);
const sparkle = motes(40, { x0: RX - 1.2, x1: RX + 1.2, y0: TOP, y1: TOP + 1.2, z0: -1.6, z1: -0.7 }, 0xffe890, 0.05, 6); scene.add(sparkle);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x3a2a1a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const ambrose = mk({ seed: 1, scale: 0.58, skin: 0xf2d2b4, shirt: 'tee', color: 0xe8e0d0, sleeve: 0xe8e0d0, pants: 0x4a3a2a, hair: { style: 'slick', color: 0xe8e8e8 }, glasses: 'round', apron: 0x6a3a1e, face: { mustache: 0xe8e8e8 } });
const ivy = mk({ seed: 2, scale: 0.42, skin: 0xe0ac69, shirt: 'tee', color: 0x3aa86a, sleeve: 0x3aa86a, pants: 0x3a4a7a, shoes: 0xd82a2a, hair: { style: 'ponytail', color: 0xc8602a }, scarf: 0xf2c230, face: { lashes: true, freckles: true } });
const elfLook = [[0xd82a2a, 0x8a6a4a], [0x2a8a4a, 0x6a6a6a], [0x2a5ad8, 0x7a5a3a]];
const elves = elfLook.map(([hat, rag], i) => mk({ seed: 10 + i, scale: 0.16, skin: 0xf4c8a8, shirt: 'tee', color: rag, sleeve: rag, stripe: 0x4a3a2a, pants: 0x5a4a3a, shoes: 0xf4c8a8, sole: 0xf4c8a8, hat: 'pointy', hatColor: hat, elfEars: true }));
const elvesNew = elfLook.map(([hat], i) => mk({ seed: 20 + i, scale: 0.16, skin: 0xf4c8a8, shirt: 'coat', color: hat, sleeve: hat, pants: 0x3a3a4a, shoes: hat, hat: 'pointy', hatColor: hat, elfEars: true, scarf: 0xf2c230 }));
const FOLK = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0x6a8a5a, 'puffer', 'curly', 0x2a1a10, 0xc68642], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4], [0x4a4a5a, 'jacket', 'swoop', 0x6a3a1a, 0x6b4226], [0xd8a040, 'tee', 'bun', 0x2a1a10, 0xe0ac69], [0x3a8ab0, 'puffer', 'pixie', 0xd86a2a, 0xf2d2b4], [0x9a6ad0, 'coat', 'bob', 0x1a1010, 0x8d5524]]
  .map(([c, sh, hs, hc, sk], i) => mk({ seed: 40 + i, scale: 0.58, skin: sk, shirt: sh, color: c, sleeve: c, pants: [0x2a2a3a, 0x4a4a5a][i % 2], hair: { style: hs, color: hc }, face: { lashes: i % 2 === 1 } }));
const ALL = [ambrose, ivy, ...elves, ...elvesNew, ...FOLK];
const T = storyTools(stage, TL, { I: [ivy], A: [ambrose] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /elves|magic/i.test(w) ? '#7dffa8' : /thank|thanks/i.test(w) ? '#ffd24a' : /bare|holes/i.test(w) ? '#ff8a5a' : null;
const onBench = (e, x, z, ry) => put(e, x, z, ry, TOP);

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); perfect.forEach(s => s.visible = false); badShoe.visible = false; tinyShoes.forEach(s => s.visible = false); tinyCoats.forEach(s => s.visible = false); note.visible = false; sparkle.visible = false;
  shelfShoes.forEach(s => s.visible = false); candleL.intensity = 0; glowHole.intensity = 0; board.rotation.x = 0; thanks.visible = false; leather.visible = true;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'golden', inside = true, night = 0, kin = null, life = [shopMotes], sky2 = [0x5aa8f0, 0xfff0dc];
  const nightShop = () => { night = 1; mood = 'night'; candleL.intensity = 3.2 + Math.sin(t * 9) * 0.3; win.forEach(m => m.color.setHex(0x1a2a5a)); };
  const dayShop = () => { win.forEach(m => m.color.setHex(0xcfeaff)); };
  const working = (list, k = 1) => list.forEach((e, i) => { onBench(e, RX - 0.7 + i * 0.55, -1.1 + (i % 2) * 0.1, 0.2 - i * 0.2); T.act(e, 'determined', { armRx: -1.4 + Math.max(0, Math.sin(t * 12 + i * 2)) * -0.9 * k, armLx: -1.0, headX: 0.3 }, 1.2); });
  switch (sc.id) {
    case 1: { nightShop(); working(elves); perfect.forEach(s => s.visible = true);
      C = shots(t, 0, [[1.6, objCam(v3(RX - 0.15, TOP + 0.45, -1.0), 0.35, 2.1, 0.35, 42, 0.18)], [99, push(v3(RX + 1.6, 2.6, 1.6), v3(RX, TOP + 0.2, -1.1), 48, 0.12)]]); break; }
    case 2: { dayShop(); put(ambrose, RX + 0.1, -2.5, 0); T.act(ambrose, 'sad', { headX: 0.35, armRx: -0.9 }, 0.4); shelfShoes.forEach(s => s.visible = false);
      S('clo', 'CLOSING', null, vs('last') + 2.2, { x: 540, y: 320, size: 92, color: '#ff5a4a', banner: true, dur: 1.6 });
      C = shots(t, sc.start, [[vs('last') + 2.0, cu(ambrose, { ang: 0.3, d: 6.0, zoom: 0.15 })], [99, objCam(v3(RX - 0.6, TOP + 0.1, -1.25), 0.3, 2.2, 0.9, 42, 0.18)]]); break; }
    case 3: { dayShop(); leather.visible = false; perfect.forEach(s => s.visible = true); sparkle.visible = true; const w = travel(t, sc.start, 1.2, 3.0); put(ambrose, RX + 3.0 - w * 0.9, 1.6 - w * 0.5, -2.2); T.act(ambrose, t > vs('morning') + 1.4 ? 'surprise' : 'smile', w < 2.9 ? walk(w * 2, 2.4 * ambrose.scale.x) : take(t, vs('morning') + 1.4, 1), 0.6);
      if (t > vs('morning') + 1.5) S('q', '?!', headP(ambrose).add(v3(0, 0.7, 0)), vs('morning') + 1.5, { size: 110, color: '#ffd24a' });
      C = shots(t, sc.start, [[vs('morning') + 1.4, objCam(v3(RX + 0.25, TOP + 0.15, -1.1), 0.4, 1.3, 0.35, 40, 0.15)], [99, cu(ambrose, { ang: 0.3, d: 6.0, zoom: 0.18 })]]); break; }
    case 4: { const u = clamp((t - vs('sold')) / 3.2); dayShop(); leather.visible = false; shelfShoes.forEach((s, i) => s.visible = i < Math.floor(u * shelfShoes.length));
      if (t < vs('sold') + 1.4) { put(ambrose, RX + 3.6, 0.2, -Math.PI / 2); put(FOLK[0], RX + 2.0, 1.4, Math.PI / 2 + 0.2); T.act(ambrose, 'beam', { armRx: -1.4 }, 0.8); T.act(FOLK[0], 'beam', { armLx: -1.4 }, 1); S('sold', 'SOLD!', v3(RX + 3.6, 3.4, 1.4), vs('sold') + 0.3, { size: 100, color: '#7dffa8', banner: true, dur: 1.1 }); }
      if (t > vs('sold') + 1.4 && t < vs('sold') + 2.8) S('x10', 'x10', null, vs('sold') + 1.6, { x: 540, y: 330, size: 120, color: '#ffd24a', banner: true, dur: 1.1 });
      if (t > vs('sold') + 2.8) { inside = false; mood = 'bright'; life = outLife; FOLK.forEach((f, i) => { put(f, -1.6 - i * 1.5, -7.2 + Math.sin(i) * 0.3, Math.PI / 2); T.act(f, i % 3 ? 'smile' : 'beam', { headY: Math.sin(t + i) * 0.3 }, 1); }); }
      C = shots(t, sc.start, [[vs('sold') + 1.4, glide(v3(RX + 2.8, 2.4, -1.6), v3(RX + 2.8, 2.3, -1.2), v3(RX + 2.8, 2.0, 1.4), null, 52)], [vs('sold') + 2.8, push(v3(RX, 2.2, 1.6), v3(RX, 1.6, -3.4), 54, 0.15)], [99, glide(v3(-16, 9, 6), v3(-12, 12, 8), v3(-6, 1.6, -8), v3(-4, 1.6, -10), 54)]]); break; }
    case 5: { const nightK = t > vs('ivy') + 1.4; if (nightK) nightShop(); else dayShop(); shelfShoes.forEach(s => s.visible = true); leather.visible = true;
      if (!nightK) { put(ivy, RX + 2.0, 0.6, -0.6); T.act(ivy, 'suspicious', { armRz: -0.6, headY: -0.3 }, 1); }
      else { put(ivy, RX + 3.6, 2.45, Math.PI + 0.5, -0.55); T.act(ivy, t > vs('midnight') + 0.6 ? 'surprise' : 'suspicious', { armLx: -2.0, armRx: -2.0, headX: -0.1 }, 0.8); }
      const up = clamp((t - vs('midnight') - 0.3) / 0.6); board.rotation.x = -up * 1.6; glowHole.intensity = up * 3;
      elves.forEach((e, i) => { const k = clamp((t - vs('midnight') - 0.7 - i * 0.35) / 0.7); if (k <= 0) return; const p = HOLE.clone().add(v3((i - 1) * 0.35, 0, 0)); put(e, p.x, p.z + k * 0.6, 0.2, -0.6 + E.outBack(k) * 0.6); T.act(e, 'smile', k < 1 ? { armLz: 2.4, armRz: -2.4 } : walk(t * 3, 0.3), 1.4); });
      if (t > vs('midnight') + 2.8) S('bare', 'BAREFOOT', null, vs('midnight') + 2.9, { x: 540, y: 320, size: 84, color: '#ff8a5a', banner: true, dur: 1.4 });
      C = shots(t, sc.start, [[vs('ivy') + 1.4, cu(ivy, { ang: -0.2, d: 6.4, zoom: 0.15 })], [vs('midnight'), push(v3(RX + 2.4, 1.9, 0.6), v3(RX + 3.6, 1.75, 2.45), 44, 0.12)],
        [vs('midnight') + 2.4, objCam(v3(HOLE.x, 0.4, HOLE.z), 0.35, 2.2, 0.8, 44, 0.15)], [99, objCam(v3(HOLE.x, 0.35, HOLE.z + 0.6), 0.2, 2.0, 0.4, 40, 0.18)]]); break; }
    case 6: { nightShop(); shelfShoes.forEach(s => s.visible = true); leather.visible = false; working(elves); perfect.forEach(s => s.visible = true); put(ivy, RX + 3.6, 2.45, Math.PI + 0.5, -0.55); T.act(ivy, 'sad', { armLx: -2.0, armRx: -2.0 }, 0.6);
      C = shots(t, sc.start, [[vs('except') + 1.3, push(v3(RX + 2.6, 1.9, 0.9), v3(RX + 3.6, 1.8, 2.45), 40, 0.12)], [99, push(v3(RX + 3.2, 2.0, 2.4), v3(RX, TOP + 0.3, -1.1), 46, 0.15)]]); break; }
    case 7: { nightShop(); shelfShoes.forEach(s => s.visible = true); leather.visible = false; const n = clamp((t - vs('sew') - 1.2) / 3.0);
      tinyShoes.forEach((s, i) => { s.visible = n > i * 0.3; s.scale.setScalar(popScale(t, vs('sew') + 1.2 + i * 0.9)); }); tinyCoats.forEach((c, i) => { c.visible = n > 0.15 + i * 0.3; });
      put(ambrose, RX - 0.6, -2.5, 0); put(ivy, RX + 0.8, -2.45, 0); T.act(ambrose, t > ve('sew') - 1.2 ? 'sleepy' : 'smile', { armLx: -1.3, armRx: -1.2 + Math.sin(t * 6) * 0.3, headX: 0.35 }, 0.6); T.act(ivy, t > ve('sew') - 1.0 ? 'sleepy' : 'beam', { armLx: -1.3, armRx: -1.3 + Math.sin(t * 7) * 0.3, headX: 0.35 }, 0.8);
      S('n3', '3 + 3', null, vs('sew') + 3.6, { x: 540, y: 330, size: 96, color: '#7dffa8', banner: true, dur: 1.2 });
      C = shots(t, sc.start, [[vs('sew') + 1.5, glide(v3(RX + 2.6, 3.2, 3.4), v3(RX + 2.2, 3.0, 3.0), v3(RX, TOP, -1.0), null, 50)], [vs('sew') + 3.4, objCam(v3(RX - 0.5, TOP + 0.05, -1.1), 0.0, 1.3, 0.7, 44, 0.15)], [99, T.twoShot(ambrose, ivy, { side: 1, dist: 0.8, min: 4.4, h: 0.8, lookY: 2.4, fov: 50 })]]); break; }
    case 8: { nightShop(); shelfShoes.forEach(s => s.visible = true); leather.visible = false; const gone = t > vs('find') + 2.0;
      elvesNew.forEach((e, i) => { if (!gone) { onBench(e, RX - 0.8 + i * 0.5, -1.1, Math.sin(t * 3 + i) * 2.5); T.act(e, 'laugh', { armLz: 2.6 + Math.sin(t * 10 + i) * 0.3, armRz: -2.6 - Math.sin(t * 10 + i) * 0.3, legL: Math.sin(t * 10 + i) * 0.5, legR: -Math.sin(t * 10 + i) * 0.5 }, 2); e.position.y = TOP + Math.abs(Math.sin(t * 8 + i)) * 0.15; }
        else { const k = clamp((t - vs('find') - 2.0 - i * 0.12) / 0.5); if (k < 1) { const p = HOLE.clone(); put(e, p.x + (i - 1) * 0.3, p.z + 0.3, Math.PI, -k * 0.7); T.act(e, 'laugh', {}, 1); } } });
      board.rotation.x = -1.6 * (1 - clamp((t - vs('find') - 2.6) / 0.3)); glowHole.intensity = board.rotation.x < -0.1 ? 3 : 0; sparkle.visible = true;
      C = shots(t, sc.start, [[vs('find') + 2.0, objCam(v3(RX - 0.3, TOP + 0.4, -1.1), 0.3, 2.6, 0.6, 46, 0.15)], [99, objCam(v3(HOLE.x, 0.2, HOLE.z), 0.4, 2.2, 0.9, 44, 0.15)]]); break; }
    case 9: { dayShop(); leather.visible = false; put(ambrose, RX + 0.1, -2.5, 0); const stage3 = t < vs('learned') + 0.7 ? 0 : t < vs('learned') + 1.4 ? 1 : 2;
      if (t < vs('learned')) { T.act(ambrose, 'worried', { headX: 0.2, armRx: -0.6 }, 0.5); }
      else { T.act(ambrose, ['sad', 'determined', 'beam'][stage3], { armRx: -1.4 + Math.max(0, Math.sin(t * 12)) * -0.8, headX: 0.3 }, 0.8);
        badShoe.visible = stage3 < 2; badShoe.scale.set(stage3 === 0 ? 2.2 : 1.9, stage3 === 0 ? 1.3 : 1.7, stage3 === 0 ? 1.5 : 1.8); badShoe.rotation.set(stage3 === 0 ? 0.25 : 0.06, 0.6, stage3 === 0 ? 0.3 : 0.05); perfect.forEach(s => s.visible = stage3 === 2); sparkle.visible = stage3 === 2;
        S('st' + stage3, ['BADLY', 'BETTER', 'PERFECT!'][stage3], null, vs('learned') + [0, 0.7, 1.4][stage3], { x: 540, y: 330, size: 96, color: ['#ff5a4a', '#ffd24a', '#7dffa8'][stage3], banner: true, dur: 0.8 }); }
      C = shots(t, sc.start, [[vs('learned'), cu(ambrose, { ang: 0.25, d: 6.0, zoom: 0.18 })], [99, objCam(v3(RX + 0.2, TOP + 0.2, -1.1), 0.45 + stage3 * 0.15, 1.6, 0.5, 42, 0.12)]]); break; }
    case 10: { dayShop(); leather.visible = false; perfect.forEach(s => s.visible = true); note.visible = true; shelfShoes.forEach(s => s.visible = true);
      put(ivy, RX - 0.1, -2.4, 0); put(ambrose, RX + 1.1, -2.6, -0.3); T.act(ivy, t > vs('read') ? 'beam' : 'surprise', { armLx: -1.3, armRx: -1.3, headX: 0.4 }, 1); T.act(ambrose, t > vs('read') + 0.6 ? 'cry' : 'smile', { headX: 0.3 }, 0.4);
      C = shots(t, sc.start, [[vs('read'), objCam(v3(RX - 0.2, TOP, -1.0), 0.1, 1.2, 1.3, 42, 0.15)], [99, T.twoShot(ivy, ambrose, { side: 1, dist: 0.8, min: 4.4, h: 0.8, lookY: 2.4, fov: 50 })]]); break; }
    case 11: { inside = false; mood = 'golden'; life = outLife; sky2 = [0xff9a5e, 0xffe8c0]; thanks.visible = true; put(ambrose, -0.6, -10.6, 0); put(ivy, 0.9, -10.4, -0.1); T.act(ambrose, 'beam', { armRz: -2.5 + Math.sin(t * 7) * 0.3 }, 0.5); T.act(ivy, 'laugh', { armLz: 2.5 + Math.sin(t * 9) * 0.3 }, 1.2);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(1, 3.2, -2), v3(6, 14, 18), v3(0, 2.2, -11), v3(0, 3, -14), 52, 'in')], [99, glide(v3(6, 14, 18), v3(10, 26, 40), v3(0, 3, -14), v3(0, 0, -30), 52)]]);
      kin = ['Who', 'do', 'YOU', 'need', 'to', 'thank?']; break; }
  }
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x2a1a10 : 0xe0e8f0);
  updateAll(life, t); if (sparkle.visible) updateAll([sparkle], t); outLife[0].visible = !inside; shopMotes.visible = inside; clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, night, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff', '#ffd24a'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
