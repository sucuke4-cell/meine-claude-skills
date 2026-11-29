// "In This World, a Magic Fish Grants Wishes…" — spark: The Fisherman and His Wife (Grimm, public domain); story + characters are ours.
// Shore + pier + sea (x 0, sea toward -z). The cottage becomes a big house, then a palace; the sea gets wilder with every wish.
const TL = await (await fetch('./timeline.json')).json();
import * as THREE from 'three';
import { makeBlockAvatar } from '../../shared/avatars_block.js';
import { v3, mat, makeSky, cloudField, contactShadow, treeRound, building, pier, boat, rainField, canvasTex } from '../../shared/world_kit.js';
import { grassTufts } from '../../shared/detail_kit.js';
import { E, clamp, lerp, walk, travel, gestureW, take, mixPose, addPose, camBreath, hash, popScale } from '../../shared/motion_kit.js';
import { birds, windSway, motes, smoke, updateAll } from '../../shared/life_kit.js';
import { rimShade } from '../../shared/light_kit.js';
import { addEyes } from '../../shared/alive_kit.js';
import { setupStage, storyTools } from '../../shared/story_kit.js';
import { ocean, splash, ripples } from '../../shared/water_kit.js';

const VO = TL.vo; const vs = k => VO[k].start, ve = k => VO[k].start + VO[k].dur;
const stage = await setupStage(TL); const { scene, camera, style, glb } = stage;
const [fishM, rodM] = await Promise.all(['fish', 'rod'].map(n => glb(n, 1.8)));
const sky = makeSky(0x5aa8f0, 0xfff0dc, 2600); scene.add(sky); stage.sky = sky; const clouds = cloudField(16, 900, 110, 4); scene.add(clouds);
scene.fog = new THREE.Fog(0xd8e4ec, 80, 700);

// ================= SEA with real waves (vertex displacement, pure function of t + storm) =================
const sea = ocean({ size: 900, segments: 260, shoreZ: -2, shoreDir: -1, deep: 0x0a3550, shallow: 0x1a8aa0, sky: 0xa8d4ff, seed: 4 }); sea.position.set(0, 0, -200); scene.add(sea);
const SKYCOL = { calm: 0xa8d4ff, storm: 0x5a6878, sunset: 0xffb880 };
function waves(t, storm) { sea.userData.update(t, { storm, sky: storm > 0.5 ? SKYCOL.storm : t > vs('poof3') ? SKYCOL.sunset : SKYCOL.calm, deep: storm > 0.5 ? 0x0a2230 : 0x0a3550, shallow: storm > 0.5 ? 0x2a5a68 : 0x1a8aa0 }); }
const seaY = (x, z, t, storm) => sea.userData.heightAt(x, z, t);
const fishSplash = splash({ position: new THREE.Vector3(3, 0, -22), t0: 0.15, power: 0.9, seed: 2 }); scene.add(fishSplash); const fishSplash2 = splash({ position: new THREE.Vector3(3, 0, -20), t0: 1.95, power: 0.7, seed: 3 }); scene.add(fishSplash2);
const releaseRip = ripples({ position: new THREE.Vector3(6.5, 0.1, -19.6), rings: 4, period: 1.4, radius: 2.0 }); scene.add(releaseRip);
// shore
const sand = new THREE.Mesh(new THREE.PlaneGeometry(400, 120), mat(0xc8b080, { roughness: 1 })); sand.rotation.x = -Math.PI / 2; sand.position.set(0, 0.3, 58); sand.receiveShadow = true; sand.userData.noBlock = true; scene.add(sand);
const grass = new THREE.Mesh(new THREE.PlaneGeometry(400, 100), mat(0x5aa040, { roughness: 1 })); grass.rotation.x = -Math.PI / 2; grass.position.set(0, 0.32, 72); grass.userData.noBlock = true; scene.add(grass);
const dock = pier(16, 2.4, 2.5); dock.position.set(6, 0.3, -10); dock.rotation.y = Math.PI; scene.add(dock); const DOCK_END = v3(6, 0, -18), DY = 1.49;
const tboat = boat(0x8a3a2a); tboat.position.set(9.5, 0, -16); scene.add(tboat);
const HOME = v3(-4, 0.3, 8);
const hut = building({ w: 4, h: 3.4, d: 4, wallColor: 0xc8b8a0, roofColor: 0x5a4a3a, roofKind: 'hip', wall: 'plaster', windowRows: 1, windowCols: 1, lit: 0.6, chimney: true, seed: 201 }); hut.scale.setScalar(1.3); hut.position.copy(HOME); scene.add(hut);
const bigHouse = building({ w: 7, h: 6.2, d: 6, wallColor: 0xe8d0b0, roofColor: 0x3a5a8a, roofKind: 'hip', wall: 'plaster', windowRows: 3, windowCols: 3, lit: 0.6, chimney: true, seed: 202 }); bigHouse.scale.setScalar(1.4); bigHouse.position.copy(HOME).add(v3(0, 0, 3)); scene.add(bigHouse);
const palace = new THREE.Group(); { const pm = mat(0xf4ecd8, { roughness: 0.6 }), gm = mat(0xe8b830, { metalness: 0.8, roughness: 0.3 }), rm = mat(0x3a5ad8);
  const keep = building({ w: 12, h: 9, d: 9, wallColor: 0xf4ecd8, roofColor: 0x3a5ad8, roofKind: 'hip', wall: 'plaster', windowRows: 3, windowCols: 5, lit: 0.6, seed: 203 }); keep.scale.setScalar(1.4); palace.add(keep);
  for (const x of [-9.5, 9.5]) { const tw = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.8, 20, 16), pm); tw.position.set(x, 10, -2); palace.add(tw); const rf = new THREE.Mesh(new THREE.ConeGeometry(3.2, 6, 16), rm); rf.position.set(x, 23, -2); palace.add(rf); const ball = new THREE.Mesh(new THREE.SphereGeometry(0.6, 12, 10), gm); ball.position.set(x, 26.4, -2); palace.add(ball); }
  const balcony = new THREE.Mesh(new THREE.BoxGeometry(6, 0.4, 2.4), pm); balcony.position.set(0, 9, 7.6); palace.add(balcony); palace.userData.balcony = v3(0, 9.2, 7.6); }
