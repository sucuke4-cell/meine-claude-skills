// "In This World, Some Naps Last Twenty Years…" — spark: Rip Van Winkle (Irving 1819, public domain); story + characters are ours.
// Mountain top with the weather vane (x -300) · the town of Harlow (x 0) with Walt's old house at the edge (x 30).
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, treePine, building, canvasTex } from '../../shared/world_kit.js';
import { streetLamp, sign } from '../../shared/interior_kit.js';
import { makeWorld } from '../../shared/city_kit.js';
import { makeForest } from '../../shared/forest_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, run, travel, gestureW, take, mixPose, addPose, camBreath, hash } from '../../shared/motion_kit.js';
import { birds, windSway, smoke, leaves, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [vaneM, cupM, tableM, rockerM] = await Promise.all(['vane', 'cup', 'table', 'rocker'].map(n => glb(n, 1.8)));
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(14, 900, 110, 7); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e4ec, 120, 900);

// ================= THE MOUNTAIN (x -300) =================
const MX = -300, PEAK = v3(MX, 0, 0);
const forest = makeForest({ center: v3(MX, 0, 0), radius: 120, seed: 17, clear: [{ x: MX, z: 0, r: 10 }], paths: [[MX + 6, 3, MX + 60, 20, 3]] }); scene.add(forest.group);
const peakRocks = new THREE.Group(); { const rm = mat(0x8a8478, { roughness: 0.95, flatShading: true }); [[-6, 1.2, -6, 3], [7, 1.0, -5, 2.6], [-8, 0.8, 4, 2.2], [3, 0.5, -9, 2], [0, 0.4, -4, 1.4]].forEach(([x, y, z, s], i) => { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 1), rm); r.position.set(MX + x, y, z); r.rotation.set(i, i * 2, 0); r.castShadow = r.receiveShadow = true; peakRocks.add(r); }); } scene.add(peakRocks);
const vane = vaneM; vane.position.set(MX + 1.5, 0, -3.5); scene.add(vane);
const napTree = treeRound(5, 1.8); napTree.position.set(MX - 2.2, 0, -1.2); scene.add(napTree);
const mtLife = [birds(6, v3(MX, 30, -20), 22, 4), windSway(napTree, 1, 0.8), leaves(30, { x0: MX - 6, x1: MX + 4, y0: 0.2, y1: 6, z0: -5, z1: 3 }, [0xd8a030, 0xc8602a, 0x8aa83a], 3)]; mtLife.forEach(o => o.parent || scene.add(o));

