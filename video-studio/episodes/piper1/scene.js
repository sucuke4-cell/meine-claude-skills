// "In This Town, Music Has Been Forbidden for 100 Years…" — spark: The Pied Piper of Hamelin (public domain); story + characters are ours.
// Town of Brindle (x 0) · mountain with a cave (x 95) · cavern of lanterns (x 2400) · Lena's bedroom (x 2600).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { room, bed, rug, streetLamp, sign } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, addPose, camBreath, hash } from '../../shared/motion_kit.js';
import { birds, windSway, motes, bunting, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [fluteM, drumM, tambM, lanternM, trumpetM] = await Promise.all(['flute', 'drum', 'tambourine', 'lantern', 'trumpet'].map(n => glb(n, 1.8)));
const sky = makeSky(0x0c1030, 0x3a3a6a, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 900, 110, 6); scene.add(clouds);
const moon = new THREE.Sprite(new THREE.SpriteMaterial({ map: canvasTex(256, 256, (g) => { const r = g.createRadialGradient(128, 128, 40, 128, 128, 128); r.addColorStop(0, '#fffbe8'); r.addColorStop(0.45, '#f4ecc8'); r.addColorStop(0.5, 'rgba(255,240,200,0.35)'); r.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); }), transparent: true, depthWrite: false, fog: false }));
moon.scale.setScalar(260); moon.position.set(900, 650, -900); sky.add(moon);
scene.fog = new THREE.Fog(0x2a2a4a, 40, 400);

// ================= BRINDLE (town) + the mountain =================
const MT = v3(95, 0, -6), CAVE = v3(83, 0, -6);
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 55, clear: [{ x: 0, z: -6, r: 24 }, { x: MT.x, z: MT.z, r: 34 }] }); scene.add(town.group);
[[-15, 0xc8b0e0, 'siding', 'gable', 101], [0, 0xe8d0a0, 'plaster', 'gable', 102], [15, 0xa8c8a0, 'brick', 'hip', 103]].forEach(([x, c, w, rk, s]) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a3a4a, roofKind: rk, wall: w, windowRows: 2, windowCols: 2, lit: 0.7, seed: s }); b.scale.setScalar(1.55); b.position.set(x, 0, -16); scene.add(b); });
[[-9, 0x9ab8d0, 'plaster'], [9, 0xd8b0b0, 'siding']].forEach(([x, c, w], i) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a3a4a, roofKind: 'hip', wall: w, windowRows: 2, windowCols: 2, lit: 0.7, seed: 104 + i }); b.scale.setScalar(1.55); b.position.set(x, 0, 12); b.rotation.y = Math.PI; scene.add(b); });
const ban = new THREE.Group(); { const post = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 3.4, 8), mat(0x5a4a3a)); post.position.y = 1.7; ban.add(post); const sg = sign(['NO MUSIC', 'by order of the town'], 2.6, 1.3, '#f4ecd8', '#2a1a1a', 'bold 90px Georgia, serif', '#c0392b'); sg.position.y = 3.2; ban.add(sg); ban.userData.sign = sg; }
ban.position.set(3.4, 0, -8.2); scene.add(ban);
[-20, -6, 8, 22, 36, 52, 68].forEach(x => { const l = streetLamp(); l.scale.setScalar(1.5); l.position.set(x, 0.16, -5.0); scene.add(l); });
const trees = [[-24, -11], [-5.5, -11.6], [6.5, -11.6], [24, -11]].map(([x, z], i) => { const t = treeRound(i + 60, 1.0); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
scene.add(grassTufts(500, { x0: -26, x1: 26, z0: -12.6, z1: -8.8 }, { flowers: 0.2, keepOut: (x, z) => Math.abs(x - 3.4) < 1, seed: 6 }));
const mountain = new THREE.Group(); { const rm = mat(0x6a6470, { roughness: 0.95, flatShading: true }); [[12, 9, 0, 13], [16, 6, -14, 10], [16, 6, 14, 10], [24, 16, 0, 15], [6, 3, -9, 6], [6, 3, 9, 6]].forEach(([x, y, z, s], i) => { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 1), rm); r.position.set(x, y, z); r.rotation.set(i, i * 2, 0); r.scale.y = 0.85; r.castShadow = r.receiveShadow = true; mountain.add(r); });
  const mouth = new THREE.Mesh(new THREE.CircleGeometry(2.6, 28), new THREE.MeshBasicMaterial({ color: 0x0a0806 })); mouth.scale.set(1, 1.3, 1); mouth.rotation.y = -Math.PI / 2; mouth.position.set(-0.4, 2.6, 0); mouth.name = 'ok:caveMouth'; mountain.add(mouth);
  const glow = new THREE.Mesh(new THREE.CircleGeometry(1.6, 24), new THREE.MeshBasicMaterial({ color: 0xffb050, transparent: true, opacity: 0.4 })); glow.rotation.y = -Math.PI / 2; glow.position.set(-0.5, 2.0, 0); glow.name = 'ok:caveGlow'; mountain.add(glow); }
