// "In This World, a Giant Lives Above the Clouds…" — spark: Jack and the Beanstalk (English folk tale, public domain); story + characters are ours.
// Town + park (x 0) · beanstalk from Jasper's yard to the cloud castle (y 60) · the giant's hall (x 2400, giant scale).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, canvasTex } from '../../shared/world_kit.js';
import { room, rug } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, run, travel, gestureW, take, mixPose, addPose, camBreath, hash, popScale } from '../../shared/motion_kit.js';
import { birds, windSway, motes, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [carM, beanM, bikeM, swingM] = await Promise.all(['carousel', 'bean', 'bicycle', 'swing'].map(n => glb(n, 1.8)));
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(14, 900, 120, 6); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e4ec, 140, 900);

// ================= TOWN + PARK =================
const PARK = v3(14, 0, -2), YARD = v3(-8, 0, -9);
const town = makeWorld({ center: v3(0, 0, 0), radius: 190, style: 'town', seed: 101, clear: [{ x: 0, z: -6, r: 26 }] }); scene.add(town.group);
[[-15, 0xe0c8a0, 'siding', 'gable', 181], [0, 0xa8d0c0, 'plaster', 'hip', 182]].forEach(([x, c, w, rk, s]) => { const b = building({ w: 6, h: 4.6, d: 5, wallColor: c, roofColor: 0x4a3a3a, roofKind: rk, wall: w, windowRows: 2, windowCols: 2, lit: 0.6, seed: s }); b.scale.setScalar(1.55); b.position.set(x, 0, -18); scene.add(b); });
const parkGrass = new THREE.Mesh(new THREE.CircleGeometry(9, 40), mat(0x5aa840, { roughness: 0.95 })); parkGrass.rotation.x = -Math.PI / 2; parkGrass.position.copy(PARK).setY(0.02); parkGrass.name = 'ok:park'; scene.add(parkGrass);
const carousel = carM.clone(); carousel.position.copy(PARK).add(v3(1.5, 0, -2)); scene.add(carousel);
const swing = swingM.clone(); swing.position.copy(PARK).add(v3(-4, 1.0, 1)); scene.add(swing);
const swingFrame = new THREE.Group(); { const wm = mat(0x6a4a2a); for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 4.2, 8), wm); leg.position.set(s * 1.4, 2.0, 0); swingFrame.add(leg); } const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 3.2, 8), wm); bar.rotation.z = Math.PI / 2; bar.position.y = 4.05; swingFrame.add(bar); } swingFrame.position.copy(PARK).add(v3(-4, 0, 1)); scene.add(swingFrame);
const bike = bikeM.clone(); bike.position.set(-2, 0, -9.6); scene.add(bike);
const trees = [[-24, -12], [24, -12], [PARK.x + 7, PARK.z + 5], [PARK.x - 7, PARK.z - 5], [-14, -2]].map(([x, z], i) => { const t = treeRound(i + 91, 1.1); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
scene.add(grassTufts(600, { x0: -26, x1: 26, z0: -14, z1: -10 }, { flowers: 0.25, seed: 14 }));
const townLife = [birds(8, v3(0, 34, -30), 26, 1), ...trees];

// ================= BEANSTALK (yard → y 64) =================
const stalkPts = Array.from({ length: 40 }, (_, i) => { const u = i / 39; return v3(YARD.x + Math.sin(u * 14) * 1.2 * (1 - u * 0.3), u * 66, YARD.z + Math.cos(u * 14) * 1.2 * (1 - u * 0.3)); });
const stalk = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(stalkPts), 200, 0.45, 10), mat(0x4aa83a, { roughness: 0.6 })); stalk.position.set(0, 0, 0); scene.add(stalk);
const leafG = new THREE.SphereGeometry(1, 12, 8); leafG.scale(1.4, 0.12, 0.7); const leaves = new THREE.InstancedMesh(leafG, mat(0x5ac84a, { roughness: 0.6 }), 70); { const d = new THREE.Object3D(); for (let i = 0; i < 70; i++) { const u = i / 70, p = stalkPts[Math.floor(u * 39)]; d.position.set(p.x + Math.sin(i * 2.4) * 0.9, p.y, p.z + Math.cos(i * 2.4) * 0.9); d.rotation.set(0.3, i * 2.4, 0.4); d.scale.setScalar(0.8 + hash(i) * 0.6); d.updateMatrix(); leaves.setMatrixAt(i, d.matrix); } } leaves.userData.noBlock = true; scene.add(leaves);
const stalkGroup = [stalk, leaves];
// cloud floor + castle (y 60)
const CY = 60, CASTLE = v3(-8, CY, -40);
const cloudFloor = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 10), mat(0xffffff, { roughness: 1 }), 260); { const d = new THREE.Object3D(); for (let i = 0; i < 260; i++) { d.position.set(-8 + (hash(i) - 0.5) * 140, CY - 1 + hash(i + 3) * 1.4, -30 + (hash(i + 7) - 0.5) * 120); d.scale.set(6 + hash(i + 9) * 8, 1.6 + hash(i + 11) * 1.6, 6 + hash(i + 13) * 8); d.updateMatrix(); cloudFloor.setMatrixAt(i, d.matrix); } } cloudFloor.userData.noBlock = true; scene.add(cloudFloor);
const castle = new THREE.Group(); { const sm = mat(0xd8d4e8, { roughness: 0.8 }), rm = mat(0x6a5aa8); const keep = new THREE.Mesh(new THREE.BoxGeometry(24, 18, 16), sm); keep.position.y = 9; castle.add(keep);
  for (const [x, z] of [[-12, -8], [12, -8], [-12, 8], [12, 8]]) { const tw = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.6, 26, 16), sm); tw.position.set(x, 13, z); castle.add(tw); const rf = new THREE.Mesh(new THREE.ConeGeometry(4.2, 7, 16), rm); rf.position.set(x, 29.5, z); castle.add(rf); }
  const door = new THREE.Mesh(new THREE.BoxGeometry(6, 10, 0.4), mat(0x5a3a2a)); door.position.set(0, 5, 8.05); castle.add(door); } castle.position.copy(CASTLE); scene.add(castle);