palace.position.copy(HOME).add(v3(0, 0, 4)); scene.add(palace);
const trees = [[-20, 14], [14, 14], [-26, 20], [22, 22]].map(([x, z], i) => { const t = treeRound(i + 11, 1.2); t.position.set(x, 0.3, z); scene.add(t); return windSway(t, i, 1); });
scene.add(grassTufts(500, { x0: -30, x1: 30, z0: 24, z1: 40 }, { flowers: 0.2, seed: 5 }));
const rain = rainField(2500, 70, 30, 3); rain.position.set(0, 0, -6); scene.add(rain); { const u = rain.userData.update; rain.userData.update = t => u(t, 0, 0); }
const bolt = new THREE.PointLight(0xd8e8ff, 0, 200, 1); bolt.position.set(-20, 40, -40); scene.add(bolt);
const sparkle = motes(50, { x0: -2, x1: 2, y0: 0.5, y1: 4, z0: -2, z1: 2 }, 0xffe890, 0.06, 4); scene.add(sparkle);
const calmLife = [birds(8, v3(0, 26, -20), 26, 4), ...trees], stormLife = [rain, ...trees];

// ================= THE FISH (golden, alive) =================
const fish = fishM; fish.scale.setScalar(2.4); fish.traverse(m => { if (m.isMesh) { m.material.metalness = 0.15; m.material.roughness = 0.45; } }); fish.userData.noBlock = true; scene.add(fish); const fishEyes = addEyes(fish, { pos: v3(0.135, 0.045, 0.0), rotY: Math.PI / 2, spread: 0.1, size: 0.034, lid: 0xc88a10, seed: 5, brows: false }); const fishEyes2 = { set() {} };

// ================= CHARACTERS =================
const mk = o => { const a = makeBlockAvatar({ shoes: 0x2a2a2a, ...o }); a.userData.noBlock = true; a.add(contactShadow(1.7 / a.scale.x)); scene.add(a); rimShade(a); return a; };
const tobi = mk({ seed: 1, scale: 0.58, skin: 0xe8b890, shirt: 'coat', color: 0xf2c230, sleeve: 0xf2c230, pants: 0x3a4a6a, boots: true, shoes: 0x2a2a2a, hair: { style: 'slick', color: 0xe8e8e8 }, hat: 'cap', hatColor: 0x2a3a6a, face: { beard: 0xe8e8e8 } });
const greta = mk({ seed: 2, scale: 0.56, skin: 0xf2d2b4, shirt: 'jacket', color: 0xa83a5a, sleeve: 0xa83a5a, pants: 0x4a3a4a, hair: { style: 'bun', color: 0xc8c0b0 }, pearls: true, scarf: 0x6a3a8a, face: { lashes: true } });
const rod = rodM; rod.scale.setScalar(1.6); rod.rotation.x = -0.7; rod.position.set(0, -1.8, 0.4); tobi.userData.P.armR.add(rod);
const ALL = [tobi, greta];
const T = storyTools(stage, TL, { G: [greta] }); const { put, act, SIT, sitY, shots, push, glide, cu, objCam, S, headP } = T;
const HL = w => /wish|wishes/i.test(w) ? '#ffd24a' : /sea|storm|roared/i.test(w) ? '#8ad0ff' : /home|safe/i.test(w) ? '#7dffa8' : null;

