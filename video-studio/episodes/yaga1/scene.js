// "In This World, the Witch in the Forest Grants Any Wish…" — spark: Vasilisa / Baba Yaga (Russian folk tale, public domain); story + characters are ours.
// Deep forest with the hut on chicken legs (x 0) · Vera's cold village (x 300) · inside the hut (x 2400).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar, setBlockFace } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, contactShadow, treePine, building, canvasTex } from '../../shared/world_kit.js';
import { room, rug } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { makeForest, fireflies } from '../../shared/forest_kit.js';
import { nightSky, horizonRing, treeWall } from '../../shared/sky_kit.js';
import { TEX } from '../../shared/prop_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, addPose, camBreath, hash, popScale } from '../../shared/motion_kit.js';
import { windSway, smoke, motes, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [hutM, broomM, lanternM, potM, breadM] = await Promise.all(['hut', 'broom', 'lantern', 'pot', 'sandwich'].map(n => glb(n, 1.8)));
const sky = makeSky(0x1a2040, 0x4a4a6a, 2600); scene.add(sky); stage.sky = sky;
scene.fog = new THREE.Fog(0x2a3040, 20, 160);
const snow = motes(400, { x0: -30, x1: 30, y0: 0.2, y1: 14, z0: -30, z1: 20 }, 0xffffff, 0.06, 7); scene.add(snow);

// ================= FOREST + THE HUT ON CHICKEN LEGS =================
const forest = makeForest({ center: v3(0, 0, -10), radius: 130, seed: 31, clear: [{ x: 0, z: -2, r: 13 }], mix: 0.8 }); scene.add(forest.group); forest.setNight(0.6);
const nsky = nightSky({ seed: 14, moonAz: -0.35, moonEl: 0.38, moonSize: 1.2, shooting: 2.2 }); scene.add(nsky);
scene.add(horizonRing({ center: v3(0, 0, -10), radius: 150, kind: 'forest', fogColor: 0x2a3040 }));
scene.add(treeWall({ center: v3(0, 0, -2), radius: 15, rows: 3, seed: 8, night: 0.5, gaps: [{ a: Math.PI / 2, w: 0.9 }] }));
const HUT = v3(0, 0, -5);
const hutRig = new THREE.Group(); scene.add(hutRig); hutRig.position.copy(HUT); hutRig.userData.noBlock = true;
const house = hutM; house.scale.setScalar(1.35); hutRig.add(house);
// roof: was a flat green pyramid that filled every low shot like a green wall → mossy wooden shingles, smaller overhang
house.traverse(m => { if (m.isMesh && m.name.startsWith('Cone')) { const t = TEX.roofTiles(0x5a4a32, 21); t.repeat.set(5, 3); m.material = new THREE.MeshStandardMaterial({ map: t, roughness: 0.9, color: 0x9aa088 }); m.scale.x *= 0.82; m.scale.y *= 0.82; } });
const legM = mat(0xd8a040, { roughness: 0.6 }), thighM = mat(0x8a6a4a, { roughness: 0.9 });
const legs = [-1, 1].map(s => { const hip = new THREE.Group(); hip.position.set(s * 1.3, 0, 0.2); hutRig.add(hip);
  const thigh = new THREE.Mesh(new THREE.CapsuleGeometry(0.55, 1.2, 6, 12), thighM); thigh.position.y = -0.9; hip.add(thigh);
  const knee = new THREE.Group(); knee.position.y = -1.8; hip.add(knee); const shin = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.2, 2.2, 10), legM); shin.position.y = -1.1; knee.add(shin);
  const foot = new THREE.Group(); foot.position.y = -2.2; knee.add(foot); for (const a of [-0.5, 0, 0.5]) { const toe = new THREE.Mesh(new THREE.CapsuleGeometry(0.1, 0.8, 4, 8), legM); toe.rotation.set(Math.PI / 2, 0, 0); toe.position.set(Math.sin(a) * 0.45, 0, Math.cos(a) * 0.45); toe.rotation.y = a; foot.add(toe); }
  const back = new THREE.Mesh(new THREE.CapsuleGeometry(0.08, 0.4, 4, 8), legM); back.rotation.x = Math.PI / 2; back.position.z = -0.3; foot.add(back); return { hip, knee, foot }; });