const skyLife = [birds(10, v3(-8, 40, -20), 20, 7)];

// ================= THE GIANT'S HALL (x 2400, everything giant) =================
const RX = 2400; const hall = room({ w: 10, d: 8, h: 4.4, wall: 0xc8c0e0, stripe: 0x6a5aa8, floor: 'wood', floorColor: 0x9a7a5a, windowWall: 'left', windows: 2 }); hall.scale.setScalar(4); hall.position.set(RX, 0, 0); scene.add(hall); hall.traverse(o => { if (o.isMesh) o.castShadow = false; });
const hallCar = carM.clone(); hallCar.position.set(RX - 8, 0, -6); scene.add(hallCar); const hallSwing = swingM.clone(); hallSwing.position.set(RX + 6, 0.2, -4); hallSwing.rotation.z = 0.3; scene.add(hallSwing); const hallBike = bikeM.clone(); hallBike.position.set(RX + 2, 0, 2); hallBike.rotation.z = 1.3; scene.add(hallBike);
const hrug = rug(0xd8603a); hrug.scale.setScalar(6); hrug.position.set(RX, 0.02, 0); scene.add(hrug);
const hallMotes = motes(60, { x0: RX - 16, x1: RX + 16, y0: 1, y1: 14, z0: -14, z1: 10 }, 0xfff0d0, 0.08, 4); scene.add(hallMotes);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const jasper = mk({ seed: 1, scale: 0.42, skin: 0xc68642, shirt: 'tee', color: 0x3ab06a, sleeve: 0x3ab06a, pants: 0x3a4a6a, shoes: 0xf2c230, hair: { style: 'curly', color: 0x1a1010 }, backpack: 0xd8602a });
const giant = mk({ seed: 2, scale: 2.4, skin: 0xf2d2b4, shirt: 'tee', color: 0xf28a3a, sleeve: 0xf28a3a, stripe: 0xffffff, pants: 0x4a6ad0, shoes: 0xe84a4a, hair: { style: 'swoop', color: 0xd8b060 }, face: { freckles: true } });
const KCOL = [[0xe87aa0, 'ponytail', 0x1a1010, 0x6b4226], [0x4a7ab0, 'swoop', 0xe8c060, 0xf2d2b4], [0x9a6ad0, 'bun', 0x3a2214, 0xe0ac69], [0x6ab04a, 'pixie', 0xe85a8a, 0xf2d2b4], [0xd8a040, 'bob', 0x6a3a1a, 0xc68642]];
const kids = KCOL.map(([c, hs, hc, sk], i) => mk({ seed: 20 + i, scale: 0.4, skin: sk, shirt: 'tee', color: c, sleeve: c, pants: 0x2a2a3a, hair: { style: hs, color: hc } }));
const hand = new THREE.Group(); { const hm = mat(0xf2d2b4, { roughness: 0.55 }); const palm = new THREE.Mesh(new THREE.BoxGeometry(3.2, 1.0, 3.0), hm); hand.add(palm); for (let i = 0; i < 4; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.7, 2.0), hm); f.position.set(-1.2 + i * 0.8, -0.4, 2.2); f.rotation.x = 0.6; hand.add(f); } const th = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.7, 1.6), hm); th.position.set(1.9, -0.3, 0.6); th.rotation.y = -0.6; hand.add(th); } scene.add(hand); const handL = new THREE.PointLight(0xffe0b0, 0, 18, 1.4); scene.add(handL);
const ALL = [jasper, giant, ...kids];
const T = storyTools(stage, TL, { J: [jasper], G: [giant] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /giant/i.test(w) ? '#ff9a3a' : /friend|play/i.test(w) ? '#7dffa8' : /disappears|missing/i.test(w) ? '#b48aff' : null;

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); hand.visible = false; handL.intensity = 0; stalkGroup.forEach(o => { o.visible = false; o.scale.set(1, 1, 1); }); carousel.visible = swing.visible = bike.visible = true; carousel.rotation.y = 0; town.setNight(0);
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', inside = false, night = 0, kin = null, life = townLife, sky2 = [0x5aa8f0, 0xfff0dc], fogC = 0xd8e4ec;
  const stalkUp = (k) => { stalkGroup.forEach(o => { o.visible = k > 0; o.scale.set(1, Math.max(0.001, k), 1); }); };
  switch (sc.id) {
    case 1: { mood = 'night'; sky2 = [0x0c1638, 0x2a3a6a]; fogC = 0x1a2038; town.setNight(1); hand.visible = true; const g = clamp((t - 1.2) / 2.6);
      hand.position.set(-2.4, 30 - Math.sin(Math.min(1, (t + 0.4) / 1.6) * Math.PI / 2) * 25.2 + g * g * 30, -10.4); bike.position.set(-2, Math.max(0, g * g * 30), -9.6); bike.rotation.z = g * 0.8; handL.intensity = 6; handL.position.copy(hand.position).add(v3(3, 2, 4)); hand.rotation.set(-1.1, 0.3, 0); hand.scale.setScalar(1.5);
      C = shots(t, 0, [[2.4, push(v3(5.5, 1.6, 1.6), v3(-2, 4.2, -9.6), 54, 0.1)], [99, () => ({ cam: v3(4, 3, 4).add(camBreath(t, 0.02)), look: bike.position.clone().add(v3(0, 1, 0)), fov: 56 })]]); break; }
    case 2: { const k = t < vs('gone') + 0.9 ? 0 : t < vs('gone') + 1.7 ? 1 : 2; bike.visible = false; swing.visible = k < 1; carousel.visible = k < 2; if (k >= 1) swing.visible = false;
      S('g' + k, 'GONE', null, vs('gone') + [0, 0.9, 1.7][k], { x: 540, y: 320, size: 92, color: '#ff5a4a', banner: true, dur: 0.9 });
      C = k === 0 ? objCam(v3(-2, 0.8, -9.6), 0.3, 4.2, 0.6, 46, 0.2)(0.5) : k === 1 ? objCam(PARK.clone().add(v3(-4, 2, 1)), 0.5, 7.5, 0.4, 48, 0.2)((t - vs('gone') - 0.9) / 0.8) : objCam(PARK.clone().add(v3(1.5, 1, -2)), 0.2, 9, 3, 52, 0.2)((t - vs('gone') - 1.7) / 1.0); bike.visible = false; carousel.visible = k < 2; break; }
    case 3: { bike.visible = false; swing.visible = carousel.visible = false; const grow = clamp((t - vs('beans') - 1.5) / 1.8); stalkUp(E.out(grow) * 0.25 + (grow > 0.99 ? 0.75 * clamp((t - vs('beans') - 3.3) / 0.6) : 0));
      put(jasper, YARD.x + 1.6, YARD.z + 1.6, -2.3); T.act(jasper, grow > 0 ? 'surprise' : 'determined', grow > 0 ? take(t, vs('beans') + 1.5, 1.2) : { bodyX: 0.6, armRx: -1.0, headX: 0.4 }, 1.4);
      S('magic', '✨', null, vs('beans') + 1.4, { x: 540, y: 330, size: 120, color: '#7dffa8', dur: 1.0 });
      C = shots(t, sc.start, [[vs('beans') + 1.5, cu(jasper, { ang: 0.3, d: 6.6, zoom: 0.15 })], [99, () => { const u = clamp((t - vs('beans') - 1.5) / 2.0); return { cam: v3(YARD.x + 5, 1.2, YARD.z + 6), look: v3(YARD.x, 2 + E.inOut(u) * 14, YARD.z), fov: 56 }; }]]); break; }
    case 4: { bike.visible = false; swing.visible = carousel.visible = false; stalkUp(1); life = skyLife; const u = clamp((t - sc.start) / (sc.end - sc.start - 1.4)); const i = Math.min(38, Math.floor(u * 38)); const p = stalkPts[i].clone().lerp(stalkPts[i + 1], u * 38 - i);
      put(jasper, p.x + 0.6, p.z + 0.4, -2.4, p.y); T.act(jasper, u > 0.85 ? 'surprise' : 'determined', { armLx: -2.8 + Math.sin(t * 8) * 0.4, armRx: -2.8 - Math.sin(t * 8) * 0.4, legL: Math.sin(t * 8) * 0.6, legR: -Math.sin(t * 8) * 0.6 }, 1.2);
      sky2 = [0x4a98f0, 0xe8f4ff]; fogC = 0xe8f0f8;
      C = shots(t, sc.start, [[vs('up') + 1.8, () => ({ cam: jasper.position.clone().add(v3(4.5, -1.2, 4.5)).add(camBreath(t, 0.03)), look: jasper.position.clone().add(v3(0, 2.2, 0)), fov: 56 })], [99, glide(v3(4, CY + 14, 10), v3(2, CY + 15, 6), v3(-8, CY + 12, -40), null, 56)]]); break; }
    case 5: case 6: case 7: { inside = true; mood = 'golden'; life = [hallMotes]; hallCar.rotation.y = t * 0.3;
      put(giant, RX + 1, -4, 0.1, 0); const sad = sc.id >= 6; T.act(giant, sc.id === 6 ? 'cry' : sc.id === 7 ? (t > vs('come') + 0.5 ? 'surprise' : 'sad') : 'scared', addPose({ legL: -1.4, legR: -1.4, armLx: -1.6, armRx: -1.6, headX: 0.25 }), 0.4); giant.position.y = -2.4 * 0.98 + 0.3;
      put(jasper, RX + 1.4, 6.5, Math.PI + 0.1); T.act(jasper, sc.id === 7 && t > vs('come') ? 'beam' : sc.id === 5 ? 'surprise' : 'worried', sc.id === 7 && t > vs('come') ? { armLz: 1.6, armRz: -1.6 } : { headX: -0.4 }, 1);
      if (sc.id === 5) C = shots(t, sc.start, [[vs('inside') + 1.4, glide(v3(RX - 4, 3.2, 12), v3(RX - 2, 3.6, 10), v3(RX - 8, 2, -6), v3(RX - 4, 3, -4), 56)], [99, push(v3(RX + 3.0, 1.0, 9.6), v3(RX + 1, 10, -4), 56, 0.12)]]);
      else if (sc.id === 6) C = shots(t, sc.start, [[vs('please') + 2.4, cu(giant, { ang: 0.1, d: 3.0, zoom: 0.12, fov: 46 })], [99, cu(jasper, { ang: 0.2, d: 6.4, zoom: 0.15 })]]);
      else C = shots(t, sc.start, [[vs('kid') + 1.8, glide(v3(RX + 12, 8, 14), v3(RX + 10, 9, 12), v3(RX + 1, 5, -4), null, 58)], [vs('come'), cu(giant, { ang: -0.2, d: 3.0, zoom: 0.1, fov: 46 })], [99, cu(jasper, { ang: 0.1, d: 6.2, zoom: 0.2 })]]);
      break; }
    case 8: case 9: { mood = 'golden'; sky2 = [0xff9a5e, 0xffe8c0]; stalkUp(1); carousel.rotation.y = t * 0.6; put(giant, PARK.x - 2, PARK.z - 8, 0.4, 0); T.act(giant, 'laugh', { legL: -1.4, legR: -1.4, armRz: -1.0, armRx: -0.4 }, 0.6); giant.position.y = -2.4 * 0.98 + 0.3;
      kids.forEach((k, i) => { const ph = (t * 0.35 + i / kids.length) % 1; if (i < 3) { const p0 = v3(PARK.x + 2.6, 6.4, PARK.z - 5.6), p1 = v3(PARK.x + 5.2, 0, PARK.z - 1.2); const p = p0.clone().lerp(p1, ph); put(k, p.x, p.z, 0.7, p.y); T.act(k, 'laugh', { armLz: 2.6, armRz: -2.6, legL: -1.2, legR: -1.2 }, 2); }
        else { const a = t * 0.6 + i; put(k, PARK.x + 1.5 + Math.cos(a) * 1.2, PARK.z - 2 + Math.sin(a) * 1.2, -a, 0.3); T.act(k, 'beam', {}, 1.4); } });
      put(jasper, PARK.x + 4.4, PARK.z + 2, -0.5); T.act(jasper, 'laugh', { armRz: -2.4 + Math.sin(t * 7) * 0.3 }, 1.4);
      if (sc.id === 8) C = shots(t, sc.start, [[vs('saturday') + 1.6, glide(v3(PARK.x + 16, 9, PARK.z + 18), v3(PARK.x + 13, 8, PARK.z + 15), v3(PARK.x, 6, PARK.z - 6), null, 56)], [vs('saturday') + 3.2, push(v3(PARK.x + 8, 3.2, PARK.z + 5), v3(PARK.x + 3.6, 3.2, PARK.z - 3.6), 50, 0.15)], [99, cu(giant, { ang: 0.2, d: 3.2, zoom: 0.12, fov: 48 })]]);
      else { C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(PARK.x + 12, 10, PARK.z + 16), v3(PARK.x + 16, 22, PARK.z + 30), v3(PARK.x, 6, PARK.z - 6), v3(PARK.x - 4, 3, PARK.z - 14), 54, 'in')], [99, glide(v3(PARK.x + 16, 22, PARK.z + 30), v3(PARK.x + 20, 36, PARK.z + 52), v3(PARK.x - 4, 3, PARK.z - 14), v3(0, 0, -40), 54)]]); kin = ['Who', 'looks', 'scary...', 'but', 'needs', 'a', 'FRIEND?']; }
      break; }
  }
  sky.visible = clouds.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x2a2434 : fogC);
  updateAll(life, t); townLife[0].visible = life === townLife; skyLife[0].visible = life === skyLife; hallMotes.visible = inside; clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, inside, night, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#fff', '#fff', '#fff', '#fff', '#fff', '#7dffa8'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