// ================= HARLOW (town, x 0) + Walt's old house (x 30) =================
const town = makeWorld({ center: v3(0, 0, 0), radius: 180, style: 'town', seed: 66, clear: [{ x: 0, z: -6, r: 22 }, { x: 30, z: -6, r: 12 }] }); scene.add(town.group);
[[-15, 0x8ad0e0, 'plaster', 'hip', 121], [0, 0xf2a0b0, 'plaster', 'hip', 122], [15, 0xa0e0a0, 'siding', 'hip', 123]].forEach(([x, c, w, rk, s]) => { const b = building({ w: 6, h: 6.2, d: 5, wallColor: c, roofColor: 0x3a4a5a, roofKind: rk, wall: w, windowRows: 3, windowCols: 3, lit: 0.4, seed: s }); b.scale.setScalar(1.55); b.position.set(x, 0, -16); scene.add(b); });
const welcome = sign(['WELCOME TO HARLOW', 'pop. 12,400'], 4.4, 1.4, '#2a8a6a', '#ffffff', 'bold 90px Inter, Arial', '#ffffff'); welcome.position.set(-6, 3.6, -9.2); scene.add(welcome);
const wpost = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 3, 8), mat(0x5a5a5a)); wpost.position.set(-6, 1.5, -9.3); scene.add(wpost);
[-20, -6, 8].forEach(x => { const l = streetLamp(); l.scale.setScalar(1.5); l.position.set(x, 0.16, -5.0); scene.add(l); });
const HX = 30; const oldHouse = building({ w: 5, h: 4.4, d: 5, wallColor: 0xc8b8a0, roofColor: 0x5a3a2a, roofKind: 'gable', wall: 'siding', windowRows: 1, windowCols: 2, lit: 0.6, chimney: true, seed: 130 }); oldHouse.scale.setScalar(1.5); oldHouse.position.set(HX, 0, -16); scene.add(oldHouse);
const porch = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.3, 3), mat(0x9a7a5a, { roughness: 0.8 })); porch.position.set(HX, 0.15, -10.8); porch.receiveShadow = true; scene.add(porch);
const chair = rockerM; chair.position.set(HX - 1.6, 0.3, -10.6); chair.rotation.y = 0.2; scene.add(chair);
const table = tableM; table.position.set(HX - 0.2, 0.3, -10.4); scene.add(table); const TT = 0.3 + 0.74 * 1.8;
const cup = cupM; cup.position.set(HX - 0.2, TT, -10.4); scene.add(cup);
const steam = smoke(v3(HX - 0.2, TT + 0.25, -10.4), { height: 0.9, color: 0xffffff }); scene.add(steam);
const chimney = smoke(v3(HX + 1.4, 8.6, -17), { height: 4 }); scene.add(chimney);
const houseTrees = [[HX - 7, -11], [HX + 7, -11], [-24, -11], [24, -11]].map(([x, z], i) => { const t = treeRound(i + 33, 1.1); t.position.set(x, 0, z); scene.add(t); return windSway(t, i); });
scene.add(grassTufts(600, { x0: -26, x1: 40, z0: -12.6, z1: -8.6 }, { flowers: 0.25, keepOut: (x, z) => Math.abs(x - HX) < 3.4, seed: 8 }));
const townLife = [birds(8, v3(0, 34, -30), 26, 6), chimney, ...houseTrees]; steam.visible = false; /* close-ups made the steam a big white blob */

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x3a2a1a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const walt = mk({ seed: 1, scale: 0.6, skin: 0xe8b890, shirt: 'jacket', color: 0x3a6a4a, sleeve: 0x3a6a4a, pants: 0x4a3a2a, hair: { style: 'slick', color: 0x6a3a1a }, hat: 'cap', hatColor: 0xc83a2a, face: { beard: 0x6a3a1a } });
const oldWalt = mk({ seed: 1, scale: 0.6, skin: 0xe8b890, shirt: 'jacket', color: 0x5a6a4a, sleeve: 0x5a6a4a, pants: 0x5a4a3a, hair: { style: 'long', color: 0xe8e8e8 }, hat: 'cap', hatColor: 0x8a5a4a, longBeard: 0xf0f0f0, beardLen: 2.6 });
const junieKid = mk({ seed: 2, scale: 0.36, skin: 0xe8b890, shirt: 'tee', color: 0xf2c230, sleeve: 0xf2c230, pants: 0x3a4a7a, shoes: 0xd82a2a, hair: { style: 'ponytail', color: 0xc8602a }, face: { lashes: true, freckles: true } });
const junieTeen = mk({ seed: 2, scale: 0.48, skin: 0xe8b890, shirt: 'jacket', color: 0x3a8ab0, sleeve: 0x3a8ab0, pants: 0x2a2a3a, hair: { style: 'long', color: 0xc8602a }, face: { lashes: true, freckles: true } });
const junie = mk({ seed: 2, scale: 0.56, skin: 0xe8b890, shirt: 'coat', color: 0xf2c230, sleeve: 0xf2c230, pants: 0x3a4a6a, hair: { style: 'bun', color: 0xc8602a }, scarf: 0xd82a2a, face: { lashes: true, freckles: true } });
const FOLK = [[0x5a6a8a, 'jacket', 'bob', 0x3a2a1a, 0xe0ac69], [0x8a5a3a, 'coat', 'slick', 0x1a1010, 0x8d5524], [0x6a8a5a, 'puffer', 'curly', 0x2a1a10, 0xc68642], [0xc86a8a, 'coat', 'long', 0xc8602a, 0xf2d2b4], [0x4a4a5a, 'jacket', 'swoop', 0x6a3a1a, 0x6b4226]]
  .map(([c, sh, hs, hc, sk], i) => mk({ seed: 40 + i, scale: 0.58, skin: sk, shirt: sh, color: c, sleeve: c, pants: 0x2a2a3a, hair: { style: hs, color: hc }, headphones: i === 2 ? 0x2a2a2a : null, face: { lashes: i % 2 === 1 } }));