const LEG = 4.0; // hip height when standing
function hutPose(t, mode, k = 0) { // 'stand' | 'walk' | 'crouch' (k 0..1)
  if (mode === 'walk') { const ph = t * 4; legs.forEach((l, i) => { const s = Math.sin(ph + i * Math.PI); l.hip.rotation.x = s * 0.5; l.knee.rotation.x = Math.max(0, -Math.cos(ph + i * Math.PI)) * 0.9; l.foot.rotation.x = -l.hip.rotation.x - l.knee.rotation.x; }); house.position.y = LEG + Math.abs(Math.sin(ph)) * 0.3; house.rotation.z = Math.sin(ph) * 0.05; }
  else { const c = mode === 'crouch' ? k : 0; legs.forEach(l => { l.hip.rotation.x = -c * 0.9; l.knee.rotation.x = c * 1.8; l.foot.rotation.x = -c * 0.9; }); house.position.y = LEG - c * 2.4 + Math.sin(t * 1.3) * 0.05; house.rotation.z = Math.sin(t * 0.9) * 0.02; }
  legs.forEach(l => l.hip.position.y = house.position.y);
}
const hutGlow = new THREE.PointLight(0xffa040, 4, 14, 1.5); scene.add(hutGlow);
const chimSmoke = smoke(v3(0, 0, 0), { height: 4 }); scene.add(chimSmoke);
const ff = fireflies(60, { x0: -12, x1: 12, y0: 0.5, y1: 4, z0: -12, z1: 8 }); scene.add(ff);

// ================= VERA'S VILLAGE (x 300) =================
const VX = 300; const village = makeWorld({ center: v3(VX, 0, 0), radius: 110, style: 'town', seed: 99, hills: false, clear: [{ x: VX, z: -6, r: 18 }] }); scene.add(horizonRing({ center: v3(VX, 0, 0), radius: 170, kind: 'hills', fogColor: 0x3a4050, seed: 5 })); scene.add(village.group);
const cottages = [[-10, -16, 0], [0, -17, 0], [10, -16, 0], [-6, 6, Math.PI], [7, 6, Math.PI]].map(([x, z, r], i) => { const b = building({ w: 5, h: 4.2, d: 5, wallColor: [0xc8b8a0, 0xb8a890, 0xd8c8b0, 0xa89880, 0xc8c0b0][i], roofColor: 0x6a4a3a, roofKind: 'gable', wall: 'siding', windowRows: 1, windowCols: 2, lit: 1.0, chimney: true, seed: 170 + i }); b.scale.setScalar(1.4); b.position.set(VX + x, 0, z); b.rotation.y = r; scene.add(b); return b; });

// ================= INSIDE THE HUT (x 2400) =================
const RX = 2400; const hutRoom = room({ w: 9, d: 7, h: 4.2, wall: 0x8a6a4a, stripe: 0x5a3a24, floor: 'wood', floorColor: 0x6a4a2a, windowWall: 'left', windows: 1 }); hutRoom.position.set(RX, 0, 0); scene.add(hutRoom); hutRoom.traverse(o => { if (o.isMesh) o.castShadow = false; });
const hwin = hutRoom.userData.winGlow;
const FIRE = v3(RX + 2.8, 0, -2.6); const fire = new THREE.Group(); { const flames = [0xffd060, 0xff8a2a, 0xff5a1a].map((c, i) => { const f = new THREE.Mesh(new THREE.ConeGeometry(0.32 - i * 0.07, 0.9 + i * 0.25, 10), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.85, depthWrite: false })); f.position.y = 0.55 + i * 0.1; fire.add(f); return f; }); fire.userData.flames = flames;
  const hearth = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.3, 1.2), mat(0x6a6460, { flatShading: true })); hearth.position.y = 0.15; fire.add(hearth); } fire.position.copy(FIRE); scene.add(fire);