mountain.position.copy(CAVE); scene.add(mountain);
const outLife = [birds(8, v3(0, 34, -30), 26, 9), ...trees];
// musical notes that float from the flute (sprites)
const noteTexs = ['♪', '♫'].map(ch => canvasTex(64, 64, (c) => { c.fillStyle = '#ffe08a'; c.font = 'bold 54px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(ch, 32, 34); }));
const notes = Array.from({ length: 24 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: noteTexs[i % 2], transparent: true, depthWrite: false, fog: false })); s.scale.setScalar(0.5); s.userData.noBlock = true; scene.add(s); return s; });
const flowNotes = (t, from, dir, k = 1) => notes.forEach((n, i) => { const ph = (t * 0.45 + hash(i)) % 1; n.visible = k > 0; n.position.copy(from).addScaledVector(dir, ph * 9).add(v3(Math.sin(t * 2 + i) * 0.6, 0.6 + ph * 2.2 + Math.sin(t * 3 + i * 2) * 0.3, Math.cos(t * 1.7 + i) * 0.6)); n.material.opacity = k * Math.sin(ph * Math.PI); });

// ================= CAVERN OF LANTERNS (x 2400) =================
const RX = 2400;
const rockTex = canvasTex(1024, 512, (g, w, h) => { let s = 9; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; g.fillStyle = '#4a4250'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.fillStyle = ['#3e3646', '#5a5262', '#2e2836', '#6a6070'][i % 4]; g.globalAlpha = 0.5; g.beginPath(); g.ellipse(r() * w, r() * h, 10 + r() * 50, 6 + r() * 30, r() * 3, 0, 7); g.fill(); } });
const cav = new THREE.Mesh(new THREE.SphereGeometry(12, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), mat(0xffffff, { map: rockTex, roughness: 0.95, side: THREE.BackSide })); cav.scale.y = 0.7; cav.position.set(RX, 0, 0); scene.add(cav);
const cfloor = new THREE.Mesh(new THREE.CircleGeometry(12.1, 40), mat(0x4a3e3a, { roughness: 1 })); cfloor.rotation.x = -Math.PI / 2; cfloor.position.set(RX, 0.005, 0); scene.add(cfloor);
const lanterns = Array.from({ length: 26 }, (_, i) => { const l = lanternM.clone(); const a = i / 26 * Math.PI * 2, r = 3 + hash(i) * 6; l.position.set(RX + Math.cos(a) * r, 4.2 + hash(i + 5) * 2.6, Math.sin(a) * r); scene.add(l); return l; });
const cavLights = [[0, 5, 0], [-5, 4, -3], [5, 4, 3]].map(p => { const L = new THREE.PointLight(0xffb060, 0, 22, 1.4); L.position.set(RX + p[0], p[1], p[2]); scene.add(L); return L; });
const bunt = [bunting(v3(RX - 8, 5.5, -4), v3(RX + 8, 5.5, -4)), bunting(v3(RX - 7, 5.0, 3), v3(RX + 7, 5.6, 5))]; bunt.forEach(b => scene.add(b));
const rockStage = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 2.0, 0.8, 10), mat(0x5a5262, { flatShading: true })); rockStage.position.set(RX, 0.4, -5); scene.add(rockStage);
const cavMotes = motes(80, { x0: RX - 8, x1: RX + 8, y0: 0.5, y1: 6, z0: -7, z1: 7 }, 0xffd890, 0.04, 3); scene.add(cavMotes);

