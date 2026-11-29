// "In This World, the Seasons Are Made Down the Well…" — spark: Mother Hulda (Grimm, public domain); story, names + helpers are ours.
// Village of Tumbleby with the old well (x 0), the falling shaft (x 4800), the sky meadow where seasons are made (x 2400).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, camBreath, popScale, hash } from '../../shared/motion_kit.js';
import { birds, windSway, motes, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { addEyes } from '../../shared/alive_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style } = stage;
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(12, 900, 110, 4); scene.add(clouds);
scene.fog = new THREE.Fog(0xe0e8f0, 140, 800);
// falling particles (snow / gold / tar): deterministic in t, centred on a point
function fallField(count, w, h, color, size, speed, additive = false) {
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(count * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: additive ? 0.95 : 1, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending }));
  p.userData.update = t => { for (let i = 0; i < count; i++) { const a = hash(i + 1), b = hash(i * 3 + 2), c = hash(i * 7 + 5); const y = ((b * h - t * speed * (0.7 + c * 0.6)) % h + h) % h;
    pos[i * 3] = (a - 0.5) * w + Math.sin(t * 1.3 + i) * 0.15; pos[i * 3 + 1] = y; pos[i * 3 + 2] = (c - 0.5) * w; } geo.attributes.position.needsUpdate = true; };
  p.frustumCulled = false; p.userData.noBlock = true; scene.add(p); return p; }

// ================= TUMBLEBY (x 0) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 140, style: 'town', seed: 23, clear: [{ x: 0, z: -2, r: 15 }] }); scene.add(town.group);
const square = new THREE.Mesh(new THREE.CircleGeometry(12, 40), mat(0xc8b89a, { roughness: 1 })); square.rotation.x = -Math.PI / 2; square.position.set(0, 0.03, -2); square.receiveShadow = true; square.userData.noBlock = true; square.name = 'ok:square'; scene.add(square);
const WELL = v3(0, 0, -4);
const stoneM = mat(0xa8a090, { roughness: 0.95 }), woodM = mat(0x7a4a2a, { roughness: 0.8 });
const well = new THREE.Group(); { const ring = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.4, 1.1, 24, 1, true), stoneM); ring.material.side = THREE.DoubleSide; ring.position.y = 0.55; well.add(ring);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.33, 0.13, 8, 28), stoneM); rim.rotation.x = Math.PI / 2; rim.position.y = 1.1; well.add(rim);
  const dark = new THREE.Mesh(new THREE.CircleGeometry(1.25, 24), new THREE.MeshBasicMaterial({ color: 0x05070c })); dark.rotation.x = -Math.PI / 2; dark.position.y = 0.7; dark.name = 'ok:welldark'; well.add(dark);
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.16, 2.2, 0.16), woodM); p.position.set(s * 1.25, 2.0, 0); well.add(p); }
  const roof = new THREE.Mesh(new THREE.ConeGeometry(1.9, 1.0, 4), mat(0x8a3a2a)); roof.position.y = 3.55; well.userData.roof = roof; roof.rotation.y = Math.PI / 4; well.add(roof);
  const axle = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 2.5, 8), woodM); axle.rotation.z = Math.PI / 2; axle.position.y = 2.6; well.add(axle); }
well.position.copy(WELL); well.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(well);
const bucket = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.18, 0.32, 14), woodM); scene.add(bucket);
const trees = [[-10, -8], [10, -8], [-11, 6], [11, 6]].map(([x, z], i) => { const t = treeRound(i + 51, 1.0); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
const snowTown = fallField(1500, 40, 18, 0xffffff, 0.12, 1.4); snowTown.position.set(0, 0, -2);
const snowCap = new THREE.Mesh(new THREE.CircleGeometry(12, 40), mat(0xf4f8ff, { roughness: 0.9 })); snowCap.rotation.x = -Math.PI / 2; snowCap.position.set(0, 0.05, -2); snowCap.userData.noBlock = true; snowCap.name = 'ok:snowcap'; scene.add(snowCap);
const goldRain = fallField(500, 3.4, 7, 0xffd040, 0.11, 3.0, true), tarRain = fallField(400, 3.0, 7, 0x0a0a0a, 0.16, 3.6);
const outLife = [birds(8, v3(0, 30, -20), 24, 3), ...trees];

// ================= THE SHAFT (x 4800) =================
const SX = 4800;
const shaft = new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 80, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0x0a1030, side: THREE.BackSide })); shaft.position.set(SX, -40, 0); shaft.userData.noBlock = true; scene.add(shaft);
const shaftStars = motes(260, { x0: SX - 2.6, x1: SX + 2.6, y0: -80, y1: 0, z0: -2.6, z1: 2.6 }, 0xbcd6ff, 0.08, 7); scene.add(shaftStars);

