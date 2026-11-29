// "In This World, Wolves Are the Ones Who Are Afraid of the Forest…" — Red Riding Hood reversed (old tale = public domain, story is ours).
// Forest + den clearing (x 0) · lost clearing (36,-44) · path between · den interior (x 2400). Uses story_kit, forest_kit, fable animals.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treePine, treeRound, canvasTex } from '../../shared/world_kit.js';
import { rug } from '../../shared/interior_kit.js';
import { makeForest, fireflies } from '../../shared/forest_kit.js';
import { E, clamp, lerp, walk, run, travel, gestureW, take, mixPose, addPose, camBreath, hash, turnTo } from '../../shared/motion_kit.js';
import { birds, windSway, smoke, motes, butterflies, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, rig, glb } = stage;
const [basketM, sandM, logM, rockerM] = await Promise.all(['basket', 'sandwich', 'log', 'rocker'].map(n => glb(n, 1.8)));
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 900, 120, 4); scene.add(clouds);
scene.fog = new THREE.Fog(0xc8d8c0, 30, 260);
// stars (child of the sky dome, so they follow the camera) + the one bright star that points home
const stars = (() => { const n = 500, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = hash(i) * 6.283, e = 0.15 + hash(i + 99) * 1.2; p[i * 3] = Math.cos(a) * Math.cos(e) * 2000; p[i * 3 + 1] = Math.sin(e) * 2000; p[i * 3 + 2] = Math.sin(a) * Math.cos(e) * 2000; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const m = new THREE.PointsMaterial({ color: 0xffffff, size: 5, sizeAttenuation: false, transparent: true, fog: false, depthWrite: false }); const s = new THREE.Points(g, m); s.userData.noBlock = true; sky.add(s); return s; })();
const LOG_X = 20, LOG_Z = -22.5; const homeStar = new THREE.Sprite(new THREE.SpriteMaterial({ map: canvasTex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 2, 64, 64, 64); r.addColorStop(0, '#ffffff'); r.addColorStop(0.15, '#fff6c8'); r.addColorStop(0.4, 'rgba(255,220,140,0.35)'); r.addColorStop(1, 'rgba(255,220,140,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); }), transparent: true, depthWrite: false, fog: false }));
homeStar.scale.setScalar(5); homeStar.position.set(LOG_X - 20, 26, LOG_Z + 40); homeStar.renderOrder = 5; scene.add(homeStar);

// ================= FOREST =================
const LOST = v3(36, 0, -44), LOG = v3(20, 0, -22.5), DEN = v3(0, 0, -7);
const forest = makeForest({ center: v3(0, 0, -10), radius: 140, seed: 21, clear: [{ x: 0, z: 0, r: 12 }, { x: LOST.x, z: LOST.z, r: 7 }, { x: 0, z: -8, r: 8 }], paths: [[LOST.x, LOST.z, 4, -4, 3.2]] }); scene.add(forest.group);
// den: a rocky hill with a dark cave mouth (faces +z)
const denG = new THREE.Group(); { const rm = mat(0x7a7268, { roughness: 0.95, flatShading: true }); [[0, 2.6, -3.2, 4.2], [-3.6, 1.8, -2.2, 2.8], [3.8, 2.0, -2.4, 3.0], [-1.8, 4.4, -4.2, 2.6], [2.2, 4.2, -4.4, 2.4], [-5.6, 0.9, -0.8, 1.6], [5.4, 1.0, -1.0, 1.7]]
  .forEach(([x, y, z, s], i) => { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 1), rm); r.position.set(x, y, z); r.rotation.set(i, i * 2, 0); r.scale.y = 0.8; r.castShadow = r.receiveShadow = true; denG.add(r); });
  const mouth = new THREE.Mesh(new THREE.CircleGeometry(1.5, 24), new THREE.MeshBasicMaterial({ color: 0x0c0806 })); mouth.scale.set(1, 1.25, 1); mouth.position.set(0, 1.5, 0.9); mouth.name = 'ok:caveMouth'; denG.add(mouth);
  const glowM = new THREE.Mesh(new THREE.CircleGeometry(0.9, 20), new THREE.MeshBasicMaterial({ color: 0xff9a40, transparent: true, opacity: 0.35 })); glowM.position.set(0, 1.1, 0.95); glowM.name = 'ok:caveGlow'; denG.add(glowM); denG.userData.glow = glowM; }
denG.position.copy(DEN); scene.add(denG);
const heroTrees = [[-9, -3, 'p'], [8.5, -2, 'r'], [-11, 6, 'r'], [10, 7, 'p'], [41, -48, 'p'], [30, -50, 'r'], [7, 12, 'p'], [-6, 13, 'p']].map(([x, z, k], i) => { const t = k === 'p' ? treePine(i + 70, 2.2) : treeRound(i + 70, 1.6); t.position.set(x, 0, z); scene.add(t); return windSway(t, i, 0.7); });
const logSeat = logM; logSeat.scale.setScalar(2.2); logSeat.position.copy(LOG); scene.add(logSeat);
const outBasket = basketM.clone(); outBasket.scale.setScalar(2.0); outBasket.position.set(0.6, 0, -4.6); scene.add(outBasket);
const noteTex = canvasTex(256, 160, (g, w, h) => { g.fillStyle = '#fbf4e0'; g.fillRect(0, 0, w, h); g.fillStyle = '#3a2a1a'; g.font = 'italic bold 34px Georgia, serif'; g.textAlign = 'center'; g.fillText('From Ruth.', w / 2, 62); g.font = 'italic 26px Georgia, serif'; g.fillText('Tell her I said hi ♥', w / 2, 110); });
const note = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.31), new THREE.MeshStandardMaterial({ map: noteTex, roughness: 0.8 })); note.name = 'ok:note'; note.rotation.set(-1.1, 0.2, 0); note.position.set(0.75, 0.74, -4.45); scene.add(note);
const sands = [0, 1].map(i => { const s = sandM.clone(); s.scale.setScalar(1.6); s.position.set(0.35 + i * 0.4, 0.66, -4.7); scene.add(s); return s; });
const walkSand = sandM.clone(); walkSand.scale.setScalar(1.5); scene.add(walkSand);
const fly = butterflies(1, v3(0, 0, 0), 0.35, 0x6ab0ff, 3); scene.add(fly);
const dayLife = [birds(7, v3(0, 40, -30), 30, 3), ...heroTrees, fly], nightLife = [fireflies(60, { x0: -14, x1: 14, y0: 0.4, y1: 3, z0: -10, z1: 12 }), fireflies(40, { x0: LOG.x - 8, x1: LOG.x + 8, y0: 0.4, y1: 3, z0: LOG.z - 8, z1: LOG.z + 8 }, 0xfff2a0, 4), ...heroTrees];
[...new Set([...dayLife, ...nightLife])].forEach(o => o.parent || scene.add(o));