// ================= LENA'S ROOM (x 2600) =================
const BX = 2600; const broom = room({ w: 7, d: 6, h: 4.2, wall: 0xc8d0e8, stripe: 0x6a7ab0, floor: 'wood', floorColor: 0x8a6a4a, windowWall: 'right', windows: 1 }); broom.position.set(BX, 0, 0); scene.add(broom); broom.traverse(o => { if (o.isMesh) o.castShadow = false; });
const bwin = broom.userData.winGlow; const lbed = bed(0x7a6ad0); lbed.scale.setScalar(1.3); lbed.position.set(BX - 1.0, 0, -1.2); scene.add(lbed);
const stand = new THREE.Mesh(new THREE.BoxGeometry(0.8, 1.0, 0.7), mat(0x9a6a44)); stand.position.set(BX + 0.9, 0.5, -2.2); scene.add(stand);
const aids = [0, 1].map(i => { const a = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.035, 8, 16, Math.PI * 1.2), mat(0xe8c8a8, { roughness: 0.4 })); a.rotation.set(-Math.PI / 2, 0, i * 0.6); a.position.set(BX + 0.75 + i * 0.28, 1.04, -2.15); scene.add(a); return a; });
const nightLamp = new THREE.PointLight(0x8aa0ff, 0, 8, 1.6); nightLamp.position.set(BX + 2.6, 2.4, 0); scene.add(nightLamp);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const piper = mk({ seed: 1, scale: 0.62, skin: 0xe0ac69, shirt: 'coat', color: 0xd82a2a, sleeve: 0xf2c230, pants: 0x3a2a5a, shoes: 0x6a3a1a, hair: { style: 'long', color: 0x5a3a1a }, hat: 'explorer', hatColor: 0x6a3aa0, scarf: 0x2a8a4a, face: { mustache: 0x5a3a1a } });
const pf = fluteM.clone(); pf.scale.setScalar(3.0); pf.rotation.set(0, Math.PI / 2, 0); pf.position.set(0.9, -1.9, 0.9); piper.userData.P.armR.add(pf);
const lena = mk({ seed: 2, scale: 0.42, skin: 0xc68642, shirt: 'tee', color: 0xb8c8f0, sleeve: 0xb8c8f0, stripe: 0xffffff, pants: 0xb8c8f0, shoes: 0xf0a0b0, hair: { style: 'long', color: 0x1a1010 }, face: { lashes: true } });
const lenaDay = mk({ seed: 2, scale: 0.42, skin: 0xc68642, shirt: 'coat', color: 0xf2a030, sleeve: 0xf2a030, pants: 0xb8c8f0, shoes: 0xf0a0b0, hair: { style: 'long', color: 0x1a1010 }, face: { lashes: true } });
for (const L of [lenaDay]) for (const sx of [-1, 1]) { const aid = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 0.18, 4, 8), mat(0xe8c8a8, { roughness: 0.4 })); aid.position.set(0.66 * sx, 0.05, -0.18); L.userData.P.head.add(aid); }
const KCOL = [[0x3ab0a0, 'bob', 0x6a3a1a, 0xc68642], [0xe87aa0, 'ponytail', 0x1a1010, 0x6b4226], [0x4a7ab0, 'swoop', 0xe8c060, 0xf2d2b4], [0xd8a040, 'curly', 0x2a1a10, 0x8d5524], [0x9a6ad0, 'bun', 0x3a2214, 0xe0ac69], [0x6ab04a, 'pixie', 0xe85a8a, 0xf2d2b4], [0xd85a3a, 'slick', 0x2a1a10, 0xe0ac69], [0x3a6ad0, 'curly', 0xc8602a, 0xf2d2b4]];
const kids = KCOL.map(([c, hs, hc, sk], i) => mk({ seed: 20 + i, scale: 0.4 + (i % 3) * 0.02, skin: sk, shirt: 'tee', color: c, sleeve: c, pants: [0x2a2a3a, 0x3a4a6a][i % 2], hair: { style: hs, color: hc }, face: { lashes: i % 2 === 1 } }));
const inst = [drumM, tambM, fluteM, trumpetM, drumM, tambM, fluteM, trumpetM].map((m, i) => { const o = m.clone(); o.scale.setScalar(m === drumM ? 2.4 : 2.6); o.position.set(0, -1.9, 0.6); if (m === fluteM || m === trumpetM) o.rotation.y = Math.PI / 2; kids[i].userData.P.armR.add(o); return o; });
const parents = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4], [0x6a8a5a, 'puffer', 'curly', 0x2a1a10, 0xc68642]].map(([c, sh, hs, hc, sk], i) => mk({ seed: 50 + i, scale: 0.58, skin: sk, shirt: sh, color: c, sleeve: c, pants: 0x2a2a3a, hair: { style: hs, color: hc }, face: { lashes: i % 2 === 1 } }));
const ALL = [piper, lena, lenaDay, ...kids, ...parents];
const T = storyTools(stage, TL, { L: [lena, lenaDay], P: [piper] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /music|sang|song|sing/i.test(w) ? '#ffd24a' : /hundred/i.test(w) ? '#ff8a5a' : /forbidden/i.test(w) ? '#ff5a4a' : null;
const playPose = (t, s = 0) => ({ armRx: -1.5 + Math.sin(t * 6 + s) * 0.08, armLx: -1.4, armRz: 0.3, armLz: -0.2, headX: 0.1 });
const SLEEP = (t, s) => ({ armLx: -1.5, armRx: -1.5, headX: 0.15, bodyX: 0.05 });

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); notes.forEach(n => n.visible = false); inst.forEach(o => o.visible = false); pf.visible = true; cavLights.forEach(L => L.intensity = 0); nightLamp.intensity = 0;
  ban.rotation.z = 0; ban.position.y = 0; town.setNight(1); moon.visible = true;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'night', inside = false, night = 0, sty = 'none', styAmt = 0, kin = null, life = outLife, sky2 = [0x0c1030, 0x3a3a6a], fogC = 0x2a2a4a, fogFar = 400;
  const parade = (t0, speed, sleepy, xStart = -14) => kids.forEach((k, i) => { const d = Math.max(0, (t - t0) * speed - i * 1.4); const x = xStart + d; put(k, x, -6.0 + ((i % 2) - 0.5) * 1.1, Math.PI / 2); k.visible = d > 0 || !sleepy; T.act(k, sleepy ? 'sleepy' : 'laugh', sleepy ? addPose(walk(d, 2.4 * k.scale.x, 0.6), SLEEP(t, i)) : addPose(walk(d, 2.4 * k.scale.x), { armRx: -1.3 + Math.sin(t * 8 + i) * 0.3 }), sleepy ? 0.4 : 1.6); });
  switch (sc.id) {
    case 1: { S('nomus', '♪ ✗', ban.position.clone().add(v3(0, 4.6, 0)), 0.3, { size: 100, color: '#ff5a4a', dur: 2.4 });
      C = shots(t, 0, [[1.4, objCam(v3(3.4, 3.0, -8.0), 0.15, 6.0, 0.2, 44, 0.2)], [99, glide(v3(-6, 6, 10), v3(-4, 5.4, 8), v3(3, 2.0, -8), null, 54)]]); break; }
    case 2: { mood = 'golden'; sty = 'sepia'; styAmt = 0.85; sky2 = [0xff9a5e, 0xffe0b0]; fogC = 0xd8b890; town.setNight(0); moon.visible = false; const d = (t - sc.start) * 3.0;
      put(piper, 6 + d, -6, Math.PI / 2); T.act(piper, 'smile', addPose(walk(d, 2.4 * piper.scale.x), playPose(t)), 0.8); flowNotes(t, piper.position.clone().add(v3(0.6, 2.8, 0)), v3(-1, 0, 0), 1);
      kids.forEach((k, i) => { const x = 6 + d - 2.2 - i * 1.5; put(k, x, -6 + ((i % 2) - 0.5) * 0.9, Math.PI / 2); T.act(k, 'sleepy', addPose(walk(x * 1.3, 2.4 * k.scale.x, 0.6), SLEEP(t, i)), 0.4); });
      S('y100', '100 YEARS AGO', null, sc.start + 0.1, { x: 540, y: 300, size: 74, banner: true, dur: 3.6 });
      C = shots(t, sc.start, [[vs('ago') + 2.0, () => ({ cam: v3(6 + d - 3.5, 2.4, 1.5).add(camBreath(t, 0.02)), look: v3(6 + d - 3, 1.6, -6), fov: 50 })], [99, glide(v3(6 + d - 16, 7, 4), v3(6 + d - 14, 6.4, 3), v3(6 + d - 2, 1.4, -6), null, 52)]]); break; }
    case 3: { const k = clamp((t - vs('tonight') - 1.2) / 2.0); town.setNight(1 - k * 0.85); parents.forEach((p, i) => { const sx = [-12, -1.5, 12, 6][i]; const d = travel(t, vs('tonight') + 0.6 + i * 0.25, 1.0, 3.0); put(p, sx, -8 - d, Math.PI); p.visible = d < 2.9; T.act(p, 'worried', walk(d * 2, 2.4 * p.scale.x), 1); });
      S('lock', 'LOCKED', null, vs('tonight') + 2.0, { x: 540, y: 320, size: 92, color: '#ff8a5a', banner: true, dur: 1.6 });
      C = shots(t, sc.start, [[vs('tonight') + 1.8, push(v3(0, 3.2, 6), v3(0, 2.2, -12), 54, 0.12)], [99, glide(v3(10, 8, 9), v3(8, 7.4, 8), v3(0, 3, -14), null, 54)]]); break; }
    case 4: { fogFar = 260; const pp = v3(40, 0, -6); put(piper, pp.x, pp.z, -Math.PI / 2); T.act(piper, 'smile', playPose(t), 0.6); flowNotes(t, pp.clone().add(v3(-0.6, 2.8, 0)), v3(-1, 0, 0), 1);
      if (t > vs('midnight') + 1.5) parade(vs('midnight') + 1.5, 2.6, true, -2);
      C = shots(t, sc.start, [[vs('midnight') + 1.5, push(v3(pp.x - 6.5, 1.3, pp.z + 3.2), v3(pp.x, 2.6, pp.z), 48, 0.15)], [99, glide(v3(4, 3.4, 4), v3(5, 3.2, 3.4), v3(-2, 1.4, -6), v3(4, 1.4, -6), 52)]]); break; }
    case 5: { const awake = t > vs('feels') - 0.1; inside = true; night = 1; bwin.forEach(m => m.color.setHex(0x1a2a5a)); nightLamp.intensity = 1.4;
      if (!awake) { put(lena, BX - 1.0, -1.0, Math.PI / 2, 0.85); lena.rotation.z = Math.PI / 2; lena.rotation.y = 0; lena.position.set(BX - 0.4, 1.25, -1.2); T.act(lena, 'sleepy', { headX: 0 }, 0.2); }
      else { put(lena, BX - 0.2, -0.6, 0.3, 0.0); T.act(lena, t > vs('feels') + 1.6 ? 'surprise' : 'confused', t > vs('feels') + 1.6 ? { headY: 1.2 } : { armRx: -0.6, headX: 0.3 }, 1); }
      if (t > vs('feels') + 1.6) { inside = false; night = 0; nightLamp.intensity = 0; parade(vs('feels') + 1.0, 2.6, true, -10); }
      C = shots(t, sc.start, [[vs('except') + 1.4, glide(v3(BX + 2.4, 3.2, 2.4), v3(BX + 2.0, 3.0, 2.0), v3(BX - 0.6, 1.0, -1.2), null, 50)], [vs('feels'), objCam(v3(BX + 0.9, 1.05, -2.15), 0.2, 1.4, 0.6, 40, 0.18)],
        [vs('feels') + 1.6, cu(lena, { ang: 0.2, d: 6.2, zoom: 0.15 })], [99, glide(v3(-1, 3.4, 4), v3(0, 3.2, 3.4), v3(4, 1.2, -6), v3(8, 1.2, -6), 52)]]); break; }
    case 6: { fogFar = 220; const u = clamp((t - sc.start) / (sc.end - sc.start)); const x = lerp(56, 80, u); put(lenaDay, x, -6, Math.PI / 2); T.act(lenaDay, 'determined', walk(x * 1.3, 2.4 * lenaDay.scale.x), 1);
      C = shots(t, sc.start, [[vs('follows') + 1.4, () => ({ cam: v3(x + 0.8, 1.6, -2.2).add(camBreath(t, 0.02)), look: v3(x, 1.2, -6), fov: 50 })], [99, push(v3(x - 4, 1.6, -4.0), v3(CAVE.x, 2.4, -6), 50, 0.15)]]); break; }
    case 7: case 8: { inside = true; mood = 'golden'; cavLights.forEach((L, i) => L.intensity = 3.2 + Math.sin(t * 3 + i) * 0.3); life = [cavMotes, ...bunt];
      put(piper, RX, -5, 0, 0.8); T.act(piper, sc.id === 8 ? 'smile' : 'beam', sc.id === 8 && t < vs('grownups') ? mixPose(playPose(t), { armLz: 0.6 }, 0.3) : playPose(t), 0.8); flowNotes(t, v3(RX + 0.6, 3.6, -5), v3(0, 0, 1), 0.9);
      kids.forEach((k, i) => { const a = i / kids.length * Math.PI * 2 + t * 0.5, r = 3.2 + (i % 2) * 1.2; put(k, RX + Math.cos(a) * r, Math.sin(a) * r * 0.8 - 0.5, -a + Math.PI); inst[i].visible = true;
        T.act(k, 'laugh', { armRx: -1.3 + Math.sin(t * 8 + i) * 0.3, armLz: 1.2 + Math.sin(t * 6 + i) * 0.6, legL: Math.sin(t * 8 + i) * 0.4, legR: -Math.sin(t * 8 + i) * 0.4 }, 2); k.position.y = Math.abs(Math.sin(t * 6 + i)) * 0.25; });
      put(lenaDay, RX + 1.0, 6.4, Math.PI); T.act(lenaDay, sc.id === 7 ? 'surprise' : t > vs('grownups') - 0.1 ? 'determined' : 'beam', {}, 1);
      if (sc.id === 7) C = shots(t, sc.start, [[vs('instead') + 1.0, push(v3(RX + 1.0, 2.6, 8.6), v3(RX, 2.2, 0), 58, 0.2)], [99, cu(lenaDay, { ang: 0.15, d: 6.0, zoom: 0.18 })]]);
      else C = shots(t, sc.start, [[vs('forgot') + 2.2, cu(piper, { ang: 0.1, d: 6.2, zoom: 0.15 })], [vs('grownups'), glide(v3(RX - 6, 3.2, 5), v3(RX - 5, 3.0, 4.2), v3(RX, 1.4, 0), null, 54)], [99, cu(lenaDay, { ang: 0.2, d: 6.0, zoom: 0.2 })]]); break; }
    case 9: { mood = 'bright'; sky2 = [0x6ab0f0, 0xfff0dc]; fogC = 0xd8e0e8; fogFar = 600; town.setNight(0); moon.visible = false; parade(sc.start, 2.0, false, -16); kids.forEach((k, i) => inst[i].visible = true);
      const px = -16 + (t - sc.start) * 2.0 + 2.6; put(piper, px, -6, Math.PI / 2); T.act(piper, 'beam', addPose(walk(px * 1.2, 2.4 * piper.scale.x), playPose(t)), 1); flowNotes(t, v3(px + 0.6, 2.8, -6), v3(-1, 0, 0), 1);
      put(lenaDay, px - 1.8, -4.6, Math.PI / 2); T.act(lenaDay, 'laugh', walk(px * 1.3, 2.4 * lenaDay.scale.x), 1.4);
      const join = t > vs('sang') - 0.2; parents.forEach((p, i) => { put(p, [-10, 2, 10, -4][i], -9.6, 0); T.act(p, join ? 'laugh' : 'surprise', join ? { armLz: 2.4 + Math.sin(t * 7 + i) * 0.3, armRz: -2.4 } : take(t, vs('morning') + 0.8 + i * 0.2, 1), 1.2); });
      if (join) { const f = clamp((t - vs('sang')) / 0.8); ban.rotation.z = -f * 1.45; ban.position.y = -f * 0.2; S('sing', '♪ ♫ ♪', null, vs('sang') + 0.3, { x: 540, y: 330, size: 110, color: '#ffd24a', banner: true, dur: 2.2 }); }
      C = shots(t, sc.start, [[vs('morning') + 1.5, () => ({ cam: v3(px + 5, 2.4, -1.4).add(camBreath(t, 0.02)), look: v3(px - 2, 1.4, -6), fov: 54, raw: true })], [vs('sang'), push(v3(-2, 2.8, -3.4), v3(-2, 2.0, -9.6), 52, 0.12)], [99, glide(v3(8, 3.6, 2), v3(9, 3.4, 1.4), v3(3.4, 3.0, -8.2), null, 50)]]); break; }
    case 10: { mood = 'golden'; sky2 = [0xff9a5e, 0xffe8c0]; fogC = 0xe0c8a0; fogFar = 600; town.setNight(0); moon.visible = false; ban.rotation.z = -1.45; ban.position.y = -0.2;
      kids.forEach((k, i) => { const a = i / 8 * Math.PI * 2 + t * 0.6; put(k, Math.cos(a) * 3.4, -6 + Math.sin(a) * 2.2, -a); inst[i].visible = true; T.act(k, 'laugh', { armRx: -1.3, armLz: 1.4 + Math.sin(t * 6 + i) * 0.5 }, 2); });
      put(piper, 0, -6, 0); T.act(piper, 'beam', playPose(t), 1); flowNotes(t, v3(0.6, 2.8, -6), v3(0, 0, 1), 1);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(2, 4, 4), v3(8, 18, 24), v3(0, 1.6, -6), v3(0, 0, -10), 52, 'in')], [99, glide(v3(8, 18, 24), v3(12, 32, 48), v3(0, 0, -10), v3(0, 0, -30), 52)]]);
      kin = ['What', 'song', 'would', 'YOU', 'play?']; break; }
  }
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x1a1420 : fogC); scene.fog.far = fogFar;
  updateAll(life, t); outLife[0].visible = !inside && mood !== 'night'; cavMotes.visible = life.includes?.(cavMotes) ?? false; clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, night, sty, styAmt, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#ffd24a', '#fff', '#ffd24a', '#fff'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