// ================= THE SKY MEADOW (x 2400) =================
const RX = 2400;
const meadow = new THREE.Mesh(new THREE.CircleGeometry(60, 48), mat(0xa8e0a0, { roughness: 1 })); meadow.rotation.x = -Math.PI / 2; meadow.position.set(RX, 0, 0); meadow.receiveShadow = true; meadow.userData.noBlock = true; scene.add(meadow);
const puffM = mat(0xffffff, { roughness: 0.9 }); const puffs = new THREE.Group(); scene.add(puffs);
for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2, r = 40 + hash(i) * 14; const s = 4 + hash(i * 3) * 6; const p = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 1), puffM); p.position.set(RX + Math.cos(a) * r, -1 + hash(i * 5) * 3, Math.sin(a) * r); puffs.add(p); }
scene.add(grassTufts(400, { x0: RX - 12, x1: RX + 12, z0: -8, z1: 8 }, { flowers: 0.5, keepOut: (x, z) => Math.abs(x - RX) < 4 && Math.abs(z + 2) < 3, seed: 9 }));
// the tired old oven (brick dome on a block) with bread inside
const brickM = mat(0xc86a4a, { roughness: 0.9 });
const oven = new THREE.Group(); { const base = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.0, 2.0), brickM); base.position.y = 0.5; oven.add(base); const dome = new THREE.Mesh(new THREE.SphereGeometry(1.2, 20, 14, 0, Math.PI * 2, 0, Math.PI / 2), brickM); dome.scale.set(1, 0.95, 0.85); dome.position.y = 1.0; oven.add(dome);
  const mouth = new THREE.Mesh(new THREE.CircleGeometry(0.5, 20, 0, Math.PI), new THREE.MeshStandardMaterial({ color: 0x1a0a04, emissive: 0xff5a10, emissiveIntensity: 0.8 })); mouth.position.set(0, 1.0, 1.03); oven.add(mouth); oven.userData.mouth = mouth;
  const chim = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.2, 0.9, 10), brickM); chim.position.set(0.5, 2.0, -0.3); oven.add(chim); }