// ================= DEN INTERIOR (x 2400) =================
const RX = 2400;
const rockTex = canvasTex(1024, 512, (g, w, h) => { let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; g.fillStyle = '#5a4a3e'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.fillStyle = ['#4a3c32', '#6a584a', '#3e322a', '#7a6656'][i % 4]; g.globalAlpha = 0.5; g.beginPath(); g.ellipse(r() * w, r() * h, 10 + r() * 50, 6 + r() * 30, r() * 3, 0, 7); g.fill(); } });
const dome = new THREE.Mesh(new THREE.SphereGeometry(7.5, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), mat(0xffffff, { map: rockTex, roughness: 0.95, side: THREE.BackSide })); dome.scale.y = 0.75; dome.position.set(RX, 0, 0); dome.receiveShadow = true; scene.add(dome);
const dfloor = new THREE.Mesh(new THREE.CircleGeometry(7.6, 40), mat(0x5a4636, { roughness: 1 })); dfloor.rotation.x = -Math.PI / 2; dfloor.position.set(RX, 0.005, 0); dfloor.receiveShadow = true; scene.add(dfloor);
const drug = rug(0x7a3a2a); drug.scale.set(2.4, 1, 1.8); drug.position.set(RX + 0.6, 0.02, 1.3); scene.add(drug);
const FIRE = v3(RX, 0, -0.6); const fire = new THREE.Group(); { const lm = mat(0x4a2e1a, { roughness: 0.9 }); for (let i = 0; i < 5; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 1.1, 8), lm); l.rotation.set(Math.PI / 2 - 0.25, i * 1.26, 0); l.position.set(Math.sin(i * 1.26) * 0.25, 0.18, Math.cos(i * 1.26) * 0.25); fire.add(l); }
  for (let i = 0; i < 9; i++) { const st = new THREE.Mesh(new THREE.DodecahedronGeometry(0.17, 0), mat(0x6a6460, { flatShading: true })); st.position.set(Math.sin(i * 0.7) * 0.75, 0.08, Math.cos(i * 0.7) * 0.75); fire.add(st); }
  fire.userData.flames = [0xffd060, 0xff8a2a, 0xff5a1a].map((c, i) => { const f = new THREE.Mesh(new THREE.ConeGeometry(0.32 - i * 0.07, 0.9 + i * 0.25, 10), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.85, depthWrite: false })); f.position.y = 0.55 + i * 0.1; f.userData.noBlock = true; fire.add(f); return f; }); }