window.renderAt = function (t) {
  T.begin(t); ALL.forEach(a => a.visible = false); fish.visible = false; fishEyes.set(t, { open: 0 }); fishEyes2.set(t, { open: 0 }); hut.visible = true; bigHouse.visible = palace.visible = false; palace.rotation.set(0, 0, 0); palace.position.copy(HOME).add(v3(0, 0, 4)); rod.visible = true;
  rain.visible = false; bolt.intensity = 0; sparkle.visible = false;
  const sc = TL.scenes.find(s => t >= s.start && t < s.end) || TL.scenes[TL.scenes.length - 1];
  let C = { cam: v3(0, 5, 12), look: v3(0, 1.5, -5), fov: 55 }, mood = 'bright', night = 0, kin = null, life = calmLife, storm = 0, sky2 = [0x5aa8f0, 0xfff0dc], fogC = 0xd8e4ec, flash = 0, shake = v3();
  const tP = vs('poof1') + 0.1, tPal = vs('poof2') + 0.1, tH = vs('poof3') + 0.1;
  // which home stands (hut → big house → palace → hut)
  const stage_ = t < tP ? 0 : t < tPal ? 1 : t < tH ? 2 : 0; hut.visible = stage_ === 0; bigHouse.visible = stage_ === 1; palace.visible = stage_ === 2;
  storm = t < tP ? 0 : t < tPal ? 0.25 : t < vs('roared') ? 0.5 : t < tH ? 1 : 0; storm = Math.min(storm, t < tH ? 1 : Math.max(0, 1 - (t - tH) * 2));
  flash = [tP, tPal, tH].reduce((a, p) => Math.max(a, 1 - Math.abs(t - p) / 0.18), 0); if (flash > 0) sparkle.visible = true;
  if (storm > 0.4) { mood = 'storm'; sky2 = [0x3a4050, 0x6a7080]; fogC = 0x5a6070; } if (storm > 0.8) { rain.visible = true; life = stormLife; const lb = [vs('roared') + 0.4, vs('roared') + 2.2, vs('window') + 1.5].reduce((a, p) => Math.max(a, 1 - Math.abs(t - p) / 0.12), 0); bolt.intensity = lb * 60; flash = Math.max(flash, lb * 0.6); shake = v3(Math.sin(t * 31) * 0.03, Math.sin(t * 27) * 0.03, 0); }
  if (t > tH) { mood = 'golden'; sky2 = [0xff9a5e, 0xffe8c0]; fogC = 0xe0c8a0; }
  waves(t, storm); fishSplash.userData.update(t); fishSplash2.userData.update(t); releaseRip.userData.update(t); releaseRip.visible = sc.id === 2 && t > vs('caught') + 2.2; const boatY = seaY(9.5, -16, t, storm); tboat.position.y = boatY; tboat.rotation.z = Math.sin(t * 1.4) * (0.04 + storm * 0.3); tboat.rotation.x = Math.sin(t * 1.1) * (0.02 + storm * 0.2);
  switch (sc.id) {
    case 1: { const u = (t % 2.2) / 2.2; fish.visible = true; const fp = v3(3, -0.6 + Math.sin(Math.min(u, 1) * Math.PI) * 3.4, -22 + u * 2); fish.position.copy(fp); fish.rotation.set(0, -Math.PI / 2, 0.8 - u * 1.6); fishEyes.set(t, { open: 1, mood: 'happy' }); fishEyes2.set(t, { open: 1, mood: 'happy' });
      put(tobi, DOCK_END.x, DOCK_END.z + 1.2, Math.PI, DY); T.act(tobi, 'surprise', { armRx: -1.2 }, 0.6);
      C = shots(t, 0, [[2.2, () => ({ cam: v3(0.2, 1.7, -17.2).add(camBreath(t, 0.02)), look: fp.clone(), fov: 46 })], [99, glide(v3(16, 6, -2), v3(14, 5, -4), v3(4, 1, -20), null, 54)]]); break; }
    case 2: { put(tobi, DOCK_END.x, DOCK_END.z + 1.2, Math.PI, DY); rod.visible = false; const rel = t > vs('caught') + 1.8; T.act(tobi, 'smile', rel ? { armLx: -0.8, armRx: -0.8 } : { armLx: -1.5, armRx: -1.5 }, 0.6);
      fish.visible = true; if (!rel) { fish.position.set(DOCK_END.x, 1.85 + DY, DOCK_END.z - 0.1); fish.rotation.set(0, 0.2, 0); } else { const d = clamp((t - vs('caught') - 1.8) / 0.8); fish.position.set(DOCK_END.x + 0.5, lerp(1.6 + DY, seaY(6.5, -19.4, t, 0) + 0.3, d), DOCK_END.z - 1.4 - d * 0.4); fish.rotation.set(0, 0.6, Math.sin(t * 5) * 0.2); }
      fishEyes.set(t, { open: 1, mood: rel ? 'happy' : 'worried' }); fishEyes2.set(t, { open: 1, mood: rel ? 'happy' : 'worried' }); fish.scale.setScalar(2.4 * (1 + (T.talking('F') ? Math.abs(Math.sin(t * 16)) * 0.05 : 0)));
      C = shots(t, sc.start, [[vs('thanks'), cu(tobi, { ang: 0.3, d: 6.4, zoom: 0.18 })], [99, objCam(fish.position.clone(), 0.6, 3.4, 0.5, 44, 0.2)]]); break; }
    case 3: { const w = travel(t, sc.start, 2.2, 10); put(tobi, DOCK_END.x, DOCK_END.z + 2 + w, 0, DY); T.act(tobi, 'smile', w < 9.8 ? walk(w * 2, 2.4 * tobi.scale.x) : {}, 0.6); put(greta, HOME.x + 0.8, HOME.z - 5.5, -0.5); T.act(greta, t > vs('bigger') ? 'grin' : 'suspicious', t > vs('bigger') ? mixPose({}, { armLz: 2.4, armRz: -2.4 }, gestureW(t, vs('bigger'), 1)) : { armLz: 0.6, armRz: -0.6 }, 1);
      C = shots(t, sc.start, [[vs('home') + 1.6, glide(v3(14, 4, 4), v3(12, 3.6, 3), v3(6, 1.6, -8), null, 52)], [99, cu(greta, { ang: 0.1, d: 6.4, zoom: 0.18 })]]); break; }
    case 4: case 5: { put(greta, HOME.x + 0.8, HOME.z - 5.5 - (sc.id === 5 ? 0 : 0), -0.4); T.act(greta, sc.id === 5 && t > tPal ? 'beam' : sc.id === 5 ? 'grin' : 'beam', sc.id === 5 && t < tPal ? mixPose({}, { armLz: 2.6, armRz: -2.6 }, gestureW(t, vs('palace'), 0.8)) : { armLz: 1.4, armRz: -1.4 }, 1.2);
      put(tobi, HOME.x + 3.4, HOME.z - 5.4, -0.9); T.act(tobi, 'worried', { headY: 0.8 }, 0.6);
      if (sc.id === 4) C = shots(t, sc.start, [[vs('poof1') + 1.2, glide(v3(10, 4, -8), v3(8, 4.4, -9), v3(HOME.x, 4, HOME.z), null, 56)], [99, glide(v3(18, 4, -6), v3(17, 4.5, -8), v3(9.5, 1, -16), v3(9.5, 1.4, -16), 50)]]);
      else C = shots(t, sc.start, [[vs('poof2'), cu(greta, { ang: 0.0, d: 6.0, zoom: 0.2 })], [99, glide(v3(12, 6, -12), v3(16, 10, -18), v3(HOME.x, 8, HOME.z), null, 58)]]); break; }
    case 6: { const bp = palace.position.clone().add(palace.userData.balcony); put(greta, bp.x, bp.z, 0, bp.y); T.act(greta, t > vs('roared') + 1.2 ? 'scared' : 'evil', t > vs('roared') + 1.2 ? take(t, vs('roared') + 1.2, 1) : { armLz: 2.8, armRz: -2.8 }, 1.2);
      const slide = clamp((t - vs('roared') - 2.0) / 1.6); palace.rotation.z = -slide * 0.12; palace.position.y = -slide * 1.2;
      C = shots(t, sc.start, [[vs('roared'), cu(greta, { ang: 0.2, d: 7.0, zoom: 0.18 })], [vs('roared') + 2.0, glide(v3(8, 3, -24), v3(10, 4, -26), v3(HOME.x, 10, HOME.z), null, 58)], [99, push(v3(-14, 4, -4), v3(HOME.x, 8, HOME.z + 4), 56, 0.15)]]); break; }
    case 7: { const bp = palace.position.clone().add(palace.userData.balcony); palace.rotation.z = -0.12; palace.position.y = -1.2; put(greta, bp.x, bp.z, 0.2, bp.y - 1.2); T.act(greta, 'sad', { armLx: -1.0, headX: 0.2 }, 0.4);
      tboat.updateMatrixWorld(true); put(tobi, tboat.position.x, tboat.position.z + 0.2, Math.PI, tboat.position.y + 0.55); tobi.rotation.z = tboat.rotation.z; T.act(tobi, 'scared', { armRx: -2.6, armLx: -2.2 }, 1.6); rod.visible = false;
      C = shots(t, sc.start, [[vs('window') + 2.0, cu(greta, { ang: 0.15, d: 6.4, zoom: 0.18 })], [99, () => ({ cam: v3(19, 5, -6).add(camBreath(t, 0.06)), look: tboat.position.clone().add(v3(0, 1.4, 0)), fov: 46 })]]); break; }
    case 8: { const home = t > tH; if (!home) { const bp = palace.position.clone().add(palace.userData.balcony); palace.rotation.z = -0.12; palace.position.y = -1.2; put(greta, bp.x, bp.z, 0.2, bp.y - 1.2); T.act(greta, 'cry', { armLx: -1.5, armRx: -1.5 }, 0.5); C = cu(greta, { ang: 0.1, d: 6.0, zoom: 0.25 })(clamp((t - sc.start) / 2)); }
      else { put(greta, HOME.x + 0.8, HOME.z - 5.4, 0.3); const w = travel(t, tH + 0.3, 1.6, 3.4); put(tobi, HOME.x + 3.6 - w * 0.9, HOME.z - 8.4 + w * 0.7, -0.9); T.act(greta, 'beam', { armLx: -1.4, armRx: -1.4 }, 0.8); T.act(tobi, 'beam', w < 3.3 ? walk(w * 2, 2.4 * tobi.scale.x) : { armLx: -1.4, armRx: -1.4 }, 0.8);
        C = T.twoShot(greta, tobi, { side: -1, dist: 1.2, min: 5, h: 1.0, lookY: 2.4, fov: 50 })(clamp((t - tH) / 2.4)); }
      break; }
    case 9: { mood = 'golden'; sky2 = [0xff9a5e, 0xffe8c0]; put(greta, HOME.x + 0.8, HOME.z - 5.4, Math.PI + 0.25); put(tobi, HOME.x + 1.9, HOME.z - 5.5, Math.PI - 0.25); T.act(greta, 'beam', {}, 0.6); T.act(tobi, 'beam', { armRz: -2.4 + Math.sin(t * 6) * 0.3 }, 0.8);
      C = shots(t, sc.start, [[vs('question') - 0.1, glide(v3(-2.6, 3, -6), v3(6, 14, -22), v3(HOME.x + 1.3, 2.2, HOME.z - 5.5), v3(HOME.x + 1.3, 1.5, HOME.z - 5.5), 54, 'in')], [99, glide(v3(6, 14, -22), v3(10, 24, -38), v3(HOME.x + 1, 2, HOME.z - 5.5), v3(HOME.x, 2, HOME.z), 54)]]);
      kin = ['What', 'would', 'YOU', 'never', 'trade?']; break; }
  }
  sky.userData.setColors(sky2[0], sky2[1]); scene.fog.color.setHex(fogC); clouds.visible = true; clouds.position.x = (t * (1.2 + storm * 8)) % 60;
  updateAll(life, t); calmLife[0].visible = life === calmLife; if (sparkle.visible) { sparkle.position.copy(stage_ === 2 ? palace.position : stage_ === 1 ? bigHouse.position : hut.position).add(v3(0, 3, 0)); updateAll([sparkle], t); }
  const tn = document.getElementById('tint'); tn.style.background = '#fff6e0'; tn.style.opacity = flash;
  return T.finish(t, C, { mood, night, kin, kinT0: vs('question') - 0.1, HL, shake, kinColors: ['#fff', '#fff', '#ffd24a', '#fff', '#fff'] });
};
window.__scene = scene; window.DURATION = TL.duration; window.READY = true;