oven.position.set(RX - 3, 0, -2.4); oven.rotation.y = 0.35; oven.traverse(o => { if (o.isMesh) o.castShadow = true; }); oven.userData.noBlock = true; scene.add(oven);
const ovenEyes = addEyes(oven, { pos: v3(0, 1.7, 0.72), spread: 0.7, size: 0.16, lid: 0x8a3a2a, brow: 0x3a1a10, seed: 1 });
const loaves = [0, 1, 2, 3].map(i => { const l = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, 0.34, 4, 10), mat(0xc88a3a, { roughness: 0.7 })); l.rotation.z = Math.PI / 2; scene.add(l); return l; });
const smoke = fallField(80, 0.6, 3, 0x9a9a9a, 0.22, -0.8); // negative speed = rises
// the heavy snow cloud with eyes
const cloud = new THREE.Group(); [[0, 0.6, 0, 1.0], [0.9, 0.5, 0.1, 0.75], [-0.9, 0.5, 0.1, 0.8], [0.4, 1.2, -0.1, 0.7], [-0.4, 1.1, 0.0, 0.7]].forEach(([x, y, z, r]) => { const p = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), mat(0xf4f8ff, { roughness: 0.8 })); p.position.set(x, y, z); cloud.add(p); });
cloud.position.set(RX + 3.2, 0, -2.0); cloud.userData.noBlock = true; scene.add(cloud);
const cloudEyes = addEyes(cloud, { pos: v3(0, 0.75, 0.95), spread: 0.5, size: 0.13, lid: 0xc8d8f0, iris: 0x3a6ac8, seed: 2, brows: false });
const cloudSnow = fallField(300, 2.6, 2.4, 0xffffff, 0.08, 1.0);
const nanaHouse = building({ w: 4, h: 3.4, d: 4, wallColor: 0xe8e0f0, roofColor: 0xf4f8ff, roofKind: 'hip', wall: 'plaster', windowRows: 1, windowCols: 2, lit: 0.8, chimney: true, seed: 71 }); nanaHouse.scale.setScalar(1.3); nanaHouse.position.set(RX, 0, -9); scene.add(nanaHouse);
const skyMotes = motes(60, { x0: RX - 8, x1: RX + 8, y0: 0.3, y1: 5, z0: -6, z1: 6 }, 0xfff0c0, 0.05, 5); scene.add(skyMotes);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x3a2a1a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const mira = mk({ seed: 1, scale: 0.44, skin: 0x8d5524, shirt: 'jacket', color: 0xe86a8a, sleeve: 0xe86a8a, pants: 0x3a4a7a, shoes: 0xf2c230, hair: { style: 'curly', color: 0x1a1010 }, scarf: 0xf2c230, face: { lashes: true } });
const tess = mk({ seed: 2, scale: 0.46, skin: 0xf2d2b4, shirt: 'puffer', color: 0x6aa8d8, sleeve: 0x6aa8d8, pants: 0x2a2a3a, shoes: 0xffffff, hair: { style: 'ponytail', color: 0xc8602a }, headphones: 0xd83a8a, face: { lashes: true, freckles: true } });
const nana = mk({ seed: 3, scale: 0.56, skin: 0xf2d2b4, shirt: 'coat', color: 0x8ab8e8, sleeve: 0x8ab8e8, pants: 0x5a6a8a, hair: { style: 'bun', color: 0xffffff }, cape: 0xd8e8ff, glasses: 'round', face: { lashes: true, blush: true } });
// glow / tar coats on the girls after they come home
const goldGlow = new THREE.PointLight(0xffd060, 0, 6, 1.5); scene.add(goldGlow);
const tarBlobs = new THREE.Group(); for (let i = 0; i < 14; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.1 + hash(i) * 0.1, 8, 6), mat(0x0a0a0a, { roughness: 0.15, metalness: 0.3 })); b.position.set((hash(i * 3) - 0.5) * 1.3, 1.2 + hash(i * 5) * 2.4, 0.5 + hash(i * 7) * 0.2); tarBlobs.add(b); } tess.add(tarBlobs);
const ALL = [mira, tess, nana];
const T = storyTools(stage, TL, { T: [tess] }); const { put, act, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /gold|kindness/i.test(w) ? '#ffd24a' : /tar|black/i.test(w) ? '#8a8a8a' : /seasons|snowed|snow/i.test(w) ? '#bfe4ff' : /tired/i.test(w) ? '#ff9a7a' : null;

window.renderAt = function (t) {
  well.userData.roof.visible = true; T.begin(t); ALL.forEach(a => a.visible = false); [snowTown, goldRain, tarRain, cloudSnow, smoke].forEach(p => p.visible = false); snowCap.visible = false; tarBlobs.visible = false; goldGlow.intensity = 0; bucket.visible = false;
  loaves.forEach((l, i) => { l.visible = true; l.position.set(oven.position.x + 0.1 + (i - 1.5) * 0.25, 1.05, oven.position.z + 0.3); }); ovenEyes.set(t, { open: 0 }); cloudEyes.set(t, { open: 0 }); cloud.position.y = 0; cloud.scale.set(1.25, 0.85, 1.1); oven.userData.mouth.material.emissiveIntensity = 0.8;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', inside = false, night = 0, kin = null, life = outLife, sky2 = [0x5aa8f0, 0xfff0dc], fog = 0xe0e8f0, shake = v3();
  const skyLand = () => { sky2 = [0xc8a8e8, 0xffe0f0]; fog = 0xf0e0f4; mood = 'golden'; life = [skyMotes]; };
  const winter = () => { sky2 = [0x9ab0c8, 0xe8f0f8]; fog = 0xdce6f0; snowCap.visible = true; snowTown.visible = true; };
  const talkO = T.talking('O'), talkC = T.talking('C');
  const ovenAlive = (mood_) => { ovenEyes.set(t, { open: 1, mood: mood_, look: [0.3, -0.2] }); oven.scale.set(1, 1 + (talkO ? Math.abs(Math.sin(t * 14)) * 0.04 : 0), 1); };
  const cloudAlive = (mood_, lift = 0) => { cloudEyes.set(t, { open: 1, mood: mood_ }); cloud.position.y = lift; cloud.scale.set(lerp(1.25, 1, Math.min(1, lift / 2)), lerp(0.85, 1, Math.min(1, lift / 2)) * (1 + (talkC ? Math.abs(Math.sin(t * 16)) * 0.05 : 0)), lerp(1.1, 1, Math.min(1, lift / 2))); };
  switch (sc.id) {
    case 1: { if (t < 1.7) { well.userData.roof.visible = false; C = push(v3(0.3, 7.5, WELL.z + 0.4), v3(0, 0, WELL.z), 50, 0.3)(clamp(t / 1.7)); }
      else { skyLand(); cloudAlive('happy', 2.6 + Math.sin(t * 2) * 0.2); cloudSnow.visible = true; cloudSnow.position.set(cloud.position.x, 0, cloud.position.z); ovenAlive('happy');
        C = glide(v3(RX + 9, 3, 9), v3(RX + 7, 3.4, 10), v3(RX, 1.6, -3), null, 54)(clamp((t - 1.7) / 1.8)); } break; }
    case 2: { const fallT = vs('fell') + 1.8; if (t < fallT) { put(mira, WELL.x, WELL.z + 1.75, Math.PI); const lean = clamp((t - vs('fell') - 0.6) / 1.0); mira.rotation.x = -lean * 0.9; T.act(mira, lean > 0.6 ? 'surprise' : 'smile', { armLx: -2.2, armRx: -2.2 }, 1);
        bucket.visible = true; bucket.position.set(WELL.x + 0.3, lerp(1.4, 0.4, clamp((t - vs('fell') - 0.3) / 0.5)), WELL.z + 0.4);
        C = shots(t, sc.start, [[vs('fell') + 0.9, () => ({ cam: v3(4.6, 2.3, WELL.z + 3.6).add(camBreath(t, 0.02)), look: v3(0, 1.7, WELL.z + 1.5), fov: 46, raw: true })], [99, push(v3(2.6, 3.4, WELL.z + 4.5), v3(0, 1.2, WELL.z + 0.6), 48, 0.15)]]); }
      else { inside = true; mood = 'night'; life = [shaftStars]; const d = (t - fallT) * 9; put(mira, SX, 0, t * 4, -6 - d); mira.rotation.x = 0.4 * Math.sin(t * 3); T.act(mira, 'scared', { armLz: 2.6, armRz: -2.6, legL: 0.5, legR: -0.5 }, 1.4);
        C = { cam: v3(SX + 0.4, -6 - d + 4.5, 1.2), look: v3(SX, -6 - d, 0), fov: 60 }; }
      break; }
    case 3: { skyLand(); ovenAlive(t < vs('loaves') ? 'worried' : 'happy'); smoke.visible = t < vs('loaves'); smoke.position.set(oven.position.x + 0.5, 2.4, oven.position.z - 0.3);
      const out = clamp((t - vs('loaves') + 0.2) / 1.2); loaves.forEach((l, i) => { const k = clamp(out * 4 - i); if (k > 0) l.position.set(oven.position.x + 1.6 + i * 0.36, 0.17 + Math.sin(k * Math.PI) * 0.5, oven.position.z + 1.6); });
      const wake = t < vs('meadow') + 1.6; put(mira, RX - 1.6, 0.4, -0.6); T.act(mira, wake ? 'confused' : t < vs('loaves') ? 'worried' : 'determined', t >= vs('loaves') ? { armLx: -1.6 + Math.sin(t * 10) * 0.4, armRx: -1.6 - Math.sin(t * 10) * 0.4 } : { headY: 0.4 }, 1);
      C = shots(t, sc.start, [[vs('meadow') + 1.6, glide(v3(RX + 4, 6, 9), v3(RX + 2, 3.6, 7), v3(RX - 1, 1, -1), null, 52)], [vs('burning'), cu(mira, { ang: 0.2, d: 5.0, zoom: 0.15 })], [vs('loaves'), objCam(oven.position.clone().add(v3(0, 1.4, 0)), -0.3, 5.6, 0.4, 46, 0.15)], [99, glide(v3(RX + 1.5, 2.2, 5), v3(RX + 1.2, 2.3, 5.4), v3(RX - 1.8, 1.0, -0.6), null, 50)]]); break; }
    case 4: { skyLand(); ovenAlive('happy'); loaves.forEach((l, i) => l.position.set(oven.position.x + 1.6 + i * 0.36, 0.17, oven.position.z + 1.6)); const shake0 = vs('snowed') - 0.2; const lift = clamp((t - shake0 - 0.4) / 1.2) * 2.6;
      cloudAlive(t < vs('shake') ? 'sad' : t < shake0 ? 'worried' : 'happy', lift); if (t > shake0 && t < shake0 + 0.6) cloud.position.x = RX + 3.2 + Math.sin(t * 40) * 0.12; else cloud.position.x = RX + 3.2;
      put(mira, RX + 1.6, 0.0, 0.8); T.act(mira, t < shake0 ? 'smile' : 'beam', t > shake0 && t < shake0 + 0.8 ? { armLx: -1.6 + Math.sin(t * 30) * 0.4, armRx: -1.6 - Math.sin(t * 30) * 0.4 } : { armLz: 0.4 }, 1);
      const snowCut = vs('snowed') + 0.9; if (lift > 0.2) { cloudSnow.visible = true; cloudSnow.position.set(cloud.position.x, 0, cloud.position.z); }
      if (t > snowCut) { sky2 = [0x9ab0c8, 0xe8f0f8]; mood = 'bright'; life = outLife; winter(); }
      C = shots(t, sc.start, [[vs('shake'), objCam(cloud.position.clone().add(v3(0, 0.8, 0)), 0.1, 6.0, 0.5, 46, 0.12)], [shake0, cu(mira, { ang: -0.4, d: 5.0, zoom: 0.15 })], [snowCut, glide(v3(RX + 6, 2, 6), v3(RX + 5, 2.4, 6.4), v3(RX + 3, 1.6, -2), v3(RX + 3, 3.4, -2), 52)], [99, glide(v3(0, 4, 12), v3(0, 6, 14), v3(0, 2, -4), v3(0, 3, -4), 56)]]); break; }
    case 5: { const home = t > vs('gold') + 1.4;
      if (!home) { skyLand(); put(nana, RX, -5.6, 0); put(mira, RX + 0.4, -3.2, Math.PI); T.act(nana, 'beam', mixPose({}, { armRz: -2.3 }, gestureW(t, vs('gold') + 0.4, 1.0)), 0.8); T.act(mira, 'smile', {}, 0.6); C = cu(nana, { ang: 0.4, d: 5.0, zoom: 0.18 })(clamp((t - sc.start) / 1.8)); }
      else { winter(); put(mira, WELL.x, WELL.z + 1.9, 0); T.act(mira, 'beam', { armLz: 2.6, armRz: -2.6 }, 1); goldRain.visible = true; goldRain.position.set(mira.position.x, 0, mira.position.z); goldGlow.intensity = 6; goldGlow.position.set(mira.position.x, 2.4, mira.position.z + 1);
        C = cu(mira, { ang: 0.1, d: 5.6, zoom: 0.15 })(clamp((t - vs('gold') - 1.4) / 1.6)); }
      setGold(home); break; }
    case 6: { setGold(false); const jump = t < vs('tess') + 1.0;
      if (jump) { winter(); const k = clamp((t - sc.start) / 1.0); put(tess, WELL.x, WELL.z + 1.4 - k * 1.4, Math.PI, Math.sin(k * Math.PI) * 1.6 + (k > 0.7 ? -(k - 0.7) * 6 : 0) + 0.2); T.act(tess, 'smug', { armLz: 2.6, armRz: -2.6 }, 1); C = push(v3(3, 2.4, WELL.z + 5), v3(0, 1.6, WELL.z), 50, 0.15)(k); }
      else { skyLand(); ovenAlive(t < vs('notmy') + 0.8 ? 'worried' : 'sad'); smoke.visible = true; smoke.position.set(oven.position.x + 0.5, 2.4, oven.position.z - 0.3); cloudAlive('sad', 0);
        const w = travel(t, vs('tess') + 1.0, 1.4, 9); const p = v3(RX - 4.5 + w, 0, 1.0); put(tess, p.x, p.z, Math.PI / 2 - 0.2); const stop = t > vs('notmy') - 0.3 && t < ve('notmy') + 0.3;
        T.act(tess, t > vs('notmy') - 0.3 ? 'smug' : 'bored', stop ? mixPose({}, { armRz: -0.4, armLz: 0.4 }, 1) : walk(w * 2, 2.4 * tess.scale.x), 1);
        C = shots(t, vs('tess') + 1.0, [[vs('notmy') - 0.3, objCam(oven.position.clone().add(v3(0, 1.4, 0)), 0.6, 6.4, 0.5, 46, 0.12)], [ve('notmy') + 0.2, cu(tess, { ang: 0.3, d: 4.8, zoom: 0.15 })], [99, glide(v3(RX + 6, 2, 5), v3(RX + 5.6, 2.2, 5.4), v3(RX + 3, 1, -1.5), v3(RX + 4.5, 1.6, 0.5), 50)]]); }
      break; }
    case 7: { winter(); setGold(false); put(tess, WELL.x, WELL.z + 1.9, 0); const k = clamp((t - vs('tar') - 0.9) / 0.8); tarBlobs.visible = k > 0; tarBlobs.children.forEach((b, i) => b.visible = i < k * 14); tarRain.visible = t > vs('tar') + 0.6 && t < vs('ew') + 0.6; tarRain.position.set(tess.position.x, 0, tess.position.z);
      T.act(tess, t < vs('tar') + 0.9 ? 'smile' : 'cry', t < vs('tar') + 0.9 ? { armLz: 1.4, armRz: -1.4 } : { armLz: 2.6 + Math.sin(t * 12) * 0.2, armRz: -2.6 - Math.sin(t * 12) * 0.2 }, 1.2); if (t > vs('ew')) shake = v3(Math.sin(t * 40) * 0.03, 0, 0);
      C = shots(t, sc.start, [[vs('tar') + 1.2, glide(v3(0, 3.2, WELL.z + 8), v3(0, 3.0, WELL.z + 7.5), v3(0, 3, WELL.z + 2), v3(0, 1.8, WELL.z + 2), 52)], [99, cu(tess, { ang: 0.0, d: 4.8, zoom: 0.18 })]]); break; }
    case 8: { skyLand(); put(nana, RX - 0.6, -0.6, 0.2); T.act(nana, 'smile', mixPose({}, { armLz: 1.2, armRz: -1.2 }, gestureW(t, vs('care') + 1.6, 1.4)), 0.8); ovenAlive('happy'); cloudAlive('happy', 1.8 + Math.sin(t * 2) * 0.15); loaves.forEach((l, i) => l.position.set(oven.position.x + 1.6 + i * 0.36, 0.17, oven.position.z + 1.6));
      C = shots(t, sc.start, [[vs('care') + 1.6, cu(nana, { ang: 0.2, d: 5.2, zoom: 0.16 })], [99, glide(v3(RX - 0.5, 2.4, 8.5), v3(RX - 0.3, 2.8, 9.5), v3(RX - 0.4, 1.6, -1.4), null, 56)]]); break; }
    case 9: { winter(); mood = 'golden'; sky2 = [0xff9a6e, 0xffe0c0]; setGold(true); put(mira, WELL.x - 0.8, WELL.z + 2.4, 0.2); put(tess, WELL.x + 0.8, WELL.z + 2.4, -0.2); tarBlobs.visible = true; tarBlobs.children.forEach((b, i) => b.visible = i % 2 === 0);
      T.act(mira, 'beam', { armRx: -1.0, armRz: -0.6 }, 0.8); T.act(tess, 'sad', { armLx: -1.0 }, 0.6); goldGlow.intensity = 3; goldGlow.position.set(mira.position.x, 2.4, mira.position.z + 1);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(0, 2.0, WELL.z + 8), v3(1.5, 5, WELL.z + 13), v3(0, 1.4, WELL.z + 2.4), v3(0, 2, WELL.z), 50, 'in')], [99, glide(v3(1.5, 5, WELL.z + 13), v3(3, 20, WELL.z + 32), v3(0, 2, WELL.z), v3(0, 0, WELL.z - 14), 52)]]);
      kin = ['Who', 'do', 'YOU', 'walk', 'past?']; break; }
  }
  if (sc.id < 5) setGold(false);
  updateAll([snowTown, goldRain, tarRain, cloudSnow, smoke].filter(p => p.visible), t);
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x05070c : fog);
  updateAll(life, t); outLife[0].visible = life === outLife && !snowTown.visible; skyMotes.visible = life.includes(skyMotes); shaftStars.visible = inside; clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, night, kin, kinT0: vs('question') - 0.1, HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff'] });
};
// gold shimmer on Mira's clothes after the reward (emissive tint, reset otherwise)
const miraMats = []; mira.traverse(o => { if (o.isMesh && o.material && o.material.emissive) { o.material = o.material.clone(); miraMats.push(o.material); } });
function setGold(on) { miraMats.forEach(m => { m.emissive.setHex(0xffb020); m.emissiveIntensity = on ? 0.35 : 0; }); }
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