const fireL = new THREE.PointLight(0xff9a4a, 0, 14, 1.5); fireL.position.copy(FIRE).add(v3(0, 1.4, 0.4)); scene.add(fireL);
const pot = potM; pot.position.set(RX + 2.8, 0.3, -2.5); scene.add(pot); const potSteam = smoke(v3(RX + 2.8, 1.6, -2.5), { height: 1.6, color: 0xffffff }); scene.add(potSteam);
const seeds = new THREE.Mesh(new THREE.ConeGeometry(1.4, 1.3, 20), mat(0x5a4a3a, { roughness: 1 })); seeds.position.set(RX - 1.2, 0.65, -1.2); scene.add(seeds);
const broom = broomM; scene.add(broom);
const stool = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.34, 0.6, 12), mat(0x7a5a3a)); stool.position.set(RX - 3.6, 0.3, -2.8); scene.add(stool);
const bread = breadM; bread.scale.setScalar(1.4); scene.add(bread);
const hutMotes = motes(50, { x0: RX - 4, x1: RX + 4, y0: 0.4, y1: 3.8, z0: -3, z1: 3 }, 0xffc890, 0.035, 2); scene.add(hutMotes);
const sparkle = motes(40, { x0: RX - 4.2, x1: RX - 3.0, y0: 0.5, y1: 1.8, z0: -3.2, z1: -2.4 }, 0xffe890, 0.05, 6); scene.add(sparkle);

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const vera = mk({ seed: 1, scale: 0.42, skin: 0xf2d2b4, shirt: 'coat', color: 0xd82a2a, sleeve: 0xd82a2a, pants: 0x3a3a5a, shoes: 0x6a3a1a, boots: true, hair: { style: 'ponytail', color: 0xe8c060 }, scarf: 0xf2c230, face: { lashes: true, freckles: true } });
const witch = mk({ seed: 2, scale: 0.6, skin: 0xd8d0b0, shirt: 'coat', color: 0x4a3a4a, sleeve: 0x4a3a4a, pants: 0x2a2a2a, hair: { style: 'long', color: 0xb8b8b8 }, hat: 'hood', hatColor: 0x2a1e2a, cape: 0x2a3a2a, face: { lashes: true } });
const doll = mk({ seed: 3, scale: 0.12, skin: 0xf4d8c0, shirt: 'tee', color: 0x8a6a8a, sleeve: 0x8a6a8a, stripe: 0x5a3a5a, pants: 0x6a5a4a, hair: { style: 'bun', color: 0xc8602a }, scarf: 0x3a8a6a, face: { lashes: true } });
const kicker = mk({ seed: 4, scale: 0.44, skin: 0xe0ac69, shirt: 'tee', color: 0x5a6a8a, sleeve: 0x5a6a8a, pants: 0x2a2a3a, hair: { style: 'swoop', color: 0x3a2a1a } });
const lantern = lanternM; lantern.scale.setScalar(2.2); lantern.position.set(0, -2.1, 0.3); vera.userData.P.armR.add(lantern); const lanL = new THREE.PointLight(0xffb040, 0, 12, 1.5); scene.add(lanL);
const ALL = [vera, witch, doll, kicker];
const T = storyTools(stage, TL, { V: [vera], Y: [witch] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /witch|wish/i.test(w) ? '#b48aff' : /fed|bread|kindness/i.test(w) ? '#7dffa8' : /failed/i.test(w) ? '#ff5a4a' : /fire|lantern|warm/i.test(w) ? '#ffb040' : null;

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); lantern.visible = false; lanL.intensity = 0; fireL.intensity = 0; hutRoom.scale.setScalar(1); seeds.visible = broom.visible = bread.visible = false; sparkle.visible = false; potSteam.visible = false;
  hutRig.position.copy(HUT); hutRig.rotation.y = 0; hutPose(t, 'stand'); village.setNight(0); fire.visible = true;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, 0), fov: 55 }, mood = 'night', inside = false, night = 0, sty = 'none', styAmt = 0, kin = null, life = [ff, snow], sky2 = [0x1a2040, 0x4a4a6a], fogC = 0x2a3040, fogFar = 160;
  const hutInside = () => { inside = true; mood = 'golden'; night = 0; life = [hutMotes, potSteam]; potSteam.visible = true; hwin.forEach(m => m.color.setHex(0x1a2a5a)); fireL.intensity = 3.6 + Math.sin(t * 13) * 0.4; fire.userData.flames.forEach((f, i) => f.scale.set(1, 1 + Math.sin(t * 9 + i * 2) * 0.18, 1)); };
  const dollAt = (sitting = true) => { put(doll, RX - 3.6, -2.8, 0.4, sitting ? sitY(doll, 0.6) : 0.6); };
  switch (sc.id) {
    case 1: case 2: { const walking = sc.id === 2; if (walking) { const d = clamp((t - sc.start) / 2.0); hutRig.position.set(HUT.x - 2 + d * 4, 0, HUT.z); hutRig.rotation.y = Math.PI / 2 - 0.4; hutPose(t, 'walk'); } else hutPose(t, 'stand');
      put(witch, HUT.x + 0.7, HUT.z + 2.4, 0, 0); witch.visible = !walking && t > 2.2; T.act(witch, 'evil', {}, 0.5);
      C = sc.id === 1 ? shots(t, 0, [[2.2, push(v3(2.4, 0.8, 9), v3(0, 4.6, -5), 50, 0.2)], [99, cu(witch, { ang: 0.2, d: 6.4, zoom: 0.2 })]]) : shots(t, sc.start, [[99, glide(v3(-8, 2.4, 6), v3(-6, 2.8, 7), v3(0, 3.6, -5), v3(1, 3.8, -5), 56)]]); break; }
    case 3: { const atHut = t > vs('vera') + 1.8;
      if (!atHut) { village.setNight(0); sky2 = [0x2a3050, 0x6a6a8a]; fogC = 0x5a6070; put(vera, VX, -6, 0.3); T.act(vera, 'sad', { armRx: -0.8 }, 0.6); lantern.visible = true; S('cold', 'NO FIRE', null, vs('vera') + 0.3, { x: 540, y: 320, size: 88, color: '#8ad0ff', banner: true, dur: 1.4 });
        C = push(v3(VX + 3.2, 3.0, 2.4), v3(VX, 1.6, -6), 50, 0.15)(clamp((t - sc.start) / 2)); }
      else { const ck = clamp((t - vs('vera') - 2.2) / 1.2); hutPose(t, 'crouch', ck); put(vera, HUT.x + 0.7, HUT.z + 4.4, Math.PI); T.act(vera, 'worried', ck < 0.2 ? { armRx: -1.6 + Math.max(0, Math.sin(t * 14)) * -0.4 } : take(t, vs('vera') + 2.4, 1), 1);
        C = push(v3(3.6, 2.0, 5.6), v3(0, 3.0, -4), 52, 0.15)(clamp((t - vs('vera') - 1.8) / 2.2)); }
      break; }
    case 4: { hutInside(); const n = t < vs('night2') ? 1 : t < vs('night3') ? 2 : 3; dollAt(); T.act(doll, 'sleepy', SIT, 0); setBlockFace(doll, 'sleepy');
      S('n' + n, 'NIGHT ' + n, null, [0, vs('night1'), vs('night2'), vs('night3')][n] + 0.05, { x: 540, y: 320, size: 90, banner: true, dur: 1.6 });
      if (n === 1) { seeds.visible = true; put(vera, RX - 0.1, -0.8, -1.2, 0); T.act(vera, 'worried', { armLx: -1.6 + Math.sin(t * 9) * 0.2, armRx: -1.6 - Math.sin(t * 9) * 0.2, bodyX: 0.35, headX: 0.3 }, 1); C = push(v3(RX + 1.6, 2.6, 2.4), v3(RX - 0.8, 1.0, -1.0), 48, 0.15)(clamp((t - vs('night1')) / 2.2)); }
      else if (n === 2) { const g = clamp((t - vs('night2')) / 2.0); hutRoom.scale.set(1 + g * 0.8, 1 + g * 0.3, 1 + g * 0.8); broom.visible = true; put(vera, RX + Math.sin(t * 3) * 1.4, 0.4, Math.PI / 2 + Math.cos(t * 3)); T.act(vera, 'scared', walk(t * 3, 2.4 * vera.scale.x), 1.2);
        vera.updateMatrixWorld(true); const hp = new THREE.Vector3(); vera.userData.P.armR.children[0].getWorldPosition(hp); broom.position.copy(hp).add(v3(0, -1.4, 0.3)); broom.rotation.set(0.4 + Math.sin(t * 12) * 0.3, 0, 0); C = glide(v3(RX + 1, 2.8, 4.0), v3(RX + 1.2, 5.0, 7.5), v3(RX, 1.2, 0), null, 56)(g); }
      else { put(vera, RX + 2.2, -1.4, Math.PI - 0.6); T.act(vera, 'cry', { armRx: -1.8 + Math.sin(t * 10) * 0.3, armLx: -1.0 }, 1.4); S('100', 'x100 GUESTS', null, vs('night3') + 0.6, { x: 540, y: 1250, size: 70, color: '#ff8a5a', banner: true, dur: 1.2 }); C = cu(vera, { ang: 0.5, d: 6.4, zoom: 0.18 })(clamp((t - vs('night3')) / 2)); }
      break; }
    case 5: { hutInside(); dollAt(); T.act(doll, 'sleepy', SIT, 0); setBlockFace(doll, 'sleepy'); const give = t > vs('failed') + 1.8;
      if (!give) { put(vera, RX + 0.4, 0.6, 0.4, sitY(vera, 0.55)); T.act(vera, 'cry', addPose(SIT, { headX: 0.35 }), 0.5); S('x', '✗ ✗ ✗', null, vs('failed') + 0.3, { x: 540, y: 320, size: 100, color: '#ff5a4a', banner: true, dur: 1.4 }); C = cu(vera, { ang: 0.1, d: 6.4, zoom: 0.18 })(clamp((t - sc.start) / 1.8)); }
      else { put(vera, RX - 2.6, -1.6, -2.3); T.act(vera, 'smile', { armRx: -1.2, bodyX: 0.3, headX: 0.3 }, 0.6); bread.visible = true; bread.position.set(RX - 3.45, 0.62, -2.6); bread.rotation.y = 0.4;
        C = { ...objCam(v3(RX - 3.1, 0.9, -2.2), -0.4, 3.4, 1.8, 48, 0.1)(clamp((t - vs('failed') - 1.8) / 2.6)), raw: true }; }
      break; }
    case 6: { hutInside(); dollAt(); T.act(doll, 'sleepy', SIT, 0); setBlockFace(doll, 'sleepy'); put(witch, RX + 0.6, -1.6, 0.3); put(vera, RX + 0.2, 1.4, Math.PI - 0.2);
      T.act(witch, t > vs('test') + 0.6 ? 'smile' : 'stern', t > vs('test') ? mixPose({}, { armLz: 1.2 }, gestureW(t, vs('test') + 0.2, 1.4)) : { armLx: -0.6 }, 0.5); T.act(vera, t > vs('test') + 1.0 ? 'confused' : 'sad', { headX: 0.2 }, 0.6);
      C = shots(t, sc.start, [[vs('know'), cu(witch, { ang: 0.0, d: 6.0, zoom: 0.2 })], [vs('test'), cu(vera, { ang: 0.3, d: 5.6, zoom: 0.18 })], [99, cu(witch, { ang: 0.25, d: 6.0, zoom: 0.15 })]]); break; }
    case 7: { hutInside(); const tw = vs('doll') + 0.2; const up = clamp((t - tw) / 0.8); put(doll, RX - 3.6, -2.8, 0.4, lerp(sitY(doll, 0.6), 0.6, up)); T.act(doll, up > 0.6 ? 'beam' : 'sleepy', up < 1 ? SIT : { armRz: -2.4 + Math.sin(t * 9) * 0.3 }, 1.5); sparkle.visible = up > 0;
      put(witch, RX + 0.6, -1.6, 0.3); put(vera, RX + 0.2, 1.4, Math.PI - 0.2); T.act(witch, 'smile', {}, 0.5); T.act(vera, up > 0 ? 'surprise' : 'confused', {}, 0.8);
      const flash = t > vs('kicked') + 2.4 && t < vs('kicked') + 4.4; if (flash) { sty = 'sepia'; styAmt = 0.9; put(kicker, RX - 2.9, -2.0, -2.4); T.act(kicker, 'smug', { legR: -1.2 + Math.max(0, Math.sin(t * 8)) * 0.6 }, 1.2); dollAt(); doll.rotation.z = 1.2; T.act(doll, 'sad', {}, 0); vera.visible = witch.visible = false; sparkle.visible = false;
        S('kick', 'NEXT!', null, vs('kicked') + 2.5, { x: 540, y: 320, size: 90, color: '#ff5a4a', banner: true, dur: 1.6 }); }
      C = shots(t, sc.start, [[vs('kicked'), objCam(v3(RX - 3.6, 0.8, -2.8), 0.4, 2.2, 0.4, 40, 0.2)], [vs('kicked') + 2.4, cu(witch, { ang: 0.1, d: 6.0, zoom: 0.18 })], [vs('kicked') + 4.4, push(v3(RX - 4.3, 1.1, -3.3), v3(RX - 2.9, 1.5, -2.0), 52, 0.12)], [99, glide(v3(RX + 2.6, 3.0, 4.6), v3(RX + 2.0, 2.8, 4.0), v3(RX - 1.2, 1.2, -1.2), null, 54)]]); break; }
    case 8: { const lk = clamp((t - vs('lantern') - 1.2) / 2.6); village.setNight(lk); sky2 = [0x1a2040, 0x4a4a6a]; fogC = 0x3a4050; put(vera, VX - 1 + clamp((t - sc.start) / 1.4) * 2, -6, 0.2); T.act(vera, 'beam', { armRx: -1.0 }, 1); lantern.visible = true; lanL.intensity = 3; vera.updateMatrixWorld(true); lantern.getWorldPosition(lanL.position);
      C = shots(t, sc.start, [[vs('lantern') + 1.4, cu(vera, { ang: 0.2, d: 6.6, zoom: 0.2 })], [99, glide(v3(VX + 6, 5, 8), v3(VX + 10, 9, 14), v3(VX, 2, -8), null, 56)]]); break; }
    case 9: { village.setNight(1); sky2 = [0x1a2040, 0x5a4a7a]; fogC = 0x3a4050; put(vera, VX + 1, -6, 0.2); T.act(vera, 'beam', { armRz: -2.4 + Math.sin(t * 7) * 0.3 }, 1); lantern.visible = true; lanL.intensity = 3; vera.updateMatrixWorld(true); lantern.getWorldPosition(lanL.position);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(VX + 4, 3, 2), v3(VX + 8, 16, 22), v3(VX + 1, 1.6, -6), v3(VX, 2, -10), 52, 'in')], [99, glide(v3(VX + 8, 16, 22), v3(VX + 12, 30, 44), v3(VX, 2, -10), v3(VX, 0, -30), 52)]]);
      kin = ['Who', 'would', 'YOU', 'share', 'your', 'bread', 'with?']; break; }
  }
  // hut glow + smoke follow the hut
  hutRig.updateMatrixWorld(true); const hw = house.localToWorld(v3(-0.8, -1.6, 1.9)); hutGlow.position.copy(hw); hutGlow.intensity = inside ? 0 : 4; chimSmoke.visible = false; /* the smoke puffs read as a big grey ball next to the hut */ chimSmoke.position.copy(house.localToWorld(v3(1.0, 0.6, 3.4))).sub(v3(0, 0, 0));
  sky.visible = !inside; if (!inside) sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(inside ? 0x2a1a10 : fogC); scene.fog.far = fogFar;
  updateAll(life, t); if (sparkle.visible) updateAll([sparkle], t); snow.visible = !inside; ff.visible = !inside && t < TL.scenes[2].start + 1.8; hutMotes.visible = inside;
  nsky.visible = !inside; nsky.userData.update(t, camera);
  return T.finish(t, C, { mood, inside, night, sty, styAmt, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff', '#7dffa8', '#fff'] });
};
window.__THREE = THREE; window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