const ALL = [walt, oldWalt, junieKid, junieTeen, junie, ...FOLK];
const T = storyTools(stage, TL, { W: [oldWalt], J: [junie] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /twenty|years/i.test(w) ? '#ffd24a' : /coffee|warm/i.test(w) ? '#ff9a5a' : null;
const sleepPose = { legL: -1.5, legR: -1.5, headX: 0.45, headZ: 0.3, armLx: -0.3, armRx: -0.3 };

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); cup.visible = true; town.setNight(0); forest.setNight(0); chair.rotation.x = 0;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', night = 0, sty = 'none', styAmt = 0, kin = null, life = townLife, sky2 = [0x5aa8f0, 0xfff0dc], fogC = 0xd8e4ec;
  const napSpot = v3(MX - 1.2, 0, 0.2);
  switch (sc.id) {
    case 1: { life = mtLife; mood = 'golden'; sky2 = [0xff9a5e, 0xffe0b0]; put(oldWalt, napSpot.x, napSpot.z, 0.6, sitY(oldWalt, 0.5)); T.act(oldWalt, 'sleepy', sleepPose, 0.2);
      S('z', 'Z z z', headP(oldWalt).add(v3(0.6, 0.6, 0)), 0.2, { size: 90, color: '#ffffff', dur: 2.2 });
      C = shots(t, 0, [[99, push(v3(napSpot.x + 2.2, 1.6, napSpot.z + 3.4), v3(napSpot.x, 1.6, napSpot.z), 46, 0.2)]]); break; }
    case 2: { life = mtLife; const climb = t < vs('walt') + 1.6, fix = t >= vs('walt') + 1.6 && t < vs('walt') + 3.0;
      if (climb) { const u = clamp((t - sc.start) / 1.7); const p = v3(MX + 16 - u * 13, 0, 8 - u * 9); put(walt, p.x, p.z, Math.atan2(-13, -9)); T.act(walt, 'determined', walk(u * 20, 2.4 * walt.scale.x), 1);
        C = { cam: p.clone().add(v3(-3.5, 2.4, 3.2)).add(camBreath(t, 0.02)), look: p.clone().add(v3(0, 1.8, 0)), fov: 52 }; }
      else if (fix) { put(walt, MX + 1.5, -2.2, Math.PI); T.act(walt, 'determined', { armRx: -2.6 + Math.sin(t * 10) * 0.2, armLx: -2.2, headX: -0.4 }, 1); vane.rotation.y = Math.sin(t * 6) * 0.4;
        C = push(v3(MX + 4.2, 2.6, 2.6), v3(MX + 1.5, 3.2, -3), 48, 0.15)(clamp((t - vs('walt') - 1.6) / 1.4)); }
      else { const k = clamp((t - vs('walt') - 3.0) / 1.6); put(walt, napSpot.x, napSpot.z, 0.6, sitY(walt, 0.5)); T.act(walt, k > 0.5 ? 'sleepy' : 'smile', mixPose({ legL: -1.5, legR: -1.5 }, sleepPose, k), 0.4);
        // time-lapse: day → night → day... while he sleeps
        const tl = clamp((t - vs('walt') - 3.6) / 1.6) * 6; const n = 0.5 - 0.5 * Math.cos(tl * Math.PI); mood = n > 0.5 ? 'night' : 'golden'; sky2 = n > 0.5 ? [0x0c1638, 0x2a3a6a] : [0xff9a5e, 0xffe0b0]; forest.setNight(n); clouds.position.x = tl * 40;
        if (tl > 0) S('tl', '⏩', null, vs('walt') + 3.6, { x: 540, y: 320, size: 110, color: '#ffffff', banner: true, dur: 1.6 });
        C = push(v3(napSpot.x + 3.6, 2.0, napSpot.z + 4.4), v3(napSpot.x, 1.4, napSpot.z), 50, 0.2)(clamp((t - vs('walt') - 3.0) / 2.1)); }
      break; }
    case 3: { life = mtLife; put(oldWalt, napSpot.x, napSpot.z, 0.6, sitY(oldWalt, 0.5)); const wake = t > vs('woke') + 0.3; T.act(oldWalt, wake ? 'surprise' : 'sleepy', wake ? addPose({ legL: -1.5, legR: -1.5 }, take(t, vs('woke') + 0.3, 1.2)) : sleepPose, 1);
      S('y20', '20 YEARS', null, vs('woke') + 0.6, { x: 540, y: 320, size: 96, color: '#ffd24a', banner: true, dur: 1.6 });
      C = shots(t, sc.start, [[vs('woke') + 0.9, T.cu(oldWalt, { ang: 0.1, d: 7.6, zoom: 0.15 })], [99, push(v3(napSpot.x + 1.8, 0.6, napSpot.z + 4.2), v3(napSpot.x, 1.0, napSpot.z), 46, 0.15)]]); break; }
    case 4: { mood = 'bright'; const runK = t < vs('town') + 1.4;
      if (runK) { life = mtLife; const d = (t - sc.start) * 5.5; const p = v3(MX + 8 + d * 0.95, 0, 5 + d * 0.3); put(oldWalt, p.x, p.z, Math.atan2(0.95, 0.3)); T.act(oldWalt, 'worried', run(d, 2.4 * oldWalt.scale.x * 1.3), 1.4);
        C = { cam: p.clone().add(v3(3.4, 2.0, 3.4)).add(camBreath(t, 0.03)), look: p.clone().add(v3(0, 1.8, 0)), fov: 52 }; }
      else { FOLK.forEach((f, i) => { const sx = [-10, -4, 3, 9, 14][i]; put(f, sx, -7.4 + (i % 2) * 1.2, Math.PI / 2 + (t > vs('town') + 2.8 ? 0.9 : 0)); T.act(f, t > vs('seen') + 1.4 ? (i % 2 ? 'laugh' : 'smug') : t > vs('town') + 2.8 ? 'suspicious' : 'smile', t > vs('town') + 2.8 ? {} : walk(t * 1.2 + i, 2.4 * f.scale.x), 1); });
        put(oldWalt, 2.2, -4.6, -1.8); T.act(oldWalt, t > vs('seen') ? 'worried' : 'confused', t > vs('seen') ? mixPose({}, { armLz: 1.6, armRz: -1.6 }, gestureW(t, vs('seen') + 0.2, 2)) : { headY: Math.sin(t * 2) * 0.6 }, 1.2);
        C = shots(t, sc.start, [[vs('town') + 2.8, glide(v3(-8, 9, 12), v3(-5, 8, 10), v3(2, 2, -10), null, 56)], [vs('seen'), push(v3(6.4, 2.6, 0.6), v3(1.4, 2.2, -6), 50, 0.12)], [vs('seen') + 1.6, cu(oldWalt, { ang: 0.0, d: 6.2, zoom: 0.18 })], [99, T.twoShot(FOLK[1], FOLK[2], { side: 1, dist: 0.9, min: 4.6, h: 0.8, lookY: 2.4, fov: 50 })]]); }
      break; }
    case 5: { FOLK.forEach((f, i) => { const sx = [-10, -4, 3, 9, 14][i]; put(f, sx, -7.4 + (i % 2) * 1.2, Math.PI / 2 + 0.9); T.act(f, i % 2 ? 'laugh' : 'smug', { armRz: i % 2 ? -0.6 : 0 }, 1.4); }); put(oldWalt, 2.2, -4.6, -1.8); T.act(oldWalt, 'sad', { headX: 0.3 }, 0.4);
      S('h', 'HA HA', null, vs('laughed') + 0.2, { x: 540, y: 330, size: 90, color: '#ffd24a', banner: true, dur: 1.2 });
      C = shots(t, sc.start, [[vs('laughed') + 1.0, cu(FOLK[1], { ang: 0.2, d: 6.8, zoom: 0.15 })], [99, cu(oldWalt, { ang: 0.2, d: 6.0, zoom: 0.2 })]]); break; }
    case 6: { const u = clamp((t - sc.start) / 1.6); put(oldWalt, HX + 6 - u * 3, -6.0, -Math.PI / 2 - 0.6); T.act(oldWalt, t > vs('coffee') ? 'surprise' : 'worried', u < 1 ? walk(u * 6, 2.4 * oldWalt.scale.x) : {}, 0.8);
      C = shots(t, sc.start, [[vs('coffee'), push(v3(HX + 4, 3.0, 2.0), v3(HX - 0.6, 1.8, -10.6), 50, 0.15)], [99, objCam(v3(HX - 0.2, TT + 0.12, -10.4), 0.3, 1.1, 0.35, 40, 0.18)]]); break; }
    case 7: { put(oldWalt, HX + 0.4, -7.6, Math.PI); const out = clamp((t - vs('woman') - 0.1) / 1.0); put(junie, HX + 0.3, -12.4 + out * 2.6, 0); T.act(junie, t > vs('late') + 0.3 ? 'cry' : 'surprise', t > vs('late') ? { armLx: -0.3 } : walk(out * 3, 2.4 * junie.scale.x), 0.6); T.act(oldWalt, t > vs('late') ? 'cry' : 'surprise', {}, 0.8);
      C = shots(t, sc.start, [[vs('late'), push(v3(HX - 2.6, 2.4, -6.2), v3(HX + 0.3, 2.4, -11.2), 50, 0.15)], [99, cu(junie, { ang: 0.95, d: 6.4, zoom: 0.18 })]]); break; }
    case 8: { const hug = t > vs('knew') - 0.2;
      if (!hug) { sty = 'sepia'; styAmt = 0.8; const st = t < vs('every') + 1.1 ? 0 : t < vs('every') + 2.2 ? 1 : 2; const who = [junieKid, junieTeen, junie][st]; put(who, HX - 0.2, -11.4, 0); T.act(who, ['smile', 'smile', 'sad'][st], { armRx: -1.4, armLx: -0.6, headX: 0.3 }, 0.6);
        S('y' + st, ['1 YEAR', '10 YEARS', '20 YEARS'][st], null, vs('every') + [0, 1.1, 2.2][st], { x: 540, y: 320, size: 86, banner: true, dur: 1.1 });
        C = push(v3(HX - 3.8, 2.6, -8.4), v3(HX - 0.2, 1.8, -11.2), 46, 0.12)(clamp((t - sc.start) / 3.4)); }
      else { put(oldWalt, HX + 0.4, -9.4, Math.PI); put(junie, HX + 0.3, -10.3, 0); T.act(oldWalt, 'cry', { armLx: -1.6, armRx: -1.6 }, 0.6); T.act(junie, 'beam', { armLx: -1.6, armRx: -1.6 }, 0.6);
        S('love', '♥', headP(junie).add(v3(0.5, 0.6, 0)), vs('knew') + 0.2, { size: 120, color: '#ff6a8a', dur: 1.4 });
        C = T.twoShot(oldWalt, junie, { side: -1, dist: 1.2, min: 4.2, h: 0.6, lookY: 2.6, fov: 48 })(clamp((t - vs('knew') + 0.2) / 2)); }
      break; }
    case 9: { mood = 'golden'; sky2 = [0xff9a5e, 0xffe8c0]; put(oldWalt, HX - 1.6, -10.6, 0.2, sitY(oldWalt, 1.15)); chair.rotation.x = Math.sin(t * 1.3) * 0.05; T.act(oldWalt, 'beam', addPose(SIT, { armRx: -1.6 }), 0.4); put(junie, HX + 0.9, -10.0, -0.5); T.act(junie, 'smile', {}, 0.5);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(HX + 2, 3.2, -5), v3(HX + 8, 16, 18), v3(HX - 0.4, 2, -10.6), v3(HX, 2, -14), 52, 'in')], [99, glide(v3(HX + 8, 16, 18), v3(HX + 14, 30, 44), v3(HX, 2, -14), v3(HX - 10, 0, -40), 52)]]);
      kin = ['Who', 'would', 'wait', 'for', 'YOU?']; break; }
  }
  sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(fogC);
  updateAll(life, t); mtLife[0].visible = life === mtLife; townLife[0].visible = life === townLife; mtLife[2].visible = life === mtLife; if (!(sc.id === 2)) clouds.position.x = (t * 1.2) % 60;
  return T.finish(t, C, { mood, night, sty, styAmt, kin, kinT0: vs('question') - 0.1, HL, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#ffd24a'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