fire.position.copy(FIRE); scene.add(fire); const fireL = new THREE.PointLight(0xff9a4a, 0, 16, 1.5); fireL.position.copy(FIRE).add(v3(0, 1.2, 0)); scene.add(fireL);
const denSmoke = smoke(FIRE.clone().add(v3(0, 1.2, 0)), { height: 3, color: 0x8a7a6a }); scene.add(denSmoke);
const rocker = rockerM; rocker.position.set(RX - 2.4, 0, -1.6); rocker.rotation.y = 0.9; scene.add(rocker);
// the scary shadow on the wall: a giant hooded figure with teeth (Grandma's story)
const shadowTex = canvasTex(512, 768, (g, w, h) => { const bg = g.createRadialGradient(w / 2, h * 0.55, 40, w / 2, h * 0.55, w * 0.75); bg.addColorStop(0, 'rgba(255,150,60,0.95)'); bg.addColorStop(1, 'rgba(255,120,40,0)'); g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = '#000'; g.beginPath(); g.moveTo(w * 0.5, 40); g.bezierCurveTo(w * 0.86, 60, w * 0.9, 300, w * 0.78, 330); g.lineTo(w * 0.98, h); g.lineTo(w * 0.02, h); g.lineTo(w * 0.22, 330); g.bezierCurveTo(w * 0.1, 300, w * 0.14, 60, w * 0.5, 40); g.fill();
  g.fillStyle = '#ff3a2a'; for (const x of [0.38, 0.62]) { g.beginPath(); g.ellipse(w * x, 210, 24, 14, 0, 0, 7); g.fill(); } g.fillStyle = '#fff'; for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(w * 0.33 + i * 26, 270); g.lineTo(w * 0.33 + i * 26 + 13, 305); g.lineTo(w * 0.33 + i * 26 + 26, 270); g.fill(); } });
const wallShadow = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 6.3), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, opacity: 0.8, depthWrite: false })); wallShadow.position.set(RX + 0.2, 3.2, -5.9); wallShadow.name = 'ok:wallShadow'; wallShadow.userData.noBlock = true; scene.add(wallShadow);
const photoTex = canvasTex(256, 320, (g, w, h) => { g.fillStyle = '#e8d8b0'; g.fillRect(0, 0, w, h); g.fillStyle = '#b8a078'; g.fillRect(14, 14, w - 28, h - 70);
  g.fillStyle = '#6a8a4a'; g.fillRect(14, 170, w - 28, 80); g.fillStyle = '#c82a2a'; g.beginPath(); g.moveTo(160, 70); g.lineTo(200, 230); g.lineTo(120, 230); g.fill(); g.fillStyle = '#e8c8a0'; g.fillRect(146, 92, 28, 26);
  g.fillStyle = '#9a9aa6'; g.fillRect(56, 130, 50, 44); g.fillRect(62, 174, 38, 50); g.beginPath(); g.moveTo(58, 130); g.lineTo(66, 108); g.lineTo(74, 130); g.fill(); g.beginPath(); g.moveTo(88, 130); g.lineTo(96, 108); g.lineTo(104, 130); g.fill();
  g.fillStyle = '#3a2a1a'; g.font = 'italic bold 28px Georgia, serif'; g.textAlign = 'center'; g.fillText('June & Ruth · 1964', w / 2, h - 22); });
const photo = new THREE.Group(); { const fr = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.76, 0.04), mat(0x7a5a3a)); const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.52, 0.66), new THREE.MeshStandardMaterial({ map: photoTex, roughness: 0.7 })); pic.position.z = 0.04; pic.name = 'ok:photo'; photo.add(fr, pic); } scene.add(photo);
const denMotes = motes(60, { x0: RX - 4, x1: RX + 4, y0: 0.4, y1: 4, z0: -4, z1: 4 }, 0xffc890, 0.035, 8); scene.add(denMotes);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x3a2a1a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const wolf = (seed, scale, fur, light, ex = {}) => mk({ seed, scale, skin: fur, animal: { kind: 'wolf', light }, shirt: 'tee', pants: 0x3a3a4a, ...ex });
const pip = wolf(1, 0.3, 0x8e8e9c, 0xe4e4ec, { color: 0x6ab0e0, sleeve: 0x6ab0e0, scarf: 0x3ab06a });
const bram = wolf(2, 0.36, 0x6a6a76, 0xd8d8e0, { color: 0xe0a040, sleeve: 0xe0a040 });
const lulu = wolf(3, 0.33, 0xb4b4be, 0xf4f4f8, { color: 0xd86aa0, sleeve: 0xd86aa0, bowtie: 0xffd23a });
const gw = wolf(4, 0.5, 0xb8b8c2, 0xf0f0f4, { shirt: 'jacket', color: 0x7a5a9a, sleeve: 0x7a5a9a, pants: 0x4a3a5a, glasses: 'round', scarf: 0xe0a040, face: { lashes: true } });
const rosie = mk({ seed: 5, scale: 0.42, skin: 0xe0ac69, shirt: 'tee', color: 0xf4efe4, sleeve: 0xf4efe4, pants: 0x3a4a6a, shoes: 0x6a3a1a, hair: { style: 'bob', color: 0x5a2e14 }, hat: 'hood', hatColor: 0xd82828, cape: 0xd82828, face: { lashes: true, freckles: true } });
const ruth = mk({ seed: 6, scale: 0.54, skin: 0xf2d2b4, shirt: 'coat', color: 0x5a6a8a, sleeve: 0x5a6a8a, pants: 0x4a4a5a, hair: { style: 'bun', color: 0xf0f0f0 }, glasses: 'round', cape: 0xb82a2a, face: { lashes: true } });
const youngJune = wolf(7, 0.3, 0xb4b4be, 0xf4f4f8, { color: 0x9a7ab8, sleeve: 0x9a7ab8 }); // Grandma as a cub (flashback)
const youngRuth = mk({ seed: 8, scale: 0.42, skin: 0xf2d2b4, shirt: 'tee', color: 0xf4efe4, sleeve: 0xf4efe4, pants: 0x4a4a5a, hair: { style: 'ponytail', color: 0xc8a060 }, hat: 'hood', hatColor: 0xd82828, cape: 0xd82828, face: { lashes: true } });
const ALL = [pip, bram, lulu, gw, rosie, ruth, youngJune, youngRuth];
const rb = basketM.clone(); rb.scale.setScalar(3.4); rb.position.set(0, -2.1, 0.35); rosie.userData.P.armL.add(rb);
const T = storyTools(stage, TL, { W: [gw], P: [pip], R: [rosie, ruth] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /red|hood/i.test(w) ? '#ff5a4a' : /afraid|scariest|monsters/i.test(w) ? '#b48aff' : /star|home/i.test(w) ? '#ffd24a' : null;

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); outBasket.visible = note.visible = false; sands.forEach(s => s.visible = false); walkSand.visible = false; photo.visible = false; wallShadow.visible = false;
  sky.visible = clouds.visible = true; stars.material.opacity = 0; homeStar.visible = false; fireL.intensity = 0; forest.setNight(0); denG.userData.glow.material.opacity = 0.35; fly.visible = false;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, 0), fov: 55 }, mood = 'bright', life = dayLife, inside = false, night = 0, sty = 'none', styAmt = 0, kin = null, sky2 = [0x5aa8f0, 0xfff0dc], fogC = 0xc8d8c0;
  const denInside = () => { inside = true; night = 1; mood = 'golden'; life = [denSmoke, denMotes]; fireL.intensity = 3.2 + Math.sin(t * 13) * 0.4 + Math.sin(t * 7.1) * 0.3;
    fire.userData.flames.forEach((f, i) => { f.scale.set(1 + Math.sin(t * 11 + i) * 0.08, 1 + Math.sin(t * 9 + i * 2) * 0.18, 1); f.rotation.y = t * (1 + i); });
    put(gw, RX - 2.4, -1.6, 0.9, sitY(gw, 0.95)); rocker.rotation.x = Math.sin(t * 1.3) * 0.05; };
  const cubsOnRug = (face, pose = {}) => [[pip, RX + 0.3, 1.2, -0.5], [bram, RX + 1.3, 1.6, -0.7], [lulu, RX + 0.9, 0.5, -0.8]].forEach(([c, x, z, ry], i) => { put(c, x, z, Math.PI + ry, sitY(c, 0.25)); T.act(c, face, addPose(SIT, pose), 1.2); });
  switch (sc.id) {
    case 1: { mood = 'golden'; sky2 = [0x5a6aa8, 0xffb070]; fogC = 0x8a7a6a;
      [[pip, -0.4, 4.0, 0.1], [bram, 0.7, 4.4, -0.1], [lulu, 1.6, 4.1, -0.2]].forEach(([c, x, z, ry], i) => { put(c, x, z, ry); T.act(c, 'scared', { armLx: -0.6, armRx: -0.6, headX: -0.1, bodyX: 0.08 }, 1.6); });
      C = shots(t, 0, [[1.4, push(v3(0.7, 1.45, 7.4), v3(0.6, 1.15, 4.2), 50, 0.12)], [99, push(v3(0.6, 1.7, 1.2), v3(0.5, 1.6, 16), 52, 0.18)]]); break; }
    case 2: { denInside(); cubsOnRug(t > vs('taller') + 2.3 ? 'scared' : 'surprise', t > vs('taller') + 2.6 ? { armLx: -1.6, armRx: -1.6 } : {});
      T.act(gw, t > vs('taller') ? 'evil' : 'smile', addPose(SIT, t > vs('taller') ? mixPose({}, { armLz: 2.6, armRz: -2.6, headX: -0.15 }, gestureW(t, vs('taller') + 0.1, 1.6)) : {}), 0.7);
      wallShadow.visible = t > vs('taller') + 1.8; const hideSmoke = wallShadow.visible; wallShadow.material.opacity = 0.9 + Math.sin(t * 13) * 0.06; wallShadow.scale.setScalar(1 + clamp((t - vs('taller') - 1.8) / 0.6) * 0.15);
      S('rawr', 'RAWR!', v3(RX + 0.2, 4.4, -5.8), vs('taller') + 2.0, { size: 104, color: '#ff4a3a', banner: true, dur: 1.5 });
      C = shots(t, sc.start, [[vs('night') + 1.6, glide(v3(RX + 3.0, 4.4, 3.8), v3(RX + 2.6, 4.2, 3.3), v3(RX - 0.8, 0.8, -0.6), null, 56)], [vs('taller'), push(v3(RX + 2.2, 1.5, -1.2), v3(RX + 0.8, 0.7, 1.1), 50, 0.12)],
        [vs('taller') + 1.8, T.cu(gw, { ang: 0.1, d: 6.2, zoom: 0.15 })], [vs('taller') + 3.1, push(v3(RX + 0.4, 1.3, 4.6), v3(RX + 0.2, 3.9, -5.9), 64, 0.12)], [99, push(v3(RX + 2.2, 1.5, -1.2), v3(RX + 0.8, 0.7, 1.1), 50, 0.12)]]); break; }
    case 3: { denInside(); cubsOnRug('worried'); T.act(gw, 'smile', SIT, 0.5); put(pip, RX + 0.3, 1.2, Math.PI - 0.3, sitY(pip, 0.25)); T.act(pip, 'scared', addPose(SIT, { armLx: -1.4, armRx: -1.4, headX: 0.1 }), 1.8);
      S('small', 'SMALLEST', headP(pip).add(v3(0, 0.6, 0)), vs('pip') + 0.3, { size: 70, banner: true, dur: 2.2 });
      C = shots(t, sc.start, [[vs('pip') + 1.3, T.cu(pip, { ang: -0.2, d: 7.0, zoom: 0.15 })], [99, push(v3(RX + 0.9, 2.3, -1.9), v3(RX + 0.7, 0.5, 1.1), 50, 0.12)]]); break; }
    case 4: { const lostK = clamp((t - vs('trouble') + 0.4) / 1.0); mood = lostK > 0.5 ? 'whisper' : 'bright'; sky2 = lostK > 0.5 ? [0x8090a8, 0xd8d0c0] : sky2; fogC = lostK > 0.5 ? 0x8a9a8a : fogC;
      const runU = clamp((t - sc.start) / (vs('trouble') - sc.start)); const p0 = v3(4, 0, -4), p1 = v3(LOST.x, 0, LOST.z); const pp = p0.clone().lerp(p1, E.inOut(runU));
      const dir = Math.atan2(p1.x - p0.x, p1.z - p0.z); put(pip, pp.x, pp.z, t < vs('trouble') - 0.1 ? dir : dir + Math.sin((t - vs('trouble')) * 3) * 1.4);
      T.act(pip, t < vs('trouble') - 0.1 ? 'beam' : 'worried', t < vs('trouble') - 0.1 ? addPose(run(pp.distanceTo(p0), 2.4 * pip.scale.x * 1.4), { armLx: -1.8 }) : { headX: 0.1 }, 1.4);
      fly.visible = t < vs('trouble'); fly.position.copy(pp).addScaledVector(v3(Math.sin(dir), 0, Math.cos(dir)), 1.2).add(v3(0, 1.5, 0));
      if (t > vs('trouble')) S('q', '?!', headP(pip).add(v3(0, 0.7, 0)), vs('trouble') + 0.1, { size: 110, color: '#ffd24a' });
      C = shots(t, sc.start, [[vs('chase') + 1.6, () => { const fw = v3(Math.sin(dir), 0, Math.cos(dir)), sd = v3(Math.cos(dir), 0, -Math.sin(dir)); return { cam: pp.clone().addScaledVector(sd, -3.4).addScaledVector(fw, 0.8).add(v3(0, 1.3, 0)).add(camBreath(t, 0.03)), look: pp.clone().addScaledVector(fw, 0.2).add(v3(0, 0.9, 0)), fov: 52 }; }],
        [vs('trouble'), () => { const fw = v3(Math.sin(dir), 0, Math.cos(dir)); return { cam: pp.clone().addScaledVector(fw, -3.4).add(v3(0.4, 1.9, 0)).add(camBreath(t, 0.02)), look: pp.clone().addScaledVector(fw, 9).add(v3(0, 1.1, 0)), fov: 58 }; }], [99, T.cu(pip, { ang: 0.4, d: 7.2, zoom: 0.18 })]]); break; }
    case 5: { mood = 'whisper'; sky2 = [0x8090a8, 0xd8d0c0]; fogC = 0x7a8a7a; put(pip, LOST.x, LOST.z, -2.6); const tRev = vs('eat') - 0.15;
      T.act(pip, t > vs('please') ? 'scared' : 'surprise', t > vs('please') - 0.1 ? { armLx: -2.6, armRx: -2.6, bodyX: 0.15 } : take(t, vs('steps') + 0.2, 1), 2.0);
      const rr = travel(t, vs('steps') + 0.6, 2.2, 4.2); put(rosie, LOST.x - 6.5 + rr * 0.9, LOST.z - 4.8 + rr * 0.55, Math.atan2(0.9, 0.55)); T.act(rosie, t > tRev ? 'laugh' : 'smile', t > tRev ? mixPose({}, { armRx: -1.0 }, gestureW(t, tRev + 0.2, 0.8)) : walk(rr * 2, 2.4 * rosie.scale.x));
      if (t > vs('please')) S('shk', '!!', headP(pip).add(v3(0, 0.6, 0)), vs('please'), { size: 100, color: '#ffd24a', dur: 1.0 });
      C = shots(t, sc.start, [[vs('steps') + 1.0, T.cu(pip, { ang: 0.6, d: 6.5, zoom: 0.2 })], [vs('please'), push(v3(LOST.x + 1.6, 1.5, LOST.z + 2.8), v3(LOST.x - 5.5, 1.6, LOST.z - 4.6), 42, 0.2)],
        [tRev, T.cu(pip, { ang: -0.2, d: 6.0, zoom: 0.15 })], [99, T.twoShot(pip, rosie, { side: 1, dist: 1.3, min: 3.6, h: 0.9, lookY: 1.2, fov: 52 })]]); break; }
    case 6: { const sandT = vs('sandwich'); const walkU = clamp((t - sc.start) / (sandT - sc.start)); const a = v3(LOST.x - 1, 0, LOST.z + 2), b = v3(LOG.x + 1.5, 0, LOG.z - 1.5); const p = a.clone().lerp(b, walkU); const dir = Math.atan2(b.x - a.x, b.z - a.z);
      const starK = clamp((t - (sandT + 1.4)) / 0.6); mood = starK > 0.5 ? 'night' : 'golden'; night = 0; sky2 = starK > 0.5 ? [0x0c1638, 0x2a3a6a] : [0xff9a5e, 0xffe0b0]; fogC = starK > 0.5 ? 0x1a2038 : 0xd8b890; forest.setNight(starK);
      stars.material.opacity = starK; homeStar.visible = starK > 0; homeStar.material.opacity = starK; life = starK > 0.5 ? nightLife : dayLife;
      if (t < sandT) { put(rosie, p.x + 0.9, p.z, dir); put(pip, p.x - 0.5, p.z + 0.4, dir); T.act(rosie, 'smile', t > vs('rosie') + 1.3 ? mixPose(walk(p.length() * 1.3, 2.4 * rosie.scale.x), { armRx: -1.9, armRz: -0.6 }, gestureW(t, vs('rosie') + 1.4, 0.8)) : walk(p.length() * 1.3, 2.4 * rosie.scale.x)); T.act(pip, 'smile', walk(p.length() * 1.6, 2.4 * pip.scale.x)); }
      else { put(rosie, LOG.x - 0.45, LOG.z, 0.4, sitY(rosie, 1.1)); put(pip, LOG.x + 0.45, LOG.z, -0.3, sitY(pip, 1.1)); const up = starK > 0.3;
        T.act(rosie, 'beam', addPose(SIT, up ? { armRx: -2.7, armRz: -0.3, headX: -0.4 } : { armRx: -1.2 }), 0.8); T.act(pip, up ? 'surprise' : 'beam', addPose(SIT, up ? { headX: -0.45 } : { armLx: -1.3 }), 1.2);
        walkSand.visible = !up; walkSand.position.copy(pip.position).add(v3(0.2, 1.55, 0.35)); }
      if (starK > 0.3) S('home', 'HOME →', null, sandT + 1.5, { x: 300, y: 330, size: 70, color: '#ffd24a', banner: true, dur: 1.4 });
      C = shots(t, sc.start, [[vs('rosie') + 1.3, () => ({ cam: p.clone().add(v3(-3.4, 1.8, 2.4)).add(camBreath(t, 0.02)), look: p.clone().add(v3(0.4, 1.2, -0.2)), fov: 50 })], [sandT, T.cu(rosie, { ang: -0.35, d: 7.2, zoom: 0.15 })],
        [sandT + 1.4, push(v3(LOG.x + 1.4, 1.9, LOG.z + 4.4), v3(LOG.x, 1.2, LOG.z), 46, 0.15)], [99, glide(v3(LOG.x + 0.6, 1.5, LOG.z - 2.8), v3(LOG.x + 0.7, 1.4, LOG.z - 3.1), v3(LOG.x - 3, 3.4, LOG.z + 9), null, 56)]]); break; }
    case 7: { mood = 'night'; night = 0; sky2 = [0x0c1638, 0x2a3a6a]; fogC = 0x1a2038; forest.setNight(1); stars.material.opacity = 1; life = nightLife; denG.userData.glow.material.opacity = 0.7;
      const turnK = clamp((t - vs('edge') - 1.2) / 0.5); put(pip, 2.2, -3.2, -2.4 + turnK * 2.8); T.act(pip, turnK > 0.5 ? 'sad' : 'smile', {}, 1);
      put(rosie, 5.2, -6.0, 0.8); rosie.visible = t < vs('edge') + 1.0; T.act(rosie, 'smile', { armRz: -2.6 + Math.sin(t * 8) * 0.3 });
      C = shots(t, sc.start, [[vs('edge') + 1.5, push(v3(-2.4, 2.0, 1.6), v3(3.2, 1.2, -4.6), 48, 0.12)], [99, push(v3(1.6, 1.1, -1.6), v3(8, 1.4, -10.0), 46, 0.15)]]); break; }
    case 8: { denInside(); cubsOnRug('surprise'); const flash = t > vs('sixty') + 1.1 && t < vs('madeup') - 0.3;
      if (t < vs('photo')) { put(pip, RX - 1.2, -0.4, -2.2); T.act(pip, 'beam', mixPose({}, { armLz: 2.2, armRz: -2.2 }, gestureW(t, vs('tells') + 0.2, 1.0)), 2); }
      else { put(pip, RX - 1.6, -0.9, -2.2); T.act(pip, 'surprise', {}, 1); }
      const holding = t > vs('photo') + 0.3; T.act(gw, t > vs('madeup') ? 'smile' : t > vs('hood') - 0.05 ? (t > vs('sixty') ? 'sad' : 'surprise') : 'smile', addPose(SIT, holding ? { armLx: -1.3, armRx: -1.3, headX: 0.25 } : {}), 0.5);
      photo.visible = holding; if (holding) { gw.updateMatrixWorld(true); photo.position.copy(gw.position).add(v3(0.75, 1.75, 0.5)); photo.rotation.set(-0.35, 0.9, 0); }
      if (t > vs('madeup') + 1.6) { put(pip, RX - 1.9, -1.05, -2.3); T.act(pip, 'beam', { armLx: -1.6, armRx: -1.6 }); }
      if (flash) { // sepia flashback: Grandma as a cub walking home with a girl in red, 60 years ago
        inside = false; night = 0; mood = 'golden'; sty = 'sepia'; styAmt = 0.85; life = dayLife; sky2 = [0xff9a5e, 0xffe0b0]; fogC = 0xd8b890; const u = clamp((t - vs('sixty') - 1.1) / 3.0); const p = v3(18 - u * 8, 0, -20 + u * 8);
        put(youngRuth, p.x + 0.7, p.z, -2.3); put(youngJune, p.x - 0.5, p.z + 0.3, -2.3); T.act(youngRuth, 'smile', walk(u * 10, 2.4 * youngRuth.scale.x)); T.act(youngJune, 'beam', walk(u * 12, 2.4 * youngJune.scale.x));
        S('y64', '1964', null, vs('sixty') + 1.15, { x: 540, y: 300, size: 80, banner: true, dur: 2.6 });
        C = { cam: p.clone().add(v3(-3.2, 1.6, -2.6)).add(camBreath(t, 0.02)), look: p.clone().add(v3(0, 1.0, 0)), fov: 46 }; break; }
      C = shots(t, sc.start, [[vs('hood'), glide(v3(RX + 1.8, 2.2, 3.4), v3(RX + 1.2, 2.0, 2.8), v3(RX - 1.6, 1.2, -0.9), null, 50)], [vs('photo'), T.cu(gw, { ang: 0.0, d: 6.0, zoom: 0.25 })],
        [vs('sixty'), objCam(v3(RX - 1.65, 1.75, -1.1), 0.9, 1.4, 0.1, 40, 0.15)], [vs('sixty') + 1.1, T.cu(gw, { ang: 0.25, d: 6.2, zoom: 0.15 })], [vs('madeup') + 1.6, T.cu(gw, { ang: 0.55, d: 7.0, zoom: 0.12 })], [99, push(v3(RX + 0.6, 2.0, 1.6), v3(RX - 2.0, 1.4, -1.4), 48, 0.12)]]); break; }
    case 9: { mood = 'bright'; sky2 = [0x6ab0f0, 0xfff4e0]; fogC = 0xd8e0d0; outBasket.visible = true; sands.forEach(s => s.visible = t > vs('note') - 0.3); note.visible = true;
      [[pip, -0.8, -2.8, 0.6], [bram, -1.8, -3.0, 0.4], [lulu, 1.9, -3.2, -0.5]].forEach(([c, x, z, ry]) => { put(c, x, z, ry); T.act(c, t > vs('note') ? 'beam' : 'surprise', {}, 1.2); });
      put(gw, 2.6, -2.4, t > vs('ruth') ? 0.25 : -0.3); T.act(gw, t > vs('ruth') + 0.3 ? 'beam' : 'surprise', t > vs('ruth') + 0.4 ? { armRz: -2.6 + Math.sin(t * 8) * 0.3 } : {}, 0.6);
      put(ruth, 5.6, 6.6, Math.PI + 0.45); put(rosie, 4.5, 6.8, Math.PI + 0.35); T.act(ruth, 'beam', { armRz: -2.5 + Math.sin(t * 7) * 0.3 }, 0.5); T.act(rosie, 'laugh', { armLz: 2.5 + Math.sin(t * 9) * 0.3 }, 1.2);
      C = shots(t, sc.start, [[vs('morning') + 1.2, push(v3(4.4, 3.2, 6.4), v3(0.4, 0.8, -4.4), 50, 0.12)], [vs('note'), objCam(v3(0.6, 0.6, -4.6), 0.2, 2.0, 1.1, 42, 0.15)], [vs('ruth'), objCam(v3(0.7, 0.72, -4.5), 0.1, 0.9, 1.0, 40, 0.15)],
        [99, push(v3(1.2, 2.7, -5.0), v3(5.2, 2.0, 6.6), 46, 0.12)]]); break; }
    case 10: { mood = 'golden'; sky2 = [0xff9a5e, 0xffe8c0]; fogC = 0xe0c8a0; outBasket.visible = true;
      [[pip, -0.8, -2.8], [bram, -1.8, -3.0], [lulu, 1.9, -3.2]].forEach(([c, x, z]) => { put(c, x, z, 0.3); T.act(c, 'beam', { armRz: -2.4 + Math.sin(t * 9) * 0.3 }, 1.2); }); put(gw, 2.6, -2.4, 0.25); T.act(gw, 'beam', {}, 0.6);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(3, 4, 8), v3(14, 30, 46), v3(0, 1.4, -3), v3(0, 0, -20), 54, 'in')], [99, glide(v3(14, 30, 46), v3(20, 48, 72), v3(0, 0, -20), v3(0, 0, -40), 54)]]);
      kin = ['Who', 'told', 'YOU', 'the', 'scariest', 'story?']; break; }
  }
  if (inside) sky.visible = clouds.visible = false; else sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x2a1a10 : fogC);
  updateAll(life, t); [...dayLife, ...nightLife].forEach(o => { if (o.isPoints || o === fly) o.visible = o === fly ? fly.visible : life.includes(o); }); denSmoke.visible = denMotes.visible = inside; if (sc.id === 2 && t > vs('taller') + 1.8) denSmoke.visible = false; clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, night, sty, styAmt, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#b48aff', '#fff'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
